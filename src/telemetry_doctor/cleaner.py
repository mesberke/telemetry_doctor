"""Bozuk ölçümler için temizleme / düzeltme stratejileri."""

from telemetry_doctor.validator import sorted_items

STRATEGIES = ("none", "drop", "ffill")


def clean(readings: dict, valid: dict, strategy: str = "drop") -> dict:
    """Her sensör için temizlenmiş {ts: değer} döndürür.

    none  : temizleme yapılmaz, ham veri olduğu gibi döner
    drop  : bozuk ölçümler atılır
    ffill : bozuk ölçümün yerine son geçerli değer yazılır (ilk geçerli
            değerden önceki bozuklar atılır)
    """
    if strategy not in STRATEGIES:
        raise ValueError(f"bilinmeyen strateji: {strategy} ({', '.join(STRATEGIES)})")

    cleaned = {}
    for name, ok in valid.items():
        if strategy == "none":
            cleaned[name] = dict(readings[name])
        elif strategy == "drop":
            cleaned[name] = dict(ok)
        else:
            last, out = None, {}
            for ts, _ in sorted_items(readings[name]):
                if ts in ok:
                    last = ok[ts]
                if last is not None:
                    out[ts] = last
            cleaned[name] = out
    return cleaned
