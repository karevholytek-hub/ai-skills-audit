---
name: cad-documentation-writer
description: Write precise documentation for CAD/geometry software — validator docs, geometry assumptions, API references, engineering limitations, known failure modes, fixture explanations, and report-schema docs. Use whenever documenting a geometry function, validator, CAD pipeline, or engineering tool, where the docs must state units, tolerances, preconditions, and what the code can and cannot guarantee. Use this skill when documenting a validator, geometry code, API, or CAD tool.
---

# CAD Documentation Writer

CAD documentation has one job generic docs don't: it must make the *engineering contract* explicit — units, tolerances, preconditions, coordinate conventions, and honest failure modes — so a downstream engineer can trust (or correctly distrust) the result. Vague docs on a validator are dangerous, not just unhelpful. See `doc-template.md` for the canonical structures.

## When to use this skill

- Documenting a validator, geometry algorithm, importer, or CAD API.
- Writing the assumptions/limitations section that makes a check trustworthy.
- Documenting a report schema or a fixture set.

## The documentation contract (what every geometry doc must state)

1. **Units** the function expects and returns.
2. **Tolerances**: which tolerance(s) it uses, default values, and that they're parameters.
3. **Representation + preconditions**: mesh or B-Rep? watertight/manifold/valid-solid required?
4. **Coordinate conventions**: handedness, up-axis, units, transform expectations.
5. **What it computes vs guarantees**: the measured quantity and the conditions under which it's trustworthy.
6. **Failure modes**: false positives/negatives, degeneracies, sampling limits — named honestly.
7. **Output schema**: the exact structure returned (verdict, measured, threshold, locations, units).

## Step-by-step workflow

1. **Extract the contract from the code** (and from the validator/algorithm skills): inputs, units, tolerance params, preconditions, output shape.
2. **State assumptions up front** — units, representation, conventions — before usage. An engineer must see them immediately.
3. **Document the algorithm at the right level**: enough that a user understands its error characteristics (e.g., "sampled ray casting — can miss thin features between samples"), not a code dump.
4. **Write the limitations section honestly** — this is the most valuable part for a validator. Borrow the failure modes the validator/algorithm skill identified.
5. **Document the output schema** field by field with units and types.
6. **Explain the fixtures**: what each represents (valid/invalid) and what it proves.
7. **Add a minimal runnable example** with explicit units and tolerance.

## Common mistakes to catch

- Docs that omit units or tolerance (the most common and most dangerous gap).
- "Validates the part" with no statement of preconditions or failure modes.
- Implying exhaustiveness for a sampled check.
- No coordinate-convention statement for transform-related APIs.
- Output schema undocumented or out of date with the code.
- Presenting a mesh measurement as exact in the docs.
- Marketing tone ("robust, accurate") instead of specified behavior ("max chord deviation 0.01 mm; misses features < 2× sample spacing").

## Output format

Use the structure from `doc-template.md`. For a validator:
```
# <Validator name>
## What it checks  (engineering question + threshold semantics)
## Units & tolerances  (expected/returned units; tolerance params + defaults)
## Representation & preconditions  (mesh/B-Rep; watertight/valid required)
## Algorithm  (method + error characteristics)
## Output schema  (fields, types, units)
## Limitations & failure modes  (false +/-, sampling, degeneracy)
## Example  (runnable, explicit units/tolerance)
## Fixtures  (what each proves)
```

## Examples

**Before (flagged):**
> `check_wall_thickness(mesh, min_thickness)` — Returns True if the part passes the wall thickness check.

Problems: no units, no tolerance, no preconditions, no failure modes, bare boolean implied.

**After:**
> `check_wall_thickness(mesh, *, min_mm, tol_mm=0.01, sample_density_per_mm2=4)`
> Measures local wall thickness by inward ray casting at sampled surface points and returns the minimum.
> **Units:** lengths in mm. **Tolerance:** `tol_mm` (default 0.01 mm). **Preconditions:** mesh must be watertight and manifold (raises `PreconditionError` otherwise).
> **Returns:** `ValidationResult{verdict, measured_value(min wall, mm), threshold(min_mm), units, locations(worst point xyz mm), params_used}`.
> **Limitations:** sampling-based — local thin spots smaller than ~2× sample spacing can be missed; for safety-critical walls also run the medial-axis method. Mesh-derived; carries the source tessellation error.

## CAD-specific rules

- State units and tolerances in every geometry doc — no exceptions.
- Document preconditions and what happens when they're violated.
- The limitations/failure-modes section is mandatory for validators.
- Never imply a sampled check is exhaustive or a mesh measurement is exact.
- Document the output schema field-by-field with units.

## Limitations / what this skill does NOT do

- It documents existing behavior; it doesn't make undocumented behavior correct (fix the code first if the contract is wrong).
- It can't infer units/tolerances absent from the code — it flags that they must be specified.
- It writes engineering docs, not marketing copy.

See `doc-template.md` for validator, API, report-schema, and fixture documentation templates.
