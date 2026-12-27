# Landing-page translation review

Machine-generated files in this folder are **candidate translations**, not approved buyer-facing copy.

## Approval procedure
1. Review the full `landing-locales/<code>.json` candidate with a fluent reviewer for that language.
2. Correct mistranslations, awkward wording, broken names, and any inaccurate product or delivery claims.
3. Set the root `_translation_status` to `editorially-reviewed`.
4. Set `_ui_reviewed` to `true` and `_ui_translation_status` to `editorially-reviewed`.
5. Keep `_ui_source_hash` and every product/ebook `_source_hash` unchanged unless the English source changed. If the source hash is stale, regenerate and review again.
6. For every product or ebook that has been reviewed, set its own `_translation_status` to `editorially-reviewed`. Unreviewed entries remain hidden.
7. Run `python scripts/build_landing_locale_manifest.py` and the landing QA workflow.

The Arabic locale is a read-only exception: it is loaded from `locales/ar.json` and must never be edited by the landing localization scripts. The public gallery registry and locale files are outside this workflow.

## Language-code rule
`pt` and `pt-BR` are separate locales. The translator requires an exact Argos `en -> <code>` model; it never silently maps Brazilian Portuguese to generic Portuguese.
