# November M1 Link-Based Layout Implementation Plan

**Goal:** Replace the synthetic Atlas's circular default with deterministic
positions derived from links, preserving data and navigation.

**Authority:** Owner request 2026-11-14; Astra Medium entry PASS_WITH_NOTES.
Beads `matryca-trama-l5a.33.5` owns execution. This remains synthetic-only:
no MA, producer, real graph, dependency, installation or publication.

**Architecture:** Keep layout in the existing pure `trama_core.exploration`
module. The browser still renders fixed coordinates with physics disabled.
The fixture, grouping algorithm, identities, partition, references and hub
selection remain unchanged. A hub is the community anchor, not its geometric
centroid. Layer direction is a drawing convention, not a semantic hierarchy.
The mapper marks geometry as `m1-link-layers-v1`, separately from fixture
`m1-scale-v3`; browser/Python measurements retain both version identifiers.

## Decision and alternatives

Use deterministic breadth-first layers on the community quotient graph and
within communities. This directly changes the initial overview and requires
no asynchronous layout lifecycle. ForceAtlas2 was evaluated from its original
paper, official vis-network documentation and the exact pinned implementation;
the existing `forceAtlas2Based` solver remains deferred, with no inactive UI.

The renderer solver adapts ForceAtlas2 equations rather than implementing
Gephi's exact algorithm. Its stabilization is asynchronous: stopping can leave
a queued batch/finalizer; `stabilized` alone does not identify successful
completion, and the finalizer may attempt to restart simulation. Any later
opt-in experiment must prove a terminal idle barrier, disabled physics,
generation tokens, Stop/reset/navigation handling and cleanup on the exact
pinned asset. Existing limits remain 100 iterations in batches of at most 10
and a five-second cooperative watchdog. No Python all-pairs force simulation,
new library, automatic physics or limit relaxation is introduced here.

## Geometry contract

- Construct weighted quotient adjacency from simple Atlas cross-community
  links. Root each component by highest weighted degree with opaque-ID ties.
- Use deterministic BFS layers, with at most two adjacent-link barycenter
  ordering sweeps. Internal community traversal begins at the existing hub;
  handle disconnected internal fragments explicitly.
- Place variable-sized group boxes in depth bands with width-aware columns
  and height-aware peer stacks. Fold excessively long/wide bands to keep
  chains and stars bounded. Pack disconnected component boxes in rows using
  their actual dimensions. Do not replace connected geometry with a generic
  global grid or radial fallback.
- Reserve 1.25-inflated asymmetric group extents plus a gap before placement,
  so anchor factors 0.8, 1 and 1.25 keep actual group boxes separated.
- Normalize uniformly only as needed; quantize and validate unique integer
  coordinates within ±3,360. Never drop nodes or silently repair topology.
  Browser spread remains within the existing ±4,200 envelope.
- Shape and anchor-relative offsets remain unchanged by browser spacing.
  Invalidate history camera snapshots and fit only when projected coordinates
  actually change; preserve semantic history and scroll otherwise.
- The scale view fixes node positions and keeps canvas panning enabled. Fit
  derives its camera from current projected node coordinates and glyph radii
  with 48 CSS pixels of viewport padding; it does not depend on cached renderer
  shape bounds. The legacy small demo retains renderer Fit and node dragging.

## Execution and verification

1. **Luna Max:** own `exploration.py` and core tests. Start with failing
   nonradial/shape tests; implement bounded layers and packing without changing
   community detection. Test permutation determinism, empty/singleton, chains,
   stars, cycles, bridged dense groups, disconnected fragments and 1,200 pages.
2. **Terra low:** own browser spacing/history adaptation and scale UI tests.
   Test unchanged-coordinate no-ops, real-change camera invalidation, irregular
   shape translation, marker anchors and deterministic appearance reset.
3. **Primary:** replace radial circumradius assumptions in mapper tests with
   actual bounding-box separation at all three spacing factors. Compare a
   canonical semantic digest before/after; all pages, references and community
   metadata excluding coordinates must match. Update README/policy projections.
4. Verify ordinary suites and validators; inspect the actual v3 overview,
   hubs, corridors and disconnected pieces. Exercise paths, settings, history,
   language/theme and reset. Use existing browser diagnostics to observe startup
   and camera cadence on the new layout; preserve earlier version-bound evidence.
5. Obtain Astra Medium exit review, correct reproducible findings, save a
   local commit and evidence, update Beads. No release or source admission follows.

## Sources

- [Original ForceAtlas2 paper](https://doi.org/10.1371/journal.pone.0098679).
- [Official renderer physics documentation](https://visjs.github.io/vis-network/docs/network/physics.html).
- [Official methods and events](https://visjs.github.io/vis-network/docs/network/).
- Pinned local renderer SHA-256:
  `3729be2f3994c83229106c3d34fb8de807572cf6f282c23e2b34ecf4e84ce863`.

These sources inform the choice; they do not qualify Trama's runtime or establish
performance on real graphs. Visual acceptance is required in addition to finite
coordinates and passing structural tests.
