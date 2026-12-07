# MA-00A | Blind reconstruction pilot

Preparation checkpoint, 2026-12-07. Core v1.4.0 pinned to 8037759580f251714b3d0ddd9b5ed7058e161d3c. A new small thermal-monitoring mission is held in the private Architecture Lab experiment custody. Agent input and evaluator-only reference are separate; do not provide the agent repository access or this evaluator's expected workspace. No answer is stored in this public lab.

## Run setup (Linux, Python 3.11 or 3.12)

From lab root, with a network-enabled shell:

~~~bash
git clone https://github.com/OrbitFabric/orbitfabric.git ../ma00-core
git -C ../ma00-core checkout --detach 8037759580f251714b3d0ddd9b5ed7058e161d3c
test "$(git -C ../ma00-core rev-parse HEAD)" = 8037759580f251714b3d0ddd9b5ed7058e161d3c
python3 -m venv .venv
. .venv/bin/activate
pip install ../ma00-core
python --version
pip freeze
orbitfabric --version
orbitfabric lint ../ma00-core/examples/demo-3u/mission --json /tmp/ma00-smoke-lint.json
orbitfabric validate scenario ../ma00-core/examples/demo-3u/scenarios/battery_low_during_payload.yaml
python -m unittest discover -s tests -v
python -m prototype.discovery > /tmp/ma00-discovery.json
~~~

For isolated workspace validation: python -m prototype.validate PATH. For independent strict comparison: python -m evaluation.compare EXPECTED CANDIDATE. Keep both evaluation output and oracle away from agent. Both tools use version-pinned internal Core APIs experimentally. The comparison normalizes top-level identified entity ordering and Core defaults but does not recognize all equivalent semantic representations; adjudicate differences against sources before scoring invention or omission. It intentionally retains scenario step order and nested lists. It is not a general equivalence proof.

## Arm protocol

Same source pack, client/model configuration, initial prompt and final output budget. A receives pinned human reference docs; B receives discovery JSON plus the same semantic reference content; C receives B plus at most three feedback iterations (four submissions total). No answer, repository access or external search. Save every submission and exact diagnostic exchange. Arm order and repetitions recorded; pilot n=1 per arm is exploratory, not statistical evidence. Final evaluation runs independently for all arms; execute scenarios separately if desired. Distinguish invalidity, strict comparator deviations, source-fidelity judgments, and unavailable measurements.

The experimental validator assumes isolated, immutable inputs and a bounded worker. It is not a production sandbox, does not yet issue acceptance receipts, and does not guarantee rejection of all adversarial YAML. No remote endpoint. Preflight rules deliberately narrow this pilot to canonical relative scenario references. If preflight fails, preserve the original failure rather than repair silently.

Status: preparation only; independent real-Core execution and blind trials not yet evidenced.
