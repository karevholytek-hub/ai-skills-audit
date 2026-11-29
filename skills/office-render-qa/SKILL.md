---
name: office-render-qa
description: >-
  Use whenever you need to SEE a pptx/docx/xlsx/pdf (visual QA of a КП deck,
  checking a converted document) — renders pages via LibreOffice to PNG plus one
  labelled contact sheet, with a private LO profile so parallel bots don't
  collide.
---
# office-render-qa

Script: `/workspace/toolkit/office-render-qa/render_preview.py`

## Workflow (token-cheap visual QA)
1. `render_preview.py deck.pptx --out <job>/qa` gives you `deck.pdf`, `p-NN.png` (50 dpi) and `sheet.jpg`.
2. Use `sheet.jpg` to review overall rhythm and flag layout issues.
3. On working drafts, render problem pages at readable scale: `--pages 7,12 --dpi 110 --prefix z --no-sheet`. Before releasing a client КП in PPTX/PDF, inspect **every** page at readable scale following the [proposal release checks](../../knowledge/kp/guides/05-qa-and-release.md).
4. After fixes, regenerate the previews and inspect changed pages. Confirm the entire final КП was reviewed.

## Notes
- The PDF is reused when it is newer than the source (`--force` to redo). A 24-slide deck takes about 7 s.
- Run `pptx_inspect.py --lint` first (see pptx-inspect). It finds off-slide shapes and tiny fonts without rendering.
- Check `pptx_inspect.py --fonts`. Don't chase rendering differences that come only from a missing font; install the font into `~/.fonts` if the brand font matters.
- Don't hand-roll `soffice --convert-to` without `-env:UserInstallation=...`. Another bot's LibreOffice makes it exit silently with no output.
- Keep QA renders in the job folder with numbered rounds (`qa1`, `qa2`, ...), not loose PNGs in a shared folder.
