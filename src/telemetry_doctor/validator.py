"""Kuralları ham veriye uygulayan motor."""

from telemetry_doctor.models import Issue, SensorSpec, SensorState
from telemetry_doctor.rules import CONTROLS, NUMERIC_DTYPES, parse_float


def sorted_items(values: dict):
    """Zaman damgasına göre sırala (JSON anahtarları str olduğu için sayısal)."""

    def key(item):
        try:
            return (0, float(item[0]), "")
        except (TypeError, ValueError):
            return (1, 0.0, str(item[0]))

    return sorted(values.items(), key=key)


def control_sensor(values: dict, spec: SensorSpec):
    """Tek sensörün ölçümlerini denetler -> (geçerli {ts: değer}, [Issue])"""
    window = spec.rules.get("no_flatline")
    state = SensorState()
    if isinstance(window, int) and not isinstance(window, bool) and window > 1:
        state.recent = type(state.recent)(maxlen=window)

    valid, issues = {}, []
    numeric = spec.dtype in NUMERIC_DTYPES

    for ts, raw in sorted_items(values):
        if numeric:
            value, reason = parse_float(raw)
        else:
            value, reason = raw, None

        if reason is None:
            for control in CONTROLS[spec.dtype]:
                reason = control(value, spec, state)
                if reason:
                    break

        if reason:
            issues.append(Issue(spec.name, str(ts), raw, reason.strip()))
            continue

        valid[ts] = value
        state.last_valid = value
        state.recent.append(value)

    return valid, issues


def control_sensors(rules: dict, readings: dict):
    """Tüm sensörleri denetler.

    rules:    {ad: SensorSpec}
    readings: {ad: {ts: ham değer}}
    -> (all_valid {ad: {ts: değer}}, all_issues [Issue], unknown [ad], missing [ad])
    """
    all_valid, all_issues = {}, []
    unknown = [name for name in readings if name not in rules]
    missing = [
        name for name, spec in rules.items() if spec.required and name not in readings
    ]

    for name, values in readings.items():
        if name not in rules:
            continue
        valid, issues = control_sensor(values, rules[name])
        all_valid[name] = valid
        all_issues.extend(issues)

    return all_valid, all_issues, unknown, missing
