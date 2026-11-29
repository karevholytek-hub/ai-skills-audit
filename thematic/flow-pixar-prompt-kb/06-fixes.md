# 6. Проблема во Flow → фраза-фикс

| Проблема | Фраза (копировать) | Ист. |
|---|---|---|
| Непрошеные склейки | Single continuous shot, no scene cuts. | [7][33] |
| Склейки «где попало» | [00:00-00:03] ... [00:03-00:05] Hard cut to ... | [8][32] |
| Неверный порядок по раскадровке | Follow key beats exactly in order from top to bottom, left to right. | [7] |
| Первый шот выпал | First, show ... for a moment. Then, ... Next, ... Finally, ... | [34] |
| Лицо уходит от референса | Use the provided reference image as the identity anchor. Preserve the subject's exact facial structure, proportions, and defining features. Maintain consistent identity and avoid generic or averaged facial features. | [20] |
| То же, жёстче | Preserve exact facial identity, same face, same features, same expression, same hair, same skin tone and texture. Do not change who she is. | [20] |
| Меняется одежда / рост / добавляются люди | Continuity lock: Preserve subject's face, hairstyle, physique, clothing, footwear, accessories, and relative height exactly from the reference frame. Do not morph the face or body between movements, exchange clothing, swap characters, add people. | [20] |
| Персонаж не тот у агента | Подключить: add character → from project; в промпте @Name | [16] |
| Ось 180° нарушена | [A] stays screen-left facing right, [B] stays screen-right facing left. The camera stays on the same side of the line between them in every shot. | [37][38] |
| Свет прыгает между шотами | Same [time of day] light in every shot: [key direction and color]. (один раз в начале) | [18][19] |
| Лицо «плывёт» при облёте | Короче движение (90° arc вместо 360° orbit) + keep facial features consistent throughout. | [30] |
| Субтитры | No subtitles, no captions, no on-screen text of any kind. Clean frame. + реплика через двоеточие | [10][27][30] |
| Водяные знаки/логотипы | No watermark, no logo, no brand marks, no UI overlay. | [30] |
| Выдуманная музыка | No background music, no score. Ambient sound only: [sound]. | [30] |
| Лишние звуки | No extra sound effects. | [7] |
| Лишний диалог | No dialogue. | [7] |
| «Пластиковые» материалы | No plastic textures. | [7] |
| Камера двигается, а не надо | No camera movement. / Locked-off static camera. | [6][7] |
| Модель игнорирует деталь | Перенести деталь в начало промпта и сделать конкретной («matte-black ceramic mug») | [30] |
| Нужно поменять одно, а меняется всё | [Change]. Keep everything else the same. | [7] |
| Нужен другой ракурс готового шота | Change the camera angle to [new angle]. | [6] |
| Свет на герое, не трогая лицо | Add a dramatic rim light on the subject while maintaining character features. | [7] |
| Цвет не совпадает со сценой | Match the color grading of this image to my scene. | [7] |
| Реплика обрезана | Сократить реплику или перенести остаток в продолжение (Save frame → новый клип) | [14] |
| Реплика звучит не в том шоте | Поставить реплику в блок, где виден говорящий; при необходимости — в последний блок | [31][35] |
| Темп действия | As [subject] reaches [point], time ramps down into extreme slow motion. | [7] |
| Мимика не та при референсе | Сделать ключевые кадры (first/last frame) с нужным выражением вместо покадрового описания | [22][6] |
| Мелкий дрейф на стыке | Cutaway на деталь или резкая смена крупности | [24] |
| Сравнение 3 персонажей в кадре ломается | Не больше 2 персонажей с личностью на шот; третий — отдельным шотом | [21] |
