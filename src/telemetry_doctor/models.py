from dataclasses import dataclass, field
from typing import Any


@dataclass
class SensorSpec:
    name : str
    value : str = "float"
    unit : str = ""
    required : bool = True
    rules : dict = field(default_factory = dict)


@dataclass 
class Reading   :
    sensor : str
    timestamp : float
    raw : Any 
    value : Any = None

