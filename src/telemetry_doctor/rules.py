from models import SensorSpec,Reading
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)

def load_json(path) -> dict[str,SensorSpec]:

    #rules_path = Path(path)
    rules_path = "/home/desktoptamirin/projects_python/telemetry_doctor/config/sensor.json"
    # projenin sonunda settings.json dosyası ile dinamik hale getirilecek
    with open(rules_path,encoding='UTF-8',mode="r") as f:
        data =json.load(f)

    return {d["name"] : SensorSpec(**d)  for d in data["sensors"]}


