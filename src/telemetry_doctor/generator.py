import random
import json
import time


def random_data():
    name = "sicaklik"
    values = [random.randint(-10, 150) for _ in range(30)]

    start = int(time.time())
    data = {start + i: v for i, v in enumerate(values)}

    return {"name": name, "value": data}


def write_json():
    path = "/home/desktoptamirin/projects_python/telemetry_doctor/data/deneme.json"
    with open(path, mode="w") as f:
        json.dump(random_data(),f,indent=4,ensure_ascii=False)


write_json()
