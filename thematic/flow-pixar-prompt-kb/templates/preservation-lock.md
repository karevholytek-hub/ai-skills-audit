# Шаблон: preservation lock (замок личности)

Дословно от u/uhhmKitchen, r/GoogleFlow [20]. Добавлять в конец промпта, когда есть референс персонажа или стартовый кадр.

Базовый:
```text
Use the provided reference image as the identity anchor. Preserve the subject's exact facial structure, proportions, and defining features. Maintain consistent identity and avoid generic or averaged facial features.
```
Персонаж + фон:
```text
Continuity lock: Preserve subject's face, hairstyle, physique, clothing, footwear, accessories, and relative height exactly from the reference frame. Preserve [background elements to keep]. Do not morph the face or body between movements, exchange clothing, swap characters, add people, or change wardrobe coverage unless specifically called to do so by the user.
```
Для мультишота с жёсткими склейками (из шаблона DG Mastery для Flow [32]):
```text
The person's identity must remain consistent throughout the entire video. Preserve the face, facial features, skin tone, hairstyle, clothing, body proportions, room layout, furniture.
```
