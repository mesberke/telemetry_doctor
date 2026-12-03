import logging
import math
from typing import Any
import json
from models import Issue, SensorSpec, SensorState
from config_loader import load_rules
import re

logger = logging.getLogger(__name__)


def load_json(path):

    # rules_path = Path(path)
    rules_path = (
        "/home/desktoptamirin/projects_python/telemetry_doctor/data/deneme.json"
    )
    # projenin sonunda settings.json dosyası ile dinamik hale getirilecek
    with open(rules_path, encoding="UTF-8", mode="r") as f:
        data = json.load(f)

    return {x["name"]: x["value"] for x in data}


def with_in_range(value: Any, spec: SensorSpec, state: SensorState):
    low = spec.rules["range"]["low"]
    high = spec.rules["range"]["high"]

    if not (low <= value <= high):
        return "veri sınırlar içinde değil  "


def is_allowed(value: Any, spec: SensorSpec, state: SensorState):
    allowed = spec.rules["allowed"]

    if value.lower() not in allowed:
        return "bu veri türüne onay verilmemiş"


def is_still_active(value: Any, spec: SensorSpec, state: SensorState):
    n = spec.rules["no_flatline"]
    if n is None or len(state.recent) < n or n == False:
        return None

    return "flatline" if len(set(state.recent)) == 1 else None


def is_jumping(value: Any, spec: SensorSpec, state: SensorState):
    if state.last_valid is None or spec.rules["max_jump"] == False:
        return None
    jumping = value - state.last_valid
    if spec.rules["max_jump"] <= abs(jumping):
        return "iki sensor verisi arasındaki fark çok fazla"


def matches_pattern(value: Any, spec: SensorSpec, state: SensorState):
    if re.search(pattern=spec.rules["pattern"], string=value):
        return
    else:
        return f"{value} , {spec.rules['pattern']}'e uygun değil"


def parse_float(value):
    try:
        sensor_value = float(value)
    except ValueError:
        return (
            "",
            "veri sayıya dönüştürelemedi ",
        )

    if not math.isfinite(float(value)):
        return "", "veri bir sayı değil  "

    return sensor_value, None


def control_sensor(values: dict, spec):

    state = SensorState()

    valid, issues = [], []
    CONTROLS = {
        "float": [with_in_range, is_jumping, is_still_active],
        "category": [is_allowed, is_still_active],
        "str": [matches_pattern, is_still_active],
        "lux": [with_in_range, is_jumping, is_still_active],
        "int": [with_in_range, is_jumping, is_still_active],
    }

    for ts, raw in values.items():
        value, reason = (
            (raw, None)
            if spec.dtype not in ["float", "int", "lux"]
            else parse_float(value=raw)
        )
        if reason is None:
            for control in CONTROLS[spec.dtype]:
                reason = control(value, spec, state)

                if reason:
                    break
        if reason:
            if reason == "flatline":
                state.recent.pop()
            issues.append(Issue(spec.name, ts, raw, reason))
            continue
        else:
            valid.append(value)
            state.last_valid = value
            state.recent.append(value)
    return valid, issues


def control_sensors(rules_path, sensor_value_path):
    valid_sensors = []
    non_valid_sensors = []
    all_valid, all_issues = {}, []

    data = load_rules(path=rules_path)  # SensorSpec nesnesi döndürür
    sensors = data.keys()
    sensors_value = load_json(path=sensor_value_path)

    for sensor in sensors_value:
        if sensor in sensors:
            valid_sensors.append(sensor)
        else:
            non_valid_sensors.append(sensor)

    if len(valid_sensors) <= 0:
        return False
    for sensor in valid_sensors:
        valid, issues = control_sensor(sensors_value[sensor], data[sensor])
        all_valid.update({sensor: valid})
        all_issues.append(issues)

    return all_valid,all_issues


control_sensors(rules_path="", sensor_value_path="")
