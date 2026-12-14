"""Optional Matplotlib view of the recorded geometry. Run plot.py to render E12."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

from proximity import ProximityPolicy, StemPolicy, stem_request
from replay import decide, evaluate, load_tracks, read_rows, replay, timely


BG, PANEL, GRID, DIM = "#0b1e29", "#122c39", "#274655", "#afc7d1"
TEXT, MINT, GOLD = "#f1f8fa", "#56e5c1", "#ffbf69"


def stamp(ms):
    return "No output" if ms is None else f"{ms / 1000:.1f} s".replace("-", "−")


def draw(clip="E12", growth_pct=10):
    """Visualize a single retrospectively attributed track and both first outputs."""
    index = {r["clip"]: r["target"] for r in read_rows("events.csv")}
    policy = ProximityPolicy(min_linear_scale_ratio=1 + growth_pct / 100)
    tracks = load_tracks()[clip]
    history = tracks.get(index[clip], [])
    outputs = decide(history, policy)
    current = outputs.local_ms
    ready = outputs.query_ms
    rows = evaluate(replay(policy))
    fig = plt.figure(figsize=(12, 5.45), dpi=110, facecolor=BG)
    label = lambda x, y, s, **kw: fig.text(x, y, s, va="center", **kw)

    label(
        0.04,
        0.923,
        "PAWGUARD    /    " + clip + "    •    TRACK REPLAY",
        color=MINT,
        weight="bold",
        fontsize=11,
    )
    label(
        0.96,
        0.923,
        f"Minimum scale growth   {growth_pct:g}%",
        color=DIM,
        ha="right",
        fontsize=11,
    )
    if current is not None and ready is not None:
        gap = ready - current
        title = (
            "Both outputs were ready on the same frame"
            if gap == 0
            else f"The local alert fired {abs(gap)} ms {'before' if gap>0 else 'after'} the query was ready"
        )
    elif not history:
        title = "The target never reached the decision stage"
    elif current is not None:
        title = "Only the local alert fired"
    elif ready is not None:
        title = "A query was ready, but the local rule stayed silent"
    else:
        title = "Neither rule fired for the target"
    label(0.04, 0.815, title, color=TEXT, weight="bold", fontsize=21)

    # The left panel shows the actual normalized box locations on a blank image plane.
    box = fig.add_axes([0.04, 0.265, 0.37, 0.458], facecolor=PANEL)
    box.set(xlim=(0, 1), ylim=(1, 0), xticks=[], yticks=[])
    for spine in box.spines.values():
        spine.set_color(GRID)
    for j in range(1, 5):
        box.axvline(j / 5, color=GRID, lw=0.6, zorder=0)
        box.axhline(j / 5, color=GRID, lw=0.6, zorder=0)
    zone = policy.guard_zone_vertices
    box.add_patch(Polygon(zone, facecolor="#19474a", edgecolor="#499b8c", lw=1.2))
    box.text(0.05, 0.13, "Camera view   /   854 × 480", size=11, color=TEXT)
    box.text(0.5, 0.64, "Ground region", ha="center", size=11, color="#9de2d3")
    for row in history:
        x, y, x2, y2 = row.box
        box.add_patch(
            Rectangle(
                (x, y), x2 - x, y2 - y, ec="#bacfd7", facecolor="none", alpha=0.58, lw=0.85
            )
        )
    for when, color in ((ready, GOLD), (current, MINT)):
        for row in history:
            if round(row.time_s * 1000) == when:
                x, y, x2, y2 = row.box
                box.add_patch(Rectangle((x, y), x2 - x, y2 - y, ec=color, fc=color, lw=1.5))
    label(
        0.04,
        0.207,
        (
            "Target boxes across all sampled frames"
            if history
            else "No target boxes in the retained tracks"
        ),
        color=DIM,
        fontsize=10.5,
    )

    # Time runs left to right. An empty lane means the rule never fired.
    lane = fig.add_axes([0.46, 0.265, 0.495, 0.458], facecolor=BG)
    lane.set(xlim=(-2000, 0), ylim=(0, 1))
    lane.set_axis_off()
    for ms in (-2000, -1500, -1000, -500, 0):
        deadline = ms == -1000
        lane.plot(
            [ms, ms],
            [0.05, 0.83],
            color=DIM if deadline else GRID,
            ls="--" if deadline else "-",
            lw=1,
        )
        lane.text(
            ms,
            -0.123,
            stamp(ms),
            ha="center" if ms else "right",
            size=10,
            color=DIM,
            va="center",
        )
    lane.text(-1000, 0.904, "Deadline", ha="center", color=TEXT, fontsize=10)
    lane.text(0, 0.904, "Endpoint", ha="right", color=DIM, fontsize=10)
    request = stem_request(history, StemPolicy())
    for level, when, name, color in (
        (0.62, current, "Local alert", MINT),
        (0.19, ready, "Query ready", GOLD),
    ):
        lane.plot([-2000, 0], [level, level], lw=2, color=GRID)
        lane.text(-2000, level + 0.096, name, color=color, fontsize=12, weight="bold")
        lane.text(
            0, level + 0.096, stamp(when), ha="right", color=color, fontsize=12, weight="bold"
        )
        if when is not None:
            lane.plot([-2000, when], [level, level], lw=2, color=color)
            lane.scatter(
                [when],
                [level],
                c=color,
                s=106,
                edgecolor=BG,
                linewidth=1.8,
                zorder=4,
                clip_on=False,
            )
        if name == "Query ready" and request:
            lane.scatter(
                [obs.time_s * 1000 for _, obs in request["cards"][:-1]],
                [level] * (request["card_count"] - 1),
                s=25,
                c=color,
                zorder=3,
            )
    fig.add_artist(
        plt.Line2D([0.04, 0.96], [0.145, 0.145], transform=fig.transFigure, color=GRID)
    )
    label(0.04, 0.075, "12 CLIPS", color=DIM, fontsize=10.5, weight="bold")
    label(
        0.17,
        0.075,
        f"{sum(timely(r.local_ms) for r in rows)} target alerts by deadline",
        color=MINT,
        fontsize=11,
    )
    label(
        0.435,
        0.075,
        f"{sum(timely(r.query_ms) for r in rows)} target queries ready by deadline",
        color=GOLD,
        fontsize=11,
    )
    label(
        0.96,
        0.075,
        f"{sum(r.all_local for r in rows)} alerts across all tracks",
        color=TEXT,
        fontsize=11,
        ha="right",
    )
    return fig


if __name__ == "__main__":
    draw().savefig("replay.png", dpi=175, facecolor=BG)
