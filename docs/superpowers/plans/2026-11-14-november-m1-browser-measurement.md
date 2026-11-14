# November M1 Browser Measurement Implementation Plan

**Goal:** Measure the local synthetic Atlas's startup proxy and controlled
camera rendering cadence, while increasing structural variation in its data.

**Architecture:** A fixed repository-owned browser module observes the existing
renderer and runs one explicitly requested, bounded camera workload. App
composition owns translated controls, presentation preservation and context.
Fixture generation changes independently; pure core analysis stays unchanged.

**Tech stack:** Existing Python standard library, browser Performance/RAF APIs
and pinned vis-network 9.1.2. No new dependency, source transport or toolchain.

**Authority:** Owner request 2026-11-14; Astra Medium entry PASS_WITH_NOTES.
This continues the admitted synthetic scale and language/theme designs. Beads
`matryca-trama-l5a.33.4` owns execution; this document fixes interfaces, not a
parallel backlog. No MA, producer, real graph, install or publication.

## Measurement contract

- Startup is navigation-relative `performance.now()` at the RAF following the
  first fitted draw after UI initialization. Bind before initial fit and exclude
  the constructor/pre-fit draw. It is a usable-view proxy, not GPU/display-ready
  timing; Python generation and serving happen outside it.
- Startup in a hidden document or without the required APIs/renderer is
  unavailable. Do not replace missing evidence with zero.
- Explicit **Run 3-second check** opt-in moves only the camera with a fixed
  small pan/zoom recipe. Reduced-motion preference disables this workload.
- Report RAF interval p50, p95 and maximum using nearest rank
  `ceil(percentile * count) - 1`, RAF scheduling cadence and separate
  `afterDrawing` event cadence. These are not displayed FPS or GPU completion.
- Report actual elapsed duration, sample counts, fixture version/counts,
  visible counts, viewport/DPR/visibility, theme/language and map settings.
  Filtered/focused runs describe their actual view; never reset user state to
  fabricate a full-Atlas observation.
- One active run, 3,000 ms target and 5,000 ms cooperative watchdog. Hidden,
  pagehide, resize/DPR change and genuine input interrupt the run. A blocked
  main thread also blocks the watchdog; report overrun rather than certification.
- Capture camera and freeze history capture; preserve scroll by not changing
  it. Cancel callbacks/listeners before camera restoration, restore on every
  terminal path and then unfreeze. Input
  cancellation precedes ordinary input handlers, preserving newer user intent.
  Provide a keyboard-accessible Stop control and translated terminal states.
- Record viewport intersection of the canvas separately from browser and graph
  dimensions. This fraction does not account for the diagnostic overlay or prove
  unobstructed visible pixels.
- No storage, downloads, outbound requests or arbitrary source selection.

## Implementation and checks

1. **Terra low — measurement module.** Create `web/performance.js` and
   `tests/demo/test_performance.cjs`. Export injected `createPerformance` with
   renderer binding, UI-ready mark, start and cancel. First write failing
   deterministic tests for startup ordering, completion, missing APIs/samples,
   exceptions, hidden/input/resize/pagehide cancellation, stale callbacks and
   repeated-run cleanup. Implement bounded lifecycle and camera restoration.
2. **Luna Max — fixture v3.** Own `scale_scenario.py` and its existing tests.
   Preserve 1,200 pages, 120 journals, 120 missing ordinary pages and at most
   3,600 references. Increase degree/density/bridge variation and connected
   multi-community structure alongside isolated/tiny components. IDs remain
   independent of generator membership. Keep analysis and its quality gate.
3. **Luna Max — app composition.** Own app/HTML/catalog/CSS and UI doubles/tests.
   Bind the observer before initial fit, mark readiness after UI and fitting,
   add translated diagnostic details and text-only results, preserve navigation
   and presentation on success/abort, wire tests into the existing Node entry.
4. **Primary — integration and observations.** Add the one fixed CSP-hashed
   asset and narrow policy projections. Run ordinary tests/validators, Python
   fixture measurement and actual visible-browser checks. Record three startup
   observations and three completed motion samples on the same exact artifact,
   retaining interrupted samples separately. Save screenshot and local raw
   measurement evidence; document context and all limitations.
5. **Astra Medium — exit review.** Review the exact integrated implementation,
   tests and evidence; correct findings before a local commit. Update README,
   roadmap/status and local Beads. No release or source admission follows.

## Primary technical references

- [MDN requestAnimationFrame](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame)
  describes repaint scheduling and background suspension.
- [MDN performance.now](https://developer.mozilla.org/en-US/docs/Web/API/Performance/now)
  describes monotonic timing relative to time origin.
- [vis-network methods and events](https://visjs.github.io/vis-network/docs/network/)
  documents camera methods and the renderer's `afterDrawing` event.

These explain instrumentation semantics; measured performance must come from
the actual local artifact. No cross-machine or real-vault result is implied.
