(function(){
"use strict";
// Remove legacy literal \n text nodes that older localized pages could render above the header.
(function cleanLeadingEscapedNewlines(){
 const nodes=Array.from(document.body.childNodes);
 for(const node of nodes){
  if(node.nodeType!==3)break;
  const original=node.nodeValue||"";
  const cleaned=original.replace(/^(?:\s*\\n)+\s*/,"");
  if(cleaned!==original)node.nodeValue=cleaned;
  if(!(node.nodeValue||"").trim())node.remove();
  else break;
 }
})();
const body=document.body, permalink=body.dataset.productPermalink||"";
const select=document.getElementById("hog-page-language");
const canonical=document.querySelector('link[rel="canonical"]');
const pageUrl=new URL(canonical&&canonical.href?canonical.href:location.href);
const siteRoot=new URL("../../",pageUrl);

const localeUrl=(path)=>new URL(path,siteRoot).href;

// Rebuild only the product-page header, reusing the exact gallery world-emblem
// animation and crown artwork. The existing language selector is moved intact.
(function buildLandingHeader(){
 const header=document.querySelector(".wrap > header");
 if(!header || !select || header.dataset.hogHeaderEnhanced==="true")return;
 const oldBack=header.querySelector("a.back");
 const oldHome=header.querySelector("a.brand");
 const languageLabel=header.querySelector(".language-label");
 if(!oldBack || !oldHome || !languageLabel)return;
 const galleryUrl=oldBack.getAttribute("href")||oldHome.getAttribute("href")||localeUrl("index.html");
 const identity=document.createElement("div");identity.className="hog-header-identity";
 const emblemLink=document.createElement("a");emblemLink.className="hog-brand";emblemLink.href=galleryUrl;emblemLink.setAttribute("aria-label","HALL OF GREATNESS home");
 const emblem=document.createElement("div");emblem.className="hog-emblem";emblem.dataset.hogWorldEmblem="";emblem.setAttribute("role","img");emblem.setAttribute("aria-label","Animated international flags emblem");
 emblem.innerHTML='<div class="hog-orbit" aria-hidden="true"></div><div class="hog-core" aria-hidden="true"></div><div class="hog-emblem-glint" aria-hidden="true"></div>';
 emblemLink.appendChild(emblem);
 const wordmark=document.createElement("div");wordmark.className="hog-wordmark";wordmark.textContent="HALL OF GREATNESS";
 const crown=document.createElement("div");crown.className="hog-crown-tile";crown.setAttribute("role","img");crown.setAttribute("aria-label","Golden royal crown emblem");
 crown.innerHTML='<svg viewBox="0 0 240 240" aria-hidden="true" focusable="false"><defs><linearGradient id="hog-crown-gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0b5"/><stop offset=".22" stop-color="#b98532"/><stop offset=".48" stop-color="#f5d98e"/><stop offset=".72" stop-color="#94631f"/><stop offset="1" stop-color="#ffe8a1"/></linearGradient></defs><path d="M42 166 29 73l48 38 43-64 43 64 48-38-13 93z" fill="url(#hog-crown-gold)" stroke="#ffe9a5" stroke-width="5" stroke-linejoin="round"/><path d="M42 166h156l-8 25H50z" fill="url(#hog-crown-gold)" stroke="#8b5c1d" stroke-width="4"/><path d="m29 73 13 93m150 0 19-93M77 111l43-64 43 64" fill="none" stroke="#fff2c4" stroke-width="3" opacity=".8"/><circle cx="29" cy="69" r="10" fill="#f8dfa0" stroke="#9c6a24" stroke-width="3"/><circle cx="120" cy="42" r="11" fill="#f8dfa0" stroke="#9c6a24" stroke-width="3"/><circle cx="211" cy="69" r="10" fill="#f8dfa0" stroke="#9c6a24" stroke-width="3"/><path d="M68 136h104" stroke="#fff1bd" stroke-width="4" opacity=".7"/><path d="M91 150q29-18 58 0" fill="none" stroke="#8a5c20" stroke-width="3" opacity=".7"/></svg>';
 identity.append(emblemLink,wordmark,crown);
 const language=document.createElement("div");language.className="header-tools";language.append(languageLabel,select);
 const nav=document.createElement("nav");nav.className="hog-header-nav";nav.setAttribute("aria-label","Page navigation");
 const links=[[galleryUrl,"gallery","Explore Gallery"],["#product-details","buyer","Buyer Experience"],["#full-description","story","Artwork Story"]];
 links.forEach(([href,key,label])=>{const a=document.createElement("a");a.href=href;a.dataset.hogNav=key;a.textContent=label;nav.appendChild(a);});
 header.replaceChildren(identity,language,nav);
 header.classList.add("hog-landing-header");
 header.dataset.hogHeaderEnhanced="true";
 // Load the same flag-sequence animation used by the public gallery.
 if(!document.querySelector('script[data-hog-world-emblem-script]')){
  const script=document.createElement("script");script.src=localeUrl("assets/world-emblem.js");script.defer=true;script.dataset.hogWorldEmblemScript="true";document.body.appendChild(script);
 }
})();

let registry=[{code:"en",name:"English",rtl:false,available:true}], applyVersion=0, productKeys=[permalink];
const autoDirectionTargets=[
 ".hero h1",".hero .sub",".hero .desc",".hero-copy",
 ".section h2",".section p",".contents",".contents li",
 ".feature",".feature strong",".feature span",
 ".detail",".detail strong",".experience-points",
 ".experience-points strong",".experience-points p",
 ".purchase-chip",".print-step",".print-step b",".print-step p",
 ".digital-reminder",".note",".price",".eyebrow",
 "[data-hog-title]","[data-hog-summary]",
 "[data-hog-full-description]","[data-hog-product-details]"
].join(",");
function setContentDirection(lang){
 const rtl=(registry.find(x=>x.code===lang)||{}).rtl||lang==="ar"||lang==="fa"||lang==="he"||lang==="ur";
 const direction=rtl?"rtl":"ltr";
 document.querySelectorAll(autoDirectionTargets).forEach(el=>{
  el.setAttribute("dir",direction);
  el.style.textAlign="start";
 });
}
async function init(){
 try{
  const [languageResponse, availabilityResponse]=await Promise.all([
   fetch(localeUrl("landing-locales/languages.json"),{cache:"no-store"}),
   fetch(localeUrl("landing-locales/product-language-availability.json"),{cache:"no-store"})
  ]);
  if(!languageResponse.ok)throw new Error("Language registry HTTP "+languageResponse.status);
  if(!availabilityResponse.ok)throw new Error("Product language availability HTTP "+availabilityResponse.status);
  const allLanguages=(await languageResponse.json()).languages||[];
  const manifest=await availabilityResponse.json();
  const availableCodes=new Set((manifest.products||{})[permalink]||["en"]);
  availableCodes.add("en");
  productKeys=[permalink,...((manifest.aliases||{})[permalink]||[])].filter((value,index,array)=>value&&array.indexOf(value)===index);
  registry=allLanguages.filter(x=>x.code==="en"||x.available!==false&&availableCodes.has(x.code));
  if(!registry.some(x=>x.code==="en"))registry.unshift({code:"en",name:"English",rtl:false,available:true});
 }catch(e){
  console.warn("HALL OF GREATNESS product locale manifest unavailable; exposing English only to avoid unsupported translations.",e);
  registry=[{code:"en",name:"English",rtl:false,available:true}];
 }
 if(select)select.innerHTML='<option value="auto">🌐 Automatic language</option>'+registry.map(x=>'<option value="'+x.code+'">'+x.name+'</option>').join("");
 document.documentElement.dataset.languageSelectorReady="true";
 const saved=(()=>{try{return localStorage.getItem("hog-language")}catch(e){return null}})();
 const auto=()=>{for(const l of (navigator.languages||[navigator.language||"en"])){const exact=registry.find(x=>x.code.toLowerCase()===l.toLowerCase());if(exact)return exact.code;const base=l.split("-")[0];const match=registry.find(x=>x.code===base);if(match)return match.code;}return "en";};
 async function apply(code){
  const version=++applyVersion;
  let lang=code==="auto"?auto():(registry.some(x=>x.code===code)?code:"en");let data={};
  if(lang!=="en"){try{const localePath=lang==="ar"?"locales/ar.json":"landing-locales/"+encodeURIComponent(lang)+".json";const r=await fetch(localeUrl(localePath),{cache:"no-store"});if(!r.ok)throw new Error("Locale "+lang+" HTTP "+r.status);data=await r.json();}catch(e){console.error("HALL OF GREATNESS could not load the selected locale; falling back to English:",e);lang="en";data={};}}
  if(version!==applyVersion)return;
  const restoreSelectors=[".eyebrow",".section h2",".section p","[data-hog-full-description]","[data-hog-product-details]","[data-hog-title]","[data-hog-subtitle]","[data-hog-summary]","[data-hog-category]",".hero .btn",".closing .btn",".note",".price span","#full-description","#product-details","#reading-experience","#digital-delivery","#learning-experience","#course-access",".experience-points","#printing .eyebrow","#printing h2",".print-step b",".print-step p",".digital-reminder",".room-showcase .eyebrow",".room-showcase h2",".room-showcase .room-intro p",".closing h2",".closing p",".purchase-chip"];
  restoreSelectors.forEach(selector=>document.querySelectorAll(selector).forEach(el=>{if(el.dataset.hogDefaultHtml===undefined)el.dataset.hogDefaultHtml=el.innerHTML;el.innerHTML=el.dataset.hogDefaultHtml;}));
  if(document.documentElement.dataset.hogDefaultTitle===undefined)document.documentElement.dataset.hogDefaultTitle=document.title;
  document.title=document.documentElement.dataset.hogDefaultTitle;
  const findByProductKey=(section)=>{const source=section||{};for(const key of productKeys){if(source[key]&&typeof source[key]==="object")return source[key];}return {};};
  const productCopy=findByProductKey(data.products);
  const ebookCopy=body.dataset.contentType==="ebook"?findByProductKey(data.ebooks):{};
  const ebookDescription=ebookCopy&&ebookCopy.overview?[
   ebookCopy.strapline,ebookCopy.overview,
   (ebookCopy.explore||[]).length?(ebookCopy.explore||[]).map(value=>"• "+value).join("\n"):"",
   (ebookCopy.takeaways||[]).length?(ebookCopy.takeaways||[]).map(value=>"• "+value).join("\n"):"",
   ebookCopy.audience,ebookCopy.cta
  ].filter(Boolean).join("\n\n"):"";
  const p=body.dataset.contentType==="ebook"&&Object.keys(ebookCopy).length?{
   title:ebookCopy.title,title_ar:ebookCopy.title,subtitle:ebookCopy.subtitle,
   summary:ebookCopy.overview,full_description:ebookDescription,
   product_details:{format:ebookCopy.format,structure:ebookCopy.structure,delivery:ebookCopy.delivery}
  }:{};
  const ui=data.ui||{};
  const setText=(selector,value)=>{const el=document.querySelector(selector);if(el&&value)el.textContent=value;};
  if(lang==="ar"){
   if(p.title_ar||p.title){const localizedTitle=p.title_ar||p.title;const h=document.querySelector("[data-hog-title]");if(h)h.textContent=localizedTitle;document.title=localizedTitle+" | HALL OF GREATNESS";}
   const sub=document.querySelector("[data-hog-subtitle]");if(sub)sub.textContent="عمل فني رقمي أصيل من HALL OF GREATNESS";
   document.querySelectorAll(".hero .btn,.closing .btn").forEach((el,i)=>el.textContent=i===0?"استكشف واحصل على العمل الفني":"احصل على العمل الفني");
   document.querySelectorAll(".note").forEach(el=>el.textContent="دفع آمن وتسليم رقمي عبر Gumroad.");
   document.querySelectorAll(".price span").forEach(el=>el.textContent="· تنزيل رقمي");
   const setText=(selector,value)=>{const el=document.querySelector(selector);if(el)el.textContent=value;};
   const replaceSectionHeading=(source,value)=>document.querySelectorAll(".section h2").forEach(el=>{if(el.textContent.trim()===source)el.textContent=value;});
   const replaceSectionBody=(heading,value)=>document.querySelectorAll(".section").forEach(section=>{const h=section.querySelector("h2");if(h&&h.textContent.trim()===heading){const p=section.querySelector("p");if(p)p.textContent=value;}});
   replaceSectionHeading("More than decoration. A feeling that stays.","أكثر من مجرد زينة؛ إحساس يبقى.");
   replaceSectionHeading("Art that finds its place","فن يجد مكانه في مساحتك");
   replaceSectionHeading("Digital download details","تفاصيل التنزيل الرقمي");
   replaceSectionBody("فن يجد مكانه في مساحتك","اختيار فني يثري المنازل والمكاتب والاستوديوهات ومساحات الضيافة، ويمنح المكان طابعاً يعكس ذوقك ومعناك.");
   replaceSectionBody("تفاصيل التنزيل الرقمي","هذا منتج رقمي. لن يتم شحن لوحة مطبوعة أو إطار مادي. راجع الملفات والمواصفات وشروط الاستخدام المرفقة بالمنتج قبل الشراء.");
   document.querySelectorAll(".section").forEach(section=>{const h=section.querySelector("h2");if(h&&h.textContent.trim()==="Five books. One connected journey.")h.textContent="خمسة كتب، ورحلة معرفية واحدة مترابطة.";});
   document.querySelectorAll(".section .eyebrow").forEach(el=>{if(el.textContent.trim()==="Inside this five-book collection")el.textContent="محتويات المجموعة الكاملة من خمسة كتب";});
   document.querySelectorAll(".section p").forEach(el=>{if(el.textContent.trim().startsWith("Explore the five individual books included in this collection."))el.textContent="استكشف الكتب الخمسة المستقلة التي تضمها هذه المجموعة. يتناول كل كتاب بُعداً مختلفاً من عصر الذكاء الاصطناعي، لتشكّل معاً رحلة قراءة متكاملة.";});
   setText("#full-description .eyebrow","حكاية العمل الفني");
   setText("#full-description h2","قصة العمل كاملة");
   setText("#product-details .eyebrow","محتويات التنزيل");
   setText("#product-details h2","مواصفات المنتج");
   setText("#printing .eyebrow","من التنزيل إلى العرض");
   setText("#printing h2","اجعل العمل الفني جزءاً من مساحتك");
   const steps=[["01 · الشراء","أتمم عملية الدفع الآمن عبر Gumroad. عملية الشراء تخص منتجاً رقمياً."],["02 · التنزيل","نزّل الملفات المتاحة لهذا المنتج وراجع المواصفات المرفقة."],["03 · الطباعة","اختر مقاساً يحافظ على النسب الأصلية للعمل، واستعن بمتخصص طباعة عند الحاجة."]];
   document.querySelectorAll(".print-step").forEach((el,i)=>{if(steps[i]){const b=el.querySelector("b"),p=el.querySelector("p");if(b)b.textContent=steps[i][0];if(p)p.textContent=steps[i][1];}});
   const reminder=document.querySelector(".digital-reminder");if(reminder)reminder.textContent="يرجى الانتباه: لن تُشحن لوحة مطبوعة أو إطار مادي. صيغ الملفات ودقتها وأبعادها وشروط استخدامها هي المحددة في ملفات المنتج والترخيص المرفق.";
   setText(".room-showcase .eyebrow","عرض العمل الفني");
   setText(".room-showcase h2","تخيّل العمل داخل إطار أنيق");
   const room=document.querySelector(".room-showcase .room-intro p");if(room)room.textContent="معاينة تساعدك على تخيل العمل الفني في إطار، مع الحفاظ على أبعاده ونسبه الأصلية.";
   setText(".closing h2","دع مساحتك تروي حكاية");
   const closing=document.querySelector(".closing p");if(closing)closing.textContent="اختر فناً يعبر عما تقدّره، ودع معناه يرافق تفاصيل المكان.";
   document.querySelectorAll(".purchase-chip").forEach((el,i)=>{const values=[["تنزيل رقمي","احصل على ملفاتك بعد إتمام الشراء"],["اطبع بطريقتك","اختر المقاس الملائم لمساحتك"],["فن يستحق العرض","للمنازل والاستوديوهات والمساحات ذات المعنى"]][i];if(values){const strong=document.createElement("strong");strong.textContent=values[0];el.replaceChildren(strong,document.createTextNode(values[1]));}});
  }
  if(lang==="ar" && body.dataset.contentType==="ebook"){
   const sub=document.querySelector("[data-hog-subtitle]");if(sub)sub.textContent="كتاب رقمي من HALL OF GREATNESS";
   const cat=document.querySelector("[data-hog-category]");if(cat)cat.textContent="كتاب إلكتروني · HALL OF GREATNESS";
   document.querySelectorAll(".hero .btn,.closing .btn").forEach((el,i)=>el.textContent=i===0?"استكشف الكتاب الإلكتروني":"احصل على الكتاب");
   setText(".closing h2","افتح آفاقاً جديدة بالمعرفة");
   const closing=document.querySelector(".closing p");if(closing)closing.textContent="ابدأ رحلة قراءة توسّع فهمك وتمنحك أفكاراً تستحق التأمل والتطبيق.";
   setText("#full-description .eyebrow","محتوى الكتاب");
   setText("#full-description h2","عن هذا الكتاب");
   setText("#product-details .eyebrow","تفاصيل النسخة الرقمية");
   setText("#product-details h2","مواصفات الكتاب");
   setText("#reading-experience .eyebrow","تجربة قراءة ثرية");
   setText("#reading-experience h2","أفكار تستحق الفهم ومعرفة تستحق الاحتفاظ بها");
   const bookPoints=[["اقرأ وفق وتيرتك","استمتع بكتابك الرقمي على الأجهزة وتطبيقات القراءة المتوافقة."],["معرفة تتجاوز الصفحات","استخدم أفكار الكتاب وموارده المرفقة مرجعاً للتعلم والتأمل."],["وصول رقمي فوري","نزّل الملفات المرفقة بهذه النسخة بعد إتمام الشراء عبر Gumroad."]];
   document.querySelectorAll("#reading-experience .experience-points>div").forEach((el,i)=>{if(bookPoints[i]){const b=el.querySelector("strong"),p=el.querySelector("p");if(b)b.textContent=bookPoints[i][0];if(p)p.textContent=bookPoints[i][1];}});
   setText("#digital-delivery .eyebrow","نسختك الرقمية");
   setText("#digital-delivery h2","اشترِ، نزّل، وابدأ القراءة");
   setText("#digital-delivery p","بعد إتمام الشراء، يمكنك الوصول إلى الملفات المرفقة بهذا المنتج عبر Gumroad. لن يتم شحن كتاب ورقي. راجع صيغ الملفات واللغة وبيانات الإصدار وشروط الاستخدام الموضحة في مواصفات المنتج والترخيص المرفق.");
  }
  if(lang==="ar" && body.dataset.contentType==="course"){
   const sub=document.querySelector("[data-hog-subtitle]");if(sub)sub.textContent="تجربة تعليمية من HALL OF GREATNESS";
   const cat=document.querySelector("[data-hog-category]");if(cat)cat.textContent="دورة تعليمية · HALL OF GREATNESS";
   document.querySelectorAll(".hero .btn,.closing .btn").forEach((el,i)=>el.textContent=i===0?"استكشف الدورة":"ابدأ رحلة التعلم");
   setText(".closing h2","ابدأ خطوتك التالية في التعلم");
   const closing=document.querySelector(".closing p");if(closing)closing.textContent="اختر تجربة تعليمية تدعم أهدافك وتساعدك على اكتساب معرفة ومهارات جديدة.";
   setText("#full-description .eyebrow","محتوى الدورة");
   setText("#full-description h2","ماذا ستتعلم؟");
   setText("#product-details .eyebrow","تفاصيل الدورة");
   setText("#product-details h2","المحتوى ومتطلبات الوصول");
   setText("#learning-experience .eyebrow","تجربة تعلم موجهة");
   setText("#learning-experience h2","تعلّم بوضوح، وطبّق المعرفة عملياً");
   const coursePoints=[["مسار تعلم واضح","تعرّف على الموضوعات والنتائج التعليمية التي تقدمها الدورة."],["تعلّم وفق وتيرتك","استخدم الدروس والمواد المتاحة وفق شروط الوصول المحددة للدورة."],["حوّل المعرفة إلى ممارسة","اربط ما تتعلمه بالأسئلة أو التدريبات أو المشروعات العملية عند توفرها."]];
   document.querySelectorAll("#learning-experience .experience-points>div").forEach((el,i)=>{if(coursePoints[i]){const b=el.querySelector("strong"),p=el.querySelector("p");if(b)b.textContent=coursePoints[i][0];if(p)p.textContent=coursePoints[i][1];}});
   setText("#course-access .eyebrow","الوصول إلى الدورة");
   setText("#course-access h2","سجّل، ابدأ، وتقدّم");
   setText("#course-access p","تُقدّم تعليمات الوصول إلى الدورة وموادها عبر صفحة المنتج ومواد الشراء. راجع المتطلبات والصيغة والمدة وشروط الوصول قبل الشراء. لا تُشحن مواد تعليمية مادية ما لم يُذكر ذلك صراحة.");
  }
  document.documentElement.lang=lang;
  const rtl=(registry.find(x=>x.code===lang)||{}).rtl||false;
  document.documentElement.dir=rtl?"rtl":"ltr";
  setContentDirection(lang);
  if(p.summary){document.querySelectorAll("[data-hog-summary]").forEach(el=>el.textContent=p.summary);}
  if(p.category){document.querySelectorAll("[data-hog-category]").forEach(el=>el.textContent=p.category);}
  if(p.full_description){const box=document.querySelector("[data-hog-full-description]");if(box){box.querySelectorAll(":scope > p").forEach(el=>el.remove());p.full_description.split(/\n\s*\n/).filter(Boolean).forEach(t=>{const el=document.createElement("p");el.textContent=t;box.appendChild(el);});}}
  if(p.product_details){const box=document.querySelector("[data-hog-product-details]");if(box){box.querySelectorAll(":scope > p").forEach(el=>el.remove());const detailUiKeys={files_included:"landingDetailFiles",product_type:"landingDetailProductType",delivery:"landingDetailDelivery",physical_item:"landingDetailPhysical",printing:"landingDetailPrinting",usage:"landingDetailUsage",bundle_item_count:"landingDetailCollection",format:"landingMetaFormat",structure:"landingMetaStructure"};const arabicLabels={files_included:"الملفات المرفقة",product_type:"نوع المنتج",delivery:"التسليم",physical_item:"المنتج المادي",printing:"الطباعة",usage:"الاستخدام والترخيص",bundle_item_count:"محتويات المجموعة",format:"الصيغة",structure:"البنية"};Object.entries(p.product_details).forEach(([k,v])=>{if(!v)return;const el=document.createElement("p"),strong=document.createElement("strong");strong.textContent=(ui[detailUiKeys[k]]||(lang==="ar"?arabicLabels[k]:null)||k.replace(/_/g," "))+": ";el.append(strong,document.createTextNode(v));box.appendChild(el);});}}
  if(p.title||p.title_ar){const localizedTitle=p.title_ar||p.title;const heading=document.querySelector("[data-hog-title]");if(heading)heading.textContent=localizedTitle;document.title=localizedTitle+" | HALL OF GREATNESS";}
  if(p.subtitle){const subtitle=document.querySelector("[data-hog-subtitle]");if(subtitle)subtitle.textContent=p.subtitle;}
  if(lang==="ar" && body.dataset.contentType==="ebook"){const cat=document.querySelector("[data-hog-category]");if(cat)cat.textContent="كتاب إلكتروني · HALL OF GREATNESS";}
  if(lang==="ar" && body.dataset.contentType==="course"){const cat=document.querySelector("[data-hog-category]");if(cat)cat.textContent="دورة تعليمية · HALL OF GREATNESS";}
  const applyUi=(selector,key)=>{if(ui[key])document.querySelectorAll(selector).forEach(el=>el.textContent=ui[key]);};
  applyUi(".language-label","landingLanguage");
  applyUi(".hero .btn","landingBuy");
  applyUi(".closing .btn","landingBuy");
  applyUi(".note","landingDelivery");
  applyUi("#full-description .eyebrow","landingStory");
  applyUi("#full-description h2","landingStoryHeading");
  applyUi("#product-details .eyebrow","landingDetails");
  applyUi("#product-details h2","landingDetailsHeading");
  applyUi(".closing h2","landingPurchaseHeading");
  // Product-type copy has higher priority than generic landing-page UI copy.
  // Keep the e-book/course CTA after generic UI labels are applied.
  // Reapply product-type Arabic copy after generic UI labels to prevent collisions.
  if(lang==="ar" && body.dataset.contentType==="ebook"){
   setText("#full-description .eyebrow","محتوى الكتاب");
   setText("#full-description h2","عن هذا الكتاب");
   setText("#product-details .eyebrow","تفاصيل النسخة الرقمية");
   setText("#product-details h2","مواصفات الكتاب");
   setText("#reading-experience .eyebrow","تجربة قراءة ثرية");
   setText("#reading-experience h2","أفكار تستحق الفهم ومعرفة تستحق الاحتفاظ بها");
   setText("#digital-delivery .eyebrow","نسختك الرقمية");
   setText("#digital-delivery h2","اشترِ، نزّل، وابدأ القراءة");
   setText(".closing h2","افتح آفاقاً جديدة بالمعرفة");
   const heroButton=document.querySelector(".hero .btn");if(heroButton)heroButton.textContent="استكشف الكتاب الإلكتروني";
   const closingButton=document.querySelector(".closing .btn");if(closingButton)closingButton.textContent="احصل على الكتاب";
  }
  if(lang==="ar" && body.dataset.contentType==="course"){
   setText("#full-description .eyebrow","محتوى الدورة");
   setText("#full-description h2","ماذا ستتعلم؟");
   setText("#product-details .eyebrow","تفاصيل الدورة");
   setText("#product-details h2","المحتوى ومتطلبات الوصول");
   setText("#learning-experience .eyebrow","تجربة تعلم موجهة");
   setText("#learning-experience h2","تعلّم بوضوح، وطبّق المعرفة عملياً");
   setText("#course-access .eyebrow","الوصول إلى الدورة");
   setText("#course-access h2","سجّل، ابدأ، وتقدّم");
   setText(".closing h2","ابدأ خطوتك التالية في التعلم");
   const heroButton=document.querySelector(".hero .btn");if(heroButton)heroButton.textContent="استكشف الدورة";
   const closingButton=document.querySelector(".closing .btn");if(closingButton)closingButton.textContent="ابدأ رحلة التعلم";
  }
  const navLabels=lang==="ar"?{gallery:"العودة إلى المعرض",buyer:"تجربة المشتري",story:"قصة العمل الفني"}:{gallery:"Explore Gallery",buyer:"Buyer Experience",story:"Artwork Story"};
  document.querySelectorAll("[data-hog-nav]").forEach(el=>{const key=el.dataset.hogNav;if(navLabels[key])el.textContent=navLabels[key];});
  if(select)select.value=lang;
  document.documentElement.dataset.languageReady=lang;
 }
 const initial=(saved&&saved!=="auto")?(registry.some(x=>x.code===saved)?saved:"en"):"auto";
 if(select)select.addEventListener("change",()=>{const v=select.value;try{if(v==="auto")localStorage.removeItem("hog-language");else localStorage.setItem("hog-language",v)}catch(e){}apply(v);});
 await apply(initial);
}
if(select)init();
})();