"""MA-00 experimental discovery, not a public Core API."""
import json
from importlib.metadata import version
from orbitfabric.model.loader import REQUIRED_FILES, OPTIONAL_FILES
from orbitfabric.model.mission import MissionModel
from orbitfabric.model.scenario import ScenarioModel

def discover():
    if version("orbitfabric") != "1.4.0":
        raise RuntimeError("MA-00 requires Core 1.4.0 and the pinned checkout")
    return {
        "kind": "orbitfabric.lab.authoring_discovery",
        "core_version": version("orbitfabric"),
        "required_files": REQUIRED_FILES,
        "optional_files": OPTIONAL_FILES,
        "mission_schema": MissionModel.model_json_schema(by_alias=True),
        "scenario_schema": ScenarioModel.model_json_schema(by_alias=True),
        "limitations": [
            "Mission schema describes merged model; use file mappings for YAML layout.",
            "Schema does not encode every validator, cross-reference or semantic rule.",
            "Read pinned semantic references and diagnostic catalog separately.",
            "No new Core semantic authority is introduced."
        ],
    }

if __name__ == "__main__":
    print(json.dumps(discover(), indent=2))
