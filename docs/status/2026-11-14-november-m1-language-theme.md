# November M1 — language, theme and fixture version 2

Local synthetic continuation of `9cf9243`, 2026-11-14. The owner authorized
English/Italian interface text, light/dark themes and less symmetric synthetic
data. Astra Medium entry review returned PASS_WITH_NOTES. No MA, producer,
real graph, dependency installation or publication belongs to this work.
The [design](../superpowers/specs/2026-11-14-november-m1-language-theme.md)
defines the unchanged source and navigation boundaries.

This is the version-2 record. The later
[browser measurement continuation](2026-11-14-november-m1-browser-measurement.md)
records fixture v3 and browser observations separately, without replacing the
measurements below.

## Data versus algorithm

Version 1 repeated 24 equal-sized source groups and their cycle/hub structure.
This produced 24 equal 45-page detected Atlas groups. Separately, the static
layout places community centers and their members on concentric rings.
Changing data can vary sizes and connections; it does not remove the layout's
radial placement rule.

Version 2 keeps seed 20261114, 1,200 source pages, 120 journal pages and 120
non-materialized ordinary pages. Its 2,038 source references become 1,918 Atlas
references after journal exclusion; all 1,080 ordinary pages remain. Planted
blocks vary in size and structure, with irregular bridges and disconnected tiny
components. IDs are assigned independently of those blocks. Analysis receives
only page markers and topology, never generator membership or title semantics.

The unchanged algorithm detected 37 groups, with sorted sizes:

```text
1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 9, 9, 9, 10, 20, 20, 21, 26,
27, 32, 32, 34, 38, 38, 38, 38, 47, 49, 55, 56, 58, 61, 67, 70, 73, 80
```

There are 19 cross-community references. Independently computed modularity is
0.942845, versus -0.008043 for the historical 40-page-row diagnostic partition.
Because version-2 opaque IDs are shuffled, this row partition is particularly
arbitrary; the comparison is not evidence of semantic accuracy or superiority
on real graphs. Previous version-1 measurements remain in their dated record.

## Measurement scope

One bounded Python-only observation on Darwin arm64/Python 3.13.15 measured
generation 0.00316 s, analysis/layout 0.03077 s, mapping including a second
layout 0.03311 s, whole-process peak RSS 24,625,152 bytes and serialized browser
data 438,698 bytes. These are fixture/machine observations. Browser frame rate,
instrumented first-usable time and larger capacities remain unmeasured.

## Verification status

The ordinary integrated suite passed 280 Python tests and 75 Node tests, with
architecture, synthetic application, foundation and whitespace validators.
The Python count includes offline maintainer-local unit tests, not a diagnostic
runner or qualification attempt. Focused tests failed before implementation;
the original core grouping-quality gate remains unchanged and passes.

Actual desktop-browser checks exercised both palettes and languages. A selected
page and one-link route survived language/theme changes and Back/Forward. After
fitting the overview, all 37 screen-sized markers kept identical pixel positions
across language/theme changes. Italian accessible search text, route feedback
and Credits were checked. Keyboard Tab moved from the language selector to the
theme selector with a visible outline. At 320 and 768 pixels, document width
matched viewport width; this does not establish full accessibility conformance.
The temporary viewport override was reset. No console warning or error was seen.

The browser exposed a layout regression: the old status-dot selector also
styled the newly wrapped translated status text. Restricting it to the
accessibility-hidden dot restored normal text width; desktop recheck measured
408 pixels for the status text and 85.5 pixels for the intro. Both interface
screenshots were saved as local restart evidence, outside tracked source.

Static sampled opaque palette pairs passed text/focus contrast thresholds.
This excludes gradients, canvas-node fills and a full rendered contrast audit.
Theme tests cover OS changes in system/light/dark modes, missing preference
APIs and idempotent listeners. UI tests cover renderer absence, locale changes
with path/history/camera/scroll retained, and theme repaint invariants.

Astra Medium initially blocked exit on a stale selected-category color after
theme changes and a mismatch between fallback documentation and catalog
validation. The color now repaints before the renderer-absence return, with a
light/dark/light regression test. The contract now explicitly requires complete
catalogs, English fallback for unsupported language codes and development
errors for unknown keys. Scoped re-review returned PASS. The reviewer inspected
source and tests; executions and browser observations above are parent-owned.

November M1 remains open for its other acceptance gates; this record does not
establish a release, source admission or Logseq support. No files have been
published by this continuation.
