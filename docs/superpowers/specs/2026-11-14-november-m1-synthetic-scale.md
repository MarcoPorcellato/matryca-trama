# November M1 synthetic scale design

Status: owner-authorized implementation; Astra Medium entry review PASS.
This is the November milestone, not historical Product-M1 or Producer-M1.

The [community continuation](2026-11-14-november-m1-communities.md) supersedes
the first increment's grid layout and adds appearance settings. The source,
scope and identity boundaries below remain in force.

The default 24-node demo remains available. An explicit `--scenario scale`
build renders a fixed, versioned, deterministic 1,200-page fictional fixture.
That total includes journal and missing/materialized page markers. Counts for
the complete fixture and derived Atlas are separate; missing markers represent
only fictional input, never inferred Plumber semantics.

Pure immutable values, validation and deterministic layout live in the existing
`trama_core.exploration` module. They validate unique opaque IDs, endpoints,
finite positions and finite collection bounds. They do not change source/client
admission limits. `apps/synthetic_demo/scale_scenario.py` generates fictional
inputs and maps the pure result into the browser view. Labels may be absent:
fallbacks identify the opaque ID without inventing content or personal/work
membership. No Parser, Plumber, source selection or external transport.

Journals are excluded before Atlas layout. Atlas paths and Focus use the full
derived Atlas graph, never a paginated list subset; excluded journals cannot
bridge paths. The source fixture remains complete. A bounded accessible list
exposes all Atlas nodes by paging/search and reveals restored selection.
Large-view labels are reduced, while selected/path labels remain available.
Existing semantic history, camera/scroll, selection and endpoint behavior stay.

Use existing standard-library Python and pinned vis-network UMD only. No new
package, dependency, bundler or renderer. Architecture policy and its validator
must admit only the precise new app/core module edges, with negative tests.

Measure fixture generation, mapping/layout duration and process peak RSS
separately from browser observations. Browser usable-view timing includes its
measurement method and limitations. No 5k/20k stress run, frame-rate or real-vault
support claim follows. Validate ordinary tests and one actual browser task at
the measured size, then obtain Astra Medium exit review. No MA or real graphs.
