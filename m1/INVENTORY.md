# M1 authority and design freeze

Lab parent 64f1ce745167db0c775cb54a9dbc607b1206bbf8. Core 8037759580f251714b3d0ddd9b5ed7058e161d3c. The explicit release in the dedicated Work handoff follows Architecture Lab #228 comment 7525951819. M0 results and evidence retain their original scope.

| Exposed element | Authority | Pinned source and scope |
|---|---|---|
| Mission file inventory and expected keys | GENERATED_FROM_CORE | src/orbitfabric/model/loader.py REQUIRED_FILES / OPTIONAL_FILES. Nine mandatory files and four extensions. Each present file requires every mapped key. |
| Merged mission shape, nested properties, native aliases, defaults | GENERATED_FROM_CORE | model/mission.py MissionModel and reachable Pydantic types. Schema serialization exposes literal defaults. Factory defaults require field introspection. JSON Schema cannot express every accepted coercion. |
| Scenario shape | GENERATED_FROM_CORE | model/scenario.py ScenarioModel and model/scenario_loader.py REQUIRED_SCENARIO_KEYS. Custom step action validator exceeds structural schema. |
| File/path convention and binding | OBSERVED_CORE_BEHAVIOR | ScenarioLoader.load / _resolve_mission_path. Relative to declaration parent or absolute, then load referenced mission. Name and ID are strings. Direct loader accepts an independent filename. |
| Workspace staging | LAB_POLICY | prototype/validate.py preflight. mission/ and scenarios/, literal ../mission, regular .yaml files, bounded size/count, plain YAML tokens. |
| Domain descriptions and diagnostic tables | DOCUMENTED_REFERENCE | docs/reference/mission-model-v0.1.md, lint-rules-v0.1.md and the four extension references. Documentation can exceed implementation. |
| Structural errors, reference checks, semantic lint | GENERATED_FROM_CORE | model/{errors,loader,scenario_loader}.py and lint/{finding,engine,rules_*}.py. Code occurrence alone is not exercised behavior. Preserve severity and context actually returned. |
| Consumer and qualified code observations | OBSERVED_CORE_BEHAVIOR | Actual pinned loaders and lab bridge; corroborate with test_model_loader, test_lint_engine, test_scenario_loader and CLI tests in Core. |
| Example locators | GENERATED_FROM_CORE | Pinned examples/demo-3u, by file/domain, with blob digests. |
| Context, validation policy, exact revision and acceptance record | LAB_POLICY | Sidecars outside YAML, canonical JSON and SHA-256. Successful validation creates no human decision. |
| Fidelity, runtime, unexercised semantic branches | UNRESOLVED | Core checks a known subset of cross-domain IDs. No truth oracle for source intent. Runtime timing, recovery and expectations need separate evidence. |

Core #273 D01 documents a stricter identifier convention than enforced for spacecraft. D02's single-key rule conflicts with the modes envelope. D03 omits the required mission binding. Historical codes OF-ID-002/003 have no identified emitter. MA-00C found engineering inconsistencies that survive structural and lint validation. Engineering-required facts can be schema optional. None of these observations changes the native model.

Design: a portable manifest indexes sections, source paths and digests, with a separate lab trust pin. Verify actual import location, installed files, source revision and referenced bytes before generation. Generate validation-mode schemas directly. Derive per-file properties from the merged schema and loader map. Reuse the existing MA-00 bridge. Separate receipts bind content, policy and the exact engineering context. Measure each claim in the matrix before requesting M2.
