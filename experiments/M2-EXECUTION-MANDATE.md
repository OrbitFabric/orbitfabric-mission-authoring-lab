# M2 | Mission Authoring Gateway — REGIA execution mandate

Date: 2026-12-13

**ARCHITECTURE DIRECTION ACCEPTED / MANDATE PREPARED / EXECUTION RELEASE PENDING.** REGIA agreed to proceed with the bounded local-filesystem architecture. Implementation begins only when REGIA releases this exact mandate and publication baseline to a dedicated execution session. M3/M4 remain locked.

## 1. Objective and authoritative baseline

Deliver a working, provider-independent, local-first Create Gateway, not another conceptual demonstration. An external author discovers the contract, submits a candidate, receives actual Core diagnostics, proposes a corrected revision when needed, and stops at human review. A trusted engineering operator explicitly accepts the exact validated revision and exports unchanged canonical YAML. No AI model is embedded.

**AI proposes. Core validates. The engineer accepts. Studio reveals.**

- Lab: https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab
- Accepted M1 closure HEAD: 47214897564a2b541e31f717c9a88d3d76cb696e; TREE 82b7ac8f3ce030bd3e7e5183b737aebff92f205b; final CI runs 48131818865 and 48131818763 SUCCESS.
- Qualified M1 implementation merge: 26149c6091e32aa6b81b14583cf7904389469b9d; TREE 7f1329c7960bc4f3a5368dead1d6a0587a9f24e6.
- Core 1.4.0 at 8037759580f251714b3d0ddd9b5ed7058e161d3c, read-only.
- M1 Authoring Contract format 1.0.0, content SHA-256 332d9da4beb719a7c4d655c7e5e5aa82b5e9c6a886153da863334c7ab35e5d69, unchanged.
- Read [M1 closure](../m1/REGIA-CLOSURE.md), [M1 review](../m1/REVIEW.md), [format](../m1/FORMAT.md), [architecture](../docs/architecture.md), the actual m1/contract.py, m1/binding.py, m1/interfaces and prototype/validate.py before design. Reuse M1 identity, validation, sidecar schemas and acceptance consistency checks. Preserve frozen M0/M1 sources, artifacts, tests, and claims. Add M2 wrappers and interfaces in a separate surface; if a genuine incompatible change to M1/Core is necessary, record HOLD for that claim and seek separate REGIA disposition.
- Dedicated branch: research/m2-mission-authoring-gateway, from exact mandate publication HEAD/TREE supplied at release. Dedicated Draft PR, never merge under this mandate.

## 2. Bounded architecture and trust model

Use a Python application interface independent of transport, a thin local CLI with stable machine-readable results/errors and a filesystem-backed repository. No database or resident service. CLI commands may be grouped/named differently if the following capabilities remain demonstrable: discover, submit, validate, inspect, history, accept, export. A minimal create/init operation is permitted. No general filesystem or shell execution capability is exposed.

Use an operator-mediated file exchange for M2: an untrusted author may prepare a submission in its own area and receive explicit discovery/diagnostic/inspection outputs; a trusted local operator invokes the Gateway on its behalf. The operator owns the custody store, verified Core/contract configuration, acceptance operation and export destination. An author submission cannot grant authority, set status, write a receipt or choose a store/export path. Engineering source/decision assertions from authors are proposals/evidence to be reviewed, not authenticated decisions. The trusted operator must explicitly review the exact candidate and its engineering context, including claimed ENGINEER_CONFIRMED values, resolutions, source fidelity and warnings. An author-supplied acceptance-shaped JSON is never an acceptance event. Do not equate role strings, CLI switches, hashes or schemas with identity or authentication.

Declare assumptions: trusted local operator and host/runtime, POSIX filesystem semantics, untrusted submission bytes; no hostile root, compromised operator account or unrestricted same-UID agent. Store and export locations must not be writable by the author. Prove the intended local permission separation with a distinct unprivileged OS principal on Linux (CI or disposable environment), in addition to application-level negative tests. Do not claim that a process sharing the operator's privileges is sandboxed. The author-facing facade is a restricted set of application operations for future M3; no remote transport, login service, RBAC infrastructure or production security claim. The operator-mediated design is intentional; M3 will address independent client access.

## 3. M2-01 — Architecture, lifecycle and qualification freeze

Inspect the pinned implementation and define the smallest viable public application interface, local CLI protocol, storage format, identity rules and failure handling. Keep native mission/ and scenarios/ YAML unchanged; engineering context and receipts separate. Use M1 exact file-byte and canonical JSON identities, with additional session/revision/parent and event bindings where required. Do not substitute normalized semantic identity for custody identity.

