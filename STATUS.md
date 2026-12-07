# Research status

Date: 2026-12-07

**ACTIVE / MA-00A PREPARATION QUALIFIED / BLIND TRIALS NOT RUN / NO PRODUCT IMPLEMENTATION**

- Core v1.4.0 pinned to 8037759580f251714b3d0ddd9b5ed7058e161d3c.
- Experimental discovery, validation bridge and strict independent comparator implemented.
- Public smoke at lab commit 4ff01bf055e719d47beaabd90dc93f75271b7d26: [PASS](https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab/actions/runs/47843140089), including four comparator unit tests, real Core demo lint/scenario declaration, discovery, bridge validation and self-comparison.
- First synthetic engineering source pack and evaluator-only reference preserved separately in restricted Architecture Lab custody; not available in this public repository.
- Restricted CI: PASS for reference structural load, lint without warnings, both scenario declarations, self-comparison, valid-but-wrong threshold control and invalid scenario command reference control. Details and custody evidence in private governance issue #228. No scenario execution or native runtime result claimed.
- Pilot protocol: [MA-00A](experiments/MA-00A.md). No independent AI authoring trial or comparative benefit result yet.

Next: freeze independent source review, prepare isolated A/B/C authoring environments and execute the blind trials with the prescribed budgets. No oracle access by authoring agents. Stop at MA-00 review; no automatic M1 authorization.

Limitations: strict comparison requires human source adjudication for legitimate alternate representations; pilot bridge assumes immutable isolated inputs and is not a production sandbox. Dependency resolution is recorded in CI, not a fully locked environment.

No change to the existing Studio visual, intelligence or main roadmap gates. License selection remains pending.
