# Шаблон: локация (location anchor)

Основа: BigWiz — локации генерируются ПУСТЫМИ, чтобы случайный человек не стал частью референса; сохраняются как именованный ассет; архитектура и мебель фиксированы, время суток задаёт уже промпт сцены [14]. Справка Flow: в референсах локации и стиля не должно быть лишних субъектов [1].

```text
Empty [LOCATION] for a stylized 3D animated film, no people, no animals, no characters.
Layout: [what is screen-left], [what is center], [what is screen-right], [background landmark].
Key props: [3–5 fixed objects with colors and materials].
Time of day: [base light], [weather].
Style: [PASTE STYLE BLOCK]. Wide establishing view from [camera position, e.g. the doorway at eye level].
```
Ориентиры (landmarks) слева/справа потом используются для оси 180° (см. dialogue-axis.md) [36][37].
