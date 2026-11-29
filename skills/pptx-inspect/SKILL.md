---
name: pptx-inspect
description: >-
  Use before reading, editing or reusing any .pptx (КП/ТКП, templates, supplier
  decks) — get a compact slide/shape/table outline, extract pictures, check
  fonts, grep leftovers, lint layout, without unzipping or reading raw XML.
---
# pptx-inspect

Script: `/workspace/toolkit/pptx-inspect/pptx_inspect.py` (python-pptx, no other deps). `--help` for all flags.

## Do this instead of unzip + reading slideN.xml
1. Outline (≈1–1.5 KB per slide): `pptx_inspect.py deck.pptx -o /tmp/deck_outline.md`, then Read only the slides you need.
   Every shape shows kind, name, position/size in cm, font sizes, trimmed text, tables as `| a | b |` rows, picture px size and crop.
   - Full text of a few slides: `--slides 5-7 --full`. Machine use: `--json`.
2. Pictures: `--media out/media`. You get `slideNN_<shape>.<ext>` plus `media_map.csv` (slide, shape, px, sha1), so you know which picture sits on which slide.
3. Fonts: `--fonts` lists each font used and marks it OK or MISSING on this box. A MISSING font renders with a substitute in LibreOffice previews. Don't "fix" what is only a box font substitution.
4. Leftovers after re-purposing a deck: `--grep 'old client|old model'` searches slides, notes **and docProps**.
5. Cheap QA before rendering: `--lint` reports off-slide shapes, fonts under 8 pt, low-res pictures and empty text boxes.

## Rules
- Never print a whole outline of a 20+ slide deck to the chat. Write it with `-o` and Read in parts.
- Cache the outline in the job folder (`<job>/outline.md`) and re-use it in later turns instead of re-inspecting.
