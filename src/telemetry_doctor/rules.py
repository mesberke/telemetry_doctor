import math
import json
import logging

logger = logging.getLogger(__name__)
def with_in_range(value: Any, spec: SensorSpec, state: SensorState, time_stamp: int):
    low = spec.rules["range"]["low"]
    high = spec.rules["range"]["high"]

    if not (low <= value <= high):
        print(
            f"veri sınırlar içinde değil  veri : {value} tarih damgası : {time_stamp} \n",
            f"low : {low} - high : {high}",
        )
        return "veri sınırlar içinde değil  "


def is_still_active(value: Any, spec: SensorSpec, state: SensorState, time_stamp: int):
    n = spec.rules["no_flatline"]
    if n is None or len(state.recent) < n:
        return None

    return "flatline" if len(set(state.recent)) == 1 else None



def parse_float(value, time_stamp):
    try:
        _ = float(valu+    except ValueError as e:
        logger.error(
            f"veri sayıya dönüştürelemedi veri : {value} tarih damgası : {time_stamp} Hata : {e}"
        )
        return False
    return True



