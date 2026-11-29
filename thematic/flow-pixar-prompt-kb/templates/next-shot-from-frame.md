# Шаблон: следующий клип со стартовым кадром (стык)

Официально: пауза → Save frame → кадр как ingredient, start frame или end frame [4]. BigWiz: для длинного диалога делить по естественным паузам, брать чистый кадр (не моргание, не смаз), добавлять те же @-персонажи и голоса; голосовые референсы работают только в режиме Ingredients [14]. Best practice Google для image-to-video: промпт только про движение, персонажа называть общими словами («she», «the subject»), не переописывать картинку [10].

```text
Use the first image as the opening frame. Continue directly from it: [motion only — what moves, camera]. Keep @[CHAR]'s approved face and costume. [Audio]. [Exclusions].
```
Чтобы стык не бросался в глаза: смена крупности/ракурса или cutaway на деталь — тогда мелкие отличия незаметны [24].
