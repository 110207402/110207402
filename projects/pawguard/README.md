# PawGuard · A dog's view of a walk

**Can a camera flag an approaching object in time, even when a cloud model is still trying to identify it?**

[Run the interactive replay in Colab](https://colab.research.google.com/github/110207402/110207402/blob/main/projects/pawguard/PawGuard.ipynb) · [Read the notebook](PawGuard.ipynb) · [Inspect the decision rules](proximity.py) · [Methods and data](METHODS.md)

When my dog lowers its head on a walk, I can lose sight of whatever caught its attention. I proposed a camera on the harness to cover that blind spot. My first idea was to predict whether the dog intended to pick something up. Then I realized how much the camera itself would miss. It faces the path, leaving the dog's expression and posture largely out of frame.

I changed the question to one I could test. **Is the same object growing in the frame as it enters the area ahead of the dog?** The local rule checks that motion. In parallel, a second rule picks two or three views of the object for a vision-language model to interpret.

![Clip E12. A local alert at −1.4 s preceded query readiness at −1.1 s. The dashed line marks the −1 s deadline.](replay.png)

**Try E12.** The local alert fired 300 ms before the software even had enough views to ask the cloud. In the [notebook](PawGuard.ipynb), raise the minimum growth from 10% to 20%. The alert moves 300 ms later. At 25% it disappears. The query time stays fixed.

## What the replay showed

The recorded tracks come from **12 short development clips** drawn from six [EgoPet](https://www.amirbar.net/egopet/) sources. Time zero marks the annotated endpoint of an approach. The deadline falls one second earlier to allow time for a response.

| What happened to the target? | Clips |
| --- | ---: |
| Enough views for a cloud query by the deadline | 8 of 12 |
| Local alert by the deadline | 5 of 12 |
| Local alert by time zero | 7 of 12 |

The two rules run independently. Across **all** tracks, the local rule produced 24 alerts. In E10, it flagged another object while the intended target never reached the decision stage. That clip still counts as a miss. I would test alert frequency on longer, unselected walks before asking anyone to rely on the system.

## Would naming the object have helped?

I wanted the model to distinguish a bag lying on the path from one someone was carrying. In a separate experiment, I compared two services on the same 48 inputs each. The multi-frame schedule sent the intended object in seven of the 12 clips. Even the fastest multi-frame response took longer than the largest remaining time budget for those targets.

| Fixed inputs | Median response¹ | Target and context matched² | Matched by deadline |
| --- | ---: | ---: | ---: |
| GPT-5.4 mini · multiple views | 1.228 s | 5/12 | 0/12 |
| Gemini 3.6 Flash · multiple views | 2.241 s | 7/12 | 0/12 |
| GPT-5.4 mini · early single view | 1.200 s | 4/12 | 0/12 |
| Gemini 3.6 Flash · early single view | 2.087 s | 5/12 | 0/12 |

¹ Each row uses 24 recorded calls. The two services ran in separate batches.

² A match requires the target's category and visible relation to agree with one AI reviewer's labels. The deadline calculation uses recorded response times and a fixed dispatch schedule. [Inspect the paired measurements](data/queries.csv).

That timing gap is why the local alert can fire on its own. A cloud response can add context later. The next question I would test is whether looking farther back in the video gives the model time to identify the right object before competing tracks use up the query budget.

## Reproduce locally

The [replay](replay.py) starts with 1,011 saved observations from 124 tracks. Python 3.10+ is enough. It needs no video downloads, model weights or API keys.

```sh
git clone --depth 1 https://github.com/110207402/110207402.git
cd 110207402/projects/pawguard
python3 replay.py
python3 replay.py --growth 20
python3 -m unittest -v
```

- [Audit an earlier experiment](earlier.py) with `python3 earlier.py`. See why zero alerts over 2.61 hours still left too much statistical uncertainty.
- [Explore the evaluation notes](METHODS.md) for the tracking bug caught by truncating clips, the detector setup and the limits of each experiment.
- [Regenerate the figure](plot.py) with `python3 plot.py` if Matplotlib is installed.

## Project context

I developed PawGuard as a solo entry for Chunghwa Telecom's 2026 innovation competition. I proposed the harness camera, questioned what its viewpoint could establish and directed the experiments. I used Codex for implementation, testing, visual review and documentation.

This research prototype measures apparent approach in recorded video. Real-world contact, ingestion prevention and live phone performance remain unverified. [Data sources and attribution](METHODS.md#data-credits) · [More projects](https://github.com/110207402)
