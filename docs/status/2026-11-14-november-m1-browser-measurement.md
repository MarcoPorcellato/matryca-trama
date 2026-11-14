# November M1 — browser measurement and fixture v3

Local synthetic continuation of `9636b83`, 2026-11-14. The owner requested
browser startup/responsiveness measurements and increased data variation.
Astra Medium entry returned PASS_WITH_NOTES for the
[protocol](../superpowers/plans/2026-11-14-november-m1-browser-measurement.md).
No MA, producer, real graph, new dependency or publication belongs to this work.

## Structural variation

Fixture `m1-scale-v3`, seed 20261115, contains 1,200 source pages and 2,463
references. Excluding 120 journal pages leaves all 1,080 ordinary pages and
2,343 references, including 120 non-materialized ordinary pages. The simple
undirected projection has 2,307 nonloop edges and density 0.0039594. The original
references retain 24 reciprocal additions and 12 self-loops; analysis collapses
reciprocal pairs and ignores loops for grouping as before.

One connected 1,000-page backbone joins unequal dense regions through short
and long corridors and shortcuts. Thirty disconnected pairs and twenty
isolates supply contrasting sparse cases. Nearest-rank simple-degree quantiles
are p50=4, p90=6, p95=6, p99=7, maximum 107. Identities are assigned independently
of the generator blocks; neither membership nor title semantics enters core.

Unchanged analysis detected 71 communities: twenty singletons, thirty pairs,
then sizes 9, 10, 10, 10, 13, 30, 37, 41, 44, 46, 46, 47, 58, 58, 62, 65, 70,
72, 76, 88 and 108. There are 40 cross-community references. Independently
computed modularity was 0.9080865, versus -0.0051003 for the arbitrary
40-page-row diagnostic. This is not semantic accuracy. Tests retain the core
quality gate and do not pin the observed group count. Radial placement remains
unchanged; greater data variation does not turn it into force-directed layout.

Version-2 observations remain in their
[historical record](2026-11-14-november-m1-language-theme.md).

A direct diagnostic regenerated the previously reviewed v2 fixture and v3:

| Simple-topology observation | v2 | v3 |
|---|---:|---:|
| Largest connected component | 287 pages | 1,000 pages |
| Connected components | 24 | 51 |
| Nonloop undirected edges | 1,918 | 2,307 |
| Maximum degree | 72 | 107 |
| Nearest-rank p95 degree | 4 | 6 |

Connected components and estimated communities are different quantities. V3
adds a much larger connected exploration space while retaining explicit sparse
cases; the higher component count comes from its isolates and pairs.

## Python observation

Darwin arm64, Python 3.13.15: generation 0.00357 s; analysis/layout 0.03403 s;
mapping including another layout 0.03479 s; whole-process peak RSS 25,083,904
bytes; serialized browser data 468,647 bytes. These are local fixture/process
observations, separate from browser timing and memory.

## Browser evidence

Final generated artifact SHA-256:
`1bcd042567bc0770a31f99026bd4478f2b600d0a6235868fcec29750f4cfe48b`.
Three navigation observations and three completed motion checks used that
exact artifact in the visible Codex in-app browser. Browser viewport was
1,280 × 900 CSS pixels, DPR 1; graph viewport was 692 × 548. The full Atlas was
drawn, without search, selection, Focus or path; dark system theme, English,
balanced spacing, hub labels and all links at opacity 0.6. The canvas's viewport
intersection fraction was 1; the open diagnostic panel still overlays part of
the canvas, so this is not an unobstructed-pixel measurement.

| Sample | Startup proxy ms | Motion ms | RAF cadence Hz | Draw events/s | RAF p95 ms | Worst interval ms |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 244.5 | 3005.0 | 119.88 | 119.80 | 9.2 | 12.6 |
| 2 | 150.2 | 3004.0 | 119.87 | 119.84 | 9.0 | 12.9 |
| 3 | 178.3 | 3004.7 | 119.90 | 119.81 | 9.1 | 12.5 |

Each motion check had 361 RAF callbacks, 360 renderer callbacks and a median
RAF interval of 8.3 ms. Startup median was 178.3 ms. Startup is a
navigation-relative post-fit draw/next-RAF proxy, including inline application
initialization; it excludes Python generation and is not display/GPU readiness.
Navigation observations share a browser process and do not represent cold OS
or browser startup. These three short checks do not qualify sustained frame
rate, battery behavior, browser memory, GPU completion, another machine, larger
graphs or real graphs. Displayed FPS and the 50-fps target remain unverified.

## Findings and interaction checks

The initial probe redundantly forced a redraw after camera movement had already
scheduled one. That artifact (`1fc13281…`) reported 118.57 RAF Hz and 237.00 draw
events/s. The pinned renderer source confirmed its camera method schedules a
redraw. Removing only the per-motion forced redraw avoided that artificial
workload; startup's explicit post-fit redraw remains. The initial sample is
preserved separately and is not part of the final table.

A subsequent real-browser Stop check restored the selected one-link route,
history and all 71 marker positions but exposed generic `interaction` feedback
instead of `stopped`. Native listener microtask checkpoints let cancellation
finish before the later intent listener ran. Registering intent first fixed
this; a failing regression reproduces the old ordering, then passes after the
fix. Earlier artifact observations (`6571dff6…`) remain separate from the final
artifact above.

On the final artifact, Stop reports `stopped` and restores the selected route,
history and marker positions exactly. A separate search interruption preserves
the newer search rather than rewinding it. Changing to Italian/light leaves
the historical report context byte-for-byte unchanged. Both interruptions are
recorded separately from the three completed baseline samples. No console
warning or error was observed. The temporary viewport override was reset.

Raw browser reports, superseded observations and an Atlas screenshot are kept
as local restart evidence outside tracked source. No screenshot or measurement
contains a real graph.

## Verification and remaining gates

The fixture/build/core focused gate passed 8 tests after a valid version-2 RED.
The measurement module passed 15 deterministic lifecycle tests, including
interruption, exception, stale callbacks, late watchdog execution and cleanup.
The integrated code review returned Astra Medium PASS_WITH_NOTES, requiring
accurate final evidence and preservation-by-nonmutation wording for scroll.
Final ordinary checks passed 280 Python tests and 96 Node tests, plus
architecture, synthetic application, foundation and whitespace validators.
The Python count includes offline maintainer-local unit tests, not a runner or
qualification attempt. Fixed script-count/hash tests were rerun after final
browser-driven code changes. Motion preservation uses tracker-owned camera
restoration and scroll nonmutation, rather than an explicit scroll restore.
After those documentation corrections, Astra Medium final closure returned
PASS. The reviewer inspected code/tests and document consistency; the primary
activity performed the executions and actual-browser checks.
Broader November M1 capacity, device/accessibility and real-source admission
remain separate. No files were pushed or released by this continuation.
