---
name: robocell-cost-path
description: >-
  Use when designing, proposing, or demoing a robot welding cell layout (HTML,
  КП, scheme) — prefer the cheapest standard path over custom fixtures; minimize
  extra axes (longer robot ~3100 mm before track); aim for repeatable positioner
  home.
---
# Robot cell: cheapest standard path

## Rule
When proposing or building a robot cell (layout, HTML demo, КП):
1. Prefer the **cheapest viable path**.
2. **Standard components cost less than custom.** Example: a normal welding table + removable tooling/оснастка is cheaper than a custom U-table / special pedestal / one-off fixture frame.
3. Default stack unless the TZ forces otherwise: standard table (or positioner only if needed) + dedicated tooling for the part + standard robot pedestal + fence/source from catalog.
4. Custom mechanics only when standard cannot meet access, cycle time, or quality — and say why in one line.
5. In demos/HTML: show standard table + fixture, not invented custom furniture, unless the accepted concept requires it.

## Axes / kinematics (project-specific preference, subject to engineering review)
1. **Minimize extra axes first.** Prefer a **longer robot** within reason (example reach **~3100 mm**) over a track / 7th axis / extra kinematic complexity.
2. Add track or extra axes **only** after a longer stationary arm still cannot cover seams with margin — say why in one line.
3. Softer goal: **repeatable home** on the rotary positioner (same seat after rotation) so weld points are taught once, not retaught every turn. See `html-robocell-layout`.

## Do not
- Default to custom tables, exotic pedestals, or one-off cell frames «для красоты».
- Jump to track / extra axes before checking a longer robot (~3100 mm).
- Ignore customer CAD for the **workpiece** (see html-robocell-customer-cad) — cost rule applies to cell furniture/equipment, not to inventing the product.


> Публичная редакция: частные примеры, пути и/или условия исключены. Сфера исходного правила сохранена; не считать это полной частной спецификацией.
