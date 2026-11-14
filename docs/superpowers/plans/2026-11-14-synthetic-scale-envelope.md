# November M1: 5k/20k synthetic scale protocol

**Status:** proposed execution envelope, reviewed for planning by Astra Medium.
**Scope:** plan and limits before tests. No 5k/20k fixture, probe or browser
load has been run. Execution requires owner approval of this envelope.
**Baseline:** local `9096bcab52bb7b998fc652720b631b9f9bb3166f`.
**Execution owner:** Matryca Trama-001; local Beads `matryca-trama-l5a.33.6`.

Final Astra Medium document review: **PASS_WITH_NOTES**. The telemetry deadline
refinement below incorporates its remaining note. This is planning review,
not approval to execute an attempt.

## What the sizes mean

Sizes count **total source pages**, including journals. Atlas pages exclude
journals, without deleting them from the source fixture. Missing ordinary
pages remain present. The larger figures below are proposed fixture targets,
not observations or support limits.

| Profile | Source pages | Journal pages | Missing ordinary pages | Atlas pages | Maximum raw directed references |
|---|---:|---:|---:|---:|---:|
| Standard, unchanged | 1,200 | 120 | 120 | 1,080 | 3,600 |
| Experimental 5k | 5,000 | 500 | 500 | 4,500 | 15,000 |
| Experimental 20k | 20,000 | 2,000 | 2,000 | 18,000 | 60,000 |

If the intended target becomes 5k/20k **displayed Atlas pages**, these source
budgets must be revised explicitly; the journal-excluded totals must never be
advertised as 5k/20k displayed pages.

Keep fixture v3 frozen. New fixtures need their own versions, opaque IDs and
fixed seeds. Preserve approximately the existing reference density of 2.05 per
source page: about 10,263/41,050 source references, with actual counts reported.
Scale the mix of unequal dense regions, hubs, corridors, reciprocal references,
self-loops, isolated pages and pairs; connect a substantial backbone. Generator
membership must not enter analysis. No new personal/work labels or descriptions.

## Architecture and source boundary

The normal 1,200/3,600 limits and every client/source contract stay unchanged.
A later implementation may introduce only closed named capacity profiles:
`STANDARD`, `EXPERIMENTAL_5K`, `EXPERIMENTAL_20K`. Propagate profile identity
consistently through graph, view, community reference-count validation and the
generator. Reject unknown profiles, inconsistent profiles and over-budget values.
Do not expose arbitrary caller-supplied maxima, monkeypatch constants, bypass
constructors or duplicate the schema/mapper. The normal builder still accepts
only its existing demo/scale scenarios; no public large-browser option follows.

Use the same typed core pipeline in a separate experimental worktree/branch.
Do not mix experimental capacity changes into the first preview by default.
Normal semantic and position digests, direct-constructor rejection, journal
exclusion, complete topology and coordinate uniqueness remain regression gates.
Coordinates remain within ±3,360, with the existing spacing envelope ±4,200.
A collision or inability to fit is a legitimate failed experiment, not grounds
to widen bounds, omit pages or substitute per-chunk results for a full graph.
Canonical architecture policy must admit the exact profile change before use.

## Resource envelope before any scale probe

These are conservative **initial stop budgets**, not predicted running times.
Run one owned Python child at a time, without browser, producer, network,
dependency installation or arbitrary filesystem input.

| Budget | 5k first attempt | 20k later attempt |
|---|---:|---:|
| CPU time, OS-enforced child limit | 10 s | 30 s |
| External monotonic wall deadline | 20 s | 45 s |
| Sampled child RSS stop threshold | 384 MiB | 768 MiB |
| stdout / stderr, each | 64 KiB | 64 KiB |
| Escaped browser-view JSON, in memory | 4 MiB | 16 MiB |
| Future HTML budget, not generated in this stage | 8 MiB | 32 MiB |

RSS is sampled nominally every 250 ms. Record observed sampling gaps and peak;
macOS sampling can overshoot and is **not a hard memory cap**. Completed child
`ru_maxrss` is a separate post-run high-water observation. Missing values stay
unknown. No platform-specific memory API is silently treated as portable RSS.
An RSS collection call has a 250-ms deadline; an observation gap exceeding
one second terminates the attempt. A host collection call has a one-second
deadline; a host observation gap exceeding 2.5 seconds terminates the attempt.
Late or missing results are failures, not reusable samples. Collection must
never block the independent wall watchdog or process cleanup; any owned
telemetry helpers also require bounded output, termination and reaping.

