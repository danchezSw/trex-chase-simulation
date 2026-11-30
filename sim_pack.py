"""Bonus round: what if more than one T. rex hunts the same crowd?

Same crowd, same people, same rules and the same random seeds as sim.py; only the number of T. rexes changes.
With n_rex = 1 this reproduces sim.py exactly (checked at start-up).

Extra assumptions for the bonus round (nothing is known about how tyrannosaurs hunted together):
- The T. rexes arrive together: with 2 or more they start 8 m from the centre, evenly spaced, facing outwards.
- "independent": each one goes after the nearest person it can sense (within 300 m), even if another
  T. rex is already chasing that person.
- "split up": a T. rex never picks a person another T. rex is already chasing (the simplest kind of teamwork).
- People run directly away from the nearest T. rex (or to their doorway). Getting away = more than 300 m from
  every T. rex, reaching a doorway, or lasting the 5 minutes.
- Each T. rex pauses 3 s after a tag, exactly like the single T. rex.

Run:  py research/sim_pack.py   (prints the table, writes pack_results.json and replay_pack*.json)
"""
import json
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sim import CATCH_R, DT, HERE, N, PAUSE, REX_TAU, SENSE_R, SPEEDS, T_END, TRIALS, crowd, run


def run_pack(speed, strat, n_rex=1, coord=False, trials=TRIALS, seed=1, turn_deg=30.0, record=False):
    if strat not in ("straight", "door", "freeze"):
        raise ValueError(strat)
    rng = np.random.default_rng(seed)
    c = crowd(rng, trials)
    pos = c["pos"].copy()
    R, ti = n_rex, np.arange(trials)
    state = np.zeros((trials, N), np.int8)          # 0 running, 1 tagged, 2 got away
    t_caught = np.full((trials, N), np.nan)
    by_rex = np.full((trials, N), -1, np.int8)      # which T. rex made the tag
    ang = np.arange(R) * 2 * np.pi / R
    off = 0.0 if R == 1 else 8.0
    rex = np.broadcast_to(np.stack([off * np.cos(ang), off * np.sin(ang)], -1), (trials, R, 2)).copy()
    rex_h = np.broadcast_to(ang if R > 1 else np.zeros(1), (trials, R)).copy()
    rex_v = np.zeros((trials, R))
    pause = np.zeros((trials, R))
    omega = math.radians(turn_deg)
    frames = []
    for k in range(int(T_END / DT)):
        t = k * DT
        active = state == 0
        # ---- people (same model as sim.py) ----
        tt = np.maximum(t - c["react"], 0.0)
        ramp = 1 - np.exp(-tt / 1.0)
        tired = np.where(tt > c["hold"], c["jog"] + (c["vmax"] - c["jog"]) * np.exp(-(tt - c["hold"]) / 12.0), c["vmax"])
        v = np.where(t > c["react"], tired * ramp, 0.0)
        rel = pos[:, :, None, :] - rex[:, None, :, :]                   # (trials, N, R, 2)
        dist = np.linalg.norm(rel, axis=-1) + 1e-9
        near = dist.argmin(-1)
        away = np.take_along_axis(rel, near[..., None, None], 2)[:, :, 0, :]
        dn = np.take_along_axis(dist, near[..., None], 2)[..., 0]
        u = away / dn[..., None]
        if strat == "door":
            to_door = c["door"] - pos
            dd = np.linalg.norm(to_door, axis=-1) + 1e-9
            u = to_door / dd[..., None]
        if strat == "freeze":
            v = np.zeros_like(v)
        step = np.where(active[..., None], u * (v * DT)[..., None], 0.0)
        if strat == "door":
            step = np.where((dd < v * DT)[..., None], to_door, step)
        pos = pos + step
        if strat == "door":
            state[active & (np.linalg.norm(c["door"] - pos, axis=-1) < 1.0)] = 2
        dmin = np.linalg.norm(pos[:, :, None, :] - rex[:, None, :, :], axis=-1).min(-1)
        state[active & (dmin > SENSE_R)] = 2
        active = state == 0
        # ---- T. rexes ----
        d_now = np.linalg.norm(pos[:, :, None, :] - rex[:, None, :, :], axis=-1)
        taken = np.zeros((trials, N), bool)
        for j in range(R):
            ok = active & (d_now[:, :, j] < SENSE_R)
            if coord:
                ok &= ~taken
            cand = np.where(ok, d_now[:, :, j], np.inf)
            tgt = cand.argmin(1)
            has = np.isfinite(cand[ti, tgt])
            if coord:
                taken[ti[has], tgt[has]] = True
            moving = (pause[:, j] <= 0) & has
            tp = pos[ti, tgt] + step[ti, tgt] / DT * 0.5
            want = np.arctan2(tp[:, 1] - rex[:, j, 1], tp[:, 0] - rex[:, j, 0])
            dh = (want - rex_h[:, j] + np.pi) % (2 * np.pi) - np.pi
            rex_h[:, j] = rex_h[:, j] + np.clip(dh, -omega * DT, omega * DT)
            rex_v[:, j] = np.where(moving, rex_v[:, j] + (speed - rex_v[:, j]) * DT / REX_TAU, 0.0)
            rex[:, j] = rex[:, j] + np.stack([np.cos(rex_h[:, j]), np.sin(rex_h[:, j])], -1) * (rex_v[:, j] * DT)[:, None]
        pause = np.maximum(pause - DT, 0.0)
        # ---- tags: at most one per T. rex per step ----
        for j in range(R):
            active = state == 0
            d_after = np.linalg.norm(pos - rex[:, j][:, None, :], axis=-1)
            caught = active & (d_after < CATCH_R) & (pause[:, j] <= 0)[:, None]
            first = np.where(caught, d_after, np.inf).argmin(1)
            idx = np.nonzero(caught[ti, first])[0]
            state[idx, first[idx]] = 1
            t_caught[idx, first[idx]] = t
            by_rex[idx, first[idx]] = j
            pause[idx, j] = PAUSE
            rex_v[idx, j] = 0.0
        if record and k % 10 == 0:
            frames.append({"t": round(t, 2),
                           "rex": [[round(float(x), 1), round(float(y), 1)] for x, y in rex[0]],
                           "p": [[round(float(x), 1), round(float(y), 1), int(s)] for (x, y), s in zip(pos[0], state[0])]})
        if not (state == 0).any():
            break
    if record:   # final state, so the animation knows how everyone ended
        frames.append({"t": round(t, 2),
                       "rex": [[round(float(x), 1), round(float(y), 1)] for x, y in rex[0]],
                       "p": [[round(float(x), 1), round(float(y), 1), int(s)] for (x, y), s in zip(pos[0], state[0])]})
    surv = state != 1
    res = {"speed_ms": speed, "strategy": strat, "n_rex": R, "teamwork": coord,
           "survival_pct": round(float(surv.mean() * 100), 1),
           "survival_pct_p10_p90": [round(float(np.percentile(surv.mean(1) * 100, 10)), 1),
                                    round(float(np.percentile(surv.mean(1) * 100, 90)), 1)],
           "you_survival_pct": round(float(surv[:, 0].mean() * 100), 1),
           "caught_mean": round(float((state == 1).sum(1).mean()), 1),
           "caught_per_rex": round(float((state == 1).sum(1).mean() / R), 1),
           "median_time_to_catch_s": round(float(np.nanmedian(t_caught)), 1) if np.isfinite(t_caught).any() else None}
    if record:
        res["_frames"] = frames
        res["_crowd0"] = {"vmax": [round(float(x), 2) for x in c["vmax"][0]],
                          "door": [[round(float(x), 1), round(float(y), 1)] for x, y in c["door"][0]]}
    return res


