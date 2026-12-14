"""Recompute the local decisions and audit the separate cloud experiment.

Run with Python 3.10+ from any directory. Standard library only.
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import median

from proximity import (
    Observation,
    ProximityPolicy,
    StemPolicy,
    first_proximity_advisory,
    stem_request,
)


DATA = Path(__file__).with_name("data")
DEADLINE_MS = -1000  # Relative to the annotated endpoint, which is time zero.


def read_rows(filename: str) -> list[dict[str, str]]:
    with (DATA / filename).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def load_tracks() -> dict[str, dict[str, list[Observation]]]:
    """Reconstruct the observations admitted by the original tracker and ranker."""
    clips = {}
    for row in read_rows("tracks.csv"):
        tracks = clips.setdefault(row["clip"], defaultdict(list))
        tracks[row["track"]].append(
            Observation(
                time_s=int(row["ms"]) / 1000,
                box=tuple(float(row[key]) for key in ("x1", "y1", "x2", "y2")),
                confidence=float(row["score"]),
                frame_width=854,
                frame_height=480,
            )
        )
    return clips


@dataclass(frozen=True)
class Decision:
    local_ms: int | None
    query_ms: int | None


def decide(history: list[Observation], policy: ProximityPolicy) -> Decision:
    """One anonymous track in, two independent timestamps out."""
    local = first_proximity_advisory(history, policy)
    query = stem_request(history, StemPolicy())
    return Decision(
        None if local is None else round(1000 * local["time_s"]),
        None if query is None else round(1000 * query["request_time_s"]),
    )


def replay(policy: ProximityPolicy = ProximityPolicy()) -> dict[str, dict[str, Decision]]:
    return {
        name: {key: decide(history, policy) for key, history in tracks.items()}
        for name, tracks in load_tracks().items()
    }


@dataclass(frozen=True)
class Result:
    clip: str
    local_ms: int | None
    query_ms: int | None
    all_local: int
    all_queries: int


def evaluate(clips: dict[str, dict[str, Decision]]) -> list[Result]:
    """Only the scoring step may look up which track belongs to the target."""
    results = []
    for ref in read_rows("events.csv"):
        tracks = clips[ref["clip"]]
        selected = tracks[ref["target"]] if ref["target"] else Decision(None, None)
        results.append(
            Result(
                ref["clip"],
                selected.local_ms,
                selected.query_ms,
                sum(d.local_ms is not None for d in tracks.values()),
                sum(d.query_ms is not None for d in tracks.values()),
            )
        )
    return results


def timely(ms: int | None, deadline: int = DEADLINE_MS) -> bool:
    return ms is not None and ms <= deadline


@dataclass(frozen=True)
class CloudResult:
    provider: str
    view: str
    queries: int
    target_clips: int
    matched: int
    on_time: int
    median_ms: float


def audit_cloud() -> list[CloudResult]:
    """Score the paired API measurements under the original dispatch schedule."""
    queries = read_rows("queries.csv")
    results = []
    for view in ("multi", "single"):
        rows = [r for r in queries if r["view"] == view]
        targets = [r for r in rows if r["target"] == "1"]
        for provider in ("openai", "gemini"):
            matched = [r for r in targets if r[provider + "_match"] == "1"]
            on_time = [r for r in matched if float(r[provider + "_ms"]) <= int(r["budget_ms"])]
            results.append(
                CloudResult(
                    provider,
                    view,
                    len(rows),
                    len({r["clip"] for r in targets}),
                    len({r["clip"] for r in matched}),
                    len({r["clip"] for r in on_time}),
                    median(float(r[provider + "_ms"]) for r in rows),
                )
            )
    return results


def report(growth_pct: float = 10) -> None:
    policy = ProximityPolicy(min_linear_scale_ratio=1 + growth_pct / 100)
    rows = evaluate(replay(policy))
    n = len(rows)
    print(f"Local replay  |  {growth_pct:g}% minimum growth  |  times relative to endpoint")
    print("Clip       Local   Query ready     All advisories")
    for r in rows:
        local = "—" if r.local_ms is None else f"{r.local_ms} ms"
        query = "—" if r.query_ms is None else f"{r.query_ms} ms"
        print(f"{r.clip}  {local:>10}  {query:>12}  {r.all_local:>17}")
    print(f"Target advisory by −1 s    {sum(timely(r.local_ms) for r in rows)}/{n}")
    print(f"Target advisory by  0 s    {sum(timely(r.local_ms, 0) for r in rows)}/{n}")
    print(f"Target query by −1 s       {sum(timely(r.query_ms) for r in rows)}/{n}")
    print(
        f"All tracks                 {sum(r.all_local for r in rows)} advisories, "
        f"{sum(r.all_queries for r in rows)} queries ready"
    )
    print("\nSeparate fixed-input cloud measurements  |  original dispatch times")
    print("Service    View       Median     Target queried     Matched    Matched in time")
    for c in audit_cloud():
        print(
            f"{c.provider:<10} {c.view:<8} {c.median_ms / 1000:>6.3f} s"
            f"    {c.target_clips:>10}/{n}      {c.matched:>4}/{n}        {c.on_time:>6}/{n}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--growth",
        type=float,
        default=10.0,
        help="Minimum linear box growth in percent (original value 10).",
    )
    args = parser.parse_args()
    if not 0 <= args.growth <= 100:
        parser.error("--growth must be between 0 and 100")
    report(args.growth)