Fresh host start gates: at least 25% available memory, 4 GiB reclaimable
uncompressed memory, 5 GiB free disk, and an admitting valid resource sample.
The read-only planning observation had 36% available and about 6.53 GiB
reclaimable on a 36-GiB Mac, with about 30.42 GiB free disk. That sample is not
a reservation and must not be reused as a future start decision.

During a run, sample host state nominally every second. Unknown, malformed,
contradictory or denied telemetry stops the child. Available memory below 20%
or reclaimable memory below 3 GiB stops immediately. Two consecutive samples
below the conservative 25%/4-GiB margins also stop. Stop if free disk falls below
4 GiB. Never free memory by killing user processes or manipulating swap.

## Supervisor contract

Create a new owned child session/process group with a shell-free, reviewed
fixed argv. Install the CPU limit before workload imports. Keep the wall
watchdog in the parent, outside the child interpreter. Drain output into bounded
buffers; overflow is terminal, not an invitation to increase the cap.

On deadline, resource denial, output overflow or error: terminate only the owned
group, allow at most one second for TERM, then KILL if needed and reap within
two further seconds. Record actual reaction/cleanup times and prove the child
is gone. A deadline is not a claim of zero scheduler latency. Opaque cleanup is
inconclusive and blocks the next stage. Preserve partial evidence; do not retry.

Before a real scale attempt, verify normal completion, timeout, CPU exhaustion,
output overflow, missing RSS, invalid host telemetry, exception and reap paths
with tiny synthetic supervisor fixtures. These are supervisor tests, not scale
attempts. Do not use CCP heavy commands for ordinary public-repository checks;
read-only resource inspection remains distinct from benchmark execution.
Include deliberately stalled telemetry in these tests and prove the wall
watchdog still fires and cleanup finishes within its stated envelope.

Freeze an attempt manifest with source commit/tree and relevant file digests,
runtime, named profile, fixture/layout versions, budgets, argv, owned output
location and maximum attempt count. Keep raw evidence local; publish only
sanitized aggregates, never local paths, environment values or private logs.

## Stages and stop rules

1. **Approve plan, then implement.** One worker owns profiles/generator; another
   owns the supervisor. Astra reviews the exact implementation. Ordinary checks
   must prove default behavior unchanged; large cases do not enter automatic CI.
2. **One 5k Python-only attempt.** Record generation, grouping/layout and mapping
   separately, CPU/wall time, sampled/terminal memory, counts, digests, JSON size,
   communities and failure/cleanup status. Do not open a browser artifact.
3. **Review 5k evidence.** Timeout, error, limit hit, telemetry gap or opaque
   cleanup ends this attempt envelope. No retry or 20k escalation. A completed
   sample still requires growth analysis and fresh Astra review.
4. **Separate explicit 20k GO.** Current code is not globally linear: coarsening
   can rescan/sort quotient edges per merge, and reference counting currently
   scans references per community in both construction and validation. Assess
   these costs before 20k; a one-pass counting change or bounded coarsening may
   need its own measured, regression-preserving implementation. Do not assume
   four times the pages means four times the work.
5. **Browser experiments remain held.** Prove isolated target ownership,
   independently effective external abort and attributable resource measurement
   before either large browser load. Shared in-app tabs and a JavaScript timer
   are insufficient. Endpoint selects currently create about twice the node
   count in options, so 20k source pages could approach 36k options after journal
   exclusion. Repeated full-node updates are another unmeasured bottleneck.

One feasibility sample per approved stage is enough initially. Three warm
repetitions, alternate graph families, optimization attempts and larger browser
tests need a separately reviewed envelope. Every failure remains visible.

## Release relationship

Neither profile becomes a support claim through passing a Python probe. Browser
usability, displayed FPS, device/accessibility coverage and real-source admission
remain separate. A first public fictional preview can retain the standard 1.2k
fixture while this experiment proceeds independently. See the
[first public preview proposal](2026-11-14-first-public-preview.md).
