# First public synthetic preview proposal

Date: 2026-11-14. Status: proposal for review, not publication authority.
Owner: Matryca Trama-001. Local Beads: `matryca-trama-l5a.44`.

Astra Medium planning review: **PASS_WITH_NOTES**. Review establishes a usable
proposal, not release readiness or publication permission.

## What users would receive

Publish a downloadable, offline fictional graph explorer as a prerelease.
The proposed identifier is `v0.1.0-preview.1`; it has not been approved or
created. Keep the existing 24-page demo and standard 1,200-source-page Atlas
within their tested bounds. Experimental 5k/20k profiles are not prerequisites
or advertised capabilities of this preview.

The preview demonstrates page navigation, connections, paths, communities,
link-based layout, theme and language controls. It accepts no user vault input.
Describe it as a synthetic UI preview, not a supported Logseq application,
qualified OG/DB integration, native installer or PyPI package. Repository and
package versions are currently `0.0.0`; the workspace is not itself a product
distribution. A preview does not complete the roadmap's supported Community
release gates or admit a new source.

## Verified starting point

The live public default branch was
`b2a58311abb0f9c38b25f111a3d35e39adb8bbbd`, with green Foundation and Python
contracts checks on that exact commit. The local candidate is
`9096bcab52bb7b998fc652720b631b9f9bb3166f`; its 44 changed files relative to
public main have not received candidate-bound hosted CI. Previous local checks
are historical evidence, not a new release verification.

The repository had no tags or GitHub Releases. The only open PR was
[#47](https://github.com/MarcoPorcellato/matryca-trama/pull/47), with failing
[Python contracts](https://github.com/MarcoPorcellato/matryca-trama/actions/runs/42397757175).
It is not a prerequisite for this preview. Its producer qualification was
skipped for the Dependabot actor; a maintainer update could change that outcome.

The branch was reported protected with required `foundation`,
`python-contracts` and `dependency-review` contexts. Full protection settings
were unavailable with HTTP 403, so they remain unverified. Recheck live refs,
checks, protection details and workflow bytes before any integration decision.

## Resolve the integration trigger before opening a PR

At the selected source, the five workflow files have no tag, release or
publication trigger. A feature-branch push alone does not execute producer
qualification and does not obtain the ordinary main-only push checks.

A same-repository PR containing the full candidate changes both
`packages/core/src/trama_core/exploration.py` and
`tests/core/test_exploration.py`. These match
`plumber-og-consumer-qualification.yml` pull-request path filters. For a
non-Dependabot actor, this activates the hosted synthetic producer unit/probe
matrix in addition to ordinary required CI. This is separate from MA, but must
not be triggered under a scope that excludes new producer execution.

Before that PR, choose and authorize either the existing hosted synthetic
qualification for this exact change, or a separately reviewed safe workflow
routing change that preserves required protection. A docs-only PR can avoid
these path filters, but does not integrate or release M1 code. Do not bypass
required checks, use an administrative merge, or treat a skipped job as a pass.
The manual macOS exploration workflow must not be dispatched for this preview.

## Proposed artifact contract

The release bundle should contain:

- The offline HTML for the standard Atlas and small demo, with clear synthetic
  labels and no import controls or remote runtime dependency.
- A short English getting-started document, limitations, known accessibility
  debt, tested browser/device matrix and release notes.
- The PolyForm Noncommercial 1.0.0 license and complete notices for bundled
  renderer code and dependencies. Verify the exact bundled inventory and
  applicable MIT/Apache texts; a top-level license alone is insufficient.
- Provenance naming the exact trusted source commit, fixture/layout versions,
  build command and dependency digests, plus SHA-256 checksums of final bytes.

Build from a clean, selected trusted source in an owned output directory.
Generate twice and compare bytes, or document any unavoidable differences and
the exact equivalence check. Inspect archive paths and contents before upload:
no caches, private evidence, qualification outputs, vault contents, local paths,
environment values or credentials. Verify escaping of synthetic titles and
that opening the HTML requires no external request. Record actual artifact
sizes and retain any remaining limitations instead of inferring support.

Repository-owned material remains source-available under PolyForm
Noncommercial, not open source. Do not merge external copyright-bearing
contributions without the lawyer-reviewed contributor agreement or an
explicitly established equivalent rights grant. Publication review must inspect
provenance and bundled third-party notices; this proposal is not legal clearance.

## Delivery sequence

1. Approve the preview identity, scope and integration-trigger route. Keep
   experimental capacity work separate. No new MA or real-graph work follows.
2. Prepare a bounded integration PR under the selected route. Obtain independent
   review and exact-head required CI. Verify protections rather than assuming
   the incomplete inspection above suffices. Merge only within explicit current
   authority; otherwise request the exact missing decision.
3. Select the trusted merged commit. Recheck every workflow, environment and
   tag-trigger consequence at that commit before proposing a tag. Complete
   ordinary regressions and focused offline/browser acceptance on final bytes,
   recording known keyboard, small-screen and platform limitations.
4. Produce and inspect the bundle, inventory, notices, checksums and release
   notes. Obtain Astra Medium publication-readiness review on the exact source
   and artifacts. This review does not itself authorize publication.
5. Obtain owner authority for the exact repository, version, commit, artifact
   digests and publication actions. If a release workflow is introduced, review
   its permissions and trusted-input model first; do not publish untrusted PR
   artifacts or silently create PyPI publishing.
6. Create the approved immutable tag and GitHub prerelease, upload the reviewed
   bundle and verify downloaded bytes against recorded checksums. Update README
   and roadmap to the observed public result, not the intended outcome.

If a published defect requires withdrawal, mark the prerelease unsuitable and
document the issue. Do not move tags or replace artifact bytes under the same
identifier; issue a new version after correction and review.

## Remaining product work

The [scale envelope](2026-11-14-synthetic-scale-envelope.md) measures synthetic
feasibility independently. Real-user value still requires Plumber's released
page/title capabilities, explicit admission under issues #2/#4 and the
applicable privacy gates. This proposal neither changes those responsibilities
nor resumes MA. No push, PR, merge, dispatch, tag, upload or release is authorized
by this document.
