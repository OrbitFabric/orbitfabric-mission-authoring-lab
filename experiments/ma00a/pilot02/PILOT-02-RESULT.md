# MA-00A | Pilot 02 result

Date: 2026-12-08. PASS for bounded declarative reconstruction. Incremental efficacy of discovery or corrective feedback remains unestablished.

## Configuration and custody

- Core v1.4.0: 8037759580f251714b3d0ddd9b5ed7058e161d3c.
- Lab execution: ff088d1d29772e061ccb92c176171f7950e212a9.
- Corrected pre-trial synthetic fixture and oracle: restricted Architecture Lab custody, issue #228. The initial fixture was rejected by Core; a documented synthetic command-risk correction was made in source and oracle before agent exposure.
- Public CI [PASS](https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab/actions/runs/48032834397); restricted qualification PASS (six unit tests, 13 mission files, 8 scenario declarations, 72 steps, two data-flow declarations, self-comparison, valid-but-wrong product-size control, invalid cross-reference control, kit generation and B/C byte identity).
- Local Python 3.11.2; six unit tests PASS; frozen oracle VALIDATED and 1468/1468 self-comparison. All 63 submitted YAML files verified against archive bytes and recorded validation hashes. Original ZIPs, notes and sealed comparison reports verified by operator.
- A: human reference and format examples; B: same plus discovery; C: byte-identical input to B plus conditional Core feedback. A/B/C first submissions preserved; no feedback needed.
- Source-to-oracle reparse matched all 14 top-level mission keys and all 8 scenarios/72 ordered steps before trial A. This was performed by the same assistant that designed the fixture. A distinct independent human engineering sign-off was not recorded before A started, a deviation from the protocol.

## Results

| Metric | A | B | C |
| --- | ---: | ---: | ---: |
| Core first-submission status | VALIDATED | VALIDATED | VALIDATED |
| Errors / warnings | 0 / 0 | 0 / 0 | 0 / 0 |
| Scenario declarations | 8/8 | 8/8 | 8/8 |
| Corrective iterations | 0 | 0 | 0 |
| Expected normalized leaves | 1468 | 1468 | 1468 |
| Matched | 1468 | 1468 | 1468 |
| Missing / extra / different | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Exact match | true | true | true |
| Comparator exit | 0 | 0 | 0 |
| YAML hashes identical to A | 21/21 | 21/21 | 1/21 |

All candidates reproduce the same normalized model despite C differing textually in 20 of 21 files. Total 4404/4404 matched leaves. No simulation or runtime qualification.

## Qualitative findings

The supplied authoring notes identify shared themes: payload lifecycle initialization vs recovery preconditions; overlapping EPS fault conditions; fault timing/arbitration/rearming; recovery outside listed modes; coordination between base FDIR and autonomy/recovery contracts; command source/contact context; telemetry/mode initialization; data-flow eligibility vs actual selection; limits of runtime semantics. A/B/C group these into 9/7/9 items respectively; counts are not a quality ranking. B/C explicitly cite discovery shapes/defaults. No evidence that these notes prove an execution failure; the issues are source-level gaps or questions for future contract investigation. Do not repair the frozen candidate or fixture to resolve them retrospectively.

Contract Quality Feedback is a secondary research insight: external authoring can expose ambiguities and discrepancies in the contract. Human triage must distinguish docs defects, actual Core defects, missing engineering inputs and author errors. Core [#273](https://github.com/OrbitFabric/orbitfabric/issues/273) tracks confirmed documentation discrepancies from Pilot 01, not a new product requirement.

## Decision proposal

Close Pilot 02 as PASS and the MA-00A complete-source feasibility slice as sufficient for progression to negative-source experiments. Across two fixtures: six of six first submissions VALIDATED, 30/30 scenario declarations, 5007/5007 normalized leaves, zero corrections. Leaf counts are not independent engineering requirements or statistical samples.

Both pilots reached a ceiling. No measurable improvement in correctness from discovery, no exercise of iterative correction, and no provider-general or statistical inference. Exact model/effort, elapsed times, token counts and full transcripts have not been recorded in this dossier. Raw evidence remains with the operator; this is a summary of supplied terminal evidence, not an independently executed or signed qualification. No independent proof of context isolation beyond the stated protocol.

Next: MA-00B incomplete sources; assess explicit abstention, missing information localization, bounded clarification and preservation of known facts. MA-00C conflicting sources follows. Pre-register withheld/conflicting facts and scoring before exposure; do not force a complete Core-valid model when information is insufficient. No M1 promotion or Core/Studio changes.
