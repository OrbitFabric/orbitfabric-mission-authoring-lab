"""Generate and independently verify the M1 file-exchange contract."""
import argparse
import ast
from dataclasses import fields
from hashlib import sha1, sha256
from importlib import metadata
import json
from pathlib import Path
import re
import subprocess
import sys

from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
PIN = json.loads((ROOT / "baseline/core.json").read_text())
MODEL = "src/orbitfabric/model/"
LINT = "src/orbitfabric/lint/"
DOCS = "docs/reference/"
REFERENCES = [
    "mission-model-v0.1", "lint-rules-v0.1", "lint-rule-code-stability",
    "scenario-declaration-surface", "payload-contract-model", "data-product-contract-model",
    "contact-downlink-contract-model", "commandability-contract-model", "cli-contract-v1",
]


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def digest(data):
    return sha256(data).hexdigest()


def identity(value):
    return digest(encode(value))


def git(core, *args):
    return subprocess.check_output(["git", "-C", str(core), *args])


def tracked(core):
    listing = git(core, "ls-tree", "-r", "-z", "HEAD").decode()
    result = {}
    for entry in listing.split("\0"):
        if entry:
            header, name = entry.split("\t", 1)
            result[name] = header.split()[2]
    return result


def checked_bytes(path, oid):
    data = path.read_bytes()
    if sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() != oid:
        raise ValueError(f"Git blob mismatch: {path.name}")
    return data


def provenance(core):
    import orbitfabric
    if git(core, "rev-parse", "HEAD").decode().strip() != PIN["commit"]:
        raise ValueError("Core revision mismatch")
    dist = metadata.distribution("orbitfabric")
    if dist.version != PIN["version"] or orbitfabric.__version__ != PIN["version"]:
        raise ValueError("Core version mismatch")
    package = Path(dist.locate_file("orbitfabric")).resolve()
    if Path(orbitfabric.__file__).resolve().parent != package:
        raise ValueError("Core import differs from installed distribution")
    blobs = tracked(core)
    prefix = "src/orbitfabric/"
    names = {p[len(prefix):] for p in blobs if p.startswith(prefix)}
    actual = {p.relative_to(package).as_posix() for p in package.rglob("*")
              if p.is_file() and "__pycache__" not in p.parts}
    if names != actual:
        raise ValueError("installed package inventory mismatch")
    hashes = {}
    for name in sorted(names):
        oid = blobs[prefix + name]
        checked_bytes(core / prefix / name, oid)
        hashes[name] = digest(checked_bytes(package / name, oid))
    return {**PIN, "tree": git(core, "rev-parse", "HEAD^{tree}").decode().strip(),
            "package_files": len(names), "installed_package_sha256": identity(hashes)}, blobs


def diagnostic_catalog(core, refs):
    from orbitfabric.model.errors import ModelDiagnostic
    from orbitfabric.lint.finding import LintFinding
    codes = {}
    pattern = r"OF-[A-Z]+-[0-9]{3}"
    for path in (DOCS + "mission-model-v0.1.md", DOCS + "lint-rules-v0.1.md"):
        for number, line in enumerate((core / path).read_text().splitlines(), 1):
            for code in set(re.findall(pattern, line)):
                item = codes.setdefault(code, {})
                item.setdefault("documentation", []).append(f"{path}#L{number}")
                severity = re.search(r"\| `(ERROR|WARNING|INFO)` \|", line)
                if line.startswith(f"| `{code}`") and severity:
                    item["documented_severity"] = severity[1]
    for path in sorted(refs):
        if not path.startswith((MODEL, LINT)) or not path.endswith(".py"):
            continue
        tree = ast.parse((core / path).read_text())
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            args = {k.arg: k.value.value for k in node.keywords if isinstance(k.value, ast.Constant)}
            code = args.get("code")
            if isinstance(code, str) and re.fullmatch(pattern, code):
                location = {"source": f"{path}#L{node.lineno}"}
                if "severity" in args:
                    location["severity"] = args["severity"]
                codes.setdefault(code, {}).setdefault("implementation_sites", []).append(location)
    return {"codes": codes, "context_fields": {cls.__name__: [f.name for f in fields(cls)]
            for cls in (ModelDiagnostic, LintFinding)},
            "interpretation": "Implementation sites are static keyword call sites. Missing severity is supplied by a helper. See qualification evidence for observed emissions. Documentation alone is not an implemented code.",
            "transport": {"authority": "LAB_POLICY", "field": "preflight_error", "core_code": None}}


def defaults(schema, module, root):
    result = {}
    for name in [root.__name__, *sorted(schema["$defs"])]:
        for key, field in getattr(module, name).model_fields.items():
            if field.default_factory is not None:
                value = field.get_default(call_default_factory=True)
                result[f"{name}.{field.alias or key}"] = (
                    value.model_dump(by_alias=True) if isinstance(value, BaseModel) else value)
    return result


