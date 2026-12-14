# PawGuard experiment notes

[Case study](README.md) · [Local rules](proximity.py) · [Replay and scoring](replay.py) · [Tests](test_replay.py)

The project went through several detector and alert designs. Each experiment below has its own inputs and denominator. All times in the published data are relative to an event or a deadline. The replay package contains numerical data and code. The [research demo](https://110207402.github.io/110207402/pawguard/) shows annotated excerpts from E01 and E12. [Film credits and source licenses](https://110207402.github.io/110207402/pawguard/credits.txt) cover the footage and animation.

## 1. When can a camera raise a local alert?

**September 2026 · v26 · 12 development clips from six EgoPet sources.** Of 14 candidate events, 12 had a visible target at or before the cutoff. A reviewer marked an object-directed endpoint in each clip. The scoring deadline was one second before that endpoint.

### What the original system ran

1. Sample frames at 10 Hz. Retain cached ECDet-L detections with confidence of at least 0.10.
2. Associate detections across frames by matching boxes to constant-velocity predictions with the Hungarian algorithm. Require two real observations spanning at least 0.1 seconds for a track.
3. Rank active tracks and admit up to five per frame. Save observations only when a selected track has a detection.
4. Run two rules independently on each admitted history. Each rule can fire once per track. The first raises a local alert. The second picks frames to send for interpretation.
5. After replay, use the annotated target boxes to identify the corresponding track for scoring. Retain clips where the target dropped out.

**The public code starts at step 4.** It recomputes both decisions on all 124 retained tracks. [tracks.csv](data/tracks.csv) contains 1,011 detector observations. Coordinates are normalized left, top, right and bottom edges for 854 × 480 frames, rounded to seven decimals. Track IDs restart in each clip. The software uses the elapsed time between observations. It never needs to know when a clip will end.

### Decision rules

Both rules require a box at least 24 pixels on its longer side and 8 pixels on its shorter side.

- **Local alert.** The bottom center must lie inside the trapezoid in [ProximityPolicy](proximity.py). Linear scale is the square root of normalized box area. Compare it with the median scale of that track 0.3 to 0.8 seconds earlier. Require at least 10% growth in two consecutive qualifying observations no more than 150 ms apart. A larger image can also result from camera motion or a change in the detector box.
- **Query ready.** Take the earliest eligible observation and the first eligible one at least 400 ms later. If another observation already lies at least 200 ms from both ends, include the one with the most pixel support. The query can go ahead with two views. A model response cannot trigger, cancel or postpone the local alert.

[events.csv](data/events.csv) records the original target ID, first output times for that target and counts across all tracks. A blank time means the rule never fired for that target. In E10 the annotated target was absent from the retained observations, even though a different track produced an alert. The replay counts that as a miss.

[The tests](test_replay.py) compare all 12 sets of target times and per-clip totals to the saved results. At 21 cutoffs per clip they also remove the future observations and rerun the decision rules. These tests cover the decisions downstream of tracking. The original pipeline separately checked that immediate, delayed and missing model replies left local alert times unchanged.

### Why check every cutoff?

An earlier tracking experiment had a subtle bug. When an object disappeared and later returned, the offline code filled a gap in the history. That changed features computed for an earlier frame. Replaying only the frames available at each instant exposed differences in 250 of 266 comparisons. After switching to incremental updates, all 266 agreed. The old risk model still produced no timely target activations on the eight cases with a timely track. The later prototype uses the explicit image-scale rule above.

## 2. How much time did cloud interpretation need?

**September 2026 · v28 · separate fixed-input experiment.** A different scheduling policy selected 24 inputs per condition from the same 12 clips. Each input went to both providers, once per provider. Multi-frame inputs used two or three crops. The early condition used one crop. Both the timing and the chosen tracks could change, so the comparison cannot isolate the effect of frame count.

[queries.csv](data/queries.csv) pairs 48 inputs with 96 measured completion times. Each row records whether the request contained the target, the remaining milliseconds until the deadline at dispatch and the result for each provider. Scoring uses model-generated reference labels fixed before the calls. A match requires agreement on both the object category and its visible relation to the scene, such as lying on the ground or being held. A field without a usable reference earns no credit.

The recorded models were GPT-5.4 mini and Gemini 3.6 Flash. The providers ran in separate batches. Reported latency is client-side completion time across all 24 requests in each condition. The two batches share images and evaluation criteria, but network conditions can differ. Each target match counts at most once per clip. [audit_cloud](replay.py) compares each recorded duration with the time left at the scheduled dispatch. It makes no new API calls.

For the multi-frame requests containing the target, only 100 or 500 ms remained. Even the fastest completion in that batch took over 900 ms. A faster provider alone would still leave five clips in which the scheduler never sent the target. This led to two separate questions for a follow-up experiment. Can a longer observation window reveal the right object earlier? How often would extra candidates crowd it out?

## 3. What can zero alerts tell us?

**August 2026 · v14 · earlier RF-DETR and learned risk model.** This experiment required two successive high scores before warning. Its results belong to this earlier model only.

- [54 controlled trials](data/controlled.csv) used synthetic trajectories with composited objects. The rule gave a timely target warning in 26 of 27 simulated contact cases and stayed silent in all 27 comparison cases. These trials checked behavior under controlled motion.
- [Six natural video sources](data/exposure.csv) supplied 9,406 seconds of footage. The sources were separate from development of this rule and model. They had been seen in an older experiment. The rule emitted zero alerts across 5,219 qualified tracks.

Under a constant-rate Poisson model, the probability of observing zero events over T hours is exp(−rate × T). Setting that probability to 0.05 gives a one-sided 95% upper bound of **1.1466 alerts per hour**. My target was at most one per hour. Even with zero alerts, the observation period was too short. Correlation within walks and differences between cameras further limit the inference. [earlier.py](earlier.py) reproduces the counts and bound from the recorded outcomes.

## Data credits

- Bar et al., [EgoPet](https://www.amirbar.net/egopet/), ECCV 2024. [Dataset and noncommercial research terms](https://huggingface.co/datasets/amirbar1/egopet) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The numerical exports use anonymized model outputs, relative times and experimental scores derived from selected clips. The derived EgoPet data here follow the same noncommercial terms.
- Proença and Simões, [TACO](https://github.com/pedropro/TACO). The earlier controlled experiment used objects from this dataset. Only the resulting trial statistics are included.
