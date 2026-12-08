"""Build the Pilot 02 isolated kits after operator-side oracle qualification."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from experiments.ma00a.prepare import CORE, REFERENCES, git_file
from prototype.discovery import discover

CUSTODY = "25fafc7ea17e8ae6a77700360101ede48f092a7b"
PREFIX = "evidence/mission-authoring/ma00a-pilot-02/source-pack/"
SOURCES = (
    "01-mission-operations.md",
    "02-telemetry-dictionary.csv",
    "03-command-event-fdir-packets.md",
    "04-payload-products.md",
    "05-ground-contacts.md",
    "06-commandability-autonomy.md",
    "07-verification-plan.md",
)
DOMAINS = (
    "spacecraft", "subsystems", "modes", "telemetry", "commands", "events",
    "faults", "packets", "policies", "payloads", "data_products", "contacts",
    "commandability",
)
EXAMPLES = (
    "battery_low_during_payload.yaml", "nominal_payload_acquisition.yaml",
    "payload_data_flow_evidence.yaml",
)

def build_payload(core, custody):
    actual = subprocess.check_output(
        ["git", "-C", str(core), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual != CORE:
        raise ValueError("Core pin mismatch")
    payload = {
        "AUTHORING_TASK.md": Path(__file__).with_name("AUTHORING_TASK.md").read_bytes()
    }
    for name in SOURCES:
        payload["sources/" + name] = git_file(custody, CUSTODY, PREFIX + name)
    for name in REFERENCES:
        payload["reference/" + name] = git_file(core, CORE, "docs/reference/" + name)
    for name in DOMAINS:
        path = "mission/" + name + ".yaml"
        payload["example/" + path] = git_file(core, CORE, "examples/demo-3u/" + path)
    for name in EXAMPLES:
        path = "scenarios/" + name
        payload["example/" + path] = git_file(core, CORE, "examples/demo-3u/" + path)
    return payload

def write_kits(out, base, discovery):
    out.mkdir(parents=True, exist_ok=False)
    manifest = {}
    for arm in "ABC":
        payload = dict(base)
        if arm != "A":
            payload["discovery.json"] = discovery
        dest = out / f"MA00A-P02-{arm}-INPUT.zip"
        with ZipFile(dest, "x", ZIP_DEFLATED) as z:
            for name, data in sorted(payload.items()):
                entry = ZipInfo(name, date_time=(2026, 12, 8, 0, 0, 0))
                entry.compress_type = ZIP_DEFLATED
                entry.external_attr = 0o100644 << 16
                z.writestr(entry, data)
        manifest[arm] = {
            "zip": dest.name,
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
            "files": {name: hashlib.sha256(data).hexdigest()
                      for name, data in sorted(payload.items())},
        }
    if manifest["B"]["sha256"] != manifest["C"]["sha256"]:
        raise RuntimeError("B/C byte identity failed")
    (out / "OPERATOR-manifest.json").write_text(json.dumps({
        "core_commit": CORE, "source_custody_commit": CUSTODY, "arms": manifest
    }, indent=2) + "\n")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--custody", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    base = build_payload(args.core, args.custody)
    discovery = json.dumps(discover(), indent=2, sort_keys=True).encode()
    write_kits(args.out, base, discovery)
    print("Pilot 02 kits created; B/C byte identity PASS.")

if __name__ == "__main__":
    main()
