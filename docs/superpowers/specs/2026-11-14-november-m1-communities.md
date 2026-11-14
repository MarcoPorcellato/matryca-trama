# November M1 — communities and layout controls

Status: owner-authorized synthetic continuation; Astra Medium entry
PASS_WITH_NOTES. No source/profile, package, dependency or release admission.

## Why and scope

Replace the arbitrary grid with an explainable topology-derived overview.
Communities are algorithmic estimates, not verified subjects, folders or page
identities. Preserve every Atlas page and original reference. Journals remain
excluded before analysis; no source data is removed. Keep existing list,
Focus, full-Atlas paths and navigation semantics.

## Core contract

Extend existing `trama_core.exploration` only. Form undirected simple adjacency
from the induced Atlas, deduplicating reciprocal references and ignoring
self-loops for grouping/degree. Preserve original references separately.
Use deterministic local-moving modularity at resolution 1, descending
degree traversal with opaque-ID tie-breaks, strictly improving moves and at most
12 passes. Follow it with adjacent-community coarsening: merge the pair with
the highest strictly positive integer gain `2*m*e_ab - degreeTotalA*degreeTotalB`,
using canonical minimum-member-ID pairs for ties. Here `m` counts simple
undirected edges, `e_ab` cross edges, and degree totals count internal edges
twice. Update cross-edge weights after each merge, at most the initial group
count minus one merges; stop when no positive adjacent merge remains. Zero-edge
graphs keep singleton groups. Scan adjacent group pairs, not all node pairs.
No fixture labels, ID prefixes or generator grouping inputs may influence
membership. Isolates remain singleton groups. This is a bounded two-stage
heuristic, not a full Louvain implementation, optimal-modularity or semantic
classification claim. Astra Medium separately approved the coarsening step
after the one-level fixture quality gate failed; that failure is retained in
the evidence report rather than weakening the gate or raising the pass cap.

Canonical group order and membership determine repeatable centers and radial
member placement. Put high-degree hubs prominently within separated groups.
Validate partition, hubs/counts, coordinate types and explicit symmetric finite
bounds. Preserve the existing 1,200-page/3,600-reference envelope. No all-pairs
force simulation in Python.

The synthetic mapper supplies group IDs, neutral ordinal labels, sizes,
hub identities, centers and reference counts. Node metadata is additive;
identity, title fallbacks, missing markers and topology remain unchanged.

## Presentation controls

Use the existing pinned renderer. Show group colors together with an accessible
text legend; selected/path labels remain visible. Settings are session-only:
compact/balanced/spread spacing, hub/selected labels, and edge visibility/opacity.
Hiding edge strokes does not remove graph edges or alter reachable paths.
Spacing changes invalidate camera snapshots across all history entries while
retaining semantic entries/index; retain scroll snapshots unless their content
layout changes. No stale camera capture may return after asynchronous work.

An optional explicitly requested force relaxation may use the existing
`forceAtlas2Based` solver only after its bounded lifecycle is verified: at most
100 iterations in chunks no larger than 10, cooperative elapsed-time checks,
one run token, Stop, deterministic Reset layout, listener/timer cleanup and
physics disabled on all terminal paths and semantic navigation. A browser
timer cannot guarantee a hard wall-clock bound if JavaScript is blocked.
Reduced motion starts static; never start physics automatically. Omit the
optional feature if responsiveness and cancellation cannot be demonstrated.

## Parser reuse and ForceAtlas evaluation

Read-only inspection of Parser LENS at local commit
`0f357160be3dd9c15ccd3600f112e60ae201b987` found the same renderer family,
force/spring controls, sizing and filters. That checkout was dirty and behind
its remote; it is provenance for ideas, not current runtime evidence. No Parser
source, naming heuristics or extraction code is copied or imported.

The official [physics documentation](https://visjs.github.io/vis-network/docs/network/physics.html)
describes `forceAtlas2Based` as adapting equations and Barnes–Hut behavior from
ForceAtlas2. It is distinct from the [original algorithm](https://doi.org/10.1371/journal.pone.0098679)
and does not detect communities. Static topology groups remain the default;
force relaxation, if qualified here, changes coordinates only.

## Acceptance

Test empty/all-journal graphs, isolates, bridged dense components, reordered
inputs, reciprocal/self-loop rules, exact partition and unchanged paths,
bounded finite coordinates and direct-constructor rejection. Verify appearance
settings, history invalidation, renderer absence and any force lifecycle using
the existing harness and real synthetic browser. Measure this fixture's Python
cost and observe one group/bridge exploration task. Keep browser frame-rate,
larger-scale and real-vault support claims outside the result.
