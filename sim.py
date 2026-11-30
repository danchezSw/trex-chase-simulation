"""T. rex vs 100 people — a simple, honest chase model.

Everything the narration says about outcomes comes from this file.
Run:  py research/sim.py            (prints the result tables, writes sim_results.json + replay_*.json)

MODEL (assumptions are marked; facts and sources are in ../facts.md)
- Open flat plain with no edge, time step 0.05 s, the hunt lasts 5 minutes (300 s).
- T. rex starts at (0, 0), standing still. Top speed is the scenario variable:
    5.0 m/s  (~18 km/h)  "slow"   — near the low end of published estimates (Sellers et al. 2017 review ~5–15 m/s)
    7.7 m/s  (~28 km/h)  "model"  — highest speed reached by the Sellers et al. 2017 model
    11.0 m/s (~40 km/h)  "fast"   — Hutchinson: "11 m/s would be pushing it" (upper plausible)
  Acceleration: speed approaches top speed with a 2.5 s time constant (assumption: big body, slow start).
  Turning: at most 30°/s (from "a 45° turn would take one or two seconds", Hutchinson et al. 2007 model);
  sensitivity run at 60°/s because Snively et al. 2019 found tyrannosaurs about twice as agile as other big theropods.
  Senses: sees and smells everyone within 300 m whether they move or not (Stevens 2006 vision; Zelenitsky 2009 smell).
  Targets the nearest person, steers at where that person will be in 0.5 s.
  A tag happens within 2.5 m; afterwards it stops for 3 s, then starts again from standstill (assumption).
- 100 adults (no children in this model). For each person (assumptions, typical-population spread):
    top sprint speed  ~ Normal(6.0, 0.9) m/s, clipped to 3.5–9.0  (6.0 m/s = 21.6 km/h)
    reaction delay    ~ Uniform(0.8, 3.0) s after the roar
    acceleration      time constant 1.0 s
    holds top speed   ~ Uniform(6, 14) s, then slows towards a jog with a 12 s time constant
    jog speed         = 45% of top speed (+ noise), clipped 1.8–4.0 m/s
  Start positions: random, 25–200 m from the T. rex.
- "YOU" is person #0: 60 m away, top speed 6.67 m/s (24 km/h, the starting sprint from our last video),
  reaction 1.5 s, holds top speed 8 s.
- Strategies (everyone uses the same one in a run):
    straight : run directly away from the T. rex
    zigzag   : run away, but when the T. rex is within 12 m, cut 75° for 0.8 s, alternating sides
    door     : run straight to your own doorway, 10–60 m away in a random direction
               (the T. rex — 4 m tall at the hips — cannot follow inside)
    freeze   : stand perfectly still (the movie myth)
- Getting away: more than 300 m from the T. rex (out of its senses), reaching a doorway, or lasting the 5 minutes.
- Speculative variant (tires=True): after 30 s of chasing the T. rex walks at 1.3 m/s for 30 s, and so on.
- Each configuration is run 400 times with different random crowds; results are averages.
"""
import json, math, pathlib
import numpy as np

HERE = pathlib.Path(__file__).parent
DT, T_END = 0.05, 300.0
N, TRIALS = 100, 400
SAFE_R, SENSE_R, CATCH_R, PAUSE = 1e9, 300.0, 2.5, 3.0   # open plain: no edge; out of sight beyond 300 m = got away
REX_TAU = 2.5
ZIG_D = 12.0   # distance at which a zigzagging person cuts sideways (sidestep test uses 5 m)
SPEEDS = {"slow": 5.0, "model": 7.7, "fast": 11.0}
STRATS = ["straight", "zigzag", "door", "freeze"]


