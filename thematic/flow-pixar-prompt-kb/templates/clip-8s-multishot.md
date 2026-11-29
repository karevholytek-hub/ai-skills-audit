# Шаблон: клип 8 с с 2–4 сменами кадра (мультишот в одной генерации)

Основа:
- Google официально: timestamp prompting — «multi-shot sequence ... within a single generation», пример 4 шота по 2 с в 8 с [8].
- Omni понимает скобки `[0-3s]` и фразы «At 2 seconds…» [7]; по умолчанию Omni сам переключает ракурсы, поэтому склейки надо режиссировать явно, а не оставлять на волю модели [7][33].
- Правила сообщества: отрезки закрыты, идут подряд и в сумме = длительность; одна инструкция камеры на БЛОК; реплика в блоке, где виден рот; персонажа не переописывать в поздних блоках [31].
- Мультишот внутри одной генерации держит лицо лучше, чем отдельные клипы («one identity event»), но хуже, чем референс-картинка — поэтому вместе с @-ассетами [31].

```text
[REFERENCES] Use @[CHAR_A] and @[CHAR_B] as the characters and @[LOCATION] as the setting.
[STYLE BLOCK]
Scene geography: @[CHAR_A] stays screen-left, @[CHAR_B] stays screen-right; [landmark] behind @[CHAR_A], [landmark] behind @[CHAR_B]. All cameras stay on the same side of the line between them. Same [time of day] light in every shot: [key light direction and color].
[00:00-00:03] [SHOT SIZE], [ANGLE], [ONE camera move or "static"]. [ONE action with a clear start and end]. SFX: [sound].
[00:03-00:05] Hard cut to [SHOT SIZE] of @[CHAR_B], looking screen-left toward @[CHAR_A]. [ONE action/reaction]. @[CHAR_B] says: [short line].
[00:05-00:08] Hard cut to [SHOT SIZE]. [ONE action]. Ends on [exact end frame: who, where, pose].
Audio: [ambience]; [music genre and mood or "no music"].
Keep @[CHAR_A] and @[CHAR_B]'s approved faces and costumes in every shot. No subtitles, no on-screen text, no extra people.
```
Варианты разметки, встречающиеся в источниках: `[00:00-00:02]` (Google [8]), `[0-3s]` (Google Flow [7]), `0-2s:` (Versely [31]), «First… Then… Next… Finally…» (рецепт, который заставил модель не пропускать первый шот [34]).
Реплика: Google в одном гайде пишет её в кавычках [8], в другом — после двоеточия без кавычек, чтобы не появлялся текст в кадре [10]. Если лезут субтитры — двоеточие без кавычек [10][27].