A Create session has a linear candidate history. A new candidate explicitly names its expected current predecessor; stale predecessor requests fail without mutating history. An accepted Create session is terminal for new submissions. Historical revisions and diagnostics remain inspectable. Only the current eligible revision may be accepted; old/superseded receipts cannot authorize another candidate. Define duplicate/retry behavior, state transitions and atomic publication boundaries. Keep state axes separate: custody, validation (not run, rejected, validated, validated with warnings), engineering review (pending, blocked, explicitly accepted), export. Export is an operation on an accepted revision, not a second validation or proof of runtime. No edit to accepted workspace, Extend, Revise or Repair.

Freeze a positive/negative qualification matrix and exact fixture expectations before implementing M2 custody. Identify M1 preflight gaps and wrapper responsibilities. Record all decisions and assumptions. Commit/publish checkpoint M2-01.

## 4. M2-02 — Isolated candidate custody

Implement durable local sessions and immutable candidate snapshots. Copy exact submitted YAML bytes and engineering context into a new private staging area owned by the operator; never validate mutable author-owned paths as accepted content. Make the candidate identity and parent/session binding unambiguous. Reopen persisted sessions after process restart. Never overwrite prior snapshots, validation reports or decisions; detect integrity mismatch and fail closed. No mutable shared candidate directories.

Admit only bounded inputs with known layout; retain M1 limits (40 YAML files, 128 KiB per YAML file, regular files, known mission filenames, literal ../mission scenario binding, no aliases/anchors/explicit tags) or explicitly stricter M2 transport policy. Bound total input and sidecar JSON sizes, nesting/processing and worker time; reject malformed/ambiguous JSON (duplicate keys and nonfinite numbers) and YAML duplicate keys, unsafe paths, symlinks, special files, unexpected directories/files and external references. Distinguish M2 transport policy errors from Core semantics. Do not introduce archive ingestion unless necessary; directory submission suffices. Read untrusted input safely without following links (including directory components), avoid FIFO/device blocking and check identity/size while copying. Document concurrent source mutation assumptions and do not claim a multi-file atomic source snapshot; the actual admitted bytes are authoritative. Recheck trusted snapshot hashes before and after validation and before acceptance/export. Use isolated temporary workspaces and bounded Core execution; do not claim arbitrary-code sandboxing.

Publish revisions and records atomically under documented same-filesystem assumptions, serialize mutations per session and reject conflicts. Interrupted writes must not appear as complete revisions or accepted/exported records. Define restart recovery and treatment of incomplete staging. Retain safe Core-rejected revisions with diagnostics. Transport/preflight rejection must leave existing custody unchanged; retain bounded structured rejection evidence without storing unsafe bytes. Test tampering, traversal/symlinks/special files, limits, stale parent, session isolation, persistence and interruption. Commit/publish checkpoint M2-02.

## 5. M2-03 — Core validation and feedback

Discover the exact qualified contract and its verified references through the Gateway. The consumer can inspect sections/examples without arbitrary path traversal. Verify actual installed Core provenance using M1. Reuse M1 and the existing bridge to validate only the stored revision; preserve actual Core diagnostics and their context, plus exact candidate/report/contract/Core/policy identities. Distinguish transport/preflight failure, structural failure, lint error/warning, scenario declaration failure and infrastructure failure. Never fabricate Core diagnostic codes; a timeout or crash is not a successful validation.

Persist report and diagnostic evidence without changing candidate bytes. A new author proposal after rejection becomes a new immutable revision. Expose bounded deterministic JSON for discovery, submission, validation, inspect and history; document exit/status contracts. Maintain engineering fidelity UNKNOWN and runtime NOT_RUN until separately established; no automatic human decision. Reuse M1 report shapes where applicable; any new envelope is M2 metadata, not changed canonical schemas. No new Core semantic validation engine. Commit/publish checkpoint M2-03.

## 6. M2-04 — Human acceptance and controlled export

Provide an explicit trusted-operator operation that constructs/records the M1-compatible acceptance reference and binds it to the current session, revision, exact validation report, context, Core/contract/policy, identified reviewer and decision reference/rationale. Require deliberate operator attestation of reviewed engineering fidelity for static declarations and disposition of every warning, claimed decision, material engineering issue and proposal. A valid Core report alone cannot authorize export. Reuse M1 check_acceptance and revalidation on exact trusted bytes; do not invent authenticity guarantees. Reject open authoring blockers, unconfirmed proposals, unclassified unresolved facts, missing warning dispositions, stale or mismatched records and invalid/rejected/never-validated candidates. Deferred runtime questions may remain open only with explicit operator disposition for static scope. For a mission-only candidate with no scenario, keep scenario NOT_RUN explicit and require review of that scope; no implied scenario qualification.

Acceptance is an operator-originated event in the trusted store, not an uploaded author receipt. An author cannot promote a candidate by asserting a role, forged acceptance JSON, self-declared engineering fidelity or edited status. Demonstrate application boundary and distinct-principal custody protection. An operator can of course deliberately attest to false information; source truth and authority verification remain human responsibilities, not solved by this prototype.