def crowd(rng, trials):
    shp = (trials, N)
    vmax = np.clip(rng.normal(6.0, 0.9, shp), 3.5, 9.0)
    react = rng.uniform(0.8, 3.0, shp)
    hold = rng.uniform(6.0, 14.0, shp)
    jog = np.clip(0.45 * vmax + rng.normal(0, 0.2, shp), 1.8, 4.0)
    r = rng.uniform(25, 200, shp)
    a = rng.uniform(0, 2 * np.pi, shp)
    pos = np.stack([r * np.cos(a), r * np.sin(a)], -1)
    dr = rng.uniform(10, 60, shp); da = rng.uniform(0, 2 * np.pi, shp)
    door = pos + np.stack([dr * np.cos(da), dr * np.sin(da)], -1)
    side = np.where(rng.random(shp) < 0.5, -1.0, 1.0)
    # person 0 is YOU
    vmax[:, 0], react[:, 0], hold[:, 0] = 6.67, 1.5, 8.0
    jog[:, 0] = 3.0
    ang0 = rng.uniform(0, 2 * np.pi, trials)
    pos[:, 0] = np.stack([60 * np.cos(ang0), 60 * np.sin(ang0)], -1)
    door[:, 0] = pos[:, 0] + np.stack([35 * np.cos(ang0 + 2.0), 35 * np.sin(ang0 + 2.0)], -1)
    return dict(vmax=vmax, react=react, hold=hold, jog=jog, pos=pos, door=door, side=side)


