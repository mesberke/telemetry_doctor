from dataclasses import dataclass, field
from typing import Any
import json


@dataclass
class SensorSpec:
    name : str
    dtype : str = "float"
    unit : str = ""
    required : bool = True
    rules : dict = field(default_factory = dict)
@dataclass 
class Reading   :
    sensor : str
    timestamp : float
    raw : Any 
    value : Any = None


def load_data(path) -> dict[str, SensorSpec]:

    # rules_path = Path(path)
    rules_path = (
        "/home/desktoptamirin/projects_python/telemetry_doctor/config/sensor.json"
    )
    # projenin sonunda settings.json dosyası ile dinamik hale getirilecek
    with open(rules_path, encoding="UTF-8", mode="r") as f:
        data = json.load(f)

    return {d["name"]: SensorSpec(**d) for d in data["sensors"]}