def sections(core, blobs):
    from orbitfabric.model import mission, scenario
    from orbitfabric.model.scenario_loader import REQUIRED_SCENARIO_KEYS
    from prototype.discovery import discover
    discovery = discover()
    merged = discovery["mission_schema"]
    scenario_schema = discovery["scenario_schema"]
    paths = {p for p in blobs if p.startswith((MODEL, LINT)) and p.endswith(".py")}
    paths.update(DOCS + name + ".md" for name in REFERENCES)
    paths.add("src/orbitfabric/cli.py")
    layout = {}
    examples = {}
    for group in ("required", "optional"):
        for filename, keys in discovery[group + "_files"].items():
            example = "examples/demo-3u/mission/" + filename
            paths.add(example)
            layout[filename] = {"presence": group, "keys": list(keys), "schema": {
                "type": "object", "required": list(keys), "additionalProperties": False,
                "properties": {k: {"$ref": "mission.schema.json#/properties/" + k} for k in keys}}}
            for key in keys:
                examples[key] = [example]
    examples["scenario"] = sorted(p for p in blobs if p.startswith("examples/demo-3u/scenarios/")
                                   and p.endswith(".yaml"))
    paths.update(examples["scenario"])
    references = {p: digest(checked_bytes(core / p, blobs[p])) for p in sorted(paths)}
    return {
        "mission.schema.json": merged, "scenario.schema.json": scenario_schema,
        "factory-defaults.json": {"mission": defaults(merged, mission, mission.MissionModel),
                                   "scenario": defaults(scenario_schema, scenario, scenario.ScenarioModel)},
        "layout.json": {"mission_directory": "mission", "scenario_directory": "scenarios",
                        "mission_files": layout, "scenario_keys": list(REQUIRED_SCENARIO_KEYS),
                        "core_path": "Absolute or relative to scenario file parent. Loader checks mission and declaration references. ID and filename may differ.",
                        "core_reference_domains": ["mode", "telemetry", "command", "event",
                                                   "data product", "downlink flow", "contact window"],
                        "staging": {"mission_path": "../mission", "suffix": ".yaml",
                                    "file_limit": 40, "byte_limit": 131072, "source": "prototype/validate.py",
                                    "restrictions": "Regular files in both directories. No anchors, aliases or explicit tags. Known mission filenames."}},
        "examples.json": examples, "core-references.json": references,
        "diagnostics.json": diagnostic_catalog(core, references)}


def generate(core):
    pin, blobs = provenance(core)
    data = sections(core, blobs)
    authorities = {
        "mission.schema.json": ("GENERATED_FROM_CORE", MODEL + "mission.py"),
        "scenario.schema.json": ("GENERATED_FROM_CORE", MODEL + "scenario.py"),
        "factory-defaults.json": ("GENERATED_FROM_CORE", [MODEL + "mission.py", MODEL + "scenario.py"]),
        "layout.json": ("GENERATED_FROM_CORE", MODEL + "loader.py"),
        "examples.json": ("GENERATED_FROM_CORE", "examples/demo-3u"),
        "core-references.json": ("GENERATED_FROM_CORE", pin["tree"]),
        "diagnostics.json": ("GENERATED_FROM_CORE", [MODEL, LINT, DOCS])}
    data["observed-codes.json"] = json.loads((ROOT / "m1/evidence/observed-codes.json").read_bytes())
    authorities["observed-codes.json"] = ("OBSERVED_CORE_BEHAVIOR", "m1/evidence.py:probes")
    for name in ("engineering-context.schema.json", "candidate.schema.json", "validation-report.schema.json",
                 "acceptance-reference.schema.json", "dispositions.json"):
        path = ROOT / "m1/interfaces" / name
        data[path.name] = json.loads(path.read_bytes())
        authorities[path.name] = ("LAB_POLICY", "m1/interfaces/" + path.name)
    manifest = {
        "kind": "orbitfabric.lab.authoring-contract", "format_version": "1.0.0",
        "core": pin, "extraction": {"python": ".".join(map(str, sys.version_info[:2])),
            "packages": {d: metadata.version(d) for d in ("pydantic", "pydantic-core", "PyYAML")}},
        "sections": {k: {"sha256": identity(v), "authority": authorities[k][0],
                          "source": authorities[k][1]} for k, v in data.items()},
        "authority_overrides": {
            "layout.json#/staging": ["LAB_POLICY", "prototype/validate.py"],
            "layout.json#/mission_directory": ["LAB_POLICY", "prototype/validate.py"],
            "layout.json#/scenario_directory": ["LAB_POLICY", "prototype/validate.py"],
            "layout.json#/core_path": ["OBSERVED_CORE_BEHAVIOR", MODEL + "scenario_loader.py"],
            "layout.json#/core_reference_domains": ["OBSERVED_CORE_BEHAVIOR", MODEL + "scenario_loader.py"],
            "layout.json#/scenario_keys": ["GENERATED_FROM_CORE", MODEL + "scenario_loader.py"],
            "diagnostics.json:documentation": ["DOCUMENTED_REFERENCE", DOCS],
            "diagnostics.json#/transport": ["LAB_POLICY", "prototype/validate.py"],
            "limitations": ["UNRESOLVED", "m1/INVENTORY.md"]},
        "semantic_documents": [DOCS + n + ".md" for n in REFERENCES],
        "limitations": ["JSON Schema exposes structural shapes. Core also applies coercion, model validators, duplicate checks, references and lint.",
                        "A schema default or optional property cannot establish engineering intent.",
                        "Core #273: hyphenated spacecraft IDs, dual-key modes envelope and required scenario mission binding differ from legacy prose.",
                        "Engineering fidelity, runtime timing and human acceptance require independent evidence."]}
    manifest["content_sha256"] = identity(manifest)
    return {"contract.json": manifest, **data}


def verify(directory, core):
    expected = generate(core)
    for name, value in expected.items():
        if (directory / name).read_bytes() != encode(value):
            raise ValueError(f"contract bytes mismatch: {name}")
    return expected["contract.json"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["generate", "verify"])
    parser.add_argument("core", type=Path)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.action == "generate":
        documents = generate(args.core)
        args.directory.mkdir(parents=True, exist_ok=True)
        for name, value in documents.items():
            (args.directory / name).write_bytes(encode(value))
    print(verify(args.directory, args.core)["content_sha256"])


if __name__ == "__main__":
    main()
