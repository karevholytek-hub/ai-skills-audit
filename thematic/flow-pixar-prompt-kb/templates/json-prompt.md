# Шаблон: JSON-промпт (вариант сообщества)

Официальные гайды Google про JSON ничего не говорят; формат — практика r/VEO3 [23][41]. Ключевое правило там же: описание персонажа одинаковыми словами во всех блоках. Для мультишота поля «shots» с таймкодами — это та же timestamp-разметка [8] в JSON-обёртке.

```json
{
  "style": "[STYLE BLOCK]",
  "references": "Use @[CHAR_A] as the character and @[LOCATION] as the setting.",
  "character_description": "[SHORT CHARACTER BLOCK, identical in every prompt]",
  "geography": "[CHAR_A] screen-left facing right; [landmark] behind; same side of the axis in every shot",
  "lighting": "[one light setup for the whole clip]",
  "shots": [
    { "time": "00:00-00:03", "shot": "wide establishing, static", "action": "[...]", "sfx": "[...]" },
    { "time": "00:03-00:05", "shot": "hard cut to medium close-up", "action": "[...]", "dialogue": "[CHAR_A] says: [...]" },
    { "time": "00:05-00:08", "shot": "hard cut to close-up, slow push in", "action": "[...]", "end_frame": "[...]" }
  ],
  "audio": "[ambience], [music or no music]",
  "negative": "no subtitles, no on-screen text, no extra people, no watermark"
}
```
r/VEO3: диалог через двоеточие без кавычек, негативы обязательны, иначе субтитры и выдуманная музыка [41].
