---
name: html-robocell-customer-cad
description: >-
  Use when building or editing an HTML/three.js robot cell demo for a client
  that sent CAD (STP/STEP/GLB) or drawings — always load their model with
  smoothed normals (no flatShading facets); exactly one CAD instance per post
  (no stacked clone; dual=A/B separate) (v6.7); frame orient on positioner =
  drawing/adapter+kit (v6.6); tip-on-seam on real mesh edges; do not invent
  workpiece geometry.
---
# HTML robocell: customer CAD only (hard rule)

## Hard rule
**Always use the 3D models the customer sent** for the workpiece / product in HTML robocells.
**Do not generate placeholder / invented product meshes** when customer CAD exists.

## Share format
Ship a **single self-contained HTML**: three.js + customer GLB inlined. Opening one file must work offline with **no** `Failed to fetch`. External GLB + zip is only for source/dev, not the deliverable.

## Allowed concept geometry
Robot arm (if no robot CAD), fence, table/fixture skeleton, floor, sources/cabinets — OK as simplified concept meshes **unless** the client also sent those CAD files. Prefer standard table + tooling (`robocell-cost-path`). **Extreme floor table without L — OK; Extreme on positioner flange — FAIL** (`html-robocell-layout`).

## Normals / facets (v6.2+)
After load: **smoothed normals** on customer CAD meshes. **No** `flatShading` / hard-edge «ромбы»-фасеты на iso сдачи (Gate V FAIL). Prefer computeVertexNormals / export with smoothing; лёгкая текстура ок, ярко-белый пересвет — нет (`html-robocell-visual`). То же для vendor KRC: без toy-facets на шкафу.

## Orientation on fixture (v6.6)
Ориентация изделия/рамы относительно стола позиционера = чертёж / посадка на adapter+kit. Кривая ориентация рамы к столу = FAIL Gate L/S.

## One CAD instance per post (v6.7)
**Ровно одна** инстанция CAD рамы/изделия на каждый пост (seat). **Не** `clone()` поверх уже посаженной рамы — одна рама над другой / дубль на одном посту = **FAIL Gate L/S**. Dual = **две** рамы на **разных** постах A и B, не две стопкой на одном. На iso/weld не должно быть видимого double CAD instance.

## Required workflow
1. Locate customer CAD on the box / Materials archive / email attachments.
2. Convert STP/STEP → GLB once (`<project>/conv.py`, venv cad, mm→m `*0.001`). Keep originals.
3. Assets under `demo3d/assets/` with ASCII-safe names (spaces → `_`).
4. Load via `THREE.GLTFLoader` from **inlined** buffers in the share HTML.
5. Apply smoothed normals; remove all placeholder workpiece builders.
6. Place/scale to meters on the fixture; **одна инстанция CAD на пост** (не clone поверх seat; dual = A+B на разных постах) (v6.7); **ориентация к столу = чертёж/adapter+kit** (v6.6); **tip-on-seam / no-clip** (Gate S in `html-robocell-first-pass`). Sim: no link through frame; **нет visible jerk** по всему циклу.
7. Seam paths: only real edges of the loaded mesh. **Запрет** лейбла «концепт траектории» — demo честная или выключена.
8. QA with `html3d-concept-qa` (обязателен `#cam=weld`).
9. Rejected cells: do not copy to утверждённое хранилище until accepted (`client-server-archive`).

## Conversion
```
# venv: <environment>/cad
python <project>/conv.py in.stp out.glb
```


> Публичная редакция: частные примеры, пути и/или условия исключены. Сфера исходного правила сохранена; не считать это полной частной спецификацией.
