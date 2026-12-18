"""Background life: extras walking the set's lanes and idle groups chatting (core/setinfo.py lanes / spots).

    import crowd
    crowd.walkers(S, t0, t1, n=6, seed=1)                 # extras walk the set's lanes, both directions
    crowd.groups(S, t0, t1, n=3, seed=2)                  # idle extras at the set's spots: alive, look, gesture
    crowd.walkers(S, t0, t1, lanes=[(-40, -5, 40, -5)], gait="scurry")   # explicit lanes / gait (fire drill)

Times are scene-local seconds. Extras are named x0, x1 ... (never collide with story actors). They start spread
along the lane so some are in frame on the first frame, walk at their own pace, and keep walking past the end of
the segment (lanes are long). Main actors stay inside info["stage"]; lanes sit outside the acting line.
"""
import math
import random

import setinfo
import walk as W
import act as A
import sit as SI

EXTRAS = ["ben", "zoe", "theo", "nora", "kai", "lily", "milo", "ivy", "dex", "teacher", "principal", "jax", "tess",
          "skye", "rosa", "remy", "mom", "dad", "dad_rain", "lunchlady", "doctor", "pizza_guy", "gary", "fogg", "red",
          "mia", "grandma"]           # everyone bundled except Noob, the mayor and the Christmas cast
EXTRAS += ["pa%02d" % k for k in range(1, 27)]   # the user's own 26 imported characters (user 2026-12-18: "use them")
EXTRAS += ["nc%02d" % k for k in range(1, 21)]  # look-alikes built from the user's screenshots (tools/screenshot_avatars.py)
_count = {}


def _name(S):
    k = _count.get(id(S), 0)
    _count[id(S)] = k + 1
    return "x%d" % k


def _pick(rng, avatars, avoid):
    pool = [a for a in (avatars or EXTRAS) if a not in avoid] or EXTRAS
    return rng.choice(pool)


def walkers(S, t0, t1, n=6, seed=1, lanes=None, avatars=None, gait="walk", avoid=("red", "mia"), speed=4.6,
            keep_out=None):
    """n extras on the lanes. keep_out=(x0, y0, x1, y1): never start inside this box (e.g. the hero's mark)."""
    info = setinfo.get(S.set)
    lanes = lanes or info["lanes"]
    if not lanes:
        return []
    rng = random.Random(seed)
    out = []
    dur = t1 - t0
    for i in range(n):
        x0, y0, x1, y1 = lanes[i % len(lanes)]
        front = (y0 + y1) / 2 > 0.5            # lane between the actors and the default camera
        if rng.random() < 0.5:
            x0, y0, x1, y1 = x1, y1, x0, y0
        for _ in range(40):
            u = rng.uniform(0.15, 0.85)
            sx, sy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            if keep_out and keep_out[0] <= sx <= keep_out[2] and keep_out[1] <= sy <= keep_out[3]:
                continue
            if front and abs(sx) < 11.0:
                continue
            break
        if front and (x1 - x0) * sx < 0:       # front-lane extras always walk AWAY from the action
            x0, y0, x1, y1 = x1, y1, x0, y0
        ln = max(1e-6, ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)   # keep right: two ways on a lane never meet
        sx, sy = sx + (y1 - y0) / ln * 1.6, sy - (x1 - x0) / ln * 1.6
        yaw = W._heading(sx, sy, x1, y1) if hasattr(W, "_heading") else 0.0
        a = S.actor(_name(S), avatar=_pick(rng, avatars, avoid), x=sx, y=sy, yaw=yaw)
        # walk far enough to stay moving through the whole segment
        L = max(8.0, speed * (dur + 1.0) * rng.uniform(0.85, 1.15))
        dx, dy = x1 - sx, y1 - sy
        d = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        ex, ey = sx + dx / d * L, sy + dy / d * L
        W.walk(a, t0 + rng.uniform(0.0, 0.25), ex, ey, scene=S, gait=gait, stop_at_end=False)
        if rng.random() < 0.5:
            a.face(t0, rng.choice(("happy", "neutral", "smug", "blank")))
        a.extra = True
        out.append(a)
    return out


def groups(S, t0, t1, n=3, seed=2, spots=None, avatars=None, avoid=("red", "mia"), keep_xy=(), sizes=(1,),
           near=()):
    """Idle extras at spots: n little groups (sizes: how many people per group, e.g. (2, 2, 3)) standing round
    each spot facing each other, chatting: talk faces, looks, nods, a shrug or a laugh. keep_xy: story actors'
    (x, y) -- a group never stands within 5 studs of them."""
    info = setinfo.get(S.set)
    spots = list(spots or info["spots"])
    rng = random.Random(seed)
    rng.shuffle(spots)
    spots = list(near) + spots               # near: spots right behind the story (seen in close shots) go first
    out = []
    used = 0
    for (x, y, yaw) in spots:
        if used >= n:
            break
        if any((x - kx) ** 2 + (y - ky) ** 2 < 36.0 for kx, ky in keep_xy):
            continue
        used += 1
        k = rng.choice(sizes)
        base = math.radians(yaw)
        for j in range(k):
            if k == 1:
                px, py, pyaw = x, y, yaw
            else:                                     # stand round the spot, turned in, but open to the camera
                ang = base + math.pi + (j - (k - 1) / 2.0) * (2.9 / max(1, k - 1))
                rr = 2.4 if k == 2 else 3.4
                px, py = x - math.sin(ang) * rr, y + math.cos(ang) * rr
                pyaw = math.degrees(math.atan2(-(x - px), (y - py))) * 0.55 + yaw * 0.45
            a = S.actor(_name(S), avatar=_pick(rng, avatars, avoid), x=px, y=py, yaw=pyaw)
            SI.hold(a, t0, t1, kind="alive")
            tt = t0 + rng.uniform(0.1, 0.7)
            talker = k > 1 and j == 0
            while tt < t1 - 0.6:
                r = rng.random()
                if talker and r < 0.3:
                    a.face(tt, "talk")
                    A.pose(a, tt, rng.choice(("shrug", "hips", "arms_crossed")))
                elif r < 0.4:
                    A.look(a, tt, turn=rng.uniform(-35, 35), nod=rng.uniform(-6, 8))
                elif r < 0.6:
                    A.nod(a, tt)
                elif r < 0.72:
                    A.pose(a, tt, rng.choice(("shrug", "hips", "arms_crossed")))
                elif r < 0.8 and k > 1:
                    a.face(tt, "joy")
                tt += rng.uniform(0.7, 1.5)
            a.face(t0, rng.choice(("happy", "neutral", "joy", "talk" if talker else "happy")))
            a.extra = True
            out.append(a)
    return out
