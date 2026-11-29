---
name: doc-translate-inplace
description: >-
  Use when translating or rewriting a supplier document or deck (docx/pptx, e.g.
  Chinese/English КП into Russian) while keeping its layout — export paragraphs
  to JSON, translate text only, apply back, check leftovers.
---
# doc-translate-inplace

Script: `/workspace/toolkit/doc-translate-inplace/tr_inplace.py`
1. `tr_inplace.py export src.docx -o <job>/paras.json [--chunk 150]` gives you `{id: text}` for every non-empty paragraph (body, tables, headers and footers, text boxes; for pptx also notes). Pure number or code paragraphs are skipped.
2. Translate the values only (chunk by chunk) and keep the ids. Keep `<job>/glossary.md` (source term → accepted term → comment) and apply it consistently. Don't invent specs that aren't in the source.
3. `tr_inplace.py apply src.docx ru*.json -o out_RU.docx --lang ru-RU`. Each paragraph keeps the formatting of its first non-empty run. `\n` makes a line break.
4. `tr_inplace.py check out_RU.docx --regex '[A-Za-z]{4,}'` finds leftover untranslated words. Brand and model names are expected hits.
5. Visual check with office-render-qa (sheet.jpg) once at the end.

Low-res scanned images inside the document: upscale them only if the user asks. EDSR/FSRCNN models are in `/workspace/tr_doc/models` (see `/workspace/tr_doc/enhance.py`).
