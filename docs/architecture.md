# Candidate architecture: Self-Describing Mission Authoring

Status: accepted research direction; mechanisms and contracts remain candidate, not product commitments.

## Authority

External engineering sources and engineer decisions ground authored declarations. External agents propose and revise candidates. Core alone interprets and validates the Mission Data Contract. The Gateway coordinates discovery, staging, validation and export; it does not duplicate Core semantics. The engineer accepts the exact revision. Studio presents Core-owned facts and authoring provenance without becoming an editor or semantic authority.

## Discovery

The agent should need no OrbitFabric-specific prior knowledge beyond generic tool use. An installed Core version should eventually expose a navigable Authoring Contract: discovery manifest; file layout and required/optional domains; structural schemas; semantic reference; diagnostic catalog; compatible examples. Discover incrementally by domain. Pin Core identity and contract digest. Existing Pydantic models and loader file mappings are potential sources, not public Python API commitments. JSON Schema alone does not capture all cross-references, validators, semantics, or unconstrained Any fields. Document such limitations; do not claim schema parity until tested.

## Existing foundation and gaps

Source inspection at Core commit 5196e128974510b4cbd3bcd89ea971ff2b68301b found MissionModel/ScenarioModel Pydantic types, REQUIRED_FILES/OPTIONAL_FILES in the mission loader, structured ModelDiagnostic and LintFinding records, lint JSON and scenario reference validation. The CLI lint command can fail structurally before emitting JSON; validate scenario currently emits human-oriented output. A uniform machine-readable failure boundary is a candidate gap, not authorization to change Core. Any lab shim over internal APIs must be version-pinned and explicitly experimental.

## Candidate exchange

Submit a whole workspace containing canonical mission/ and scenarios/ sources, optionally with a separate provenance report. JSON may be used for transport; no parallel canonical model. Candidate revisions are immutable by identity after submission; correction creates another revision. Validation binds exact file bytes, manifest, Core identity and policy. Distinguish structural failure, lint errors/warnings, scenario declaration validity and optional simulation outcomes. A scenario simulation FAIL is not automatically an invalid declaration. A rejected or superseded revision cannot be admitted under stale validation.

Suggested provenance dispositions: SOURCE_DECLARED, CONTRACT_DEFAULT, AI_PROPOSED, ENGINEER_CONFIRMED, UNRESOLVED. Record source locators, conflicts and assumptions separately from YAML. AI assertions of provenance are not proof; evaluator or engineer checks source fidelity. Missing required engineering values must be surfaced, not silently fabricated to obtain PASS. Defaults must actually be declared by the contract.

## Security and custody

Local-first. Treat documents and candidate files as untrusted data; no arbitrary commands, network access or filesystem writes by the agent. Bound file sizes/counts, reject path traversal, symlinks, archive escapes and scenario references outside the candidate mission. Validate in isolated staging. Export only exact validated bytes after explicit approval and warning/decision disposition; no overwrite of accepted workspaces. Distinguish proposed export from human admission. No real mission data in public fixtures. Remote MCP would require explicit reachability, authentication and authorization; no remote transport is required in MA-00.

## Non-goals

No embedded LLM, provider lock-in, GUI model editor, mission readiness score, native execution or semantic duplication. No product changes in MA-00.
