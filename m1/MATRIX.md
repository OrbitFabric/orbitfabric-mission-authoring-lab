# Frozen qualification matrix

Frozen before candidate implementation. All rows mandatory. Core pin and authority paths are in INVENTORY.md. Demo means pinned examples/demo-3u. Mini means a synthetic spacecraft with hyphenated ID, class cubesat, one initial mode READY, empty collections, declared policy lists and a scenario with an expect_mode READY step. Use temporary copies. Each row has an independent regression assertion.

| ID | Input or mutation | Expected observable and reason |
|---|---|---|
| Q01 | Installed distribution vs exact Git tree, wrong HEAD, wrong version and altered installed source | Exact match passes, each mismatch fails before extraction. |
| Q02 | Enumerate required/optional maps against loader; load Demo with each extension absent through mission loader | Nine plus four, every envelope mapped; optional absence structurally loads. Remove required spacecraft file: OF-SYN-002. |
| Q03 | Compare both emitted schemas to Core; inspect class, from, Mode.initial, scenario dispatch and factory fields; mini modes without mode_transitions or with extra key | Identical validation schemas, native aliases/defaults and requiredness. OF-STR-001/002 for bad envelopes. |
| Q04 | Mini valid relative, equivalent absolute mission path, missing mission key, invalid initial mode, step without action and filename distinct from ID | Core resolves both paths; staging accepts only canonical relative binding. Direct loader rejects missing binding and missing action. Unknown mode yields OF-SCN-006. |
| Q05 | Clean mini, no initial mode, missing spacecraft file, unknown scenario mode and noncanonical staging path | Separate structure/lint/scenario/preflight outputs; OF-MODE-001, OF-SYN-002 and OF-SCN-006 emitted with severity/context. Distinguish documented-only OF-ID-002/003. |
| Q06 | Mini hyphenated ID, conflicting source assertion about spacecraft class, generic single-key modes and missing scenario mission | D01 accepted; independent engineering claim differs despite Core validity. D02/D03 rejected in Q03/Q04. Runtime remains NOT_RUN. |
| Q07 | Generate twice in unrelated directories; verify pinned documentation and examples; alter/remove section or source reference, change manifest digest | Equal bytes and digests; each integrity error rejected. |
| Q08 | Bind mini with a pending human decision, then explicit synthetic decision. Change one YAML comment, rename scenario, change context, contract, Core, policy or report | Every stale binding rejected; absent human decision never yields acceptance. |
| Q09 | Source evidence, default pointer, proposal, unresolved blocker, deferred runtime question, explicit historical resolution, missing authority, undisposed warning | Enforce disposition evidence and allowed transitions, retain historical record; blocker and unresolved warning prevent acceptance reference, deferred alone permits static review. |
| Q10 | Consumer reads indexed layout, writes mini native YAML, submits clean and unknown-mode variants | Capture actual positive and negative reports and explicit pending-human boundary. |
| Q11 | Run original tests without edits plus M1 tests and final push CI | All pass on exact final tree. No MA-00 campaigns or simulation. |

Recover from each Git checkpoint in sequence. A failed assertion remains visible with the repair and rerun. No redefinition of these expectations after observation.
