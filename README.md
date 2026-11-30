# I Simulated 100 People Running From a T. Rex — the simulation

The Python code behind the video. Every result about who gets away comes from these files.

## Run it
Needs Python 3.10+ and NumPy (`pip install numpy`).

```
python sim.py            # one T. rex: one-on-one chases + 100 people x 4 strategies x 3 speeds, 400 runs each (a few minutes)
python sim_pack.py       # bonus round: 1, 2, 3 and 5 T. rexes (slower: ~30 minutes)
python make_replays.py   # the single runs animated in the video (replay_*.json)
```
`sim_results.json` and `pack_results.json` are the exact outputs used in the video.

## The model in one paragraph
A flat, open plain with no obstacles. The T. rex starts in the middle, standing; its top speed is 5.0, 7.7 or 11.0 m/s (18, 28 or 40 km/h), reached with a 2.5 s time constant; it turns at most 30° per second, senses everyone within 300 m whether they move or not, and goes after the nearest person. A tag is a touch within 2.5 m, after which it pauses for 3 s. A hundred adults start 25–200 m away, each with a random top speed (mean 6.0 m/s), reaction time (0.8–3 s) and stamina (top speed held 6–14 s, then a jog). "You" are 60 m away: 24 km/h for 8 s, then a ~11 km/h jog. Getting away means getting more than 300 m from the T. rex, reaching your own doorway, or lasting 5 minutes. Each scenario runs 400 times with different random crowds.

Published facts, every assumption and the honest limits of the model are listed in `SOURCES_AND_ASSUMPTIONS.md`.

## Limits
It's a game of tag on an idealised plain, not a prediction. The T. rex's real top speed and stamina are unknown, so the code brackets the published range instead of picking one number. The group behaviour in the bonus round is invented: nobody knows how, or whether, tyrannosaurs hunted together.
