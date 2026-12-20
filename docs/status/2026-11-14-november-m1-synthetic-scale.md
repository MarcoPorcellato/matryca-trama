# November M1 — bounded synthetic vertical

Local candidate, 2026-11-14. No producer, MA, real graph or external source was
executed. This records the smallest useful scale vertical, not completion of
the entire November M1 roadmap or a released application.

This is the historical first grid increment. The [community continuation](2026-11-14-november-m1-communities.md)
supersedes its layout and adds appearance settings; the measurements below
remain observations of that earlier grid candidate.

## Implemented scope

Version `m1-scale-v1`, seed `20261114`: 1,200 source pages and 2,376 references,
including 120 fictional journals and 120 unmaterialized-page placeholders.
The source fixture is retained. Its induced Atlas excludes journals before
layout, giving 1,080 pages and 2,112 references. Titles are fictional sidecar
annotations; absent titles fall back to explicit opaque IDs. No descriptions
or work/personal membership are fabricated.

The pure immutable model is separate from source/client profiles. Layout is a
deterministic grid, not community detection or a semantic grouping algorithm.
The existing renderer uses fixed computed positions and reduced labels. The
node list has 100-row paging; native endpoint selectors still enumerate the
whole visible Atlas. No virtualization claim is made for those selectors.

## Measurements

One bounded Python-only run on Darwin arm64, Python 3.13.15:

| Observation | Value |
|---|---:|
| Fixture generation | 0.00374 s |
| Atlas layout | 0.000969 s |
| Mapping, including its own layout | 0.00233 s |
| Whole-process peak RSS | 23,494,656 bytes |
| Browser JSON serialization | 346,406 bytes |

Memory includes Python imports, fixture and mapping; this is not browser memory.
Timing is an observation of this fixture and machine, without a portability or
capacity promise. Run `python -m scripts.benchmark_synthetic_scale` in the existing
workspace environment to repeat the Python measurement. No instrumented browser
first-usable time or frame rate is established, and no 5k/20k stress run occurred.

## Browser and test evidence

At an observed 1,280-pixel desktop viewport, actual keyboard actions advanced
the list to rows 101–200, selected a Unicode-titled page, focused its four-node
neighborhood, returned to the full Atlas, and found a four-link path to a page
outside that list page. Back/Forward restored the route. The list contained
100 buttons; no horizontal page overflow or console warning/error was observed.
This is a bounded functional check, not a complete accessibility/device audit.

Ordinary Python groups passed: architecture 43, contracts 68, core 47, client 30,
containment 21, maintainer-local offline units 24, demo 20, synthetic integration
7, foundation-validator 11 (271 total after final review corrections).
The existing hosted Node command includes scale tests (64 passing). Local
architecture, synthetic-app boundary and foundation validators passed. A
localhost-denied test attempt was inconclusive; its permitted rerun passed.
Astra Medium exit review: PASS_WITH_NOTES after the direct-constructor
validation correction; the final checks above passed. Local Beads records
the implementation and remaining milestone work.

## Remaining roadmap work

Community/group presentation, topology-aware layout choices, light/dark and
IT/EN presentation, instrumented browser performance, larger resource-bounded
fixtures and broader keyboard/device coverage remain separate work. This
vertical does not complete historical Product-M1/Producer-M1, admit page/title
artifacts or remove real-vault gates. Keep November M1 open in Beads until its
remaining acceptance criteria are explicitly satisfied or revised.
