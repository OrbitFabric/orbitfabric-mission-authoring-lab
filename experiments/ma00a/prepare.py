"""Build three blind MA-00A kits from exact Git commits. Run from lab root."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

CORE = "8037759580f251714b3d0ddd9b5ed7058e161d3c"
CUSTODY = "b113b544ad4103f791b7852bb0b70ec8f9e42255"
PREFIX = "evidence/mission-authoring/ma00a-pilot-01/source-pack/"
SOURCES = (
    "01-mission-operations.md",
    "02-telemetry-dictionary.csv",
    "03-command-fdir-packets.md",
    "04-verification-plan.md",
)
REFERENCES = (
    "mission-model-v0.1.md",
    "mission-model-stability-contract.md",
    "lint-rules-v0.1.md",
    "scenario-declaration-surface.md",
    "payload-contract-model.md",
    "data-product-contract-model.md",
    "contact-downlink-contract-model.md",
    "commandability-contract-model.md",
)

def git_file(repo, commit, path):
    return subprocess.check_output(
        ["git", "-C", str(repo), "show", f"{commit}:{path}"]
    )

def build_payload(core, custody, prompt):
    payload = {"AUTHORING_TASK.md": prompt}
    for name in SOURCES:
        payload["sources/" + name] = git_file(custody, CUSTODY, PREFIX + name)
    for name in REFERENCES:
        payload["reference/" + name] = git_file(core, CORE, "docs/reference/" + name)
    # The same public examples are supplied to every arm, not the held-out answer.
    for name in (
        "spacecraft", "subsystems", "modes", "telemetry", "commands",
        "events", "faults", "packets", "policies"
    ):
        path = "mission/" + name + ".yaml"
        payload["example/" + path] = git_file(core, CORE, "examples/demo-3u/" + path)
    name = "scenarios/battery_low_during_payload.yaml"
    payload["example/" + name] = git_file(core, CORE, "examples/demo-3u/" + name)
    # Include the optional domains referenced by the demo.
    for name in ("payloads", "data_products", "contacts", "commandability"):
        path = "mission/" + name + ".yaml"
        payload["example/" + path] = git_file(core, CORE, "examples/demo-3u/" + path)
    return payload

def write_kits(out, base, discovery):
    out.mkdir(parents=True, exist_ok=False)
    manifest = {}
    for arm in "ABC":
        payload = dict(base)
        if arm != "A":
            payload["discovery.json"] = discovery
        dest = out / f"MA00A-{arm}-INPUT.zip"
        with ZipFile(dest, "x", ZIP_DEFLATED) as z:
            for name, content in sorted(payload.items()):
                z.writestr(name, content)
        manifest[arm] = {
            "zip": dest.name,
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
            "files": {name: hashlib.sha256(data).hexdigest()
                      for name, data in sorted(payload.items())},
        }
    (out / "OPERATOR-manifest.json").write_text(json.dumps({
        "core_commit": CORE, "source_custody_commit": CUSTODY, "arms": manifest
    }, indent=2) + "\n")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--custody", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    checked_out = subprocess.check_output(
        ["git", "-C", str(args.core), "rev-parse", "HEAD"], text=True
    ).strip()
    if checked_out != CORE:
        raise SystemExit("Core checkout must match the pinned commit")
    from prototype.discovery import discover
    prompt = Path(__file__).with_name("AUTHORING_TASK.md").read_bytes()
    base = build_payload(args.core, args.custody, prompt)
    discovery = json.dumps(discover(), indent=2, sort_keys=True).encode()
    write_kits(args.out, base, discovery)
    print("Three isolated input ZIPs created; only give each agent its own ZIP.")

if __name__ == "__main__":
    main()