def main():
    # sanity check: one T. rex must give exactly the sim.py numbers
    for st in ("straight", "door"):
        a, b = run(7.7, st, trials=60, seed=3), run_pack(7.7, st, n_rex=1, trials=60, seed=3)
        assert (a["survival_pct"], a["you_survival_pct"]) == (b["survival_pct"], b["you_survival_pct"]), (st, a, b)
    print("check: n_rex=1 reproduces sim.py\n")
    results = []
    hdr = f"{'speed':>6} {'strategy':>9} {'rexes':>5} {'team':>5} {'survive%':>9} {'p10-p90':>13} {'YOU%':>6} {'tagged':>7} {'per rex':>8}"
    print(hdr)

    def show(r):
        print(f"{r['speed_ms']:6.1f} {r['strategy']:>9} {r['n_rex']:5d} {str(r['teamwork']):>5} {r['survival_pct']:9.1f} "
              f"{str(r['survival_pct_p10_p90']):>13} {r['you_survival_pct']:6.1f} {r['caught_mean']:7.1f} {r['caught_per_rex']:8.1f}")

    for sp in SPEEDS.values():
        for n in (1, 2, 3, 5):
            r = run_pack(sp, "straight", n_rex=n); results.append(r); show(r)
    for n in (2, 5):
        r = run_pack(7.7, "straight", n_rex=n, coord=True); results.append(r); show(r)
    for sp in SPEEDS.values():
        for n in (2, 5):
            r = run_pack(sp, "door", n_rex=n); results.append(r); show(r)
    for n in (2, 5):
        r = run_pack(7.7, "freeze", n_rex=n); results.append(r); show(r)
    (HERE / "pack_results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    for n in (2, 5):   # replays for the animation: the same crowd (seed 7) as replay_straight.json
        r = run_pack(7.7, "straight", n_rex=n, trials=1, seed=7, record=True)
        (HERE / f"replay_pack{n}.json").write_text(json.dumps(r, separators=(",", ":")), encoding="utf-8")
    print("\nwrote pack_results.json and replay_pack2.json, replay_pack5.json")


if __name__ == "__main__":
    main()
