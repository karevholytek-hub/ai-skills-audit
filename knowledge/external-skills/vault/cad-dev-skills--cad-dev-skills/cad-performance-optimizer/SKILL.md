---
name: cad-performance-optimizer
description: Optimize performance and memory for large geometry, meshes, and assemblies. Use whenever geometry code is slow or memory-heavy on big models — spatial indexing (BVH/KD-tree/R-tree), lazy loading, chunked/streamed processing, memory profiling, parallel geometry checks, large assemblies, and eliminating O(n²) all-pairs work. Use this skill when geometry code is slow on large meshes or assemblies, when memory is exhausted loading a model, or when optimizing a geometry check.
---

# CAD Performance Optimizer

Geometry code is almost always slow for one of two reasons: an O(n²) all-pairs loop with no spatial index, or materializing a huge model in memory at once. This skill targets both, in that order. **Correctness first:** never trade a correct verdict for speed — the accelerated path must agree with brute force on fixtures. See `spatial-indexing.md` for structure selection and patterns.

## When to use this skill

- A geometry/validation routine is too slow or OOMs on large meshes/assemblies.
- Choosing a spatial acceleration structure.
- Parallelizing or streaming a geometry pipeline.

## Step-by-step workflow

1. **Profile before optimizing.** Find the actual hot path (time) and the memory peak. Don't guess. Note the input size where it hurts.
2. **Kill O(n²) first.** Any all-pairs loop (interference, closest-pair, dedup) over large geometry → add a spatial index for a broad-phase cull. This is usually the biggest win.
3. **Pick the right structure** (see table) and build it **once**, reusing across queries; refit/rebuild on geometry transform.
4. **Reduce memory:** stream/chunk large files, use compact representations (indexed vertices, float32 where precision allows — but keep float64 for decisive math), free intermediates.
5. **Parallelize embarrassingly-parallel checks** (per-triangle, per-part) — but ensure determinism of the *verdict* (order-independent reductions).
6. **Re-validate correctness:** accelerated results must match brute force on the fixture set, including degenerate cases.

## Structure selection

| Structure | Use when | Build | Query | Note |
|---|---|---|---|---|
| BVH (AABB tree) | triangle meshes; ray, overlap, distance | O(n log n) | ~O(log n) | best general mesh accelerator |
| KD-tree | point clouds; nearest-neighbor | O(n log n) | ~O(log n) | degrades in high dimension |
| R-tree | many AABBs, large assemblies, disk-backed/GIS | O(n log n) | ~O(log n) | good for bounding-box sets |
| Uniform grid / hash | roughly uniform density, fast broad-phase | O(n) | O(1) avg | bad for highly non-uniform density |
| Octree | spatially varying density, voxel queries | O(n log n) | ~O(log n) | flexible, more overhead |

## Common mistakes to catch

- **O(n²) interference/closest-pair** with no broad-phase cull.
- **Rebuilding the index per query** instead of once; or querying a **stale** index after parts moved (refit/rebuild on transform).
- **AABB as final answer** (false positives for rotated parts) — it's a cull, follow with narrow phase.
- **Loading the whole assembly** when only bounding boxes / one part are needed (no lazy loading).
- **float32 for decisive geometric predicates** (introduces verdict errors) — use it for storage/display, not for the math that decides topology/pass-fail.
- **Non-deterministic parallel reductions** changing the verdict run-to-run.
- **Premature optimization** of cold code without profiling.

## Output format

```
Perf Plan
Hot path (profiled): <function, % time, input size>
Memory peak: <where>
Bottleneck class: <O(n^2) | memory materialization | serial>
Fix: <spatial index <which> | streaming/chunking | parallel + det. reduction>
Expected complexity: before O(__) -> after O(__)
Correctness guard: <brute-force cross-check on fixtures, incl. degenerate>
```

## Examples

**Example 1 — O(n²) interference in an assembly**
Before: nested loop testing every part pair (and every triangle pair) → O(n²) parts × O(m²) triangles. After: R-tree/BVH over part AABBs for broad-phase (cull non-overlapping pairs), then BVH-of-triangles per candidate pair for narrow-phase. Complexity drops from O(n²m²) toward O(n log n + k·(narrow)). Verify the culled result matches brute force on a small fixture so the cull isn't dropping real clashes.

**Example 2 — OOM loading a 5 GB assembly**
Before: load all parts + full-res meshes into RAM. After: lazy-load part metadata + AABBs first; stream tessellation on demand; process in chunks; keep float64 only for measurement math, float32 for display buffers. Profile to confirm peak memory drop.

## CAD-specific rules

- Profile first; optimize the measured hot path only.
- Replace all-pairs loops with broad-phase spatial culling before micro-tuning.
- Build the index once; refit/rebuild when geometry moves; never query stale.
- AABB/BVH overlap is a cull, not a verdict — always narrow-phase.
- Keep float64 for decisive math; float32 only for storage/display.
- Guarantee deterministic verdicts under parallelism.

## Limitations / what this skill does NOT do

- It won't make an inherently exact-arithmetic boolean as fast as a float one — it helps you choose where exactness is worth the cost.
- Speedups depend on data distribution; a structure that helps uniform meshes may not help pathological ones.
- It optimizes your code paths, not the internals of a closed kernel.

See `spatial-indexing.md` for build/query patterns, parallelization, and memory tactics.
