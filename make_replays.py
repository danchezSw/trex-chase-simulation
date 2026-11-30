"""Regenerate only the animation replays (one crowd, seed 7, T. rex at 7.7 m/s) without the 400-run statistics.

Run:  py research/make_replays.py   -> research/replay_{straight,zigzag,door,freeze,pack2,pack5}.json
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sim import STRATS, run  # noqa: E402
from sim_pack import run_pack  # noqa: E402

for st in STRATS:
    r = run(7.7, st, trials=1, seed=7, record=True)
    (HERE / f"replay_{st}.json").write_text(json.dumps(r, separators=(",", ":")), encoding="utf-8")
    print(st, r["survival_pct"], "% got away in this one run")
for n in (2, 5):
    r = run_pack(7.7, "straight", n_rex=n, trials=1, seed=7, record=True)
    (HERE / f"replay_pack{n}.json").write_text(json.dumps(r, separators=(",", ":")), encoding="utf-8")
    print(f"pack{n}", r["survival_pct"], "% got away in this one run")