Export only an accepted exact revision from trusted custody to an explicit operator-selected new destination. Revalidate identities, copy unchanged YAML bytes, bind receipt/evidence to exported content separately from native workspace, verify byte identity and publish atomically without overwriting existing destinations. Concurrent destination creation, failed/incomplete export, changed evidence or stale receipt must not overwrite data or be reported as a successful export. Re-export of same accepted revision to a fresh destination may be supported; never reopen the accepted session. Commit/publish checkpoint M2-04.

## 7. M2-05 — Bounded end-to-end qualification and STOP

Run the frozen M2 matrix plus unchanged MA-00 (8) and M1 (12) regression suites, including M1 deterministic artifact regeneration and exact Core provenance. Use redistributable synthetic or public fixtures only; restricted KESTREL-EO inputs/oracles remain private. The end-to-end acceptance witness must use the actual CLI/application and Core, not mocks or a simulated flow:

1. Discover Contract 1.0.0; construct a native workspace plus engineering sidecar.
2. Submit revision 1 with an unknown scenario mode. Obtain actual OF-SCN-006 and persist rejected report; acceptance/export refused.
3. Correct the mode externally and submit revision 2 referencing revision 1; prove both snapshots and reports remain unchanged. Validate with Core.
4. Exercise a Core-valid candidate containing a declared open engineering blocker (e.g. the known demo argument-bound discrepancy); acceptance/export refused. Demonstrate separate reviewed resolution with new context/revision, not silently weakening intent or adding duplicate Core rules.
5. Exercise a warning requiring explicit disposition; prove omission prevents acceptance.
6. Reopen store in fresh process, verify history, then have a trusted operator explicitly accept eligible current revision using clearly labeled synthetic qualification decision. Prove author operations cannot create acceptance.
7. Export accepted YAML to fresh destination, compare every path and original byte hash; reject overwrite, stale binding and tampered snapshot/receipt. Demonstrate process interruption/recovery at custody/accept/export commit boundaries using deterministic fault injection and restart. Include actual distinct-principal permission test on Linux and separate-session isolation.
8. Preserve all outcomes, including intentional negative controls, infrastructure errors, unexpected failures, NOT_RUN runtime and engineering review scope. Demonstrate interface usability without any AI provider dependency.

Use one compact coherent journey plus targeted negative tests; no repeat of broad M0 campaigns, no new real AI efficacy study. Scripted correction demonstrates the Gateway interaction loop, not autonomous AI correction effectiveness. The synthetic review proves the mechanism, not independent engineering truth.

## 8. Acceptance gates and persistence discipline

| Gate | Mandatory evidence |
| --- | --- |
| G1 | Pinned baseline, source-grounded architecture, trust boundary, storage/lifecycle/API specification and frozen test matrix |
| G2 | Exact immutable custody, bounded admission, restart/recovery, safe input negative controls, session and parent integrity |
| G3 | Verified discovery, actual Core-backed validation/feedback, persisted reports, rejection and corrected revision history |
| G4 | Trusted operator acceptance, explicit engineering/warning disposition, author/OS boundary negative evidence, stale/tampered refusal, atomic no-clobber byte-identical export |
| G5 | End-to-end witness, unchanged M0/M1 regressions, M2 matrix PASS, exact final HEAD/TREE and green CI, sealed portable evidence, local reproduction instructions, REGIA review dossier |

Checkpoint each milestone in a fast-forward commit on the dedicated branch; push immediately, update Draft PR with HEAD/TREE, evidence and recovery instructions. No force push, no merge. Preserve failed attempts and qualification deviations. Keep tests proportionate to actual boundaries, not inflated counts. A mandatory failed or unavailable gate is HOLD; do not change acceptance criteria after observing results. Record honest limitations. Pin dependency/execution environment and provide reproducible qualification command on an independent Linux workstation, including how to reproduce the separate-principal test without permanently changing the user's host configuration. Preserve exact final source, evidence archive/digests, CI run identities, known gaps and recommendations for a separately authorized M3. Do not depend on transient Work workspace retention.

## 9. Explicit non-goals

No Core/Studio/adapters/Reference Mission/Studio Intelligence Lab changes; no new release, no native YAML changes, no M1 contract/schema identity changes. No database, daemon, HTTP server, MCP, remote endpoint, provider SDK, embedded LLM, UI/editor, runtime simulation, flight claims, production authentication/authorization or security assurance. No accepted-mission revision workflow, semantic duplicate, automated acceptance, unrestricted code execution or arbitrary filesystem access. No confidential mission data or private oracles in public repo. License selection pending. No new comparative AI research under M2.

**Deliver final review dossier and STOP. Do not merge. M3 and M4 require separate REGIA authorization.**
