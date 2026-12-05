from collections import deque
from dataclasses import dataclass, field
from typing import Any

DEFAULT_WINDOW = 4


@dataclass
class SensorSpec:
    name: str
    dtype: str = "float"
    unit: str = ""
    required: bool = True
    rules: dict = field(default_factory=dict)


@dataclass
class Reading:
    sensor: str
    timestamp: int
    raw: Any
    value: Any = None


@dataclass
class SensorState:
    last_valid: Any = None
    recent: deque = field(default_factory=lambda: deque(maxlen=DEFAULT_WINDOW))


@dataclass
class Issue:
    sensor: str
    timestamp: str
    raw: Any
    reason: str
