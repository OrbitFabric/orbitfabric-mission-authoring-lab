"""External file/CLI consumer of the lab contract and validation bridge."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import yaml


def section(directory, index, filename):
    raw = (directory / filename).read_bytes()
    if hashlib.sha256(raw).hexdigest() != index["sections"][filename]["sha256"]:
        raise ValueError(f"section hash mismatch: {filename}")
    return json.loads(raw)


def write_yaml(path, value):
    path.write_text(yaml.safe_dump(value, sort_keys=False), encoding="utf-8")


def construct(directory, output):
    index = json.loads((directory / "contract.json").read_bytes())
    layout = section(directory, index, "layout.json")
    schema = section(directory, index, "mission.schema.json")
    # Synthetic engineering brief. Empty inventories and policy selections are intentional.
    facts = {"spacecraft": {"id": "test-cube", "name": "Static fixture", "class": "cubesat",
                            "model_version": "0.1.0"},
             "subsystems": [], "modes": {"READY": {"description": "Review mode", "initial": True}},
             "mode_transitions": [], "telemetry": [], "commands": [], "events": [],
             "faults": [], "packets": [], "policies": {p: {"allowed_values": []}
             for p in ("persistence", "downlink_priority", "command_risk")}}
    mission = output / layout["mission_directory"]
    scenarios = output / layout["scenario_directory"]
    mission.mkdir(parents=True)
    scenarios.mkdir()
    for filename, envelope in layout["mission_files"].items():
        if envelope["presence"] == "required":
            values = {}
            for key in envelope["keys"]:
                if key not in schema["properties"]:
                    raise ValueError("unrecognized domain")
                values[key] = facts[key]
            write_yaml(mission / filename, values)
    scenario = scenarios / ("review" + layout["staging"]["suffix"])
    write_yaml(scenario, {"scenario": {"id": "check-ready", "name": "Review"},
               "mission": {"path": layout["staging"]["mission_path"]},
               "initial_state": {"mode": "READY"}, "steps": [{"t": 0, "expect_mode": "READY"}]})
    return scenario


def bridge(candidate, expected_exit):
    proc = subprocess.run([sys.executable, "-m", "prototype.validate", str(candidate)],
                          capture_output=True, text=True)
    if proc.returncode != expected_exit:
        raise RuntimeError(f"unexpected bridge exit {proc.returncode}: {proc.stderr} {proc.stdout}")
    return json.loads(proc.stdout)


def run(core, artifact, output):
    subprocess.run([sys.executable, "-m", "m1.contract", "verify", str(core), str(artifact)],
                   check=True, capture_output=True)
    for label in ("positive", "negative"):
        workspace = output / label
        scenario = construct(artifact, workspace)
        if label == "negative":
            declaration = yaml.safe_load(scenario.read_bytes())
            declaration["initial_state"]["mode"] = "MISSING"
            write_yaml(scenario, declaration)
        report = bridge(workspace, 0 if label == "positive" else 1)
        if label == "positive":
            assert report["status"] == "VALIDATED"
        else:
            assert any(item["code"] == "OF-SCN-006" for s in report["scenarios"]
                       for item in s["diagnostics"])
        (output / (label + ".json")).write_text(json.dumps(report, indent=2) + "\n")
    (output / "review.json").write_text(json.dumps({"human_acceptance": "PENDING",
         "runtime": "NOT_RUN", "engineering_fidelity": "UNKNOWN"}, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("core", "artifact", "output"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    run(args.core, args.artifact, args.output)