def run(speed, strat, trials=TRIALS, seed=1, turn_deg=30.0, record=False, tires=False):
    rng = np.random.default_rng(seed)
    c = crowd(rng, trials)
    pos = c["pos"].copy()
    state = np.zeros((trials, N), np.int8)          # 0 running, 1 caught, 2 escaped
    t_caught = np.full((trials, N), np.nan)
    rex = np.zeros((trials, 2)); rex_v = np.zeros(trials); rex_h = np.zeros(trials)
    pause = np.zeros(trials); run_t = np.zeros(trials)   # time since the T. rex (re)started
    cut = np.full((trials, N), -1.0)
    omega = math.radians(turn_deg)
    frames = []
    steps = int(T_END / DT)
    for k in range(steps):
        t = k * DT
        active = state == 0
        # ---- people ----
        tt = np.maximum(t - c["react"], 0.0)
        ramp = 1 - np.exp(-tt / 1.0)
        tired = np.where(tt > c["hold"], c["jog"] + (c["vmax"] - c["jog"]) * np.exp(-(tt - c["hold"]) / 12.0), c["vmax"])
        v = np.where(t > c["react"], tired * ramp, 0.0)
        away = pos - rex[:, None, :]
        dist = np.linalg.norm(away, axis=-1) + 1e-9
        u_away = away / dist[..., None]
        if strat == "door":
            to_door = c["door"] - pos
            dd = np.linalg.norm(to_door, axis=-1) + 1e-9
            u = to_door / dd[..., None]
        elif strat == "zigzag":   # cut 75° for 0.8 s, alternating sides, at most once every 1.4 s
            trig = (dist < ZIG_D) & (cut <= -0.6) & active
            cut = np.where(trig, 0.8, cut)
            c["side"] = np.where(trig, -c["side"], c["side"])
            th = np.where(cut > 0, math.radians(75) * c["side"], 0.0)
            cs, sn = np.cos(th), np.sin(th)
            u = np.stack([u_away[..., 0] * cs - u_away[..., 1] * sn, u_away[..., 0] * sn + u_away[..., 1] * cs], -1)
            cut = np.maximum(cut - DT, -5.0)
        else:
            u = u_away
        if strat == "freeze":
            v = np.zeros_like(v)
        step = np.where(active[..., None], u * (v * DT)[..., None], 0.0)
        if strat == "door":
            step = np.where((dd < v * DT)[..., None], to_door, step)
        pos = pos + step
        # escapes
        if strat == "door":
            reached = active & (np.linalg.norm(c["door"] - pos, axis=-1) < 1.0)
            state[reached] = 2
        out = active & ((np.linalg.norm(pos, axis=-1) > SAFE_R) | (np.linalg.norm(pos - rex[:, None, :], axis=-1) > SENSE_R))
        state[out] = 2
        active = state == 0
        # ---- T. rex ----
        d_now = np.linalg.norm(pos - rex[:, None, :], axis=-1)
        cand = np.where(active & (d_now < SENSE_R), d_now, np.inf)
        tgt = np.argmin(cand, axis=1)
        has = np.isfinite(cand[np.arange(trials), tgt])
        moving = (pause <= 0) & has
        run_t = np.where(moving, run_t + DT, 0.0)
        tp = pos[np.arange(trials), tgt]
        # lead the target by 0.5 s using its last step
        tp = tp + step[np.arange(trials), tgt] / DT * 0.5
        want = np.arctan2(tp[:, 1] - rex[:, 1], tp[:, 0] - rex[:, 0])
        dh = (want - rex_h + np.pi) % (2 * np.pi) - np.pi
        rex_h = rex_h + np.clip(dh, -omega * DT, omega * DT)
        top = speed
        if tires:   # speculative variant: after 30 s of continuous chasing it drops to its walking pace for 30 s
            phase = run_t % 60.0
            top = np.where((run_t > 30.0) & (phase >= 30.0), 1.3, speed)
        rex_v = np.where(moving, rex_v + (top - rex_v) * DT / REX_TAU, 0.0)
        rex = rex + np.stack([np.cos(rex_h), np.sin(rex_h)], -1) * (rex_v * DT)[:, None]
        pause = np.maximum(pause - DT, 0.0)
        # catches
        d_after = np.linalg.norm(pos - rex[:, None, :], axis=-1)
        caught = active & (d_after < CATCH_R) & (pause <= 0)[:, None]
        # at most one catch per step per trial
        first = np.where(caught, d_after, np.inf).argmin(axis=1)
        got = caught[np.arange(trials), first]
        idx = np.nonzero(got)[0]
        state[idx, first[idx]] = 1
        t_caught[idx, first[idx]] = t
        pause[idx] = PAUSE
        rex_v[idx] = 0.0
        if record and k % 10 == 0:
            frames.append({"t": round(t, 2), "rex": [round(float(rex[0, 0]), 1), round(float(rex[0, 1]), 1)],
                           "p": [[round(float(x), 1), round(float(y), 1), int(s)] for (x, y), s in zip(pos[0], state[0])]})
        if not (state == 0).any():
            break
    if record:   # final state, so the animation knows how everyone ended
        frames.append({"t": round(t, 2), "rex": [round(float(rex[0, 0]), 1), round(float(rex[0, 1]), 1)],
                       "p": [[round(float(x), 1), round(float(y), 1), int(s)] for (x, y), s in zip(pos[0], state[0])]})
    surv = (state != 1)
    res = {
        "speed_ms": speed, "strategy": strat, "turn_deg_s": turn_deg, "tires": tires,
        "survival_pct": round(float(surv.mean() * 100), 1),
        "survival_pct_p10_p90": [round(float(np.percentile(surv.mean(1) * 100, 10)), 1), round(float(np.percentile(surv.mean(1) * 100, 90)), 1)],
        "you_survival_pct": round(float(surv[:, 0].mean() * 100), 1),
        "caught_mean": round(float((state == 1).sum(1).mean()), 1),
        "median_time_to_catch_s": round(float(np.nanmedian(t_caught)), 1) if np.isfinite(t_caught).any() else None,
    }
    # survival by fitness (top speed) band
    bands = [(0, 5.0), (5.0, 6.0), (6.0, 7.0), (7.0, 99)]
    res["survival_by_top_speed"] = {f"{lo:g}-{hi:g} m/s": round(float(surv[(c['vmax'] >= lo) & (c['vmax'] < hi)].mean() * 100), 1) for lo, hi in bands}
    # survival by start distance
    r0 = np.linalg.norm(c["pos"], axis=-1)
    got = state == 1
    if got.any():
        res["tagged_profile"] = {"mean_top_speed_tagged": round(float(c["vmax"][got].mean()), 2), "mean_top_speed_all": round(float(c["vmax"].mean()), 2),
                                 "mean_start_dist_tagged": round(float(r0[got].mean()), 1), "mean_start_dist_all": round(float(r0.mean()), 1),
                                 "pct_tagged_started_within_50m": round(float((r0[got] < 50).mean() * 100), 1)}
    dbands = [(0, 50), (50, 100), (100, 150), (150, 999)]
    res["survival_by_start_distance"] = {f"{lo}-{hi} m": round(float(surv[(r0 >= lo) & (r0 < hi)].mean() * 100), 1) for lo, hi in dbands}
    if record:
        res["_frames"] = frames
        res["_crowd0"] = {"vmax": [round(float(x), 2) for x in c["vmax"][0]], "door": [[round(float(x), 1), round(float(y), 1)] for x, y in c["door"][0]]}
    return res


