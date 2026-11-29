---
name: tolerance-gdt-review
description: Review tolerance- and GD&T-aware code and logic — linear/angular tolerance, flatness, parallelism, perpendicularity, position, runout, datum references, tolerance stack-up, and measurement uncertainty. Use whenever code interprets dimensional tolerances, evaluates geometric tolerances against measured/CAD geometry, computes stack-ups, or reasons about datums and measurement error. Use this skill for GD&T questions, tolerance stack-up work, flatness/position/runout checks, or any "is this within tolerance" question.
---

# Tolerance & GD&T Review

GD&T is a precise language; software that "checks tolerance" usually gets the *datum semantics* or the *tolerance-zone definition* wrong, not the arithmetic. This skill reviews that logic. Crucial distinction: **manufacturing tolerance (the spec) is not the same as numerical/geometric tolerance (your eps) or tessellation tolerance.** See `tolerance-reference.md` for zone definitions and stack-up math.

## When to use this skill

- Reviewing code that evaluates GD&T callouts against geometry or measurements.
- Building/auditing a tolerance stack-up calculation.
- Reasoning about datum reference frames or measurement uncertainty in software.

## Step-by-step workflow

1. **Separate the three tolerances.** Spec (e.g., ±0.1 mm, flatness 0.05) vs your numerical eps vs tessellation error. Never compare a tessellation error to a manufacturing spec.
2. **Get the datum reference frame right.** Order matters: primary (3 points / plane), secondary (2 points / line), tertiary (1 point) constrain degrees of freedom in sequence. Many bugs are datum precedence errors.
3. **Use the correct tolerance-zone definition** for each characteristic (see table). A position tolerance is a cylindrical zone (with Ø), flatness is two parallel planes, etc.
4. **Handle material condition modifiers** (MMC/LMC/RFS) if present — MMC grants a bonus tolerance that depends on the actual feature size.
5. **Account for measurement uncertainty.** A measured value within spec by less than the measurement uncertainty is *indeterminate*, not a clean pass. Report it.
6. **For stack-ups,** choose worst-case vs statistical (RSS) deliberately and state which; don't mix.

## Tolerance-zone quick reference

| Characteristic | Zone definition | Datum needed? |
|---|---|---|
| Flatness | between two parallel planes, gap = tol | no |
| Straightness | between two parallel lines / cylinder | no |
| Parallelism | parallel to datum, zone = two planes | yes |
| Perpendicularity | 90° to datum, zone = two planes/cylinder | yes |
| Angularity | at angle to datum | yes |
| Position | cylindrical zone Ø tol around true position | yes (usually 2–3 datums) |
| Concentricity/coaxiality | cylindrical zone about datum axis | yes |
| Circular runout | per-revolution FIM about datum axis | yes |
| Total runout | full-surface FIM about datum axis | yes |
| Profile (line/surface) | bilateral/unilateral band about true profile | often |

## Common mistakes to catch

- **Conflating manufacturing tolerance with code eps** — e.g., "the mesh deviates 0.04 mm so it fails ±0.1 mm" (the 0.04 is your discretization, not the part).
- **Datum precedence ignored** — evaluating position without establishing the datum reference frame in order.
- **Wrong zone shape** — treating a position tolerance as ± box instead of a Ø cylindrical zone (the diagonal of a box exceeds the cylinder!).
- **MMC bonus tolerance omitted** when the modifier is specified.
- **Stack-up mixing worst-case and RSS**, or summing tolerances with inconsistent signs.
- **Ignoring measurement uncertainty** → false pass/fail near the limit.
- **Angular tolerance applied as linear** (or vice versa).

## Output format

```
GD&T Review
Characteristic: <…>  Spec: <value + modifier>  Datums: <A|B|C order>
Zone interpreted as: <correct geometric zone>
Numerical eps (code): __ (separate from spec)  Tessellation error: __ (if mesh)
Findings: [severity] <issue> -> <fix>
Stack-up (if any): method=<worst-case|RSS>, result=__, contributors=[…]
Measurement uncertainty handling: <present/absent>
```

## Examples

**Example 1 — position check uses a box zone**
Before: code passes a hole if |dx| ≤ tol/2 and |dy| ≤ tol/2 (a square zone). Bug: position tolerance Ø t defines a *cylinder* of diameter t; the square's corners (up to t/√2 from center) wrongly pass. Fix: test `sqrt(dx²+dy²) ≤ t/2`. Add MMC bonus if modifier present.

**Example 2 — flatness vs eps confusion**
Before: flatness check rejects a CAD nominal surface because triangle deviation (0.03 mm) exceeds flatness spec (0.05 mm)? Actually it conflates tessellation with the spec. Fix: flatness applies to the *measured/as-built* surface, evaluated as min gap between two parallel planes enclosing the points; the CAD tessellation error must be separated and ideally below the spec by an order of magnitude.

## CAD-specific rules

- Keep spec tolerance, code eps, and tessellation error strictly separate.
- Implement each characteristic's *actual zone geometry* (cylinder for position, parallel planes for flatness, FIM for runout).
- Establish datums in precedence order before evaluating related tolerances.
- Apply MMC/LMC bonus when modifiers are specified.
- Report measurement-uncertainty-indeterminate results honestly; declare worst-case vs RSS for stack-ups.

## Limitations / what this skill does NOT do

- It reviews tolerance *logic*; it is not a metrology package and doesn't replace a CMM/inspection software's fitting algorithms.
- Full GD&T per ASME Y14.5 / ISO GPS has many cases; this covers the common, high-impact ones — consult the standard for edge callouts.
- **ASME Y14.5 and ISO GPS are not equivalent.** Datum models, material condition definitions, and independency rules differ. Always identify which standard governs a drawing before implementing zone logic. See `tolerance-reference.md` for a key-divergences table.
- It can't supply the real measurement uncertainty — that comes from the measurement system.

See `tolerance-reference.md` for zone math, MMC bonus, and worst-case vs RSS stack-up formulas.
