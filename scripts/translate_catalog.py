#!/usr/bin/env python3
"""Free offline localization using open-source Argos Translate models.

Only language pairs present in the upstream Argos package index are translated.
Other registered languages safely retain English fallback until a model exists.
New/changed products are translated automatically during storefront builds.
"""
import argparse, hashlib, json, re
from pathlib import Path

import argostranslate.package
import argostranslate.translate

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description="Translate storefront catalogue and UI copy with Argos Translate.")
parser.add_argument("--ui-only",action="store_true",help="Only fill missing UI keys; do not reprocess products or e-book copy.")
parser.add_argument("--retry-fallback-ui",action="store_true",help="Retry previously stored English-fallback UI keys.")
parser.add_argument("--product",help="Translate one Gumroad product identified by permalink, retained alias, or product ID.")
ARGS=parser.parse_args()
REGISTRY_PATH=ROOT/"locales/languages.json"
REGISTRY_DATA=json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
REG=REGISTRY_DATA["languages"]
CAT=json.loads((ROOT/"catalog-data.json").read_text(encoding="utf-8"))
EBOOK_COPY=json.loads((ROOT/"ebook-copy.json").read_text(encoding="utf-8"))
source=(ROOT/"assets/i18n.js").read_text(encoding="utf-8")
match=re.search(r"const M=(\{[\s\S]*?\});\nconst map=",source)
if not match: raise SystemExit("Could not locate canonical UI dictionary.")
UI_DICTIONARY=json.loads(match.group(1))
ui=UI_DICTIONARY["en"]

# Argos package language codes are not always identical to BCP-47 storefront tags.
CODE_MAP={"zh-CN":"zh","pt":"pt","fa":"fa","he":"he","ar":"ar"}
def product_selected(product):
    if not ARGS.product:
        return True
    identifiers=[product.get("permalink"),product.get("product_id"),*(product.get("permalink_aliases") or [])]
    return ARGS.product.casefold() in {str(value).strip().casefold() for value in identifiers if value}

def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

print("Refreshing the free Argos Translate model index...",flush=True)
argostranslate.package.update_package_index()
available=argostranslate.package.get_available_packages()
print(f"Argos model index ready: {len(available)} package(s).",flush=True)
installed_codes={x.code for x in argostranslate.translate.get_installed_languages()}
translation_cache={}

def get_translator(target):
    target=CODE_MAP.get(target,target)
    if target in translation_cache: return translation_cache[target]
    installed=argostranslate.translate.get_installed_languages()
    src=next((x for x in installed if x.code=="en"),None)
    dst=next((x for x in installed if x.code==target),None)
    if src and dst:
        translator=src.get_translation(dst)
        if translator:
            translation_cache[target]=translator
            return translator
    package=next((p for p in available if p.from_code=="en" and p.to_code==target),None)
    if not package:
        translation_cache[target]=None
        print(f"NO MODEL: en -> {target}; keeping English fallback.")
        return None
    try:
        print(f"Installing free Argos model en -> {target}...")
        argostranslate.package.install_from_path(package.download())
        installed=argostranslate.translate.get_installed_languages()
        src=next(x for x in installed if x.code=="en")
        dst=next(x for x in installed if x.code==target)
        translation_cache[target]=src.get_translation(dst)
        return translation_cache[target]
    except Exception as exc:
        print(f"MODEL ERROR {target}: {exc}; keeping English fallback.")
        translation_cache[target]=None
        return None

def translate_many(values, target):
    translator=get_translator(target)
    if translator is None: return None
    result=[]
    for index,value in enumerate(values,1):
        # Argos splits longer content into sentence-sized segments internally.
        try:
            result.append(translator.translate(str(value)))
            if index==1 or index%10==0 or index==len(values):
                print(f"  {target}: translated {index}/{len(values)} strings",flush=True)
        except Exception as exc:
            print(f"Translation failed for {target}: {exc}")
            return None
    return result