def solo(speed, d0, vmax=6.67, hold=8.0, jog=3.0, react=1.5, tires=False):
    """One on one, open plain, straight line: you start d0 metres ahead. Returns (caught_time or None, metres you ran)."""
    x, r, rv, t = d0, 0.0, 0.0, 0.0
    while t < T_END:
        tt = max(t - react, 0.0)
        v = 0.0 if t < react else (vmax if tt <= hold else jog + (vmax - jog) * math.exp(-(tt - hold) / 12.0)) * (1 - math.exp(-tt / 1.0))
        x += v * DT
        top = speed
        if tires and t > 30.0 and (t % 60.0) >= 30.0:
            top = 1.3
        rv += (top - rv) * DT / REX_TAU
        r += rv * DT
        t += DT
        if x - r < CATCH_R:
            return round(t, 1), round(x - d0, 0)
        if x - r > SENSE_R:
            return None, round(x - d0, 0)
    return None, round(x - d0, 0)


def main():
    results = []
    print("ONE ON ONE (you: 24 km/h sprint for 8 s, then a 3 m/s jog), open plain, start distance -> catch time (s) / metres run")
    solo_tab = []
    for sp in SPEEDS.values():
        row = {"speed_ms": sp}
        for d in (30, 60, 100):
            ct, ran = solo(sp, d); row[f"{d}m"] = ct; row[f"{d}m_ran"] = ran
        ct, ran = solo(sp, 60, vmax=12.4, hold=6.0, jog=5.0); row["bolt_60m"] = ct; row["bolt_60m_ran"] = ran
        ct, ran = solo(sp, 60, tires=True); row["60m_rex_tires"] = ct
        solo_tab.append(row); print(row)
    results.append({"solo": solo_tab})
    print(f"{'speed':>6} {'strategy':>9} {'survive%':>9} {'p10-p90':>12} {'YOU%':>6} {'caught':>7} {'t_catch':>8}")
    for name, sp in SPEEDS.items():
        for st in STRATS:
            r = run(sp, st)
            results.append(r)
            print(f"{sp:6.1f} {st:>9} {r['survival_pct']:9.1f} {str(r['survival_pct_p10_p90']):>12} {r['you_survival_pct']:6.1f} {r['caught_mean']:7.1f} {str(r['median_time_to_catch_s']):>8}")
    print("\nsensitivity: turning 60°/s (Snively 2019 'twice as agile')")
    for sp in SPEEDS.values():
        for st in ["straight", "zigzag"]:
            r = run(sp, st, turn_deg=60.0)
            r["sensitivity"] = "turn60"
            results.append(r)
            print(f"{sp:6.1f} {st:>9} {r['survival_pct']:9.1f} {str(r['survival_pct_p10_p90']):>12} {r['you_survival_pct']:6.1f} {r['caught_mean']:7.1f}")
    print("\nspeculative: the T. rex tires (30 s chase, 30 s walking at 1.3 m/s)")
    for sp in SPEEDS.values():
        r = run(sp, "straight", tires=True)
        r["sensitivity"] = "tires"
        results.append(r)
        print(f"{sp:6.1f} {'straight':>9} {r['survival_pct']:9.1f} {str(r['survival_pct_p10_p90']):>12} {r['you_survival_pct']:6.1f} {r['caught_mean']:7.1f}")
    print("\nby top speed / start distance (model speed 7.7, straight):")
    base = next(r for r in results if r.get("speed_ms") == 7.7 and r.get("strategy") == "straight" and r.get("turn_deg_s") == 30.0)
    print(base["survival_by_top_speed"]); print(base["survival_by_start_distance"])
    (HERE / "sim_results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    # replays for the animation (one crowd, seed 7)
    for st in STRATS:
        r = run(7.7, st, trials=1, seed=7, record=True)
        (HERE / f"replay_{st}.json").write_text(json.dumps({k: v for k, v in r.items()}, separators=(",", ":")), encoding="utf-8")
    print("\nwrote sim_results.json and replay_*.json")


if __name__ == "__main__":
    main()
