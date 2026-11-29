---
name: price-list-normalize
description: >-
  Use when collecting prices from many supplier price lists, invoices,
  quotations or КП spreadsheets (xlsx/xls/csv) into one table, or when looking
  up "what did we pay / quote for X" — builds a normalized price DB once and
  queries it without re-reading sources.
---
# price-list-normalize

Script: `/workspace/toolkit/price-list-normalize/price_normalize.py`
- Build: `price_normalize.py build <root_dir_or_files> -o <job>/db.csv [--include 'робот|weld'] [--supplier X]` writes `db.csv`, `db.xlsx` (filter and freeze) and `db_report.md` (rows by supplier and currency, skipped sheets with the reason). Supplier = first folder under the root.
- Query: `price_normalize.py query db.csv 'KR ?16|KR16' --currency EUR --kind input --top 20` lists the newest first, with file#sheet:row as provenance.

## How it reads files
The header row is auto-detected from RU/EN synonyms (наименование/артикул/цена/кол-во/валюта/НДС). Numbers in RU/EU/US formats are parsed. Currency comes from the header, then the cell, then the sheet, then the path. `price_kind` is input (закуп/EXW/счёт) or client (РРЦ/КП/с маржой). The date comes from the file or sheet name, else the file mtime (marked `~mtime`).

## Rules
- Build once per source set and keep `db.csv` in a shared place (for example `/workspace/prices/out/`). Next time, query; don't re-open the xlsx files.
- `.xls` is read directly (xlrd). Don't convert the whole archive with LibreOffice.
- Check `db_report.md` → skipped sheets. Fix only the important ones, by hand or by adding a synonym to `SYN` in the script.
- Rows with an empty currency need a human decision. Never guess a currency into a client КП.
