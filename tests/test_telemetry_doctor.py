import json
import tempfile
import unittest
from pathlib import Path

from telemetry_doctor.cleaner import clean
from telemetry_doctor.config_loader import ConfigError, load_readings, load_rules
from telemetry_doctor.main import main
from telemetry_doctor.models import SensorSpec
from telemetry_doctor.rules import parse_float
from telemetry_doctor.stats import all_stats
from telemetry_doctor.validator import control_sensor, control_sensors

ROOT = Path(__file__).resolve().parents[1]


def spec(dtype="float", **rules):
    return SensorSpec(name="s", dtype=dtype, rules=rules)


def series(*vals):
    return {str(1000 + i): v for i, v in enumerate(vals)}


class ParseFloatTest(unittest.TestCase):
    def test_bad_inputs(self):
        for bad in ["abc", None, float("nan"), float("inf"), True]:
            value, reason = parse_float(bad)
            self.assertIsNone(value)
            self.assertTrue(reason)

    def test_good(self):
        self.assertEqual(parse_float("3.5"), (3.5, None))


class RuleTest(unittest.TestCase):
    def test_range(self):
        valid, issues = control_sensor(series(5, 200, -3), spec(range={"low": 0, "high": 100}))
        self.assertEqual(list(valid.values()), [5.0])
        self.assertEqual([i.raw for i in issues], [200, -3])

    def test_no_rules_means_everything_passes(self):
        valid, issues = control_sensor(series(1, 2, 3), spec())
        self.assertEqual(len(valid), 3)
        self.assertFalse(issues)

    def test_disabled_rules_with_false(self):
        valid, issues = control_sensor(
            series(1, 1, 1, 1, 100), spec(max_jump=False, no_flatline=False)
        )
        self.assertEqual(len(valid), 5)

    def test_max_jump_uses_last_valid(self):
        valid, issues = control_sensor(series(10, 50, 12), spec(max_jump=20))
        self.assertEqual(list(valid.values()), [10.0, 12.0])
        self.assertEqual(len(issues), 1)

    def test_flatline(self):
        valid, issues = control_sensor(series(5, 5, 5, 5, 6), spec(no_flatline=3))
        self.assertEqual(list(valid.values()), [5.0, 5.0, 6.0])
        self.assertEqual([i.raw for i in issues], [5, 5])
        self.assertTrue(all(i.reason == "flatline" for i in issues))

    def test_category_case_insensitive(self):
        valid, issues = control_sensor(
            series("OPEN", "closed", "ajar"), spec("category", allowed=["open", "closed"])
        )
        self.assertEqual(len(valid), 2)
        self.assertEqual(issues[0].raw, "ajar")

    def test_pattern(self):
        valid, issues = control_sensor(
            series("DEV-123", "bad", 7), spec("str", pattern=r"^DEV-\d{3}$")
        )
        self.assertEqual(list(valid.values()), ["DEV-123"])
        self.assertEqual(len(issues), 2)

    def test_int_rejects_fractions(self):
        valid, issues = control_sensor(series(3, 3.5, "4"), spec("int"))
        self.assertEqual(len(valid), 2)
        self.assertEqual(issues[0].raw, 3.5)

    def test_unsorted_timestamps_are_ordered_numerically(self):
        values = {"1000": 1, "999": 50, "1001": 52}
        valid, issues = control_sensor(values, spec(max_jump=10))
        # sıra: 999(50) -> 1000(1) sıçrama -> 1001(52) önceki geçerli 50
        self.assertEqual(sorted(valid), ["1001", "999"])

    def test_non_numeric_does_not_crash(self):
        valid, issues = control_sensor(series(None, "x", float("nan")), spec(range={"low": 0, "high": 1}))
        self.assertFalse(valid)
        self.assertEqual(len(issues), 3)


class ConfigTest(unittest.TestCase):
    def write(self, obj):
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="UTF-8")
        json.dump(obj, f)
        f.close()
        self.addCleanup(Path(f.name).unlink)
        return f.name

    def test_sample_config_loads(self):
        rules = load_rules(ROOT / "config" / "sensors.json")
        self.assertIn("sicaklik", rules)

    def test_bad_dtype(self):
        with self.assertRaises(ConfigError):
            load_rules(self.write({"sensors": [{"name": "a", "dtype": "wat"}]}))

    def test_missing_file(self):
        with self.assertRaises(ConfigError):
            load_rules("/nonexistent/x.json")

    def test_readings_dict_and_list(self):
        one = {"name": "a", "value": {"1": 2}}
        self.assertEqual(load_readings(self.write(one)), {"a": {"1": 2}})
        self.assertEqual(load_readings(self.write([one])), {"a": {"1": 2}})


class EngineTest(unittest.TestCase):
    def test_unknown_missing_stats_clean(self):
        rules = {
            "a": SensorSpec("a", rules={"range": {"low": 0, "high": 10}}),
            "b": SensorSpec("b", required=True),
        }
        readings = {"a": series(1, 99, 3), "zzz": series(1)}
        valid, issues, unknown, missing = control_sensors(rules, readings)
        self.assertEqual(unknown, ["zzz"])
        self.assertEqual(missing, ["b"])
        self.assertEqual(len(issues), 1)

        stats = all_stats(rules, readings, valid, issues)[0]
        self.assertEqual((stats["total"], stats["valid"], stats["invalid"]), (3, 2, 1))
        self.assertEqual((stats["min"], stats["max"], stats["mean"]), (1, 3, 2))

        self.assertEqual(list(clean(readings, valid, "drop")["a"].values()), [1.0, 3.0])
        self.assertEqual(list(clean(readings, valid, "ffill")["a"].values()), [1.0, 1.0, 3.0])
        self.assertEqual(clean(readings, valid, "none")["a"], readings["a"])
        with self.assertRaises(ValueError):
            clean(readings, valid, "bogus")


class CliTest(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "d.json"
            out = Path(tmp) / "reports"
            cleaned = Path(tmp) / "clean.json"
            code = main(
                [
                    "--config", str(ROOT / "config" / "sensors.json"),
                    "--data", str(data), "--generate", "--seed", "1",
                    "--out-dir", str(out), "--clean", "drop", "--clean-out", str(cleaned),
                ]
            )
            self.assertEqual(code, 0)
            report = (out / "report.txt").read_text("UTF-8")
            self.assertIn("[sicaklik]", report)
            self.assertGreater(len((out / "issues.txt").read_text("UTF-8").splitlines()), 1)
            self.assertIn("sicaklik", json.loads(cleaned.read_text("UTF-8")))

    def test_missing_files_return_error(self):
        self.assertEqual(main(["--config", "/nope.json", "--data", "/nope2.json"]), 2)


if __name__ == "__main__":
    unittest.main()
