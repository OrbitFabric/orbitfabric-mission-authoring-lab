"""Offline pilot bridge. Only isolated, bounded YAML workspaces are admitted."""
import argparse
import json
from dataclasses import asdict
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import yaml
from orbitfabric.model.loader import MissionModelLoader, REQUIRED_FILES, OPTIONAL_FILES
from orbitfabric.model.errors import MissionModelError
from orbitfabric.model.scenario_loader import ScenarioLoader
from orbitfabric.lint.engine import LintEngine

def preflight(root):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("workspace must be a real directory")
    for folder in ("mission", "scenarios"):
        p = root / folder
        if p.is_symlink() or not p.is_dir():
            raise ValueError("missing or unsafe directory: " + folder)
    files = []
    for folder in ("mission", "scenarios"):
        for p in sorted((root / folder).iterdir()):
            if p.is_symlink() or not p.is_file() or p.suffix != ".yaml":
                raise ValueError("only regular YAML files allowed: " + p.name)
            if folder == "mission" and p.name not in REQUIRED_FILES | OPTIONAL_FILES:
                raise ValueError("unknown mission file: " + p.name)
            if p.stat().st_size > 128 * 1024:
                raise ValueError("file exceeds pilot size limit")
            raw = p.read_bytes()
            # Pilot accepts plain YAML only; no aliases, anchors or explicit tags.
            for token in yaml.scan(raw):
                if isinstance(token, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken, yaml.tokens.TagToken)):
                    raise ValueError("YAML aliases, anchors and explicit tags not admitted")
            if folder == "scenarios":
                value = yaml.safe_load(raw)
                ref = value.get("mission") if isinstance(value, dict) else None
                if not isinstance(ref, dict) or ref.get("path") != "../mission":
                    raise ValueError("scenario must bind to ../mission")
            files.append({"path": p.relative_to(root).as_posix(), "sha256": sha256(raw).hexdigest()})
            if len(files) > 40:
                raise ValueError("too many files")
    return files

def validate(root):
    if version("orbitfabric") != "1.4.0":
        raise RuntimeError("wrong Core version")
    root = Path(root)
    report = {"core_version": version("orbitfabric"), "mission": {"status": "NOT_RUN"},
              "scenarios": [], "status": "REJECTED"}
    try:
        report["files"] = preflight(root)
    except (ValueError, OSError, yaml.YAMLError, RecursionError) as exc:
        report["preflight_error"] = str(exc)
        return report
    try:
        model = MissionModelLoader().load(root / "mission")
    except MissionModelError as exc:
        report["mission"] = {"status": "STRUCTURAL_FAILURE", "diagnostics": [asdict(d) for d in exc.diagnostics]}
        return report
    lint = LintEngine().run(model)
    report["mission"] = {"status": lint.result_label, "diagnostics": [asdict(d) for d in lint.findings]}
    for p in sorted((root / "scenarios").glob("*.yaml")):
        try:
            ScenarioLoader().load(p)
            item = {"file": p.name, "status": "PASSED"}
        except MissionModelError as exc:
            item = {"file": p.name, "status": "FAILED", "diagnostics": [asdict(d) for d in exc.diagnostics]}
        report["scenarios"].append(item)
    if not lint.has_errors and all(s["status"] == "PASSED" for s in report["scenarios"]):
        report["status"] = "VALIDATED_WITH_WARNINGS" if lint.warning_count else "VALIDATED"
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    result = validate(args.workspace)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["status"].startswith("VALIDATED") else 1)
