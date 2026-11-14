# November M1 — community layout evidence

Local synthetic candidate, 2026-11-14, continuing commit `47d16fc`.
This records fixture version 1 and its original checks. The later
[language/theme continuation](2026-11-14-november-m1-language-theme.md) records
version 2 and supersedes the pending language/theme statement below.
The [community design](../superpowers/specs/2026-11-14-november-m1-communities.md)
replaces that first increment's grid. No MA, producer or real graph was run.

## Result

The source fixture remains 1,200 pages and 2,376 references. Its Atlas retains
all 1,080 non-journal pages and all 2,112 references. The two-stage heuristic
produced 24 communities of 45 pages, with 24 cross-community references. This
count was observed, not supplied to the algorithm. Group identities, hubs,
colors and radial positions are derived from the journal-excluded topology;
titles and generator group prefixes are not grouping inputs.

Independently computed modularity was 0.946839, versus 0.761163 for a diagnostic
partition into the previous grid's 40-page rows. Cross-partition references were
24 versus 420. This compares grouping cohesion, not geometric line crossings or
semantic accuracy. The first one-level attempt failed the gate (250 groups,
modularity 0.64699); changing traversal and a diagnostic higher pass cap did not
resolve it. The final cap is 12 passes plus finite adjacent-group coarsening,
approved by Astra Medium. The failing gate was retained rather than weakened.

## Local measurement

Final bounded Python run: Darwin arm64, Python 3.13.15. Generation 0.00346 s;
community analysis/layout 0.02339 s; mapping including another layout 0.02445 s.
Whole-process peak RSS was 25,362,432 bytes; serialized browser data 460,657
bytes. These are machine/fixture observations. Browser frame rate, instrumented
first-usable time and 5k/20k capacity remain unmeasured.

## Interaction and verification

Actual 1,280-pixel desktop browser checks showed 24 readable screen-sized group
markers. The text legend identified hub titles and group sizes; selecting a hub
showed its community in the inspector. A path between two group hubs remained
one link when link strokes were hidden, after spacing changes and Back/Forward.
Reset appearance preserved selection, endpoints and history. A 40-by-10-pixel
pan moved a marker by exactly that amount; fitting restored the overview.
No console warning or error was observed. This is bounded functional evidence,
not an accessibility or frame-rate qualification.

Final ordinary checks: 279 Python tests, 67 Node tests, architecture, synthetic
application boundary, foundation validator and whitespace checks passed. Core
cases cover empty/all-journal graphs, isolates, clique bridges, reciprocal and
self-loop conventions, partition validation, permutation-stable positions and
metadata, and nondecreasing coarsening modularity. UI cases cover stale camera
invalidation, hidden-link paths, programmatic zoom labels and appearance reset.
A generic mutation guard initially rejected internal set removal calls; using
equivalent set-discard operations resolved that without weakening the guard.
Astra Medium's code/overlay exit reviews passed with the documented mock pan
limitation; the actual-browser pan observation above supplements it.

## ForceAtlas and remaining scope

Parser LENS and official renderer documentation informed the settings and solver
evaluation; no Parser code was copied. ForceAtlas2-inspired runtime relaxation
remains deferred until its opt-in cancellation/navigation lifecycle is verified.
The current default is static and requires no new dependency. Settings are
session-only; old camera captures are invalidated when group spacing changes.
November M1 remains open for its other acceptance criteria, including IT/EN,
light/dark presentation and instrumented browser performance. This candidate
has not been pushed, merged, tagged or released.
