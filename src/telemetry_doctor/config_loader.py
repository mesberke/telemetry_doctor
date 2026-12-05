import json
from pathlib import Path

from telemetry_doctor.models import SensorSpec

VALID_DTYPES = {"float", "int", "lux", "category", "str"}


class ConfigError(ValueError):
    """Config veya veri dosyası beklenen biçimde değil."""


def _read_json(path):
    path = Path(path)
    try:
        with open(path, encoding="UTF-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise ConfigError(f"dosya bulunamadı: {path}") from None
    except json.JSONDecodeError as e:
        raise ConfigError(f"{path} geçerli bir JSON değil: {e}") from None


def load_rules(path) -> dict[str, SensorSpec]:
    """config/sensors.json -> {sensör adı: SensorSpec}"""
    data = _read_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("sensors"), list):
        raise ConfigError("config dosyasında 'sensors' listesi bulunmalı")

    specs = {}
    for d in data["sensors"]:
        if not isinstance(d, dict) or "name" not in d:
            raise ConfigError(f"geçersiz sensör tanımı: {d!r}")
        try:
            spec = SensorSpec(**d)
        except TypeError as e:
            raise ConfigError(f"geçersiz sensör tanımı {d.get('name')!r}: {e}") from None
        if spec.dtype not in VALID_DTYPES:
            raise ConfigError(
                f"{spec.name}: bilinmeyen dtype {spec.dtype!r} "
                f"(geçerli: {', '.join(sorted(VALID_DTYPES))})"
            )
        if spec.name in specs:
            raise ConfigError(f"{spec.name} birden fazla tanımlanmış")
        specs[spec.name] = spec
    return specs


def load_readings(path) -> dict[str, dict]:
    """Ham ölçüm dosyası -> {sensör adı: {zaman damgası: ham değer}}

    Dosya biçimi: [{"name": "sicaklik", "value": {"1700000000": 21.5, ...}}, ...]
    (tek bir sözlük de kabul edilir)
    """
    data = _read_json(path)
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        raise ConfigError("veri dosyası bir liste olmalı")

    readings = {}
    for item in data:
        if not isinstance(item, dict) or "name" not in item or not isinstance(
            item.get("value"), dict
        ):
            raise ConfigError(f"geçersiz sensör verisi: {item!r}")
        readings.setdefault(item["name"], {}).update(item["value"])
    return readings
