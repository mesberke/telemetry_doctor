"""CLI: python -m telemetry_doctor --config config/sensors.json --data data/sample.json"""

import argparse
import sys

from telemetry_doctor.cleaner import STRATEGIES, clean
from telemetry_doctor.config_loader import ConfigError, load_readings, load_rules
from telemetry_doctor.report import write_reports
from telemetry_doctor.stats import all_stats
from telemetry_doctor.validator import control_sensors


def build_parser():
    p = argparse.ArgumentParser(prog="telemetry_doctor", description="Sensör verisi doktoru")
    p.add_argument("--config", default="config/sensors.json", help="sensör kuralları")
    p.add_argument("--data", default="data/sample.json", help="ham ölçüm dosyası")
    p.add_argument("--out-dir", default="reports", help="rapor klasörü")
    p.add_argument("--clean", choices=STRATEGIES, default="none", help="temizleme stratejisi")
    p.add_argument("--clean-out", help="temizlenmiş veriyi bu JSON dosyasına yaz")
    p.add_argument("--generate", action="store_true", help="--data için örnek veri üret")
    p.add_argument("--seed", type=int, help="örnek veri üretimi için seed")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    if args.generate:
        from telemetry_doctor.generator import write_json

        print(f"örnek veri yazıldı: {write_json(args.data, seed=args.seed)}")

    try:
        rules = load_rules(args.config)
        readings = load_readings(args.data)
    except ConfigError as e:
        print(f"hata: {e}", file=sys.stderr)
        return 2

    all_valid, issues, unknown, missing = control_sensors(rules, readings)
    if not all_valid:
        print("hata: config ile eşleşen hiçbir sensör verisi yok", file=sys.stderr)
        return 1

    stats = all_stats(rules, readings, all_valid, issues)
    report_path, issues_path = write_reports(args.out_dir, stats, issues, unknown, missing)
    print(f"rapor: {report_path}\nbozuk veriler: {issues_path}")

    if args.clean_out:
        import json
        from pathlib import Path

        cleaned = clean(readings, all_valid, args.clean)
        Path(args.clean_out).write_text(
            json.dumps(cleaned, indent=2, ensure_ascii=False), "UTF-8"
        )
        print(f"temizlenmiş veri: {args.clean_out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
