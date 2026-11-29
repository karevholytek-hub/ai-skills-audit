---
name: html3d-concept-qa
description: >-
  Use when building or checking a self-contained HTML/three.js robot cell —
  WebGL screenshots, console, perf, and gates V|L|S|P (shaded vs утверждённый эталон; min axes /
  longer robot before track; index→stop→arm weld soft; feeder on J3; one CAD per
  post; dual A-weld/B-load→swap; no visible jerk; KRC no facets; speed ×10;
  whole source/KRC; no inner screens; #cam=weld required).
---
# html3d-concept-qa

> Публичная редакция: имена, внутренние пути и ссылки на частные примеры заменены. Конкретные предпочтения компоновки относятся к выбранному демонстрационному профилю, а не являются универсальной нормой безопасности. Требования реального проекта и оценка риска имеют приоритет.


Скрипт: `<toolkit>/html3d-concept-qa/html_shot.py`

```
html_shot.py out/cell.html --size 1680x960 \
  --state '#cam=iso' --state '#cam=top' --state '#cam=side' \
  --state '#cam=load' --state '#cam=weld' --sheet --wait 20000
```

- Сохраняет `shot_<size>_<state>.png` и `sheet.jpg`, печатает console errors. Exit 1 при сбоях.
- `--wait` — virtual time Chrome (ms). Для тяжёлых GLB (10–15 МБ) ставь **15000–25000**, default 8000 мало.
- Dual: состояния A/B (`#cam=weld&kit=A` / `#cam=weld&kit=B`) и iso A/B.
- Кадры сдачи: **Каркас OFF**, **reach OFF**.

Единые критерии: Page «Правила рисования ячеек · цифровой двойник» (**v6.2**) + `html-robocell-first-pass` (Gate 1–5).

**Процесс:** замечание пользователя → Page + скиллы → HTML. Не копить.

---


## Дополнительные регрессионные тесты (25.11.2026)
1. Чистый старт: fence ON (непрозрачный по умолчанию), speed ×10, автоматический ход симуляции после загрузки без кликов (проверить изменение времени цикла), переключение ограждения не меняет логику безопасности. Пауза удерживает время; АО отключает дугу/движение; снятие АО не возобновляет ход без явного пуска. Это UI симуляции, не safety PLC.
2. Dual: проверить минимум два полных цикла A→B→A. Свободный пост: захват, подъём, вынос, освобождение оснастки, подача новой рамы, посадка, зажим и готовность; наблюдаемая сварка на соседнем посту. Не засчитывать одно текстовое состояние, клон на том же месте или телепортацию. При смене — оба доступа закрыты, дуга OFF, готовность подтверждена. Проверить физическое разделение зон по layout; неподтверждённая безопасность UNKNOWN.
3. Сверить происхождение, масштаб и ориентацию всех покупных CAD-моделей (в том числе cleaner). Отсутствующий CAD = FAIL критерия визуальной комплектности, маркированный аналог не равен точной модели. Проверка JS/IK не заменяет визуальный контроль и коллизии.

## Обязательный набор кадров (robocell)

| Кадр | Зачем |
|------|--------|
| `#cam=iso` (+ A/B если dual) | Visual vs утверждённый эталон (shaded, без пересвета/ромбов) |
| `#cam=top` | Внешний fence (без внутр. экранов), проходы, шкафы |
| `#cam=side` | Высоты, кран, постамент, лёгкое основание |
| `#cam=load` | Завесы (не огромная дверь), широкий проём |
| `#cam=weld` (**обязателен**, + A/B) | Sim: tip-on-seam, синхрон, auto, без сквозь-раму/рывков |
| mobile `390x844` **или** `WAIVE` | Perf / UI |
| iso эталона утверждённый эталон тем же `--size` | Side-by-side V |

Проверь, что `location.hash` **реально** меняет камеру.

Зонд кода: bg / BoxGeometry vs GLTF / **Edges-default OFF** / **reach-default OFF** / flatShading OFF / exposure / **любая надпись TOR** / внутр. экраны / объекты без опоры / **dress-pack cyl stubs** / битый источник|KRC / feeder не на J3 / fs / fetch / HUD / fence-toggle.

---

## Четыре гейта (писать в QA.txt отдельно)

Общий PASS при любом FAIL — запрещён. СамоQA без свежих iso+sheet не принимается.

### V · Visual vs утверждённый эталон
1. Iso утверждённый эталон + iso кандидата (reach OFF, Каркас OFF).
2. **Read оба PNG.** Shaded как утверждённый эталон или игрушка / ромбы-фасеты / **пересвет** / purple / чёрные позиционеры (не Bingo) / объекты в воздухе / dress-cyl stubs / битый источник|KRC / любая надпись TOR?
3. FAIL → `html-robocell-visual` (фон, целые GLB, shaded, нормали, exposure, без TOR-лого, KRC без ромбов/фасетов, источник, cleaner к роботу).

### L · Layout (только после V PASS)
См. `html-robocell-layout`. Adapter+kit; Extreme на фланец = FAIL; Extreme пол-стол без L — ок. **Минимум доп. осей:** длинный робот (~3100 мм) раньше трека; стремиться к repeatable home на L; индекс→стоп→рука под дугой (мягче, не FAIL). Завесы не дверь; feeder **жёстко на J3**; источник+KRC целые vendor ровно снаружи fence (не сквозь, не битые; KRC shaded без ромбов); cleaner лицом к роботу; лёгкое основание **только** под робот+L (**нет** полки за fence под source); постамент; ориентация рамы к столу = чертеж/adapter+kit; **одна CAD-рама на пост** (не стопка/clone на одном seat; dual=A/B) (v6.7); **ничего не висит** без опоры; **без** toy dress-pack stubs (5 серых cyl — FAIL v6.4; dress = feeder J3 ± hose); **без** внутр. экранов/щитов/1,2 м (только внешний периметр); E-stop; кран.

### S · Sim (Gate 4)
На `#cam=weld` (+ A/B):
- Tip на ребре CAD; синхрон L ↔ деталь ↔ робот (деталь на оси L).
- **Под дугой (мягче, не FAIL):** индекс → стоп → варит рука; без sync робот+L под дугой, кроме кольцевых (труба/ролик). На глаз в HTML часто почти не видно — смысл в процессе/teach.
- Auto; только скорость (**UI до ×10**); без пошагового дёрганья.
- Dual цикл: A варит / B load (креп/съём рамы) → swap; читаемый A-weld/B-load (v6.6).
- Ориентация изделия к столу позиционера = чертеж (кривая = FAIL).
- **Одна** CAD-инстанция на пост — нет double CAD / рама над рамой на одном seat (v6.7 FAIL L/S).
- **Плавность по всему циклу (v6.7):** lerp; **нет visible jerk** суставов/цикла/swap A↔B. Visible jerk или double CAD на посту = FAIL S.
- **Полный цикл без проникновения** линков/корпуса сквозь раму / изделие / внешний fence.
- No-clip горелки/hose; dual читается; запрет «концепт траектории».

### P · Perf (Gate 5)
- Критерии и оптимизация — Gate 5 `html-robocell-first-pass`. Измерить байты HTML, время до `__ready` и первого кадра, FPS и frame times (медиана/95-й перцентиль), при активной сварке каждого поста, смене/кантовке и загрузке в реальном браузере. Записать режим GPU/CPU, viewport, длительность выборки и показатели до/после; не подменять замер заявлением. Повторно проверить геометрию и TCP после оптимизации. Целевой компьютер не тестировался — UNKNOWN, не PASS.

---

## QA.txt (обязательный формат)

```
visual: PASS|FAIL — … (shaded; Edges/reach OFF; no overexposure/facets; no TOR logo; KRC no facets)
layout: PASS|FAIL — … (min axes / longer robot before track; feeder on J3; source+KRC whole outside; no rear shelf under source; one CAD per post; frame orient=drawing; nothing floating; no dress-cyl stubs; no inner screens)
sim:    PASS|FAIL — … (auto; tip-on-seam; A-weld/B-load→swap; speed×10; index→stop→arm soft; no through-frame; no visible jerk; no double CAD)
perf:   PASS|FAIL — … (mobile: shot|WAIVE)
```

---

## Конвенции сборки

- `location.hash` → камера / kit / sim.
- `window.__ready = true` после ассетов.
- data / scene / UI раздельно.
- three.js + GLB **inline** в одном HTML.
- QA loop: sheet → взгляд → фикс → пересъём затронутых state.

Playwright: `<environment>/pw`, не ставить заново.

## Наблюдаемое состояние и проверка движения (29.11.2026, guidance-only)
Для новой/существенно изменённой HTML/Three.js сцены при возможности добавить локальный read-only интерфейс наблюдения над тем же состоянием, что использует рендер: время, фаза, активный пост, готовность ресурсов, положения, TCP, дуга. Проверять штатные действия; диагностический переход к фазе не заменяет непрерывный полный цикл.
- Выбрать 3–5 рискованных инвариантов из действующих требований; например, конечность координат, соответствие TCP заданному шву, уникальность изделия на пост, дуга OFF при смене. Инженерные допуски брать из ТЗ/расчётов, не из игры.
- Сохранить последовательность кадров до/во время/после перехода и соответствующее наблюдаемое состояние. Не выводить отсутствие коллизий лишь из кадров; действующие геометрические проверки обязательны. Для realtime отделить шаг симуляции от рендера; интерполяция не должна нарушать геометрию, TCP, синхронизацию или расчётное время цикла.
- Не создавать фиктивную параллельную логику для PASS. Не изменять требования V|L|S|P, CAD, производственную скорость или безопасность. Непроверенный диагностический интерфейс — UNKNOWN.
Источник идеи: [OpenGame game gates](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/references/game-gates.md) и [3D motion](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/references/game-3d-animation.md). Собственная адаптация; тест на промышленной сцене не выполнялся.
