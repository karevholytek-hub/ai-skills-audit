---
name: dfm-manufacturing-checks
description: Apply Design-for-Manufacturing (DFM) rules for injection molding, CNC machining, sheet metal, and 3D printing. Use whenever the user is building or reviewing manufacturability checks — draft angle, minimum wall thickness, ribs, bosses, shutoffs, undercuts, sink marks, parting-line assumptions, sharp corners, tool access, support material, minimum feature size, bend radius, and similar. Use this skill for manufacturability questions, DFM checks, injection-molding/CNC/sheet-metal/3D-print feasibility reviews, or any process-specific rule-set review.
---

# DFM Manufacturing Checks

DFM rules are process-specific and depend on material, machine, and tooling — there is no universal "manufacturable." This skill organizes the rules by process and frames each as a *deterministic geometric check with a process parameter*, never an AI judgment call. See `dfm-checklist.md` for the per-process rule tables and typical (not authoritative) values. For molded thermoplastics, use `injection-molding-checks.md` for the deeper draft/wall/rib/boss/shutoff/undercut/sink/parting-line review.

## When to use this skill

- Implementing or reviewing a DFM rule set for a specific process.
- Triaging why a part is hard/expensive to make.
- Mapping a manufacturability concern to a concrete geometric validator.

## The core framing

Each DFM rule = a geometric measurement + a process-specific threshold the user supplies.
- The geometry side routes to `cad-validator-designer` (e.g., draft = angle(normal, pull)).
- The threshold side is a *manufacturing input* (material, mold, machine, printer) — the AI must not invent it as fact. Provide typical ranges, ask for the real spec, and let the deterministic check decide.

## Step-by-step workflow

1. **Identify the process** (injection molding / CNC / sheet metal / 3D printing) — rules differ fundamentally.
2. **Gather process parameters:** material, wall targets, draft requirement, tool/printer specs, pull/parting direction, parting-line assumption, bend radius. Ask if missing; don't assume.
3. **Map each concern to a geometric check** (draft, min wall, undercut, tool access, etc.).
4. **Run deterministic validators** (route to cad-validator-designer); collect measured values + locations.
5. **Report manufacturability per rule** with measured vs threshold and *which process/material the threshold assumes*.
6. **Flag interactions:** thick+thin transitions (sink/warp), sharp internal corners (stress/tool radius), unsupported overhangs (printing).

## Process quick map

| Process | Top geometric concerns |
|---|---|
| Injection molding | draft angle, uniform wall, min/max wall, ribs, bosses, shutoffs, undercuts, sink risk, parting-line assumptions |
| CNC machining | tool access/reachability, internal corner radii (≥ tool radius), deep narrow pockets (L/D), min feature vs tool, undercuts needing special tooling |
| Sheet metal | min bend radius (≥ material thickness-ish), min flange length, hole-to-edge/bend distance, K-factor/bend allowance, uniform thickness |
| 3D printing (FDM/SLA/SLS) | min wall/feature ≥ resolution, overhang angle vs support threshold, support removal access, trapped volumes (resin/powder), bridging spans |

## Injection-molding minimum review

When the process is injection molding, do not stop at min wall + draft. Require material, nominal wall, pull direction, and parting-line/core-cavity assumptions; then report separate rule results for draft, wall thickness/uniformity, ribs, bosses, shutoffs, undercuts, sink risk, and parting-line consistency. Route the geometric details to `injection-molding-checks.md`.

## Common mistakes to catch

- **Stating "manufacturable" without the process/material/threshold** — meaningless and a hallucination risk.
- **Using one min-wall value across processes/materials** — molding ABS ≠ printing PLA ≠ CNC aluminum.
- **Ignoring pull/parting direction** for draft and undercut (results are direction-relative).
- **Checking molding draft without core/cavity side assignment** — the sign and threshold depend on the parting-line assumption.
- **Treating ribs and bosses as cosmetic feature names** instead of measuring their wall ratio, base thickness, draft, and sink risk.
- **Collapsing shutoffs into generic undercuts** — shutoffs have their own angle, land, and tooling-risk checks.
- **Sharp internal corners** flagged generically instead of "< tool radius" (CNC) or "stress concentration / fill" (molding).
- **Reporting sink as a deterministic defect from geometry alone** — geometry can flag risk; mold-flow/cooling analysis owns the prediction.
- **Overhang checks without the support-angle threshold** for the specific printer/material.
- **Trapped volumes** in resin/powder printing missed (no drain/escape path).
- **Treating mesh-derived draft/wall as exact** (carries tessellation error).

## Output format

```
DFM Report — Process: <…>  Material: <…>  (thresholds assume this process/material)
Pull/parting direction: <vector or n/a>
Parting-line assumption: <supplied / missing / candidate>
[rule] measured=__  threshold=__ (source: user spec / typical range)  verdict=__  location=…
…
Interactions flagged: <sink-risk transitions, sharp corners, unsupported overhangs>
Note: thresholds are manufacturing inputs; geometry verified deterministically.
```

## Examples

**Example 1 — injection-molding rule set review**
Input: "Review this injection-molding feasibility rule set." Check that it: (1) takes material, nominal/min/max wall, draft requirements, pull direction, and parting-line assumptions as inputs, not constants; (2) verifies wall thickness/uniformity and sink-risk thick clusters, not just min wall; (3) computes draft relative to the actual pull direction and core/cavity side; (4) checks ribs and bosses for wall ratio, base thickening, draft, and spacing/support assumptions; (5) separates shutoff checks from generic undercuts; (6) detects undercuts against the supplied pull/side-action assumptions; (7) reports measured values + locations and threshold sources. Flag any rule asserting "OK to mold" without those inputs.

**Example 2 — 3D-print overhang check**
Input: "Flag unprintable overhangs." Deterministic check: faces whose normal makes an angle with the build direction exceeding the support threshold (e.g., > 45° from vertical for typical FDM — but the threshold is printer/material specific; ask). Report face locations; check support-removal access; check trapped volumes for resin/powder. Don't assert "printable" — report per-rule with the assumed threshold.

## CAD-specific rules

- Never declare manufacturability without naming process, material, and threshold source.
- Thresholds are inputs (typical ranges offered, real spec requested) — geometry is verified deterministically.
- Draft/undercut/shutoff/overhang are direction-relative — require the pull/parting/build direction and the side assignment where applicable.
- Report measured value + location + the assumed process/material, every rule.
- Mesh-based DFM measurements carry tessellation error — flag it.

## Limitations / what this skill does NOT do

- It does not certify a part as manufacturable — only a process engineer + validated checks against the real spec can.
- Typical values in `dfm-checklist.md` are starting points, not authoritative for any specific shop/material.
- It covers geometric DFM, not cost estimation, cycle time, or tolerancing capability (see tolerance-gdt-review).
See `dfm-checklist.md` for per-process rule tables, typical ranges, and the geometric check each maps to. Deep-dive reference files:

- Injection molding: `injection-molding-checks.md`
- CNC machining: `cnc-machining-checks.md`
- Sheet metal: `sheet-metal-checks.md`
- Additive manufacturing: `additive-manufacturing-checks.md`
