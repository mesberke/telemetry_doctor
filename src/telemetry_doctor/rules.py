"""Kural fonksiyonları ve dtype -> kural kaydı (RULES / CONTROLS).

Her kural (value, spec, state) alır; değer uygunsa None, değilse sebep (str) döner.
Bir kural config'te tanımlı değilse (anahtar yok, None ya da False) atlanır.
"""

import math
import re
from typing import Any

from telemetry_doctor.models import SensorSpec, SensorState

FLATLINE = "flatline"
NUMERIC_DTYPES = {"float", "int", "lux"}


def _rule(spec: SensorSpec, key: str):
    """Kural tanımını döndürür; tanımsız/kapalıysa None."""
    rule = spec.rules.get(key)
    if rule is None or rule is False:
        return None
    return rule


def with_in_range(value: Any, spec: SensorSpec, state: SensorState):
    rng = _rule(spec, "range")
    if rng is None:
        return None
    low = rng.get("low", -math.inf)
    high = rng.get("high", math.inf)
    if not (low <= value <= high):
        return f"veri sınırlar içinde değil ({low}..{high})"


def is_allowed(value: Any, spec: SensorSpec, state: SensorState):
    allowed = _rule(spec, "allowed")
    if allowed is None:
        return None
    if str(value).lower() not in {str(a).lower() for a in allowed}:
        return "bu veri türüne onay verilmemiş"


def is_still_active(value: Any, spec: SensorSpec, state: SensorState):
    """Son n ölçüm (şimdiki dahil) birebir aynıysa sensör takılmış demektir."""
    n = _rule(spec, "no_flatline")
    if n is None or isinstance(n, bool) or n < 2:
        return None
    previous = list(state.recent)[-(n - 1) :]
    if len(previous) < n - 1:
        return None
    return FLATLINE if all(p == value for p in previous) else None


def is_jumping(value: Any, spec: SensorSpec, state: SensorState):
    max_jump = _rule(spec, "max_jump")
    if max_jump is None or state.last_valid is None:
        return None
    if abs(value - state.last_valid) >= max_jump:
        return "iki sensor verisi arasındaki fark çok fazla"


def matches_pattern(value: Any, spec: SensorSpec, state: SensorState):
    pattern = _rule(spec, "pattern")
    if pattern is None:
        return None
    if not re.search(pattern, str(value)):
        return f"{value} , {pattern}'e uygun değil"


def is_integer(value: Any, spec: SensorSpec, state: SensorState):
    if spec.dtype == "int" and value != int(value):
        return "veri tam sayı değil"


def parse_float(value):
    """Ham değeri float'a çevirir -> (sayı, None) ya da (None, sebep)."""
    if isinstance(value, bool):
        return None, "veri sayıya dönüştürelemedi "
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None, "veri sayıya dönüştürelemedi "
    if not math.isfinite(number):
        return None, "veri bir sayı değil  "
    return number, None


RULES = {
    "range": with_in_range,
    "allowed": is_allowed,
    "no_flatline": is_still_active,
    "max_jump": is_jumping,
    "pattern": matches_pattern,
    "integer": is_integer,
}

CONTROLS = {
    "float": [with_in_range, is_jumping, is_still_active],
    "lux": [with_in_range, is_jumping, is_still_active],
    "int": [is_integer, with_in_range, is_jumping, is_still_active],
    "category": [is_allowed, is_still_active],
    "str": [matches_pattern, is_still_active],
}
