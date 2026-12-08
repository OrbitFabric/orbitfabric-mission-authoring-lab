"""Write reproducible public M1 controls, receipts and native YAML examples."""
import argparse
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_STORED

import yaml

from m1 import binding, consumer, contract
from m1.review_fixture import context, synthetic_reference
from prototype.validate import validate


def save(directory, name, value):
    (directory / name).write_bytes(contract.encode(value))


def probes(artifact, root):
    scenario = consumer.construct(artifact, root)
    original = scenario.read_bytes()
    reports = {"clean": validate(root)}
    declaration = yaml.safe_load(original)
    consumer.write_yaml(scenario, dict(declaration, initial_state={"mode": "MISSING"}))
    reports["unknown-mode"] = validate(root)
    consumer.write_yaml(scenario, dict(declaration, mission={"path": "./../mission"}))
    reports["noncanonical-path"] = validate(root)
    scenario.write_bytes(original)
    modes = root / "mission/modes.yaml"
    data = yaml.safe_load(modes.read_bytes())
    data["modes"]["READY"]["initial"] = False
    consumer.write_yaml(modes, data)
    reports["no-initial-mode"] = validate(root)
    data["modes"]["READY"]["initial"] = True
    consumer.write_yaml(modes, data)
    mission = root / "mission"
    consumer.write_yaml(mission / "subsystems.yaml", {"subsystems":[{"id":"obc","name":"OBC","type":"core","criticality":"low"}]})
    consumer.write_yaml(mission / "events.yaml", {"events":[{"id":"boot","source":"obc","severity":"info","description":"Boot"}]})
    reports["event-warnings"] = validate(root)
    (mission / "spacecraft.yaml").unlink()
    reports["missing-spacecraft"] = validate(root)
    return reports


def observations(reports):
    observed = {}
    for case, report in reports.items():
        observed[case] = {"bridge_status": report["status"],
                          "preflight_error": report.get("preflight_error"),
                          "emissions": report["mission"].get("diagnostics", []) +
                          [d for s in report["scenarios"] for d in s.get("diagnostics", [])]}
    return observed


def write_archive(source, path):
    with ZipFile(path, "w") as archive:
        for member in sorted(p for p in source.rglob("*") if p.is_file()):
            info = ZipInfo(member.relative_to(source).as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, member.read_bytes(), compress_type=ZIP_STORED)


def collect(core, artifact, output):
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        example = work / "external"
        consumer.run(core, artifact, example)
        reports = probes(artifact, work / "probes")
        observed = observations(reports)
        if observed != json.loads((artifact / "observed-codes.json").read_bytes()):
            raise ValueError("published observations differ from current Core emission")
        save(output, "probe-reports.json", reports)
        ctx = context(contract.verify(artifact, core)["content_sha256"])
        candidate = example / "positive"
        bound, report = binding.inspect_candidate(candidate, core, artifact, ctx)
        acceptance = synthetic_reference(bound, report, ctx)
        binding.check_acceptance(candidate, core, artifact, ctx, bound, report, acceptance)
        for label, obj in (("engineering-context", ctx), ("candidate", bound),
                           ("validation-report", report), ("synthetic-acceptance", acceptance)):
            save(example, label + ".json", obj)
        write_archive(example, output / "consumer-and-bindings.zip")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("core", "artifact", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    collect(args.core, args.artifact, args.output)
