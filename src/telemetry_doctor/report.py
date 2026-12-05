"""Txt rapor yazıcı."""

from datetime import datetime
from pathlib import Path


def fmt_ts(ts) -> str:
    try:
        return datetime.fromtimestamp(float(ts)).strftime("%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError, OverflowError, OSError):
        return str(ts)


def _num(x) -> str:
    return f"{x:.2f}"


def build_report(stats: list, issues: list, unknown: list, missing: list) -> str:
    lines = ["TELEMETRY DOCTOR RAPORU", "=" * 40]
    for s in stats:
        unit = f" {s['unit']}" if s["unit"] else ""
        lines.append(f"\n[{s['sensor']}] ({s['dtype']})")
        lines.append(
            f"  toplam: {s['total']}  geçerli: {s['valid']}  bozuk: {s['invalid']}"
        )
        if "mean" in s:
            lines.append(
                f"  min: {_num(s['min'])}{unit}  max: {_num(s['max'])}{unit}"
                f"  ort: {_num(s['mean'])}{unit}"
            )
        elif "counts" in s:
            counts = ", ".join(f"{k}={v}" for k, v in sorted(s["counts"].items()))
            lines.append(f"  dağılım: {counts or '-'}")
        elif s["valid"] == 0:
            lines.append("  geçerli ölçüm yok")
    if missing:
        lines.append(f"\nVerisi bulunmayan zorunlu sensörler: {', '.join(missing)}")
    if unknown:
        lines.append(f"Config'te tanımlı olmayan sensörler: {', '.join(unknown)}")
    lines.append(f"\nToplam bozuk ölçüm: {len(issues)}")
    return "\n".join(lines) + "\n"


def build_issue_log(issues: list) -> str:
    rows = [f"{fmt_ts(i.timestamp)}\t{i.sensor}\t{i.raw!r}\t{i.reason}" for i in issues]
    header = "zaman\tsensör\tham değer\tsebep"
    return "\n".join([header, *rows]) + "\n"


def write_reports(out_dir, stats, issues, unknown, missing):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    report_path = out / "report.txt"
    issues_path = out / "issues.txt"
    report_path.write_text(build_report(stats, issues, unknown, missing), "UTF-8")
    issues_path.write_text(build_issue_log(issues), "UTF-8")
    return report_path, issues_path
