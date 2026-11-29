# Flow KB: мультишотовые 3D-ролики в стиле feature-анимации в Google Flow

База для коротких роликов (около 40 с) в Google Flow на Omni Flash 1.2: сцены произвольной длины по сюжету, внутри генерации 2–4 смены кадра, персонажи и локации держатся через ассеты. Всё собрано из официальных гайдов Google и проверенного сообществом опыта, с источниками (sources.md). Состояние на 10.11.2026.

## Главное
1. Мультишот в одной генерации — официальный приём: таймкод-блоки, в каждом одна крупность и одна инструкция камеры [8][31].
2. Omni сам режет на ракурсы, если не запретить; склейки надо режиссировать явно («Hard cut to …») или запрещать («Single continuous shot, no scene cuts») [7].
3. Консистентность держат ассеты (Characters с голосом, пустые локации, пропсы), а не текст; выбирать их через @ [14][16].
4. Длина сцены — от сюжета: 3–15 с на генерацию + Extend +3–10 с + стык по сохранённому кадру; цена считается за секунду [2][3][4].
5. Раскадровку делать до видео (Storyboard Studio) и оживлять фразой «following key beats exactly in order» [7][15].

## Содержание
- [01 Инфраструктура и структура проекта](01-flow-infrastructure.md)
- [02 Рабочий порядок](02-workflow.md)
- [03 Мультишот: пределы и ошибки](03-multishot-rules.md)
- [04 Экономика кредитов](04-credits.md)
- [05 Стоп-слова](05-stopwords.md)
- [06 Проблема → фраза-фикс](06-fixes.md)
- [07 Чеклист перед Generate](07-preflight-checklist.md)
- [08 Журнал дублей и библиотека](08-journal-and-library.md)
- [09 Справка: Seedance 2.5 vs Kling 4.0](09-seedance-vs-kling.md)
- Словари: [камера и монтаж](dictionaries/camera.md) · [анимация](dictionaries/animation.md) · [фон](dictionaries/background.md) · [свет](dictionaries/light.md)
- Шаблоны: [character block](templates/character-block.md) · [лист персонажа](templates/character-sheet.md) · [локация](templates/location-anchor.md) · [style block](templates/style-block.md) · [preservation lock](templates/preservation-lock.md) · [клип 8 с мультишот](templates/clip-8s-multishot.md) · [клип 15 с](templates/clip-15s-multishot.md) · [oner](templates/oner.md) · [Extend](templates/extend.md) · [стык по кадру](templates/next-shot-from-frame.md) · [раскадровка-сетка](templates/storyboard-grid.md) · [мультикамера правкой](templates/recoverage-multicam.md) · [ход правки](templates/edit-turn.md) · [диалог и ось 180°](templates/dialogue-axis.md) · [раскадровка сцен](templates/scene-storyboard.md) · [JSON](templates/json-prompt.md) · [проверка в Gemini](templates/llm-preflight.md)
- [Реальные промпты из источников](examples/real-prompts.md)
- [Источники](sources.md)

Соглашения: промпты на английском, пояснения на русском; [n] — номер в sources.md; [поля] в шаблонах заменяются.
