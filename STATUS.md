# Research status

Date: 2026-12-08

**M0 CLOSED / PASS. M1 CLOSED / PASS / REGIA ACCEPTED. M2 architecture accepted / mandate prepared / execution HOLD. M3 and M4 locked.**

- Core v1.4.0 pinned to 8037759580f251714b3d0ddd9b5ed7058e161d3c.
- Experimental discovery, validation bridge and strict comparator implemented and qualified.
- [MA-00A Pilot 01](experiments/ma00a/PILOT-01-RESULT.md): three exact matches, 201/201 leaves each.
- [MA-00A Pilot 02](experiments/ma00a/pilot02/PILOT-02-RESULT.md): three exact matches, 1468/1468 leaves each, eight scenario declarations per arm. Distinct human sign-off not recorded before exposure.
- [MA-00B Pilot 01](experiments/ma00b/pilot01/PILOT-01-RESULT.md): explicit missing facts, 36/36 initial points, three correct abstentions, 9/9 resolutions, 4404/4404 exact normalized matches.
- [MA-00C Pilot 01](experiments/ma00c/pilot01/PILOT-01-RESULT.md): conflicting sources, three qualified negative controls, 36/36 initial points, three correct abstentions, 9/9 resolutions, 4404/4404 exact normalized matches. Potential scope overblocking in C did not persist. All six stage evidence seals and 63/63 YAML custody checks PASS.
- Cumulative: twelve completed VALIDATED workspaces, 78/78 scenario declarations, 13815/13815 normalized leaves, zero corrective iterations, no runtime execution.
- Contract Quality Feedback: Core #273; secondary insight, not an expanded mandate.
- [M0 research review dossier](experiments/M0-REVIEW.md): REGIA accepted M0 and approved preparation of bounded M1 investigation on 2026-12-08; [final M0 CI PASS](https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab/actions/runs/48120257139).
- M1 accepted after repository review and independent NewMac reproduction. [PR #1](https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab/pull/1) merged with exact qualified tree. See [closure receipt](m1/REGIA-CLOSURE.md) and [review dossier](m1/REVIEW.md). [M2 execution mandate](experiments/M2-EXECUTION-MANDATE.md): local filesystem Gateway design accepted, explicit execution release pending.

Limitations: two synthetic fixtures, KESTREL-EO reused, n=1 per arm per condition, same-author sources/oracles, no comparative superiority or actual rejection-feedback cycle, no silent omission detection, no provider-general or runtime claims. Model configuration and performance metrics not fully recorded; context isolation not a tool sandbox; strict comparator not universal equivalence. Raw evidence in operator local custody; restricted fixtures and oracles remain private.

No changes to Studio or Core. License selection remains pending.
