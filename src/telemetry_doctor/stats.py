"""Sensör istatistikleri."""

from collections import Counter
from statistics import fmean

from telemetry_doctor.rules import NUMERIC_DTYPES


def sensor_stats(spec, total: int, valid: dict, issue_count: int) -> dict:
    stats = {
        "sensor": spec.name,
        "dtype": spec.dtype,
        "unit": spec.unit,
        "total": total,
        "valid": len(valid),
        "invalid": issue_count,
    }
    values = list(valid.values())
    if spec.dtype in NUMERIC_DTYPES:
        if values:
            stats.update(min=min(values), max=max(values), mean=fmean(values))
    elif spec.dtype == "category":
        stats["counts"] = dict(Counter(values))
    return stats


def all_stats(rules: dict, readings: dict, all_valid: dict, all_issues: list) -> list:
    per_sensor_issues = Counter(i.sensor for i in all_issues)
    return [
        sensor_stats(
            rules[name], len(readings[name]), valid, per_sensor_issues.get(name, 0)
        )
        for name, valid in all_valid.items()
    ]
