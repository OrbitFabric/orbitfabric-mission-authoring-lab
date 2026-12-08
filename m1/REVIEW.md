# M1 REGIA review dossier

**Recommend GO for a separately authorized M2.** The Create authoring contract has passed the frozen consistency checks against Core 1.4.0. An external file/CLI consumer constructed native mission and scenario YAML, obtained a real positive result and a real rejection, and stopped at a pending engineering decision. REGIA retains the M2 decision. The exact final revision, CI URLs and observed conclusions are recorded in Draft PR #1. The M1 CI archive includes this dossier, the exact checkout identity, dependencies, regenerated contract, validation reports, portable examples, original test logs and a SHA-256 manifest.

[Draft PR #1](https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab/pull/1) · [Mandate](../experiments/M1-EXECUTION-MANDATE.md) · [REGIA release](https://github.com/OrbitFabric/OrbitFabric-Architecture-Lab/issues/228#issuecomment-7525951819)

## Gate disposition

| Gate | Decision and independently inspectable evidence |
|---|---|
| G1 | PASS. Exact Core HEAD, TREE, 97 installed files matched to Git blobs. Authority inventory and Q01-Q11 frozen at M1-01. |
| G2 | PASS. Format 1.0.0, 14 artifact files. Generation in separate directories and on CI reproduced the published bytes. Missing or modified inputs rejected. |
| G3 | PASS. Four research schemas and disposition policy. Fresh synthetic decision verified. Changed bytes, paths, policy, context, Core, contract and report each invalidated the binding. |
| G4 | PASS. Eight original tests and twelve M1 tests, all passed locally and in the qualification workflow. Actual warnings, structural, lint, scenario and staging rejections preserved. |
| G5 | Exact-revision gate. Use the final PR receipt and the matching green M1 and MA-00 push runs. The CI package includes revision.txt and SHA256SUMS. A failing or absent final run means HOLD. |

## Baselines and recovery

Branch `research/m1-authoring-contract`. Recover by checking out the full commit from the table or final PR receipt. Each commit is a fast-forward descendant of the mandate publication. M0 checkpoint `aa828061dda36e5346356ad82d83fdaede49db7c`, tree `5b0966c5acc15735cfc045bb7f3caffa11a9565f`. M0 results and source tests retain their original bytes.

| Milestone | HEAD | TREE |
|---|---|---|
| Mandate | 64f1ce745167db0c775cb54a9dbc607b1206bbf8 | 983a4265307dd87c518f23a8d823dfdc44190091 |
| M1-01 | 05f7583cb377ebfeb184188fca9c0d455a14013e | a3c6e62adae4d95b060f433cb4468829a851d59d |
| M1-02 | aea1bb8c965e44951b7d6a23708eba2de7018886 | 74b15fa9412594a91fb7edde55080ca2a1ab8415 |
| M1-03 | 79217828074256f8625946dda80c690890d3c3b2 | 538cd694c7e936693df95068c124df6047a6a1d8 |
| M1-04 | 117a47e9805dbb3d56ad05f255d6c2f5c43cbb71 | 31b38cb790e0efbc3f50162366b2ebb64d398b7e |
| M1-05 | Final PR receipt and CI revision.txt, line 1 | Same receipt, revision.txt, line 2 |

[M1-04 qualification CI](https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab/actions/runs/48128531250) · [M1-04 regression CI](https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab/actions/runs/48128530932)

## Contract identity

| Object | Identity |
|---|---|
| Core 1.4.0 commit | 8037759580f251714b3d0ddd9b5ed7058e161d3c |
| Core tree | 20e7d826e6ec74adcd7a4b9f7a9f50892ddebb0d |
| Installed package file-set SHA-256 | 4d3be31cd774fc4c9130361b38456fbcded70def79197cf6ac2238725c7e566c |
| Contract content SHA-256 | 332d9da4beb719a7c4d655c7e5e5aa82b5e9c6a886153da863334c7ab35e5d69 |
| Serialized contract.json SHA-256 | 6a8ed5d74f2dcad12a637436e15bb4d60ad2276c15ba8cbf49a63e086da65109 |
| Consumer and bindings ZIP SHA-256 | 1be64d76736b523112cb04abcc50ee299e58eaad5e8f1eb0b1dc92cc8582c8ce |
| Raw diagnostic probe reports SHA-256 | 8d196d6d34de3709eec9d0f838bfb567962bff12c7e84099c3c919c6172154f1 |
| Frozen matrix SHA-256 | f9d4ac0ef2322e9f44f7b10194a143bb11cf32e10c741f86f4800cf61f204062 |

[Entry point](artifact/contract.json) · [Format and digest specification](FORMAT.md) · [Authority inventory](INVENTORY.md) · [Core build and installation evidence](evidence/core-install.txt) · [All artifact and evidence hashes](SHA256SUMS)

## Frozen matrix outcomes

| ID | Outcome | Observation |
|---|---|---|
| Q01 | PASS | Correct wheel verified. Wrong Git revision, distribution version and altered installed source each rejected. |
| Q02 | PASS | Nine required files and four optional extensions matched the loader. Omission of each extension loaded structurally. Removing spacecraft.yaml emitted OF-SYN-002. |
| Q03 | PASS | Both complete schemas compared to the Core model export. Class/from aliases, defaults, required fields and all 13 per-file schemas checked. Missing/extra modes keys and mistyped fields rejected. |
| Q04 | PASS | Absolute and scenario-relative mission references loaded directly. Staging rejected noncanonical binding. Filename differed from ID. Missing binding, actionless step, missing mission and unknown mode produced Core diagnostics. |
| Q05 | PASS | Catalogue reconciled 90 distinct implementation codes with model/lint source. Of 115 indexed identities, 25 were found only in the two indexed documents. The observation section records five distinct native codes across six controls, with exact severity, context and messages from this run. |
| Q06 | PASS | Hyphenated spacecraft ID loaded. Synthetic cubesat declaration remained Core-valid against a conflicting microsatellite source assertion. In the public data-flow demo, duration_s=601 exceeded the declared command maximum of 600 and still validated. Runtime NOT_RUN. |
| Q07 | PASS | Independent directories and exact artifact bytes matched. Corrupted digest, absent/altered sections, documentation and example references rejected. |
| Q08 | PASS | Fresh synthetically authored reference verified. Missing decision and modified paths, bytes, report, policy and other identities rejected. |
| Q09 | PASS | Historical contradiction retained after authorized resolution. Deferred runtime question allowed static review. Open blockers, pending proposals, invalid default provenance and undisposed warnings rejected. |
| Q10 | PASS | Separate CLI consumer wrote nine required files and a scenario. Positive PASSED. Negative OF-SCN-006 included the check-ready scenario ID. Human decision PENDING in both authoring journeys. |
| Q11 | PASS on qualification checkpoint | Existing suite 8/8, new suite 12/12. Final checkout repeats both and compares the deterministic example archive and reports. See final PR receipt. |

[Frozen inputs and expectations](MATRIX.md) · [Core controls](tests/test_contract.py) · [Revision controls](tests/test_binding.py) · [Original suite log](evidence/ma00-tests.txt) · [M1 suite log](evidence/m1-tests.txt) · [Raw bridge reports](evidence/probe-reports.json) · [Portable native workspaces, decisions and receipts](evidence/consumer-and-bindings.zip)

## Reproduction on a REGIA workstation

Use Bash, Git and CPython 3.12. Run from a fresh parent directory. Replace FINAL_HEAD with the full SHA in the final PR receipt. The tests use temporary workspaces. The qualification script requires a fresh output directory and writes the dependency inventory and the tested HEAD and TREE there.

```bash
git clone --branch research/m1-authoring-contract https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab.git lab
git -C lab checkout --detach FINAL_HEAD
git clone https://github.com/OrbitFabric/orbitfabric.git core
git -C core checkout --detach 8037759580f251714b3d0ddd9b5ed7058e161d3c
python3.12 -m venv venv
source venv/bin/activate
cd lab
python -m pip install -c m1/requirements.txt ../core
sha256sum -c m1/SHA256SUMS
bash m1/qualify.sh ../core ../m1-review
python -m m1.consumer ../core m1/artifact ../external-example
```

Open positive.json, negative.json and review.json from external-example. Extract consumer-and-bindings.zip to inspect the separate engineering-context, candidate, validation-report and synthetic-acceptance records. The latter is explicitly authored qualification data. No consumer command grants acceptance. CI records actual runner packages and its checkout in its downloadable evidence.

## Limitations, decisions and deviations

No mandatory test was skipped or observed failing in the local M1-04 qualification or its CI. Deliberate negative results are part of PASS. Runtime execution, real-mission generalization, provider comparison, silent omission detection and iterative AI correction were NOT RUN. M0's 12 workspaces and 78 declaration validations are historical evidence. A Core-valid declaration can conflict with its source. External source authenticity, completeness, engineer authority and operational security remain outside this consistency check. Concurrent workspace mutation is outside the quiescent-input policy.

Implementation choices within mandate: lab contract version 1.0.0, JSON with deterministic SHA-256, one local entry point, file-level schemas referencing merged Core properties, explicit factory defaults, Python 3.12 with recorded extraction dependencies, and separate sidecars. Code locations in the catalog come from static extraction; only probe emissions are classified as observed. The Python loader/lint interfaces are pinned internal dependencies. Format or dependency changes require renewed qualification. The existing bridge staging limits are inherited. Warning dispositions bind each distinct warning by digest. An open runtime-only question retains its history and scope. No engineering decision for a real candidate was made here.

Direct Git HTTPS write lacked a CLI credential. Published each checkpoint through GitHub git objects using the exact locally staged tree, a parent lease and fast-forward ref updates. Re-fetched each published checkpoint for verification. The final SHA and post-push CI verdict live in the PR and CI evidence to avoid a self-referential commit. License selection remains pending. Stop for REGIA review.
