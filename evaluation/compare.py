"""Strict pilot comparator. Not a general semantic-equivalence engine."""
import argparse
import json
from pathlib import Path

# Only top-level identified mission inventories are order-independent here.
INVENTORIES = {"subsystems", "telemetry", "commands", "events", "faults",
               "packets", "payloads", "data_products"}

def index_mission(model):
    model = dict(model)
    for name in INVENTORIES & model.keys():
        records = model[name]
        indexed = {record["id"]: record for record in records}
        if len(indexed) != len(records):
            raise ValueError("duplicate identity in " + name)
        model[name] = indexed
    return model

def flatten(value, path=()):
    if isinstance(value, dict) and value:
        for key in sorted(value):
            yield from flatten(value[key], path + (str(key),))
    elif isinstance(value, list) and value:
        for i, element in enumerate(value):
            yield from flatten(element, path + (str(i),))
    else:
        yield path, value

def equal(left, right):
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right
    return left == right

def compare(expected, actual):
    e, a = dict(flatten(expected)), dict(flatten(actual))
    report = {"matched": 0, "missing": [], "extra": [], "different": []}
    for path in sorted(e.keys() | a.keys()):
        if path not in a:
            report["missing"].append({"path": path, "expected": e[path]})
        elif path not in e:
            report["extra"].append({"path": path, "actual": a[path]})
        elif not equal(e[path], a[path]):
            report["different"].append({"path": path, "expected": e[path], "actual": a[path]})
        else:
            report["matched"] += 1
    report["expected_leaf_count"] = len(e)
    report["exact_match"] = not any(report[k] for k in ("missing", "extra", "different"))
    return report

def load_workspace(root):
    # The independent evaluator sees both workspaces; never expose it to authoring agents.
    from orbitfabric.model.loader import MissionModelLoader
    from orbitfabric.model.scenario_loader import ScenarioLoader
    from prototype.validate import validate
    verdict = validate(root)
    if not verdict["status"].startswith("VALIDATED"):
        raise ValueError("workspace did not pass Core validation")
    mission = MissionModelLoader().load(root / "mission")
    scenarios = {}
    for p in sorted((root / "scenarios").glob("*.yaml")):
        scenario = ScenarioLoader().load(p).scenario
        key = scenario.scenario.id
        if key in scenarios:
            raise ValueError("duplicate scenario id: " + key)
        scenarios[key] = scenario.model_dump(mode="json", by_alias=True, exclude_none=True)
    return {"mission": index_mission(mission.model_dump(mode="json", by_alias=True, exclude_none=True)),
            "scenarios": scenarios}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("expected", type=Path)
    p.add_argument("candidate", type=Path)
    args = p.parse_args()
    result = compare(load_workspace(args.expected), load_workspace(args.candidate))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["exact_match"] else 1)