for lang_index,lang in enumerate(REG,1):
    code=lang["code"]
    if code=="en": continue
    target=CODE_MAP.get(code,code)
    print(f"[{lang_index}/{len(REG)}] Processing locale {code} ({target})...",flush=True)
    path=ROOT/"locales"/(code+".json")
    old=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    ui_hash=digest(ui)
    products=old.setdefault("products",{})
    pending=[]
    for p in CAT["products"]:
        if not p.get("published") or not product_selected(p): continue
        key=p["permalink"]
        from localization_source import landing_translation_fields
        fields=landing_translation_fields(p)
        existing=products.get(key,{})
        existing_status=existing.get("_translation_status")
        if existing_status in ("editorial-draft-ai-assisted","editorially-reviewed"):
            if existing.get("_source_hash")!=digest(fields):
                print(f"REVIEW REQUIRED: {code}/{key} source changed; preserving editorial copy.")
            continue
        if existing.get("_source_hash")!=digest(fields):
            pending.append((p,key,fields))
    existing_ui=old.setdefault("ui",{})
    # Reuse the exact hand-authored gallery dictionary wherever it exists.
    # For all other locales, add only missing keys through the same Argos engine;
    # never regenerate or overwrite the gallery's existing product/UI translations.
    manual_ui=UI_DICTIONARY.get(code,{})
    for key in ui:
        if key not in existing_ui and key in manual_ui:
            existing_ui[key]=manual_ui[key]
    reviewed_ui = old.get("_ui_reviewed") is True and bool(existing_ui)
    if reviewed_ui and old.get("_ui_source_hash") != ui_hash:
        print(f"REVIEW REQUIRED: {code} source UI changed; preserving reviewed translation.")
    needs_ui=not bool(existing_ui)
    fallback_ui_keys=set(old.get("_ui_fallback_keys",[]))
    missing_ui_keys=[key for key in ui if key not in existing_ui or (ARGS.retry_fallback_ui and key in fallback_ui_keys)]
    if ARGS.ui_only and not needs_ui and not missing_ui_keys:
        print(f"UI up to date: {code}; skipping catalogue and e-book translation.",flush=True)
        continue
    needs_missing_ui=bool(missing_ui_keys)
    selected_ebook_keys={p["permalink"] for p in CAT["products"] if p.get("published") and product_selected(p) and p.get("content_type")=="ebook"}
    needs_ebooks = False if ARGS.ui_only else any(
        not isinstance(old.get("ebooks",{}).get(book_key),dict)
        or old.get("ebooks",{}).get(book_key,{}).get("_source_hash") != digest(copy.get("en",{}))
        or not isinstance(old.get("ebooks",{}).get(book_key,{}).get("title"),str)
        or len(old.get("ebooks",{}).get(book_key,{}).get("title","").strip()) < 1
        or not isinstance(old.get("ebooks",{}).get(book_key,{}).get("overview"),str)
        or len(old.get("ebooks",{}).get(book_key,{}).get("overview","").strip()) < 80
        or any(
            not isinstance(old.get("ebooks",{}).get(book_key,{}).get(field),str)
            or len(old.get("ebooks",{}).get(book_key,{}).get(field,"").strip()) < minimum
            for field,minimum in (("subtitle",8),("strapline",8),("audience",30),("cta",8),("format",8),("structure",3),("delivery",8))
        )
        or any(
            not isinstance(old.get("ebooks",{}).get(book_key,{}).get(field),list)
            or len(old.get("ebooks",{}).get(book_key,{}).get(field,[])) != len(copy.get("en",{}).get(field,[]))
            or any(not isinstance(part,str) or len(part.strip()) < 10 for part in old.get("ebooks",{}).get(book_key,{}).get(field,[]))
            for field in ("explore","takeaways","package")
        )
        for book_key,copy in EBOOK_COPY.items() if not ARGS.product or book_key in selected_ebook_keys
    )
    needs_ar_titles = (not ARGS.ui_only) and code=="ar" and any(
        p.get("published") and p.get("permalink") and
        not str(products.get(p["permalink"],{}).get("title_ar","")).strip()
        for p in CAT["products"]
    )
    if code=="ar" and not ARGS.ui_only:
        # Persist the already-curated Arabic e-book copy even if the Argos
        # model index is unavailable; this content does not require machine translation.
        ebook_translations=old.setdefault("ebooks",{})
        for book_key,source_copy in EBOOK_COPY.items():
            if not isinstance(source_copy.get("ar"),dict):
                continue
            item=dict(ebook_translations.get(book_key,{}) or {})
            for field,value in source_copy["ar"].items():
                if not item.get(field):
                    item[field]=value
            item["_source_hash"]=digest(source_copy.get("en",{}))
            item["_translation_status"]="editorially-reviewed"
            ebook_translations[book_key]=item
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(old,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        needs_ebooks=False
    if not needs_ui and not needs_missing_ui and not pending and not needs_ebooks and not needs_ar_titles:
        print(f"Up to date: {code}; no model installation needed.")
        continue
    translator=get_translator(target)
    if translator is None:
        if needs_missing_ui:
            existing_ui.update({key: ui[key] for key in missing_ui_keys})
            old["ui"]=existing_ui
            old["_ui_fallback_keys"]=sorted(fallback_ui_keys.union(missing_ui_keys))
            old["_ui_translation_status"]="english-fallback-incomplete"
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(json.dumps(old,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
            print(f"English fallback added for unsupported UI keys: {code} ({len(missing_ui_keys)} key(s)); locale remains unavailable.")
        continue
    if needs_ui or needs_missing_ui:
        keys=list(ui) if needs_ui else missing_ui_keys
        raw=[re.sub(r"<[^>]+>","",ui[k]) if "<" in ui[k] else ui[k] for k in keys]
        vals=translate_many(raw,code)
        if vals is not None:
            translated=dict(zip(keys,vals))
            if "heroTitle" in translated and "<em>" in ui.get("heroTitle",""):
                translated["heroTitle"]="<em>"+translated["heroTitle"]+"</em>"
            if needs_ui:
                old["ui"]=translated
                old["_ui_source_hash"]=ui_hash
                old["_ui_translation_status"]="machine-generated-unreviewed"
            else:
                # Preserve all existing gallery strings and add only missing keys.
                existing_ui.update(translated)
                old["ui"]=existing_ui
                if reviewed_ui:
                    old["_ui_translation_status"]="editorially-reviewed-with-new-machine-keys"
                else:
                    old["_ui_translation_status"]=old.get("_ui_translation_status","machine-generated-unreviewed")
            old["_ui_fallback_keys"]=sorted(fallback_ui_keys.difference(keys))
        else:
            # A model may be installed but fail on individual UI strings.
            # Keep the selector structurally safe using explicitly labelled
            # English fallback keys; this locale remains unavailable for pages.
            still_missing=[key for key in ui if key not in existing_ui]
            existing_ui.update({key:ui[key] for key in still_missing})
            old["ui"]=existing_ui
            old["_ui_fallback_keys"]=sorted(set(old.get("_ui_fallback_keys",[])).union(still_missing))
            old["_ui_translation_status"]="english-fallback-incomplete"
    if reviewed_ui and not needs_missing_ui:
        old["_ui_translation_status"]="editorially-reviewed"
    for p,key,fields in ([] if ARGS.ui_only else pending):
        source_hash=digest(fields)
        flat=[]; flat_keys=[]
        for k,v in fields.items():
            if k=="product_details":
                for dk,dv in v.items():
                    if dv: flat_keys.append(("detail",dk)); flat.append(str(dv))
            elif v:
                flat_keys.append((k,None)); flat.append(str(v))
        vals=translate_many(flat,code)
        if vals is None: continue
        item={}
        for (k,dk),value in zip(flat_keys,vals):
            if k=="detail": item.setdefault("product_details",{})[dk]=value
            else: item[k]=value
        item["_source_hash"]=source_hash
        item["_translation_status"]="machine-generated-unreviewed"
        products[key]=item

    # Translate curated e-book copy field-by-field. Never replace existing
    # editorial text: only fill missing/unsafe fields, preserving every approved
    # string and list item even when the source hash has changed.
    ebook_translations=old.setdefault("ebooks",{})
    for book_key, source_copy in ([] if ARGS.ui_only else EBOOK_COPY.items()):
        if ARGS.product and book_key not in selected_ebook_keys:
            continue
        source_english=source_copy.get("en",{})
        if not source_english:
            continue
        source_hash=digest(source_english)
        existing=dict(ebook_translations.get(book_key,{}) or {})
        if code=="ar" and isinstance(source_copy.get("ar"),dict):
            # The Arabic book copy is already curated in the editorial source.
            # Reuse it verbatim rather than producing a second machine translation.
            for field,value in source_copy["ar"].items():
                if field not in existing or not existing.get(field):
                    existing[field]=value
            existing["_source_hash"]=source_hash
            existing["_translation_status"]="editorially-reviewed"
            ebook_translations[book_key]=existing
            print(f"Reused curated Arabic e-book copy {book_key}.")
            continue
        status=existing.get("_translation_status","")
        editorial=status in ("editorially-reviewed","editorial-draft-ai-assisted")
        pending_paths=[]
        pending_values=[]
        for field,value in source_english.items():
            if isinstance(value,list):
                current=existing.get(field)
                current=list(current) if isinstance(current,list) else []
                if len(current)<len(value):
                    current.extend([""]*(len(value)-len(current)))
                for index,source_value in enumerate(value):
                    current_value=current[index]
                    valid=isinstance(current_value,str) and len(current_value.strip())>=10 and not re.search(r"(.)\1{5,}",current_value,re.I)
                    if not valid and isinstance(source_value,str) and source_value.strip():
                        pending_paths.append((field,index))
                        pending_values.append(source_value)
                existing[field]=current
            elif isinstance(value,str) and value.strip():
                current_value=existing.get(field)
                minimum=1 if field=="title" else (30 if field=="overview" else 8)
                valid=isinstance(current_value,str) and len(current_value.strip())>=minimum and not re.search(r"(.)\1{5,}",current_value,re.I)
                if not valid:
                    pending_paths.append((field,None))
                    pending_values.append(value)
        if pending_values:
            translated_values=translate_many(pending_values,code)
            if translated_values is not None and len(translated_values)==len(pending_paths):
                for (field,index),translated_value in zip(pending_paths,translated_values):
                    if not isinstance(translated_value,str) or not translated_value.strip():
                        continue
                    if index is None:
                        # Replace invalid machine copy, but never overwrite
                        # editorially prepared content.
                        if not editorial:
                            existing[field]=translated_value.strip()
                        elif not str(existing.get(field,"")).strip():
                            existing[field]=translated_value.strip()
                    else:
                        values=existing.setdefault(field,[])
                        while len(values)<=index: values.append("")
                        if not editorial or not str(values[index]).strip():
                            values[index]=translated_value.strip()
                if not editorial:
                    existing["_translation_status"]="machine-generated-unreviewed"
        existing["_source_hash"]=source_hash
        ebook_translations[book_key]=existing
        print(f"Checked curated e-book translation {code}/{book_key}; preserved existing editorial fields.")
    # Arabic product cards require a localized display title in addition to
    # the translated description. Generate missing titles for newly imported
    # products while preserving any existing editorially prepared title.
    if code=="ar" and not ARGS.ui_only:
        for p in CAT["products"]:
            if not p.get("published") or not p.get("permalink") or not product_selected(p):
                continue
            item=products.setdefault(p["permalink"],{})
            if str(item.get("title_ar","")).strip():
                continue
            title_values=translate_many([p.get("name","")],code)
            if title_values and title_values[0].strip():
                item["title_ar"]=title_values[0].strip()
                item["_title_translation_status"]="machine-generated-unreviewed"

    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(old,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Localized {code}: {len(products)} products; UI keys={len(old.get('ui',{}))}",flush=True)



# Product-page readiness is evaluated per product by the landing-page builders.
# Do not write product-page completeness into locales/languages.json: that file
# is the canonical PUBLIC GALLERY registry. A single incomplete/scraped Gumroad
# product (or an ebook whose authoritative copy lives in ebook-copy.json) must
# never disable a language across the main gallery.
print("Preserved canonical gallery language availability; product pages apply per-product content safety checks.",flush=True)
