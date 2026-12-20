# November M1 — link-based layout

Local synthetic continuation of `320746d`, 2026-11-14. The owner requested a
less circular layout driven by links and an evaluation of ForceAtlas2.
Astra Medium selected a deterministic static default at entry. The
[implementation plan](../superpowers/plans/2026-11-14-november-m1-link-layout.md)
records constraints and work ownership. No MA, producer, real graph, new
dependency or publication belongs to this continuation.

## Decision

The default replaces ring geometry with link layers and disconnected-component
packing in the existing pure core. The fixture and grouping are unchanged.
Layer direction is a drawing convention; community anchors identify hubs,
not geometric centroids or semantic hierarchy.
The mapper adds `layoutVersion: m1-link-layers-v1` while retaining data fixture
`m1-scale-v3`; measurement context records both rather than conflating data
and positioning revisions.

ForceAtlas2 was evaluated against the original paper, official renderer
documentation and the exact pinned vis-network asset. The renderer's
`forceAtlas2Based` solver adapts equations from ForceAtlas2; it is not Gephi's
exact implementation. Its asynchronous stabilization finalizer can attempt to
restart simulation after completion events, and cancellation can leave a
queued batch. A reliable optional implementation needs a verified idle barrier
in addition to disabled physics, tokens, Stop and reset. No physics experiment
was executed. The current result enables no simulation or inactive control.

## Preservation and geometry checks

Before layout changes, a canonical digest of every Atlas page marker, ordered
reference, community identity/membership/label, hub and reference count was:
`a9e645fecdd6d594f6fb5a28377cd68e0f4e706277328cb423a699c032c8f7bc`.
Coordinates are deliberately excluded. The baseline is v3: 1,080 Atlas pages,
2,343 references and 71 communities. New geometry must match that digest.
The completed layout matches it exactly. The mapper and fixture generator
retain every source marker, page, ordered reference, partition and hub.

Actual point bounding-box checks at compact/balanced/spread factors exposed
five old radial compact-layout overlaps. The new packing reserves clearance
for asymmetric group shapes, and tests replace the old circumradius-only
assumption. These boxes cover node points, not rendered glyphs or labels;
visual inspection remains necessary. Spacing translates whole groups and
their marker anchors. A no-op spacing/reset preserves saved camera snapshots.

## Evidence status

The new fixture layout occupies a 4,800 × 6,472 coordinate box, within the
existing ±3,360 envelope. Tests also cover 1,200-page chains and stars, bounded
folding, cycles, disconnected fragments and input permutation. Packing uses
actual asymmetric group extents; no all-pairs force simulation is performed.
The implementation is bounded, but sorting, component selection and metadata
scans mean it is not claimed to be globally linear.

An independent diagnostic measured mean original nonloop-reference Euclidean
length divided by the overall point-box diagonal: 0.035704 for the radial
baseline and 0.030238 for this layout. This scale-normalized aggregate includes
reciprocal reference multiplicity. It is not a crossing count, semantic-quality
score or proof of an optimal layout.

The scale camera now fits current projected coordinates and node radii with
48 CSS pixels of padding. Scale nodes are fixed; dragging pans the canvas.
The small legacy demo retains draggable nodes and renderer-based fitting.
During inspection, full-page screenshot capture perturbed coverage in this
viewport-dependent scene; fixed-viewport captures remained stable. A stale
renderer-bound cache was considered but not established as the cause. The
new deterministic fit is an explicit geometry contract, not a claim that a
renderer defect was proved.

Astra's visual review required two bounded corrections: badges for trivial
singleton/pair groups hid their own nodes, and the diagnostic overlay obscured
upper groups. The default now shows 21 nontrivial-group badges; selecting a
tiny group adds its badge, and clearing returns to 21. Paths also retain needed
badges. All 71 legend entries and all 1,080 nodes remain. Diagnostics now occupy
an inspector section outside the drawing canvas. Fixed-viewport review found
the linked groups and bridges legible and the ring arrangement removed.

## Browser observations

Final generated artifact SHA-256:
`dbcc67cabdad690494b5aed00f44fdf2846ec308ecdd68a50327479e0af9eda0`.
Three startup observations and three completed camera checks used the visible
in-app browser at 1,280 × 900 CSS pixels, DPR 1, with a 692 × 548 canvas wholly
inside the viewport. Workload: fixture v3, layout `m1-link-layers-v1`, all
1,080 pages/2,343 references, no search/selection/path, balanced spacing, hub
labels, links at opacity 0.6, English, resolved dark system theme. Diagnostics
were open in the inspector and did not overlay the canvas.

| Sample | Startup proxy ms | Motion ms | RAF cadence Hz | Draw events/s | RAF p95 ms | Worst interval ms |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 206.2 | 3002.1 | 119.94 | 119.92 | 10.1 | 10.8 |
| 2 | 153.9 | 3004.4 | 119.86 | 119.82 | 10.1 | 13.0 |
| 3 | 164.4 | 3004.2 | 119.89 | 119.83 | 10.0 | 10.8 |

Each check had 361 RAF callbacks, 360 draw callbacks and a median RAF interval
of 8.3 ms. These are scheduling/renderer-event observations on one local
synthetic workload. Startup is the post-fit/next-RAF proxy, not cold browser,
display or GPU readiness. No sustained/displayed FPS or cross-machine claim.

A selected one-link route survived compact/spread spacing, Reset appearance
and Back/Forward. Stop returned `stopped` and preserved route/history/marker
positions. Italian/light feedback worked; the final 320-pixel check had no
horizontal document overflow. No console warning or error was seen. Temporary
viewport override was reset. Earlier candidates and superseded screenshots are
kept separately; final visual evidence uses viewport-only capture.

One Python-only observation on Darwin arm64/Python 3.13.15 measured generation
0.00302 s, layout 0.03678 s and mapping including another layout 0.03843 s;
whole-process peak RSS 23,592,960 bytes, browser JSON 468,722 bytes. It does not
measure browser memory or real-source capacity.

Earlier radial measurements remain in the
[browser measurement record](2026-11-14-november-m1-browser-measurement.md),
bound to their original artifact. This work does not establish a release,
real-graph support, sustained displayed FPS or larger admitted bounds.

## Review and validation

Core/UI review passed with notes, followed by visual review and corrections.
Astra identified that draggable nodes would invalidate coordinate-based Fit;
the scale view now explicitly disables node dragging while keeping map panning.
Its scoped correction passed. Core maintainability refinements renamed band
spacing, shared barycenter scoring and clarified adjacency types; the
before/after position-and-anchor digest stayed identical. Final ordinary suite
passed 283 Python tests and 101 Node tests, plus architecture, synthetic app,
foundation and whitespace validators. The Python suite includes offline
maintainer-local unit tests, not a runner or qualification attempt. Final
artifact bytes were regenerated from current source and matched the recorded
hash; semantic digest and browser-report cardinality/status/checks were verified.
The raw local browser report SHA-256 is
`f87d96914770257c50c8142db7193bd4d5f20da9c63d56462d2f33f18cf48e95`.
After the scoped code, visual and documentation corrections, Astra Medium
document closure returned PASS. The primary activity performed executions and
browser checks; the reviewer inspected code, screenshots and record consistency.
No files were pushed or released by this continuation.
