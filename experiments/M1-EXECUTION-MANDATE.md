# M1 | Self-Describing Authoring Contract — REGIA execution mandate

Date: 2026-12-08

**PREPARED / EXECUTION RELEASE PENDING.** REGIA accepted the M0 review and approved bounded M1 investigation preparation. The implementation team must not begin source changes until REGIA explicitly releases this mandate. This document proposes the execution scope and gates; it does not authorize M2 or product changes.

## 1. Purpose and authority

Produce a usable, version-bound, machine-readable candidate Authoring Contract for external Create workflows against the existing OrbitFabric Core. A generic consumer must be able to discover canonical workspace layout, structural shapes, defaults, documented semantics, diagnostics and the limits of validation without prior OrbitFabric-specific assumptions. The result is a research contract, not a second model, a second lint engine or a production API.

**AI proposes. Core validates. The engineer accepts. Studio reveals.**

Core owns the native YAML Mission Data Contract and implemented validation; engineering sources and authorized decisions own engineering intent; the external author proposes; the engineer accepts an exact validated revision. Contract metadata and provenance remain outside canonical mission/scenario YAML.

## 2. Authoritative baseline

- Lab repository: OrbitFabric/orbitfabric-mission-authoring-lab.
- Accepted M0 evidence checkpoint: `aa828061dda36e5346356ad82d83fdaede49db7c`, tree `5b0966c5acc15735cfc045bb7f3caffa11a9565f`; CI run 48120257139 PASS.
- Core v1.4.0, exact source commit `8037759580f251714b3d0ddd9b5ed7058e161d3c`.
- Read [M0 review](M0-REVIEW.md), [roadmap](../ROADMAP.md), [architecture hypotheses](../docs/architecture.md), the existing experimental discovery/validation modules and the actual pinned Core source, docs and tests before design.
- Retain all MA-00 inputs, evidence, scores, comparator and historical decisions. Restricted fixtures/oracles remain in private operator custody; public fixtures must be synthetic and redistributable.
- Proposed execution branch: `research/m1-authoring-contract`, based on the exact mandate publication revision supplied by REGIA at execution release. No branch or PR creation required during preparation. Work in a dedicated draft PR; never merge under this mandate.

## 3. Mandatory scope

### M1-01 — Authority and coverage inventory

Inspect the pinned loader, mission/scenario models, field aliases/defaults, validators, lint diagnostics, CLI and authoritative documentation. Map each exposed element to its source at the pinned revision, with classification: GENERATED_FROM_CORE, DOCUMENTED_REFERENCE, OBSERVED_CORE_BEHAVIOR, LAB_POLICY or UNRESOLVED. Distinguish documented but unimplemented behavior from actual checks. Identify discrepancies without silently resolving or changing Core; existing Core #273 and MA-00C semantic coverage observations are inputs, not bug-fix mandates. Inventory unsupported, partially represented and runtime-only semantics.

### M1-02 — Contract artifact and deterministic discovery

Provide one versioned machine-readable contract entry point, with a manifest and referenced sections where necessary. Specify contract format version independently of Core package version, exact Core revision, extraction environment/dependencies, deterministic content identity and reference digests. Demonstrate that the installed package actually corresponds to the pinned source/build provenance; a version string alone is insufficient. Fail closed on incompatible or unverifiable source identity; record how it was established.

Expose canonical mission/scenario workspace layout and loader-required/optional domains; distinguish merged model schemas from per-file envelopes; represent the actual scenario reference and naming constraints separately from lab staging restrictions. Generate schemas using Core-owned models, including aliases, requiredness, defaults and descriptions where exposed. Distinguish schema-optional fields from engineering-required intent. Preserve references to pinned semantic documentation and observed Core coverage; no duplicated executable rule engine. Expose stable diagnostic identities, severities and context where available; distinguish actual emitted codes, documented-only entries and lab transport/preflight errors. Do not invent Core codes or promise exact diagnostic text. Describe how a consumer finds a compatible example by domain. Keep public contract artifacts free of restricted fixtures and oracle answers.

Use portable JSON/JSON Schema and local CLI/file exchange initially. A minimal query/read interface or indexed sections is sufficient: no service or protocol commitment. Repeat generation in the recorded environment and verify deterministic artifact hashes, independent of temporary directories or timestamps. Define digest serialization/scope explicitly; exclude the digest itself from its input. Record the dependency/version sensitivity and migration boundary, not a speculative multi-version implementation.

### M1-03 — Engineering context and revision-bound interface

Specify machine-readable research shapes for source references, engineering findings and decisions, outside native YAML. Suggested dispositions: SOURCE_DECLARED, CONTRACT_DEFAULT, AI_PROPOSED, ENGINEER_CONFIRMED, UNRESOLVED; define meaning, permitted transitions and required evidence. Distinguish Authoring Blocker, Deferred Engineering Question and Authorized Resolution, with issue IDs, affected declarations, source locators, open/closed state and decision authority/reference. A proposal is not an approval; source claims are not independently verified merely by recording them. Runtime questions do not necessarily block static authoring; unresolved material engineering contradictions do. Preserve historic findings after resolution.

