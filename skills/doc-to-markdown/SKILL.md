---
name: doc-to-markdown
description: >-
  Use when you need the content of a docx/pdf/pptx/xlsx/xls/csv/html/doc/rtf/odt
  file — converts to compact Markdown on disk (spreadsheets as per-sheet
  previews with detected header rows) and prints only a summary, so big files
  never get dumped into the conversation.
---
# doc-to-markdown

Script: `/workspace/toolkit/doc-to-markdown/doc2md.py`
- `doc2md.py file1.pdf file2.docx file3.xlsx --out <job>/md/` prints one line per file (chars, lines, headings). Then Read the `.md` with offset/limit.
- Spreadsheets: each sheet gets its dimensions, the detected header row and the first `--rows` (default 30) rows. Cells are clipped to `--cell` (80) chars. To work with all rows, use pandas or price-list-normalize, not the chat.
- PDF: `pdftotext -layout`. Pages with no text layer are listed (scans). Render those with office-render-qa and look at them, or OCR them.
- Legacy doc/rtf/odt/ppt/ods are converted through LibreOffice with a private profile.

## Rules
- Never `cat`/print a whole xlsx or a PDF text dump. Past runs wasted 40–75 KB tool outputs on exactly this.
- Convert once per file and keep the `.md` next to the job. Later turns re-use it.
- For pptx structure (positions, pictures, tables) prefer pptx-inspect. doc2md gives you text only.
