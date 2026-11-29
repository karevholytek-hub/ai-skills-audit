---
name: client-server-archive
description: >-
  Use whenever you save or update client materials, living TZ.docx,
  КП/расчёты/HTML-ячейки, or supplier quotations in the user's server folder —
  required for every bot.
---
# Client server archive

## Destination
`<approved archive>`: duplicate deliverables in the approved storage; do not leave the only copy in a temporary environment.

## Per-client layout
One top-level folder per client (short company name; reuse existing spelling).

Create a subtype folder **only when you have something to put in it**. Never create empty `Материалы`, `КП`, or `Квотации` «на будущее».

### `Материалы` — create only if there is incoming client input
- TZ, drawings, CAD, photos, videos, letters, attachment originals
- **Living TZ** — Word `ТЗ.docx`: email text → write here; later TZ-changing facts → append the same file
- If no incoming brief/materials — **do not** create `Материалы`

### `КП` — create only if we produced offer artefacts
- КП/ТКП, calculations, cell schemes, **HTML cells**, related simulations
- If only TZ/materials and no КП yet — **do not** create `КП`

### HTML cells on the server (all bots)
1. Put the HTML cell on approved archive **immediately** when ready, e.g. `Ячейка_<Клиент>_v1.html`.
2. If пользователь **rejected** it — **delete from approved archive at once**, then remake.
3. Next file after rejection uses `v1.1` / `v2` in the **filename** only, e.g. `Ячейка_<Клиент>_v1.1.html`.
4. On approved archive keep **only the current accepted / latest active** HTML cell for that client — delete rejected and superseded iterations (do not accumulate v1, v1.1, v1.2 side by side after a reject).

### `Квотации` — create only if a supplier request/quote exists
Do not create empty.

## Naming
Readable names; spaces → `_`; no mojibake.

## How
1. Find/create the client top-level folder when the client is known.
2. Create the matching subtype folder in the same step as the first file for that subtype.
3. Write via user's authorized file transfer (if approved archive blocked, stage under Documents then Move/Copy to approved archive).

## Do not
- Pre-create empty subtype folders.
- Leave rejected or obsolete HTML cells on approved archive.
- Use `.txt` for the living TZ — it is `ТЗ.docx`.


> Публичная редакция: частные примеры, пути и/или условия исключены. Сфера исходного правила сохранена; не считать это полной частной спецификацией.
