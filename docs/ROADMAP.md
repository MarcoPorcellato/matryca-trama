# Matryca Trama Roadmap

The accepted [Plumber gateway adoption](decisions/ADR-0006-PLUMBER-GATEWAY-ADOPTION.md)
sets ownership: Trama and Brain consume only published
Plumber public contracts and remain unaware of Parser and source adapters. The
[cross-repository contract roadmap](superpowers/specs/2026-09-05-cross-repository-contract-roadmap.md)
remains a migration plan; no canonical contract artifact or consumer profile is
published by this decision.

## Current restricted Plumber admission — 2026-10-24

The owner decision in [issue #2, comment
6383824647](https://github.com/MarcoPorcellato/matryca-trama/issues/2#issuecomment-6383824647)
admits only the jointly bound `plumber.graph.read/v1` and
`plumber.graph.topology/v1` experimental tuple: original Plumber `2.1.0a3`
wheel, producer `8c30f70e217722e719c5aedc322219ebccb87e68`, its exact
hash-locked closure with Parser `1.9.0`, CPython `3.12.14`, Linux x86_64/macOS
arm64, and the authenticated disposable synthetic fixture. The
[source-admission record](contracts/PLUMBER_SOURCE_ADMISSION.md#current-owner-admission--2026-10-24)
preserves the exact decision, wheel digest and immutable M1 evidence.

Packaged qualification labels are unchanged. This is not general Logseq,
network-isolation, stable, payload, DB or user-graph support. Issue #2 remains
open. The separately approved Producer-M2 slice under #4 is implemented and
synthetically qualified as described below; it grants no permission to inspect
an arbitrary graph. A future real-vault capability profile remains
separate work in [Plumber #654](https://github.com/MarcoPorcellato/matryca-plumber/issues/654).

## Release readiness — 2026-11-14

The local [November M1 synthetic vertical](status/2026-11-14-november-m1-synthetic-scale.md)
adds a fixed 1,200-page fictional source fixture, journal-excluded Atlas,
bounded paging and a Python measurement command. It is a candidate, not a
release or source admission. Its deterministic grid does not implement semantic
communities; remaining November M1 acceptance criteria stay open.

The subsequent local [community continuation](status/2026-11-14-november-m1-communities.md)
replaces the grid with topology-derived groups, hub metadata, readable overview
markers and session-only appearance controls. The full Atlas and path semantics
remain intact. ForceAtlas2-based relaxation was evaluated and deferred; this
does not complete the other November M1 acceptance criteria or establish a release.

The [language/theme continuation](status/2026-11-14-november-m1-language-theme.md)
adds session-only English/Italian and system/light/dark controls, plus a
heterogeneous version-2 synthetic fixture. It preserves navigation and the
topology analysis algorithm. Instrumented browser performance and broader
device/accessibility acceptance remain open; no real graph is admitted.

The subsequent [browser measurement continuation](status/2026-11-14-november-m1-browser-measurement.md)
adds bounded startup and camera-cadence diagnostics on heterogeneous fixture
v3. Its post-fit startup proxy and rendering-event cadence are local
observations, not display-FPS certification or real-graph capacity. Historical
fixture measurements remain version-bound.

The [link-based layout continuation](status/2026-11-14-november-m1-link-layout.md)
replaces circular geometry with a deterministic static arrangement based on
links and disconnected-component packing. It preserves the v3 data and
communities. ForceAtlas2 remains evaluated/deferred; no physics is enabled.

Published `main` was observed at `b2a58311abb0f9c38b25f111a3d35e39adb8bbbd`;
Foundation and Python contracts checks passed at that head. A local candidate
contains an unreleased Credits accessible-name correction. The [release-readiness
plan](superpowers/plans/2026-11-14-next-release-readiness.md) records the proposed
sequence and separate review, source-admission and publication gates. It is not an
accepted public ADR or a release.

The [5k/20k protocol](superpowers/plans/2026-11-14-synthetic-scale-envelope.md)
is planning-only: source-page targets, experimental capacity profiles, Python
resource budgets and a separate decision before 20k. No large fixture or probe
has run, and browser experiments remain held. Standard bounds stay unchanged.
The [first public preview proposal](superpowers/plans/2026-11-14-first-public-preview.md)
keeps the existing synthetic demo independent of those experiments and records
the CI-trigger decision needed before integrating the full local candidate.
It authorizes no publication or producer execution.

## Observed implementation and evidence — 2026-10-25

The main snapshot observed on 2026-10-25 was `d21f2adb2101ce5fae222f6235925c1d66ece126`, tree
`2b2e11c5937f350139e6ee46b2dde13a750a609b`. The original **Product-M1**
(epistemic Blocks 2–3 and conditional review presentation) remains incomplete.
It is distinct from the later **Producer-M1/M2/M3** sequence:

| Slice | Recorded outcome | Boundary |
|---|---|---|
| Producer-M1 | Synthetic producer qualification followed by the separate owner admission above. | The original pre-admission receipt remains unchanged; the later decision does not rewrite its earlier “not admitted” result. |
| Producer-M2 | Restricted domain port and outer client merged in [PR #33](https://github.com/MarcoPorcellato/matryca-trama/pull/33), merge `28e9b5dfb350c7fe875a91c2a630162d7da36582`. [Qualification attempt 2](https://github.com/MarcoPorcellato/matryca-trama/actions/runs/40112844731/attempts/2) succeeded at `a4463638baaca846fe731556417f1d2d660838f1`; PR-head and merge tree `6c6fc59abb2f1d2f46f85d03374b6d5f4d31cbdf`. | Complete only for the exact admitted synthetic capsule; no Trama release or user utility. Tree equivalence corroborates provenance, not another exercised head. |
| Main CI | [Foundation](https://github.com/MarcoPorcellato/matryca-trama/actions/runs/40148195978) and [Python contracts](https://github.com/MarcoPorcellato/matryca-trama/actions/runs/40148195966) succeeded at the observed main. | Exact-main checks do not rebind specialized producer qualification or prove merge enforcement. |
| Producer-M3 | [One exploratory attempt](https://github.com/MarcoPorcellato/matryca-trama/actions/runs/40148317931/attempts/1) completed successfully at the observed main; [PR #34](https://github.com/MarcoPorcellato/matryca-trama/pull/34) reports bounded macOS observations and cleanup. | Attempt consumed, not supported OS containment or Block 3 admission. This reconciliation did not download or independently rehash the original artifacts. |
| MA | Separate maintainer-local synthetic tooling work. | No completed product result is established here; its active owner and execution scope remain separate. It does not unblock the comparator, real-graph or release lanes. |

The admitted producer remains original Plumber `2.1.0a3` at
`8c30f70e217722e719c5aedc322219ebccb87e68`; later Plumber verifier work or
newer Parser releases do not replace that producer or upgrade its pinned closure.

## Synthetic navigation demo — 2026-10-26

The owner authorized a fictional graph application after Astra plan review.
The scoped [design](superpowers/specs/2026-10-26-synthetic-graph-demo-design.md)
and [ADR-0011](decisions/ADR-0011-SYNTHETIC-GRAPH-DEMO.md) admit only its local
composition and bundled renderer. It presents invented labels and relationships
through the existing core, without Parser/Plumber invocation or a source picker.
Search, category/context filters, visible neighbors and accessible list
navigation are demo behaviors, not new Plumber profile semantics.

The initial demo merged in [PR #38](https://github.com/MarcoPorcellato/matryca-trama/pull/38)
at `ec8c81aa5acc379d6fc1fed35ca413e2d44f1f9d`, with passing ordinary PR and
post-merge checks. The separate owner-authorized history slice restores
fictional selections and filters through bounded in-memory Back/Forward; see
its [design](superpowers/specs/2026-10-26-synthetic-navigation-history-design.md).
It adds no source, persistence or producer capability.

The owner-authorized [view-restoration slice](superpowers/plans/2026-10-27-synthetic-view-restoration.md)
extends that fictional history with map centre/zoom and page/list/detail scroll
captures. Captures remain session-only and bounded with their navigation entry;
map and scroll interactions do not add steps. Changed layouts clamp scrolling
to current content. Camera changes are immediate, avoiding a renderer race when
interrupting an animation before its first frame. This slice grants no source
or runtime capability. The slice subsequently merged in PR #45 at
`0f5f8be`.

The owner-authorized [Focus connections slice](superpowers/specs/2026-10-27-synthetic-focus-connections-design.md)
adds a derived one-hop presentation scope, not a topology/source profile.
It respects active filters and history; Show all retains those filters and
selection. Focused framing covers the entire retained neighborhood.

The owner-authorized [Find a path slice](superpowers/specs/2026-10-27-synthetic-find-a-path-design.md)
adds shortest undirected link routes between two fictional pages in the current
visible diagram. Native endpoint controls, ordered steps and map highlighting
respect filters, Focus and full-view history. This is a presentation helper,
with no shared intelligence, source acquisition or new contract capability.
The owner-authorized Use selected as start/end convenience slice forwards the
currently visible selected fictional page to either existing endpoint action.
It preserves the other endpoint, filters, Focus, history rules and camera view.

The default demo presentation is English for international demonstrations,
including invented annotations and accessible status text. This copy update
preserves topology, history behavior, legal notices and source-admission gates.

Ordinary offline tests and browser checks establish only the exact demo source.
The demo slices merged in PRs #38–#43 and #45; each source revision
requires its own evidence, and their merges do not establish a release. Original Product-M1, Block 3, real OG/DB,
payload, performance and distribution retain their independent gates. Existing
MA evidence is historical; this demo neither reruns nor expands it.

## Historical experimental baseline

The historical merge-parent observation was
`70fc14c27b11e31e8f557fd70684b6a83933e7d6`; it retains
the historical experimental `trama.logseq.read/v1` source for owned synthetic
OG fixtures. Hosted evidence at `862c5c89157f28c1985cde6145fc2c8af04a70b4`
qualifies only its baseline profile:

- `graph.identify`;
- `page.read`;
- complete ordered `block.subtree.read.complete`.

User graphs, Logseq DB, writes, events, DB-source Shadow, synchronization,
export, recovery, app/UI/Nodi, distribution, performance, and network behavior
remain unsupported by that evidence. The experimental contract is historical
evidence only; a future consumer requires the separate Plumber contract and
profile gates; the restricted later admission above is not an expansion of this
historical experiment.

## Delivery rule

Only one cross-repository mutating slice is active at a time. The owning
contract merges before a dependent consumer branch starts. Every repository
uses its own short-lived branch and PR; no long-lived integration branch or
multi-repository PR is allowed.

Disjoint read-only research and non-overlapping documentation may run in
parallel. Runtime, schema, adapter, session, authority, and product changes
remain sequential.

### First epistemic-review tranche — Block 2 and Block 3 protocol merged; comparator execution blocked

Block 2 is merged in PR #23 at `eca93f19398972ede50127ce6aaa93d78fb5d5cd`. Exact PR checks and merged-main Python contracts and Foundation CI passed. Evidence establishes only the private synthetic review core. The synthetic utility protocol is merged in PR #24 at `2eecb0f3c0a179f71bd323a514ce55ab65948c4d`; comparator execution remains blocked until a supported tool-isolation or independently auditable transcript route is admitted. No comparator calls or utility results are claimed. This Block 3 gate applies to the planned synthetic review experience, not to the separately gated `og_markdown` consumer under Phase 3 below. No real-graph, operational application, performance, user-utility, or release support is established. The fixture-only scope excludes graph access, Plumber, Parser, UI/editor, application shell, apply/write, persistence, network, database, and truth claims. See [the tranche specification](specs/2026-09-19-epistemic-review-first-tranche.md) and [the Block 2 implementation specification](specs/2026-09-26-synthetic-review-block2.md).

External/deferred references are Plumber [#582](https://github.com/MarcoPorcellato/matryca-plumber/issues/582), [#491](https://github.com/MarcoPorcellato/matryca-plumber/issues/491), and [#493](https://github.com/MarcoPorcellato/matryca-plumber/issues/493), Parser [#213](https://github.com/MarcoPorcellato/logseq-matryca-parser/issues/213), and Matryca-per-Delineat [#430](https://github.com/MarcoPorcellato/Matryca-per-Delineat/issues/430). These links assign no ownership, do not claim completion, and do not establish consumer readiness.

The source-admission record and [ADR-0007](decisions/ADR-0007-PLUMBER-CAPABILITY-ADMISSION.md) distinguish Plumber capabilities: `plumber.graph.read/v1` supplies identity/session binding; `plumber.graph.topology/v1` adds complete content-free relationships; and the additive `plumber.graph.payload.read/v1` is additionally required for title/text/property-backed analysis. Plumber accepted payload semantics in [PR #590](https://github.com/MarcoPorcellato/matryca-plumber/pull/590), but that decision alone establishes no released payload artifact, host, or runtime. The Trama adapter floor still requires both read and topology; no reduced-profile consumer is authorized. Beyond the exact synthetic exception above, admission requires stable released mode-specific artifacts, owner-defined profile coherence, and independent OG/DB evidence. This roadmap grants no additional admission. PolyForm Noncommercial and the contributor-rights gate remain in force.

## Ordered programme

### Phase 0 — Public foundation and coordination

Maintain the public repository policy, PolyForm Noncommercial boundary,
contributor licensing gate, architecture, ADRs, contracts, roadmap, and
fork-safe CI. Reconcile stale planning surfaces; do not treat the accepted
ownership decision as a runtime, host, or consumer-profile claim.

Evidence: exact-head documentation checks; unambiguous ownership and authority;
no private or Pro source; no unsupported runtime claim. Issue #8 is closed for
foundation planning and evidence only. The dated
[foundation evidence register](status/receipts/2026-09-28-phase-0-foundation-evidence.md)
records historical anchors and the exact post-merge checks; it does not claim
runtime, consumer, or platform support.

### Phase 1 — Clean Architecture enforcement

Issue #9 is closed. The repository-owned R1 projection is present: the
canonical standard and dependency map, deterministic validator and boundary
tests, repository-local development skill, contributor guidance, reviewed
exception process, and fork-safe CI. The personal/global discovery skill is
deferred by ADR-0005; no global installation is delivered or claimed here.

At the exact PR #27 head `030d1d7fe7720c14c6f88534a1bc4fc48de5582e`,
Foundation CI, Dependency Review, and Python contracts succeeded. The merge
commit `ce3dbd2e5ad4b39cfb84ec38d0d5f93557a8c4b2` also passed its push-triggered
Foundation CI and Python contracts checks. The latter runs the architecture
validator and boundary suite before contract and containment suites. This
qualifies the repository-local R1 checks at those exact hosted heads only; it
does not qualify a runtime, host, user graph, consumer profile, platform, or
release.

Evidence: forbidden dependency fixtures fail; allowed dependency fixtures pass;
the skill is tested; fork-safe CI enforces the stack-independent rules.

### Phase 2 — Plumber contract decision and compatibility evidence

First, Plumber must publish its ADR, canonical public contract, schemas,
fixtures, compatibility policy, and evidence profile. Parser remains the owner
of its stable package-root API. Until that publication, no consumer adopts
`trama.logseq.read/v1` as a future interface.

Trama issue #2 tracks consumer-side profile admission within this phase. Its
status does not imply that Plumber has published or qualified the required
bundle. A Trama adapter remains separately tracked under Phase 3.

Evidence: exact version/profile matrix; accepted and rejected fixtures;
producer, source, binding, capability, bounds, uncertainty, and digest fields;
unsupported versions, missing provenance, direct-database access, mutation,
foreign sessions, and incomplete subtrees fail closed. Capability-specific
text reads require the separately published payload profile and may not infer
content from graph topology.

### Decision D1 — Plumber selects official host transport or stops

After the Plumber contract and capability spike are terminal, Plumber selects
exactly one supported official-host route or records `capability_no_go` or
`upstream_blocked`. Trama builds no partial DB adapter.

### Phase 3 — Trama Plumber consumer profile

The completed Producer-M2 slice is limited to the exact synthetic-only admission
above. `KnowledgeGraphGateway.snapshot() -> GraphSnapshot` and
`PlumberClientAdapter` provide a content-free internal port and outer mapping.
The client imports Community core and the standard library; its producer runs
separately. Only an authenticated disposable synthetic fixture handle is
accepted. The admitted profile allows at most 1,024 nodes and 4,096 edges,
complete-only results and opaque revision-bound IDs. These limits are not
product capacity measurements. Titles, text and properties are absent. All
broader Phase 3 capabilities retain their existing gates.

After stable mode-specific Plumber artifacts are published, separately admitted
and qualified, Trama may extend its consumer behind the internal port through a
new bounded plan. A qualified `og_markdown` Plumber profile may support the
Trama consumer independently of D1. Here D1 is the DB transport decision; a
separately authorized OG Community vertical also need not wait for Block 3
epistemic utility or commercial-tier decisions. The full delivery checklist is
unchanged. A `db_native` consumer profile
requires D1 outcome `supported`. Trama does not import Parser or implement Logseq
OG/DB adapters. Existing experimental adapters remain historical until explicitly
deprecated or removed. A DB graph never falls back to Markdown.

Evidence: stable graph binding, one page, one complete ordered subtree,
explicit failures, bounded lifecycle, zero forbidden state change, and exact
cross-repository hosted compatibility. Any text-backed page/subtree result
also requires `plumber.graph.payload.read/v1`, including titles and properties;
all combined profiles must
match owner-defined compatibility and graph/session/revision bindings. OG and
DB remain separately qualified.

### Phase 4 — Nodi

Define the Trama-owned Nodi presentation-state contract, then deliver one small
read-only vertical. Nodi depends on public Community use cases and a Plumber
client adapter, never Parser, a Logseq host, Brain, Pro, network, or telemetry
implementations.

Evidence: deterministic states, accessibility checks, honest empty/loading/
unsupported/error presentation, and independent local Community operation.

### Phase 5 — Distribution and community

Prepare reproducible Community artifacts, provenance, support matrix, examples,
onboarding, and release documentation.

Evidence: clean release rehearsal and fork-safe hosted CI. Publication remains
a separate authorization gate.

## Unphased backlog

Community core issue #3 has no numbered phase in the current roadmap. Its
acceptance criteria remain a planning and validation backlog, not a delivery
commitment; placement requires an explicit roadmap revision.

## Deferred programmes

Events, DB-source Shadow, DB writes, Brain connection, Pro packaging,
entitlement, pricing, and commercial terms each require their own re-entry gate
defined by the canonical roadmap. No deferred capability enters Trama by
implication.

Repository-owned Community material remains under PolyForm Noncommercial
1.0.0. Commercial use requires a separate written agreement. External
copyright-bearing contributions remain merge-blocked until a lawyer-reviewed
contributor agreement or equivalent grant exists.
