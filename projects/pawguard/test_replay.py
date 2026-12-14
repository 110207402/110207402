from __future__ import annotations

import unittest

from proximity import (
    Observation,
    ProximityPolicy,
    StemPolicy,
    first_proximity_advisory,
    point_in_convex_polygon,
    stem_request,
)


def obs(t: float, side: float, cx: float = 0.5, bottom: float = 0.8) -> Observation:
    half = side / 2.0
    return Observation(
        time_s=t,
        box=(cx - half, bottom - side, cx + half, bottom),
        confidence=0.8,
        frame_width=1000,
        frame_height=1000,
    )


class GeometryTests(unittest.TestCase):
    def test_guard_zone_is_boundary_inclusive_and_rejects_sidewalk_edge(self) -> None:
        policy = ProximityPolicy()
        assert point_in_convex_polygon((0.5, 0.7), policy.guard_zone_vertices)
        assert point_in_convex_polygon((0.32, 0.45), policy.guard_zone_vertices)
        assert not point_in_convex_polygon((0.02, 0.5), policy.guard_zone_vertices)

    def test_stem_emits_earliest_pair_without_waiting_for_third_card(self) -> None:
        request = stem_request([obs(0.0, 0.04), obs(0.2, 0.05), obs(0.4, 0.06)], StemPolicy())
        assert request is not None
        assert request["request_time_s"] == 0.4
        assert [name for name, _ in request["cards"]] == ["early", "max_information", "near"]

    def test_stem_uses_two_cards_when_no_distinct_interior_exists(self) -> None:
        request = stem_request([obs(0.0, 0.04), obs(0.4, 0.06)], StemPolicy())
        assert request is not None
        assert [name for name, _ in request["cards"]] == ["early", "near"]

    def test_advisory_requires_positive_looming_and_two_consecutive_real_observations(
        self,
    ) -> None:
        rows = [obs(0.0, 0.040), obs(0.1, 0.041), obs(0.3, 0.050), obs(0.4, 0.056)]
        alert = first_proximity_advisory(rows, ProximityPolicy())
        assert alert is not None
        assert alert["time_s"] == 0.4
        assert alert["claim"] == "named_or_generic_proximity_advisory_only"

    def test_static_or_shrinking_track_never_advises(self) -> None:
        rows = [obs(0.0, 0.06), obs(0.1, 0.06), obs(0.3, 0.058), obs(0.4, 0.057)]
        assert first_proximity_advisory(rows, ProximityPolicy()) is None

    def test_future_observations_cannot_change_a_prefix_decision(self) -> None:
        policy = ProximityPolicy()
        prefix = [obs(0.0, 0.040), obs(0.1, 0.041), obs(0.3, 0.050), obs(0.4, 0.056)]
        with_future = prefix + [obs(0.5, 0.020), obs(0.6, 0.015)]
        assert first_proximity_advisory(prefix, policy) == first_proximity_advisory(
            with_future, policy
        )


class ReplayTests(unittest.TestCase):
    def test_every_saved_target_and_all_track_totals(self):
        from replay import evaluate, read_rows, replay

        expected = read_rows("events.csv")
        results = evaluate(replay())
        self.assertEqual(len(results), 12)
        self.assertEqual({r.clip for r in results}, {f"E{i:02d}" for i in range(1, 13)})
        for result, ref in zip(results, expected, strict=True):
            with self.subTest(clip=result.clip):
                for name in ("local_ms", "query_ms", "all_local", "all_queries"):
                    self.assertEqual(
                        getattr(result, name), int(ref[name]) if ref[name] else None
                    )

    def test_every_truncated_replay_agrees_with_full_run(self):
        from replay import decide, load_tracks, replay

        # At each of the 21 frame cutoffs in each clip, rerun with future rows removed.
        full = replay()
        for clip, tracks in load_tracks().items():
            for i in range(-2000, 1, 100):
                for track, history in tracks.items():
                    partial = decide(
                        [obs for obs in history if round(1000 * obs.time_s) <= i],
                        ProximityPolicy(),
                    )
                    for event in ("local_ms", "query_ms"):
                        when = getattr(full[clip][track], event)
                        self.assertEqual(
                            getattr(partial, event),
                            when if when is not None and when <= i else None,
                            (clip, i, track, event),
                        )

    def test_example_does_not_wait_for_a_query(self):
        from replay import evaluate, replay

        e12 = next(r for r in evaluate(replay()) if r.clip == "E12")
        self.assertEqual((e12.local_ms, e12.query_ms), (-1400, -1100))

    def test_timing_and_competing_tracks(self):
        from replay import evaluate, replay, timely

        self.assertTrue(timely(-1000))
        self.assertFalse(timely(-999))
        self.assertFalse(timely(None))
        rows = evaluate(replay())
        self.assertEqual(sum(timely(r.local_ms) for r in rows), 5)
        self.assertEqual(sum(timely(r.local_ms, 0) for r in rows), 7)
        self.assertEqual(sum(timely(r.query_ms) for r in rows), 8)
        self.assertEqual(sum(r.all_local for r in rows), 24)
        self.assertEqual(sum(r.all_queries for r in rows), 65)
        missed = next(r for r in rows if r.clip == "E10")
        self.assertIsNone(missed.local_ms)
        self.assertGreater(missed.all_local, 0)

    def test_provider_comparison(self):
        from replay import audit_cloud

        cases = audit_cloud()
        self.assertEqual(len(cases), 4)
        for c in cases:
            self.assertEqual((c.queries, c.target_clips, c.on_time), (24, 7, 0))
        self.assertEqual(
            {(c.provider, c.view): (c.matched, round(c.median_ms)) for c in cases},
            {
                ("openai", "multi"): (5, 1228),
                ("gemini", "multi"): (7, 2241),
                ("openai", "single"): (4, 1200),
                ("gemini", "single"): (5, 2087),
            },
        )

    def test_long_gap_breaks_confirmation(self):
        history = [obs(0, 0.04), obs(0.1, 0.04), obs(0.3, 0.05), obs(0.5, 0.06)]
        self.assertIsNone(first_proximity_advisory(history, ProximityPolicy()))


class PriorExperimentTests(unittest.TestCase):
    def test_exposure_is_too_short_for_the_gate(self):
        from earlier import zero_count_upper
        from replay import read_rows

        rows = read_rows("exposure.csv")
        self.assertEqual(sum(int(r["alerts"]) for r in rows), 0)
        seconds = sum(int(r["seconds"]) for r in rows)
        self.assertEqual(seconds, 9406)
        self.assertAlmostEqual(zero_count_upper(seconds / 3600), 1.1466, places=4)

    def test_separate_controlled_set(self):
        from replay import read_rows

        trials = read_rows("controlled.csv")
        pos = [r for r in trials if r["motion"].startswith("contact")]
        others = [r for r in trials if r not in pos]
        self.assertEqual((len(pos), len(others)), (27, 27))
        self.assertEqual(sum(int(r["lead_ms"] or 0) >= 1000 for r in pos), 26)
        self.assertEqual(sum(int(r["any_alert"]) for r in others), 0)