Specify the candidate manifest, validation report and acceptance reference at contract level only. Bind exact relative paths and file-byte hashes, Core and contract identities, validation policy and decision/approval references. Distinguish structural failure, lint errors/warnings, scenario declaration validity, engineering fidelity and optional execution status. Define explicit not-run/unknown dispositions, no acceptance by successful lint alone. Candidate modification invalidates the binding; acceptance of a prior revision cannot transfer automatically. Define warning disposition and blocking issue checks before engineering admission. These are schemas/interface examples and deterministic consistency checks, not an admission service, database, security claim or Gateway implementation.

### M1-04 — Consistency qualification and bounded consumer example

Provide reproducible automated checks comparing contract claims to the pinned Core, rather than testing only self-consistency. At minimum:

- exact layout maps and required/optional domain coverage, including all four extension domains and the modes file envelope;
- schema/alias/requiredness/default parity for exposed structural fields and representative positive/negative loader cases;
- scenario shape and mission-reference handling, valid and invalid references, with lab restrictions explicitly identified;
- diagnostic catalog/observed output reconciliation and machine-readable structural/lint/scenario rejection reporting through a version-pinned lab shim if necessary;
- explicit tests of documented-vs-implemented gaps, including the distinction between Core-valid and engineering-inconsistent declarations; do not make those gaps disappear with duplicate lint rules;
- deterministic generation, source identity mismatch, missing/modified references and digest mismatch; exact-revision binding, stale receipt rejection at schema/consistency-check level, blocked/unresolved vs deferred classification and no implicit approval.

Freeze the test matrix and expected outcomes before qualification, with exact inputs and references. Use existing redistributable public Core examples plus small synthetic positive and negative cases where needed; record why each case is needed. A deterministic consumer example must discover the layout, construct a small native workspace, submit to the existing Core-backed validation bridge, inspect diagnostics and show an explicit human-decision boundary. Include a bounded actual negative response to prove the interface carries diagnostics; no AI correction efficacy experiment is implied. Do not repeat MA-00 campaigns just to increase counts. No private oracle exposed. No simulation required. Do not claim exhaustive semantic coverage or security qualification.

### M1-05 — Evidence and REGIA stop

Deliver an exact revision review dossier with contract artifact and format documentation, coverage/authority matrix, test matrix, commands and full results, known gaps, positive/negative consumer example, source/contract identity and SHA-256 evidence, and recommendation for GO/HOLD/NO-GO to M2. Distinguish pass, fail, skipped and not run. Explain limitations of any internal Python API dependency; no claim it is a supported Core API. Preserve CI and local results, including failures and deviations.

## 4. Execution discipline

Work incrementally, checkpoint and push after each of M1-01 through M1-05 with recoverable commits and draft PR evidence. First checkpoint includes inspection and design/qualification matrix, before implementing the candidate artifact. Keep scope proportionate: prefer extending the lab prototype and reusing existing tests, not introducing an architectural framework. No changes to frozen M0 experiment behavior or results; run existing MA-00 lab regression suite unchanged. If a necessary Core feature is absent, document the gap and stop only the affected claim; do not patch Core or invent semantics. A failing mandatory gate is HOLD unless REGIA explicitly revises the mandate. A known, honestly characterized coverage limitation is not itself a failure of a contract claim that explicitly excludes it.

## 5. Acceptance gates

| Gate | Mandatory evidence |
| --- | --- |
| G1 | Pinned source/environment provenance, authority inventory, documented vs implemented coverage and frozen test matrix |
| G2 | Versioned contract artifact, deterministic identity and references; layout/schema checks against Core |
| G3 | Separate engineering context and revision-bound report/acceptance schemas, positive/negative consistency checks |
| G4 | Core-backed consumer example and qualified actual positive/negative diagnostics, MA-00 regression suite and new tests PASS |
| G5 | Exact HEAD/TREE, final CI PASS, artifact and evidence hashes, coverage/gaps and REGIA review dossier |

Do not silently remove failed tests or relax assertions; report unexpected findings and disposition. No gate may imply engineering truth, runtime verification or provider-general performance. Final success is bounded M1 candidate contract qualification only; it is not acceptance of a product or release. Do not merge. STOP for REGIA review and separate M2 decision.

## 6. Out of scope

No Core/Studio/adapters/Reference Mission/Studio Intelligence Lab changes; no new Core release; no native YAML format changes; no embedded AI/provider SDK; no service, database, MCP, remote endpoint, editor, Studio integration or automatic admission; no Extend/Revise/Repair workflows; no actual flight/runtime claims; no repeat of broad comparative AI campaigns. Silent omission detection and iterative AI corrective-feedback efficacy remain separately authorized research questions. License selection remains pending. Public visibility is not a license grant.

## 7. Release gate

REGIA must confirm the mandate and exact implementation baseline. Upon release, create the dedicated branch, open a draft PR and execute the five checkpoints. Until then: **M0 CLOSED / PASS; M1 PREPARED / EXECUTION HOLD; M2-M4 LOCKED.**
