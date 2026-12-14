"""PawGuard's original per-track decision rules, adapted for numerical replay.

Each Observation holds a normalized xyxy box from an existing track.
The two branches share observations, but neither depends on the other.
Image paths, file hashes and the external services are omitted.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass
from typing import Any, Iterable


@dataclass(frozen=True)
class StemPolicy:
    min_long_side_px: float = 24.0
    min_short_side_px: float = 8.0
    pair_separation_s: float = 0.40
    middle_margin_s: float = 0.20


@dataclass(frozen=True)
class ProximityPolicy:
    # A fixed trapezoid in normalized image coordinates.  The vertices are
    # [top-left, top-right, bottom-right, bottom-left].  They represent the
    # central ground corridor of a low, forward-facing chest camera.
    guard_zone_vertices: tuple[tuple[float, float], ...] = (
        (0.32, 0.45),
        (0.68, 0.45),
        (0.96, 1.00),
        (0.04, 1.00),
    )
    min_long_side_px: float = 24.0
    min_short_side_px: float = 8.0
    looming_lookback_s: float = 0.30
    looming_max_lookback_s: float = 0.80
    min_linear_scale_ratio: float = 1.10
    minimum_consecutive_observations: int = 2
    maximum_inter_observation_gap_s: float = 0.15


@dataclass(frozen=True)
class Observation:
    time_s: float
    box: tuple[float, float, float, float]
    confidence: float
    frame_width: int
    frame_height: int

    @property
    def width_px(self) -> float:
        return max(0.0, self.box[2] - self.box[0]) * self.frame_width

    @property
    def height_px(self) -> float:
        return max(0.0, self.box[3] - self.box[1]) * self.frame_height

    @property
    def long_side_px(self) -> float:
        return max(self.width_px, self.height_px)

    @property
    def short_side_px(self) -> float:
        return min(self.width_px, self.height_px)

    @property
    def normalized_area(self) -> float:
        return max(0.0, self.box[2] - self.box[0]) * max(0.0, self.box[3] - self.box[1])

    @property
    def linear_scale(self) -> float:
        return math.sqrt(max(self.normalized_area, 1e-12))

    @property
    def bottom_center(self) -> tuple[float, float]:
        return ((self.box[0] + self.box[2]) / 2.0, self.box[3])


def _cross(a: tuple[float, float], b: tuple[float, float], p: tuple[float, float]) -> float:
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def point_in_convex_polygon(
    point: tuple[float, float], vertices: Iterable[tuple[float, float]]
) -> bool:
    """Boundary-inclusive test for a consistently wound convex polygon."""
    rows = list(vertices)
    if len(rows) < 3:
        raise ValueError("a polygon needs at least three vertices")
    crosses = [
        _cross(rows[index], rows[(index + 1) % len(rows)], point) for index in range(len(rows))
    ]
    return all(value >= -1e-12 for value in crosses) or all(value <= 1e-12 for value in crosses)


def quality_qualified(
    observation: Observation, long_side_px: float, short_side_px: float
) -> bool:
    return (
        observation.long_side_px + 1e-12 >= long_side_px
        and observation.short_side_px + 1e-12 >= short_side_px
    )


def _information_key(observation: Observation) -> tuple[float, float, float, float]:
    # Pixel support dominates detector confidence; earlier time is the stable
    # final tie-break.  Sharpness is intentionally omitted here because the
    # online core need not decode pixels to schedule a request.
    return (
        observation.short_side_px,
        observation.long_side_px,
        observation.confidence,
        -observation.time_s,
    )


def stem_request(observations: list[Observation], policy: StemPolicy) -> dict[str, Any] | None:
    """Return the earliest multi-frame request for one track, or None.

    EARLY is the first pixel-qualified observation.  NEAR is the earliest
    later observation at least pair_separation_s after EARLY.  A distinct
    MAX_INFORMATION card is included only if an interior observation exists;
    two-card requests are valid and are not delayed waiting for a third view.
    """
    qualified = [
        row
        for row in sorted(observations, key=lambda item: item.time_s)
        if quality_qualified(row, policy.min_long_side_px, policy.min_short_side_px)
    ]
    if len(qualified) < 2:
        return None
    early = qualified[0]
    for near in qualified[1:]:
        if near.time_s - early.time_s < policy.pair_separation_s - 1e-12:
            continue
        interior = [
            row
            for row in qualified[1:]
            if row.time_s - early.time_s >= policy.middle_margin_s - 1e-12
            and near.time_s - row.time_s >= policy.middle_margin_s - 1e-12
        ]
        cards: list[tuple[str, Observation]] = [("early", early)]
        if interior:
            cards.append(("max_information", max(interior, key=_information_key)))
        cards.append(("near", near))
        return {
            "request_time_s": near.time_s,
            "cards": cards,
            "card_count": len(cards),
        }
    return None


def looming_features(
    observations: list[Observation], current_time_s: float, policy: ProximityPolicy
) -> dict[str, Any]:
    """Compare sqrt(box area) with the median over the lookback window."""
    prefix = sorted(
        (row for row in observations if row.time_s <= current_time_s + 1e-12),
        key=lambda row: row.time_s,
    )
    if not prefix:
        return {"available": False, "reason": "no_observation"}
    current = prefix[-1]
    lower = current.time_s - policy.looming_max_lookback_s
    upper = current.time_s - policy.looming_lookback_s
    reference = [row for row in prefix[:-1] if lower - 1e-12 <= row.time_s <= upper + 1e-12]
    if not reference:
        return {
            "available": False,
            "reason": "insufficient_past_span",
            "current_time_s": current.time_s,
            "current_linear_scale": current.linear_scale,
        }
    reference_scale = statistics.median(row.linear_scale for row in reference)
    ratio = current.linear_scale / max(reference_scale, 1e-12)
    return {
        "available": True,
        "reason": None,
        "current_time_s": current.time_s,
        "reference_start_s": reference[0].time_s,
        "reference_end_s": reference[-1].time_s,
        "reference_count": len(reference),
        "reference_linear_scale_median": reference_scale,
        "current_linear_scale": current.linear_scale,
        "linear_scale_ratio": ratio,
        "positive": ratio + 1e-12 >= policy.min_linear_scale_ratio,
    }


def instantaneous_proximity(
    observations: list[Observation], current_time_s: float, policy: ProximityPolicy
) -> dict[str, Any]:
    prefix = sorted(
        (row for row in observations if row.time_s <= current_time_s + 1e-12),
        key=lambda row: row.time_s,
    )
    if not prefix:
        return {"qualifies": False, "reason": "no_observation"}
    current = prefix[-1]
    fresh = abs(current.time_s - current_time_s) <= 1e-6
    pixel_ok = quality_qualified(current, policy.min_long_side_px, policy.min_short_side_px)
    in_guard_zone = point_in_convex_polygon(current.bottom_center, policy.guard_zone_vertices)
    looming = looming_features(prefix, current_time_s, policy)
    qualifies = bool(fresh and pixel_ok and in_guard_zone and looming.get("positive", False))
    reasons = []
    if not fresh:
        reasons.append("no_current_detector_observation")
    if not pixel_ok:
        reasons.append("pixel_support_below_floor")
    if not in_guard_zone:
        reasons.append("outside_fixed_guard_zone")
    if not looming.get("available", False):
        reasons.append(str(looming.get("reason")))
    elif not looming.get("positive", False):
        reasons.append("no_positive_looming")
    return {
        "qualifies": qualifies,
        "reason": None if qualifies else ";".join(reasons),
        "time_s": current_time_s,
        "box": list(current.box),
        "bottom_center": list(current.bottom_center),
        "pixel_qualified": pixel_ok,
        "in_guard_zone": in_guard_zone,
        "looming": looming,
    }


def first_proximity_advisory(
    observations: list[Observation], policy: ProximityPolicy
) -> dict[str, Any] | None:
    """Return the first advisory supported by consecutive detections.

    Confirmation is per associated track and uses no interpolated boxes.  The
    function makes no claim about dog intent, future contact, or ingestion.
    """
    ordered = sorted(observations, key=lambda row: row.time_s)
    streak: list[dict[str, Any]] = []
    for row in ordered:
        state = instantaneous_proximity(ordered, row.time_s, policy)
        if not state["qualifies"]:
            streak = []
            continue
        if (
            streak
            and row.time_s - float(streak[-1]["time_s"])
            > policy.maximum_inter_observation_gap_s + 1e-12
        ):
            streak = []
        streak.append(state)
        if len(streak) >= policy.minimum_consecutive_observations:
            return {
                "time_s": row.time_s,
                "confirmation_count": policy.minimum_consecutive_observations,
                "first_support_time_s": float(
                    streak[-policy.minimum_consecutive_observations]["time_s"]
                ),
                "state": state,
                "claim": "named_or_generic_proximity_advisory_only",
            }
    return None
