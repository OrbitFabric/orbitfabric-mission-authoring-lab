import copy
import json
from importlib import metadata
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012
from orbitfabric.model.errors import MissionModelError
from orbitfabric.model.loader import MissionModelLoader, REQUIRED_FILES, OPTIONAL_FILES
from orbitfabric.model.mission import MissionModel, Mode, Spacecraft, ModeTransition
from orbitfabric.model.scenario import ScenarioModel, ScenarioExpectedCommand
from orbitfabric.model.scenario_loader import ScenarioLoader
import yaml

from m1 import binding, consumer, contract
from prototype.validate import validate

CORE = Path(os.environ["M1_CORE"]).resolve()
ART = contract.ROOT / "m1/artifact"


def read(name):
    return json.loads((ART / name).read_bytes())


class Cases(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.root = self.temp / "candidate"
        self.scenario = consumer.construct(ART, self.root)
        self.modes = self.root / "mission/modes.yaml"

    def test_q01_provenance(self):
        expected = read("contract.json")["core"]
        self.assertEqual(contract.provenance(CORE)[0], expected)
        clone = self.temp / "other"
        subprocess.run(["git", "init", "-q", str(clone)], check=True)
        subprocess.run(["git", "-C", str(clone), "-c", "user.name=Q01", "-c",
                        "user.email=q01@example.invalid", "commit", "-q", "--allow-empty", "-m", "other"], check=True)
        with self.assertRaisesRegex(ValueError, "revision"):
            contract.provenance(clone)
        dist = metadata.distribution("orbitfabric")
        with patch.object(metadata, "distribution") as fake:
            fake.return_value.version = "1.4.1"
            with self.assertRaisesRegex(ValueError, "version"):
                contract.provenance(CORE)
        installed = self.temp / "site/orbitfabric"
        shutil.copytree(dist.locate_file("orbitfabric"), installed)
        (installed / "model/mission.py").write_text("# mutated module")
        import orbitfabric
        with patch.object(orbitfabric, "__file__", str(installed / "__init__.py")), patch.object(metadata, "distribution") as fake:
            fake.return_value.version = dist.version
            fake.return_value.locate_file.return_value = installed
            with self.assertRaisesRegex(ValueError, "blob mismatch"):
                contract.provenance(CORE)

    def test_q02_layout(self):
        layout = read("layout.json")["mission_files"]
        self.assertEqual((len(REQUIRED_FILES), len(OPTIONAL_FILES)), (9, 4))
        self.assertEqual(set(layout), set(REQUIRED_FILES) | set(OPTIONAL_FILES))
        demo = self.temp / "demo"
        shutil.copytree(CORE / "examples/demo-3u/mission", demo)
        for group, files in (("optional", OPTIONAL_FILES), ("required", REQUIRED_FILES)):
            for name, keys in files.items():
                with self.subTest(name=name):
                    self.assertEqual((layout[name]["presence"], set(layout[name]["keys"])), (group, set(keys)))
                    if group == "optional":
                        p = demo / name
                        p.rename(p.with_suffix(".unused"))
                        MissionModelLoader().load(demo)
                        p.with_suffix(".unused").rename(p)
        (demo / "spacecraft.yaml").unlink()
        with self.assertRaises(MissionModelError) as err:
            MissionModelLoader().load(demo)
        self.assertEqual(err.exception.diagnostics[0].code, "OF-SYN-002")

    def test_q03_structural_parity(self):
        mission = read("mission.schema.json")
        self.assertEqual(mission, MissionModel.model_json_schema(by_alias=True))
        self.assertEqual(read("scenario.schema.json"), ScenarioModel.model_json_schema(by_alias=True))
        self.assertEqual(Spacecraft.model_fields["spacecraft_class"].alias, "class")
        self.assertIn("class", mission["$defs"]["Spacecraft"]["required"])
        self.assertEqual(ModeTransition.model_fields["from_mode"].alias, "from")
        self.assertEqual(mission["$defs"]["Mode"]["properties"]["initial"]["default"], Mode(description="x").initial)
        scenario = read("scenario.schema.json")
        self.assertEqual(scenario["$defs"]["ScenarioExpectedCommand"]["properties"]["dispatch"]["default"],
                         ScenarioExpectedCommand(id="id").dispatch)
        layout = read("layout.json")["mission_files"]
        registry = Registry().with_resource("mission.schema.json", Resource.from_contents(mission, default_specification=DRAFT202012))
        for filename, item in layout.items():
            value = yaml.safe_load((CORE / "examples/demo-3u/mission" / filename).read_bytes())
            Draft202012Validator(item["schema"], registry=registry).validate(value)
        model = MissionModelLoader().load(self.root / "mission")
        self.assertEqual(read("factory-defaults.json")["mission"]["MissionModel.contacts"], model.contacts.model_dump(by_alias=True))
        original = yaml.safe_load(self.modes.read_bytes())
        for data, code in (({"modes": original["modes"]}, "OF-STR-001"), (dict(original, alien=1), "OF-STR-002")):
            consumer.write_yaml(self.modes, data)
            self.assertFalse(Draft202012Validator(layout["modes.yaml"]["schema"], registry=registry).is_valid(data))
            self.assertEqual(validate(self.root)["mission"]["diagnostics"][0]["code"], code)

        spacecraft = self.root / "mission/spacecraft.yaml"
        source = yaml.safe_load(spacecraft.read_bytes())["spacecraft"]
        for invalid in (dict(source, spacecraft_class=source["class"]), dict(source, name=17),
                        {k:v for k,v in source.items() if k != "class"}):
            consumer.write_yaml(spacecraft, {"spacecraft": invalid})
            consumer.write_yaml(self.modes, original)
            with self.assertRaises(MissionModelError) as err:
                MissionModelLoader().load(self.root / "mission")
            self.assertIn("OF-STR-003", [d.code for d in err.exception.diagnostics])

    def test_q04_scenario_binding(self):
        original = yaml.safe_load(self.scenario.read_bytes())
        for ref in ("../mission", str(self.root / "mission")):
            data = copy.deepcopy(original)
            data["mission"]["path"] = ref
            consumer.write_yaml(self.scenario, data)
            loaded = ScenarioLoader().load(self.scenario)
            self.assertEqual(loaded.mission_path, self.root / "mission")
            self.assertNotEqual(loaded.scenario.scenario.id, self.scenario.stem)
            if ref.startswith("/"):
                self.assertIn("preflight_error", validate(self.root))
        missing = dict(original)
        del missing["mission"]
        for data, code in ((missing, "OF-SCN-011"), (dict(original, steps=[{"t": 0}]), "OF-SCN-013"),
                           (dict(original, initial_state={"mode": "MISSING"}), "OF-SCN-006")):
            consumer.write_yaml(self.scenario, data)
            with self.assertRaises(MissionModelError) as err:
                ScenarioLoader().load(self.scenario)
            self.assertEqual(err.exception.diagnostics[0].code, code)
        broken = dict(original, mission={"path": "../absent"})
        consumer.write_yaml(self.scenario, broken)
        with self.assertRaises(MissionModelError) as err:
            ScenarioLoader().load(self.scenario)
        self.assertEqual(err.exception.diagnostics[0].code, "OF-SYN-001")

    def test_q05_diagnostics(self):
        catalog = read("diagnostics.json")
        sites = {code for code, item in catalog["codes"].items() if "implementation_sites" in item}
        source_codes = set()
        for folder in ("lint", "model"):
            for p in (CORE / "src/orbitfabric" / folder).glob("*.py"):
                source_codes.update(re.findall(r"OF-[A-Z]+-[0-9]{3}", p.read_text()))
        self.assertEqual(sites, source_codes)
        for code in ("OF-ID-002", "OF-ID-003"):
            self.assertTrue(catalog["codes"][code]["documentation"])
            self.assertNotIn(code, sites)
        ctx = dict(facts=[], decisions=[], issues=[])
        def report():
            return binding.inspect_candidate(self.root, CORE, ART, ctx)[1]
        def diagnostic(d, code):
            self.assertEqual((d["code"], d["severity"]), (code, "ERROR"))
            self.assertIn(code, sites)
            self.assertEqual(set(d), set(catalog["context_fields"]["ModelDiagnostic"]))
            self.assertTrue(d["message"] and d["suggestion"])
        self.assertEqual((report()["structure"], report()["lint"]), ("PASS", "PASS"))
        data = yaml.safe_load(self.scenario.read_bytes())
        consumer.write_yaml(self.scenario, dict(data, initial_state={"mode": "MISSING"}))
        diagnostic(report()["scenarios"][0]["diagnostics"][0], "OF-SCN-006")
        modes = yaml.safe_load(self.modes.read_bytes())
        modes["modes"]["READY"]["initial"] = False
        consumer.write_yaml(self.modes, modes)
        self.assertEqual(report()["lint"], "FAIL")
        diagnostic(report()["diagnostics"][0], "OF-MODE-001")
        (self.root / "mission/spacecraft.yaml").unlink()
        r = report()
        self.assertEqual((r["structure"], r["lint"], r["scenario_status"]), ("FAIL", "NOT_RUN", "NOT_RUN"))
        diagnostic(r["diagnostics"][0], "OF-SYN-002")
        consumer.write_yaml(self.scenario, dict(data, mission={"path": "./../mission"}))
        raw = validate(self.root)
        self.assertIn("preflight_error", raw)
        self.assertNotIn("diagnostics", raw["mission"])

    def test_q06_engineering_gap(self):
        actual = MissionModelLoader().load(self.root / "mission").spacecraft
        self.assertEqual(actual.id, "test-cube")
        self.assertEqual(validate(self.root)["status"], "VALIDATED")
        source = {"class": "microsatellite"}
        self.assertNotEqual(actual.spacecraft_class, source["class"])
        ctx = dict(facts=[], decisions=[], issues=[])
        report = binding.inspect_candidate(self.root, CORE, ART, ctx)[1]
        self.assertEqual((report["engineering_fidelity"], report["runtime"]), ("UNKNOWN", "NOT_RUN"))

    def test_q06_public_demo_argument_bound(self):
        demo = self.temp / "public"
        shutil.copytree(CORE / "examples/demo-3u", demo)
        path = demo / "scenarios/payload_data_flow_evidence.yaml"
        scenario = yaml.safe_load(path.read_bytes())
        commands = yaml.safe_load((demo / "mission/commands.yaml").read_bytes())["commands"]
        command = next(c for c in commands if c["id"] == "payload.start_acquisition")
        duration = next(a for a in command["arguments"] if a["name"] == "duration_s")
        step = next(s for s in scenario["steps"] if s.get("command") == command["id"])
        step["args"]["duration_s"] = duration["max"] + 1
        consumer.write_yaml(path, scenario)
        self.assertGreater(step["args"]["duration_s"], duration["max"])
        self.assertEqual(validate(demo)["status"], "VALIDATED")

    def test_q07_integrity_and_determinism(self):
        generated = self.temp / "regeneration"
        for directory in (generated, self.temp / "other/place"):
            subprocess.run([os.sys.executable, "-m", "m1.contract", "generate", str(CORE), str(directory)],
                           capture_output=True, check=True)
            self.assertEqual({p.name:p.read_bytes() for p in ART.iterdir()},
                             {p.name:p.read_bytes() for p in directory.iterdir()})
        for name in ("layout.json", "contract.json"):
            p = generated / name
            original = p.read_bytes()
            if name == "contract.json":
                value = json.loads(original)
                value["content_sha256"] = "0"*64
                p.write_bytes(contract.encode(value))
            else:
                p.write_bytes(original + b" ")
            with self.assertRaisesRegex(ValueError, "mismatch"):
                contract.verify(generated, CORE)
            p.unlink()
            with self.assertRaises(FileNotFoundError):
                contract.verify(generated, CORE)
            p.write_bytes(original)
        clone = self.temp / "core"
        subprocess.run(["git", "clone", "-q", "--local", "--no-hardlinks", str(CORE), str(clone)], check=True, capture_output=True)
        for path in ("docs/reference/mission-model-v0.1.md", read("examples.json")["scenario"][0]):
            p = clone / path
            original = p.read_bytes()
            p.write_bytes(original+b' ')
            with self.assertRaisesRegex(ValueError, "blob mismatch"):
                contract.verify(ART, clone)
            p.unlink()
            with self.assertRaises(FileNotFoundError):
                contract.verify(ART, clone)
            p.write_bytes(original)

    def test_q10_external_consumer(self):
        out = self.temp / "external"
        consumer.run(CORE, ART, out)
        positive = json.loads((out / "positive.json").read_bytes())
        self.assertEqual(positive["scenarios"], [{"file":"review.yaml", "status":"PASSED"}])
        negative = json.loads((out / "negative.json").read_bytes())
        self.assertEqual(negative["status"], "REJECTED")
        self.assertEqual(negative["scenarios"][0]["diagnostics"][0]["object_id"], "check-ready")
        self.assertEqual(json.loads((out / "review.json").read_bytes())["human_acceptance"], "PENDING")
