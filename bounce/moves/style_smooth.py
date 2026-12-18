"""SMOOTH animation profile: "Roblox Studio" timing instead of the snappy cartoon timing.

User 2026-12-16 ("the animations still look robotic"): the default profile was tuned to fast story-short references
(poses land in 2 fr, 180-deg turns in 2 fr, 5-fr steps, stiff springs). Roblox Studio / Moon Animator shorts move
on eased tweens of ~6-12 fr, the head and arms trail the body, bodies lean into gestures and never stand still.

plan.json: "anim_style": "smooth"  -> plan_story calls apply() before any actor is built (every process that builds
segments: check, preview, final), so the whole video uses one profile.

What changes (all values are the engine's own parameters, scaled; nothing else in the moves is rewritten):
- springs: periods ~2x longer and better damped (zeta 0.6-0.78): a soft 3-6 % settle instead of 15-50 % pops
- overlap: head trails the torso by 3 fr, arms by 2 fr (was 1 fr)
- act.py: pose travel / whip / shock / slap / nod timings x3, loop periods x1.8
- walk.py: steps 7/24 s (walk), 5/24 s (run), 4/24 s (scurry) with matching accel/decel; turns ~3.5x slower with
  more body/head trail; stops ease out over ~6 fr
- standing life: drift x2.2 plus slow breathing and weight shift on everyone, busy or not
"""
import math

import anim
import act
import walk
import sit
import use

F = anim.F30
APPLIED = {"on": False}


def _scale(d, keys, k):
    for key in keys:
        if key in d:
            d[key] = d[key] * k


def apply():
    if APPLIED["on"]:
        return
    APPLIED["on"] = True
    # ---- springs + overlap
    anim.SPRING_DEFAULT.update({
        "root.z": (9 * F, 0.72), "root.yaw": (10 * F, 0.78),
        "torso": (10 * F, 0.70), "head": (12 * F, 0.60),
        "larm": (11 * F, 0.62), "rarm": (11 * F, 0.62),
        "lleg": (8 * F, 0.72), "rleg": (8 * F, 0.72)})
    anim.SPRING_CLASS["std"] = (10 * F, 0.62, 0.0)
    anim.SPRING_CLASS["light"] = (1 / 4.0, 0.78, 1.0)
    anim.SPRING_CLASS["pop"] = (1 / 2.4, 0.62, 1.4)
    anim.LAG_DEFAULT.update(head=3 * F, larm=2 * F, rarm=2 * F, torso=0.5 * F)
    # ---- acting: tween times x3, loop periods x1.8
    P = act.P
    for k in list(P):
        if k.endswith("_fr"):
            P[k] = P[k] * (1.8 if "period" in k else 3.0)
    P["point_over"] = 0.06            # keyed overshoot past the target (the softer spring adds a little)
    P["angry_amp"] = 6.0
    P["switch_dip"] = 0.05
    # ---- walking / turning
    W = walk.P
    W["turn_time_180"] = 7.0 * F
    W["whip_time"] = 4.0 * F
    W["turn_spring"] = (9.0 * F, 0.75)
    W["turn_body_lag"] = 2.0 * F
    W["turn_head_lag"] = 2.5 * F
    W["walk_turn_overlap"] = 3.0 * F
    W["stop_in"] = 5.0 * F
    W["stop_lead"] = 4.0 * F
    W["stop_out"] = 6.0 * F
    W["stop_extra"] = 6.0
    W["plant_fade"] = 4.0 * F
    g24 = 1 / 24.0
    G = W["gaits"]
    for name, step in (("walk", 7), ("carry", 7), ("stagger", 7), ("scurry", 4), ("run", 5)):
        if name not in G:
            continue
        old = G[name]["step"]
        G[name]["step"] = step * g24
        r = G[name]["step"] / old
        _scale(G[name], ("accel", "decel", "arm_lag", "bob_delay"), r)
        G[name]["stop_extra"] = G[name].get("stop_extra", 9.0) * 0.7
    G["walk"].update(amp=28.0, arm=26.0, bob=0.05, roll=-2.5)
    G["run"].update(amp=40.0, arm=42.0, lean=14.0)
    # ---- standing life
    sit.P["alive_deg"] = 3.2
    sit.P["alive_period_fr"] = (61.0, 83.0, 107.0)
    sit.P["alive_ramp_fr"] = 8.0
    use.alive_layer.__defaults__ = (3.4,)


def breathe(a, t0, t1, seed=0):
    """Slow breathing + weight shift for anyone standing: chest rises (torso pitch back, head nods with it),
    shoulders lift a touch, and the body sways side to side on a long period. Purely additive."""
    s = (sum(ord(c) for c in a.name) + seed) % 997
    ph0 = (s * 0.6180339) % 1.0 * 2 * math.pi
    Tb = 2.9 + (s % 7) * 0.12          # breath period (s)
    Ts = 5.3 + (s % 5) * 0.4           # weight-shift period (s)

    def env(t):
        if t < t0 or t > t1:
            return 0.0
        return min(1.0, (t - t0) / 0.3, (t1 - t) / 0.3)

    @a.layer
    def _breathe(actor, t):
        e = env(t)
        if e <= 0:
            return {}
        b = math.sin(2 * math.pi * t / Tb + ph0)
        w = math.sin(2 * math.pi * t / Ts + ph0 * 1.7)
        return {"torso.pitch": -1.1 * b * e, "head.nod": 0.9 * b * e,
                "arms.raise": 1.6 * (0.5 + 0.5 * b) * e,
                "torso.roll": 1.8 * w * e, "head.tilt": -1.2 * w * e}
    return t1
