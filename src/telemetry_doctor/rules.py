import math
import json
import logging

logger = logging.getLogger(__name__)
def with_in_range(values: list[float], range: tuple):
    pass


def is_still_active(values: list[float], max_flatline: int):
    pass


def is_jumping(value1 : float , value2 : float , max_jump: float):
    pass


def is_it_valid(values: dict):
    invalid_data_time_dumps = []

    for time_stamp, sensor_value in values.items():
        if not parse_float(value=sensor_value, time_stamp=time_stamp):
            continue
        if not math.isfinite(float(sensor_value)):
            logger.error(
                f"veri bir sayı değil  veri : {sensor_value} tarih damgası : {time_stamp} "
            )
            invalid_data_time_dumps.append(sensor_value)


def parse_float(value, time_stamp):
    try:
        _ = float(valu+    except ValueError as e:
        logger.error(
            f"veri sayıya dönüştürelemedi veri : {value} tarih damgası : {time_stamp} Hata : {e}"
        )
        return False
    return True



