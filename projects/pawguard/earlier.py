"""Audit the earlier two-observation experiment independently of the local replay."""

from math import log

from replay import read_rows


def zero_count_upper(hours: float, confidence: float = 0.95) -> float:
    """For zero observations, solve exp(−rate × hours) = 1 − confidence."""
    if hours <= 0 or not 0 < confidence < 1:
        raise ValueError("Positive exposure and confidence in (0, 1) required")
    return -log(1 - confidence) / hours


def report() -> None:
    print("Earlier RF-DETR experiment  |  separate model and data")
    trials = read_rows("controlled.csv")
    for mode in sorted({r["motion"] for r in trials}):
        sample = [r for r in trials if r["motion"] == mode]
        if mode.startswith("contact"):
            count = sum(r["lead_ms"] != "" and int(r["lead_ms"]) >= 1000 for r in sample)
            print(f"{mode:<17} {count}/{len(sample)} timely target alerts")
        else:
            count = sum(int(r["any_alert"]) for r in sample)
            print(f"{mode:<17} {count}/{len(sample)} scenes with any alert")
    sources = read_rows("exposure.csv")
    hours = sum(int(r["seconds"]) for r in sources) / 3600
    alerts = sum(int(r["alerts"]) for r in sources)
    print(f"Natural footage   {alerts} alerts in {hours:.4f} h across {len(sources)} sources")
    if alerts == 0:
        print(f"One-sided 95% Poisson upper bound   {zero_count_upper(hours):.4f} alerts/h")
        print(f"Exposure needed to reach 1/h with zero alerts   {-log(0.05):.4f} h")


if __name__ == "__main__":
    report()
