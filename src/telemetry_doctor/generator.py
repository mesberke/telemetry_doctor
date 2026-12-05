"""Bozuk veri içeren örnek ölçüm üreticisi."""

import json
import random
import time
from pathlib import Path


def random_data(seed=None, n=60, start=None):
    if start is None and seed is not None:
        start = 1_700_000_000  # seed verilince çıktı tekrarlanabilir olsun
    rng = random.Random(seed)
    start = int(time.time()) - n if start is None else start

    def series(fn):
        return {str(start + i): fn(i) for i in range(n)}

    temp = 20.0
    temp_values = []
    for _ in range(n):
        temp += rng.uniform(-1, 1)
        temp_values.append(round(temp, 2))
    humidity = [round(rng.uniform(30, 70), 1) for _ in range(n)]
    lux = [rng.randint(0, 800) for _ in range(n)]
    door = [rng.choice(["open", "closed"]) for _ in range(n)]
    codes = [f"DEV-{rng.randint(100, 999)}" for _ in range(n)]

    sensors = {
        "sicaklik": temp_values,
        "nem": humidity,
        "isik": lux,
        "kapi": door,
        "kod": codes,
    }

    # bozukluk ekle
    bad = {
        "sicaklik": [None, "abc", float("nan"), 999, -80],
        "nem": ["??", 250, -5],
        "isik": [-1, "x", 999999],
        "kapi": ["broken", 42],
        "kod": ["xyz", "", 7],
    }
    for name, values in sensors.items():
        for b in bad[name]:
            values[rng.randrange(n)] = b
    # takılmış (flatline) sensör
    for i in range(10, 16):
        humidity[i] = 50.0

    return [{"name": name, "value": series(lambda i, v=v: v[i])} for name, v in sensors.items()]


def write_json(path, seed=None, n=60):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, mode="w", encoding="UTF-8") as f:
        # NaN geçerli JSON değildir; Python json 'NaN' yazar ve tekrar okuyabilir
        json.dump(random_data(seed, n), f, indent=2, ensure_ascii=False)
    return path


if __name__ == "__main__":
    print(write_json("data/sample.json", seed=42))
