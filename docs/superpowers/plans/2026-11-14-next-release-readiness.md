# Next release readiness and implementation plan

Date: 2026-11-14. Status: proposed delivery sequence; not a release or source admission.

Later planning follow-ups define the [5k/20k experimental envelope](2026-11-14-synthetic-scale-envelope.md)
and [first public synthetic preview](2026-11-14-first-public-preview.md). These
preserve the historical evidence below; no large test or publication is implied.

## Terminology and planning authority

Here **November M1** names the realistic-scale synthetic milestone in the
owner-approved 2026-11-07 local direction plan, tracked by local Trama Beads
`matryca-trama-l5a.33`. It is distinct from historical **Product-M1**
(epistemic Blocks 2–3) and **Producer-M1** qualification. This public proposal
summarizes that direction; it does not turn the local plan into an accepted
architecture decision. The 1.2k/5k/20k sizes and Atlas view below are proposed
targets, not existing source profiles or product capabilities. Completing the
synthetic vertical does not complete historical Product-M1.

## Outcome and recommendation

Prepare one coherent development candidate that reconciles published source,
unreleased fixes and user/agent guidance. Then prioritize the November M1
realistic-scale synthetic vertical, rather than further cosmetic work on the
24-node fixture. Neither candidate is a supported application for real Logseq
graphs. Do not assign a public version or create a tag until the distribution
scope, exact bytes and owner publication decision are explicit.

Three options were considered: tag current main immediately; consolidate known
fixes and documentation first; or implement the full real-vault product now.
Consolidation is recommended. Current main omits a verified accessibility fix
and contains dated status summaries; a real-vault product still requires
separately admitted Plumber artifacts and the owner's real-graph gate.

## Verified baseline and carry-forward

Public main observed on this date is
`b2a58311abb0f9c38b25f111a3d35e39adb8bbbd`. Ordinary Foundation and Python
contracts checks passed. The demo already includes search/filtering, visible
neighbors, Focus, shortest paths, selected endpoints and bounded Back/Forward
with camera/scroll restoration. Hand-authored labels, spaces and positions
belong to this fictional presentation, not a source contract.

The previously reviewed Credits accessible-name correction from
`ca35c9f051f7f1f1bff39caebbe5b36c79f4c91d` is carried into the local candidate.
Its regression test failed before the fix and passed afterward. Remaining
keyboard/responsive coverage is known debt; one visible focus-transfer case
does not establish either a full audit or a reproduced offscreen defect.

The PR #47 test-pin correction is retained separately on local branch
`fix/pr47-setup-uv-contract-20261107-rebound` at
`1ea24618c993badf7614d52942e650b7bb1c69ce`. Its 68 contract tests passed in
the prior bounded assessment. Reverify its live PR parent before use. A
maintainer push may trigger the existing producer-qualification workflow:
do not push it, dispatch or retry qualification under this assessment.

The restricted producer admission still binds original Plumber `2.1.0a3`,
Parser `1.9.0`, the exact closure/runtime and an authenticated synthetic fixture.
New upstream versions, source research and ordinary CI do not change that tuple.

The live audit found no Trama GitHub Releases. PR #47 is still open at
`21d5d5072c6438a68a8938854373271f04ae5ecd`: Foundation and Dependency Review
pass, Python contracts fail, and qualification jobs are skipped. The local
test correction is not a green remote PR. [Plumber #654](https://github.com/MarcoPorcellato/matryca-plumber/issues/654)
remains open; Plumber’s latest published release is still
[v2.1.0-alpha.3](https://github.com/MarcoPorcellato/matryca-plumber/releases/tag/v2.1.0-alpha.3).
Its finite limits and absent title profile do not cover the intended real-vault
product. No new scale measurement was executed for this assessment.

## Delivery sequence

### 1. Consolidate and verify the development candidate

- Retain the Credits fix and regression test; do not add unrelated UI polish.
- Update README, contributor/agent guidance, changelog, roadmap, delivery
  status and claim ledger. Label historical observations and local candidates.
- Verify demo Node/Python suites, contracts, architecture/demo/foundation
  validators and whitespace. Record environment denials as inconclusive, then
  repeat only the affected ordinary probe with appropriate permission.
- Review the coherent candidate with Astra Medium. Hosted checks remain a
  later exact-head gate; local success does not imply publication readiness.

Exit: one reviewed local candidate, accurate entry documentation and explicit
remaining gates. Beads owns execution status; this document defines acceptance,
not a second task database.

### 2. Deliver the smallest useful November M1 scale vertical

Use a separately reviewed internal view model and mapper that never copies or
claims Plumber wire semantics. A versioned deterministic fictional generator
should exercise page identities, missing/materialized pages, journal markers
and graph distributions. Proposed owner fields remain optional design inputs,
not accepted schema. Do not infer identities from labels.

First implement one representative approximately 1.2k-page fixture and measure
layout time, first usable view, memory and interaction behavior. Add 5k/20k
stress fixtures only within an explicit resource envelope; these sizes and
50 fps are targets, not support claims. Keep layout and graph algorithms below
application composition when reusable, admitting new modules/dependencies through
the canonical architecture policy. Retain vis-network until evidence justifies
a separately reviewed renderer ADR. No Node toolchain or new vendored asset.

Preserve Focus, path and navigation semantics on the new view model. Make
missing annotations explicit; do not require invented work/personal categories
or descriptions to render a graph. Journal exclusion from the Atlas affects
that view, not source completeness or silent deletion of graph data.

Exit: a reproducible synthetic benchmark and one demonstrable exploration task
at the measured size; report actual limits. No real-graph or performance-support
claim follows. Have Astra review this milestone, rather than each cosmetic edit.

### 3. Keep source integration and publication as separate gates

Plumber owns scale qualification and page/title artifacts. Trama may draft
consumer wishes but must not publish D6 to [Plumber #654](https://github.com/MarcoPorcellato/matryca-plumber/issues/654) without the owner's approval.
It may not adopt unresolved-reference/collision semantics, a new Parser closure
or arbitrary real roots by inference. Combine title and topology profiles only
after owner-defined identity/session/revision coherence and exact artifact
admission under [Trama #2](https://github.com/MarcoPorcellato/matryca-trama/issues/2), followed by the separate adapter work under [Trama #4](https://github.com/MarcoPorcellato/matryca-trama/issues/4).

Real-graph gate A must cover process authority and title traces in browser,
system temporary storage, indexing and backups. No real graph is requested or
read here. The product remains read-only; a later correction checklist must
not introduce backlinks into a vault. DB, Brain/Pro and write lanes remain
separate. PolyForm Noncommercial and contributor-rights requirements remain.

## Review and publication checklist

- [x] Candidate source and documentation reviewed together by Astra Medium (PASS).
- [x] Ordinary checks pass on the local candidate; remaining browser debt stated.
      Verified: 61 Node, 68 contract and 11 demo Python tests; architecture,
      synthetic-demo and foundation validators. No hosted candidate CI claimed.
- [ ] Safe #47 integration path established without unintended producer runs.
- [ ] Hosted PR checks and protections reverified if publication is authorized.
- [ ] Distribution contents, license notices, checksums, version and rollback
      defined before any proposed tag or GitHub Release.

Current request authorizes study, bounded corrections and documentation work.
It does not publish a release, alter admission, clean disk or launch MA.
