---
name: siegmund-robocell-fixturing
description: >-
  Use when designing, proposing, or building an HTML/КП/scheme robot welding
  cell that needs workholding — pick concrete Siegmund fixtures (not generic
  clamps), attach each part via adapter plate + kit on positioner (never full
  table on flange), System 28 default.
---
# Siegmund fixturing for robocells

Подбор конкретной оснастки Siegmund для HTML/КП/схем. Каталог и серии — официальный источник. Компоновка — подтверждённая схема проекта.

## Правила
1. Для соответствующих робоячеек по умолчанию **System 28** (не смешивать 16/22/28 без адаптеров).
2. Называть типы/серии (Stop, Square, Screw Clamp, Vireo Prism…), не «зажим».
3. Одно изделие = один fixture-kit; несколько номенклатур = kits A/B/C + схема смены.
4. **На позиционере:** переходная плита/адаптер с сеткой Ø28 + сменный kit. **Запрещено** ставить целый сварочный стол Professional Extreme на фланец.
5. На столе в ячейке (без позиционера): стол Extreme + kit — scenario A.
6. 3D-модели оснастки не обязательны — схематика + артикулы в BOM/панели, **без** плавающих SKU в 3D-сцене.
7. Прижимы/упоры не перекрывают горелку, FOV лазера и путь крана.

## Типовые SKU System 28 (ориентир)
- Bolts: Fast short 280510; long 280512
- Stops: Universal 280410 / 280420 / 280430
- Squares: 280152 / 280162 (крупнее 280166/167)
- Clamps: Screw 280610; 45° 280630; Toggle+Adapter 280715
- Pipe: Vireo Prism 280648.1
- Sets: Set 2 (4-283200), Set 4.1 (4-283400.1)

Точный SKU и прайс — siegmund.com / дистрибьютор; здесь логика для ТЗ.

## Смежные
`html-robocell-layout`, `robocell-cost-path`, `welding-knowledge-base`.


> Публичная редакция: частные примеры, пути и/или условия исключены. Сфера исходного правила сохранена; не считать это полной частной спецификацией.
