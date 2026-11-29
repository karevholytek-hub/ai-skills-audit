# Шаблон: character block

Основа: Google — дать персонажу имя и голос, перечислить неизменяемые черты (сложение, возраст, волосы, лицо, глаза, приметы) и вставлять описание целиком без изменений в каждый промпт [10]. Сообщество: узнаваемый силуэт + 1–2 фирменные детали, которые никогда не меняются [29]; одно слово отличия («auburn» → «brown») = другой персонаж [28].

Две версии: ПОЛНАЯ — в описание Character во Flow и в промпт листа; КОРОТКАЯ — в видеопромпт. Если персонаж подключён как @-ассет или ингредиент, в видеопромпте внешность НЕ пересказывать: только имя и то, чего не видно на картинке (эмоция, поза) [10][18].

## Полная (Character во Flow)
```text
[NAME], an original character for a stylized 3D animated film.
Silhouette: [one line you could recognize in shadow, e.g. small and round / tall and lanky].
Proportions: [N] heads tall, [head shape], [body shape], [hands], [legs].
Face: [face shape], [eye size, shape and color], [brows], [nose], [mouth], [defining mark].
Hair / fur / surface: [color, length, style, one signature detail].
Outfit (never changes): [garment 1 + color + material], [garment 2], [shoes], [signature accessory].
Materials: [soft matte skin with subsurface scattering / fabric with visible weave / glossy eyes].
Manner: [how they move: bouncy, careful, clumsy], [habitual gesture].
Voice: [age, pitch, texture, accent, pace, emotional default].
```

## Короткая (в видеопромпт без @-ассета)
```text
[NAME], [age/type], [silhouette], [eyes], [hair], [outfit with colors], [signature accessory].
```
Пример формы из официального гайда Google: «Clara, a historian in her early 30s, with observant, dark brown eyes that hold a quiet intensity. She has chin-length, black hair styled in a classic bob. She is dressed in a sophisticated, dark navy-blue wool coat, with a silk scarf patterned with subtle gold and cream designs tied around her neck.» [10]

## С @-ассетом (Omni, Ingredients)
```text
@[NAME] [action/pose/expression only]. Keep @[NAME]'s approved face and costume.
```
«Keep their approved faces and costumes» — формулировка из туториала BigWiz [14]. Имя надо выбрать через @ из списка: обычный текст «Frank» карточку не подключает [14][16].
