"""Writes bounce/clips/promise_lights/plan.json (staging for "Promise LIGHTS").

The promise light: verb "orb" (state glow / black / burst, k = brightness) over a person's head; beat "orbs" starts
someone with one. Noob hides his under a bucket hat ("hats", verb "hat"). The mayor's own top hat comes off with
"acc_off" and a flying top_hat prop. Townspeople are the engine's own cast (user 2026-12-16: not the imported avatars).
"""
import json
import re
import sys

OUT = sys.argv[1]
beats = []


def B(text, set_, place, do=(), **kw):
    b = {"text": text, "set": set_, "place": place, "do": list(do)}
    b.update(kw)
    beats.append(b)
    return b


def sh(at, on, size="medium", az=0, height="chest", **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


def spot(x, y, yaw=0):
    return {"x": x, "y": y, "yaw": yaw}


def w(text, word, n=0):
    ws = [re.sub(r"[^a-z']", "", x.lower()) for x in text.split()]
    hits = [i for i, x in enumerate(ws) if x == word.lower()]
    return "w%d" % hits[n]


def orb(who, at, state="glow", **kw):
    d = {"who": who, "do": "orb", "state": state, "at": at}
    d.update(kw)
    return d


def pose(who, at, p, face=None, **kw):
    d = {"who": who, "do": "pose", "pose": p, "at": at}
    if face:
        d["face"] = face
    d.update(kw)
    return d


def face(who, at, f):
    return {"who": who, "do": "face", "face": f, "at": at}


def shock(who, at):
    return {"who": who, "do": "shock", "at": at}


TOWER = [{"name": "tower", "pos": [0, -25, 0], "size": [12, 10, 46]}]
CROWD = {"c1": "ben", "c2": "nora", "c3": "theo", "c4": "ivy", "c5": "jax", "c6": "tess", "c7": "skye",
         "c8": "rosa", "c9": "mom", "c10": "dad", "c11": "lunchlady", "c12": "fogg"}
CAST = {"noob": "noob", "pip": "remy", "mayor": "mayor", "hobb": "gary", "g1": "principal", "g2": "teacher",
        "k1": "lily", "k2": "kai", "k3": "dex", "k4": "mia", "k5": "milo", "k6": "zoe"}
CAST.update(CROWD)
POOL = ["red", "doctor", "grandma", "pizza_guy", "dad_rain"]

# ------------------------------------------------------------------ 1. the rule (town square, day)
t = "In this world, every promise you make turns into a light."
B(t, "town_square", {"k1": [-2.6, -5.0, 0], "k2": [2.6, -5.6, 0], "c1": [-9, -4, -25], "c2": [9, -4.5, 25]},
  [{"who": "k1", "do": "run", "to": [-2.6, 1.5], "at": "w0"},
   {"who": "k2", "do": "run", "to": [2.6, 1.2], "at": "w0"},
   {"who": "k1", "do": "hop", "at": w(t, "promise")}, {"who": "k2", "do": "hop", "at": w(t, "promise") + "+0.08"},
   pose("k1", w(t, "promise"), "both_arms_up", face="joy"), pose("k2", w(t, "promise") + "+0.08", "both_arms_up", face="joy"),
   orb("k1", w(t, "promise")), orb("k2", w(t, "promise") + "+0.1"),
   pose("k1", w(t, "light"), "point", face="happy", keep=True),
   orb("c1", w(t, "turns")), orb("c2", w(t, "light"))],
  shots=[sh("w0", ["k1", "k2"], "medium", az=0, world_az=True, height="chest", follow=True, punch=True),
         sh(w(t, "promise") + "+0.15", ["k1", "k2"], "medium", az=15, world_az=True, height="chest"),
         sh(w(t, "into"), "k1", "close", az=-20, height="chest")],
  life=[2, 1])

t = "It floats above your head, glowing, until you keep it."
B(t, "town_square", {"k1": [-2.0, 3.0, -20], "k2": [2.0, 3.0, 20]},
  [pose("k1", "w1", "point", face="joy", keep=True), {"who": "k1", "do": "look", "nod": -25, "at": "w1"},
   {"who": "k2", "do": "look", "nod": -25, "at": "w2"}],
  orbs={"k1": "glow", "k2": "glow"},
  shots=[sh("w0", "k1", "close", az=-15, height="chest"),
         sh(w(t, "glowing"), "k1", "xclose", az=20, height="high"),
         sh(w(t, "until"), ["k1", "k2"], "medium", az=0, world_az=True)],
  life=[2, 1])

t = "Keep it, and it bursts into sparkles."
B(t, "town_square", {"k1": [-1.9, 3.0, -35], "k2": [1.9, 3.0, 35]},
  [{"who": "k1", "do": "hold", "item": "cookie", "at": 0.0, "until": w(t, "bursts")},
   pose("k1", "w0", "hold_forward", face="happy"), face("k2", "w1", "love"),
   orb("k1", w(t, "bursts"), "burst"), face("k1", w(t, "bursts"), "joy"), face("k2", w(t, "bursts"), "happy"),
   pose("k1", w(t, "sparkles"), "both_arms_up", face="joy")],
  orbs={"k1": "glow", "k2": "glow"},
  shots=[sh("w0", ["k1", "k2"], "medium", az=0, world_az=True),
         sh(w(t, "bursts") + "-0.1", "k1", "close", az=-45, world_az=True, height="chest", punch=True)],
  life=[2, 1])

t = "Break it, and it goes black forever."
B(t, "town_square", {"k3": [0.5, 3.0, 10], "k4": [-3.5, 2.0, -40]},
  [{"who": "k3", "do": "eat", "item": "cookie", "at": "w0", "until": w(t, "goes")},
   face("k4", "w1", "sad"), pose("k4", "w1", "shrug", face="sad"),
   orb("k3", w(t, "black"), "black"), face("k3", w(t, "black"), "shock"),
   pose("k3", w(t, "forever"), "hands_on_head", face="terror")],
  orbs={"k3": "glow"},
  shots=[sh("w0", ["k3", "k4"], "medium", az=10),
         sh(w(t, "goes"), "k3", "close", az=15, height="chest", punch=True)],
  life=[2, 1])

t = "And everyone can see it."
B(t, "town_square", {"k3": [0, 2.5, 0], "c3": [-4.5, -1.5, -25], "c4": [4.5, -1, 25], "c5": [-8.5, -3, -35],
                     "c6": [8.5, -3.5, 35], "c7": [-1.5, -5.5, -5]},
  [pose("c3", "w0", "point", face="shock", keep=True), pose("c4", "w1", "point", face="shock", keep=True),
   pose("c5", "w2", "point", face="smug", keep=True), pose("c6", "w2", "point", face="shock", keep=True),
   pose("k3", "w0", "hands_on_face", face="cry")],
  orbs={"k3": "black"},
  shots=[sh("w0", ["k3", "c3", "c4", "c5", "c6"], "wide", az=0, world_az=True, height="high")],
  life=[0, 0])

# ------------------------------------------------------------------ 2. the ban
t = "So our mayor made one rule."
B(t, "town_square", {"mayor": [0, -11.0, 0], "c1": [-6, 2, 160], "c2": [6, 2.5, -160], "c3": [-2, 4, 175],
                     "c4": [3, 5, -170]},
  [pose("mayor", "w1", "both_arms_up", face="smug"), pose("mayor", w(t, "rule"), "point", face="evil", keep=True)],
  props=[{"prop": "microphone", "name": "mic", "pos": [1.5, -9.8, 0], "yaw": 0}],
  frames=TOWER,
  shots=[sh("w0", "mayor", "medium", az=0, height="ground", pose_at="w1"),
         sh(w(t, "one"), "mayor", "close", az=10, height="ground")],
  life=[0, 0])

t = "No promises. Not one. Not ever."
B(t, "town_square", {"mayor": [0, -11.0, 0], "k5": [-3.5, 1.5, 175], "k6": [3.5, 1.0, -175]},
  [pose("mayor", "w0", "point", face="furious", keep=True),
   {"who": "mayor", "do": "look", "turn": -25, "at": w(t, "not")},
   {"who": "mayor", "do": "look", "turn": 25, "at": w(t, "one")},
   pose("mayor", w(t, "ever"), "both_arms_up", face="furious"),
   face("k5", w(t, "not"), "worried"), face("k6", w(t, "one"), "scared" if False else "worried")],
  shots=[sh("w0", "mayor", "close", az=0, height="chest", punch=True),
         sh(w(t, "not"), "mayor", "xclose", az=-20, height="ground"),
         sh(w(t, "not", 1), "mayor", "medium", az=15, height="ground", punch=True)],
  life=[2, 1])

# ------------------------------------------------------------------ 3. Mr Hobb
t = "Old Mr Hobb broke that rule."
B(t, "town_square", {"hobb": [0, -8.0, 0], "k1": [-4.5, -5, -140], "k2": [4.5, -5, 140]},
  [pose("hobb", "w0", "wave", face="happy"), pose("hobb", w(t, "broke"), "shrug", face="smug")],
  frames=TOWER,
  shots=[sh("w0", "hobb", "medium", az=10, height="ground", pose_at="w1"),
         sh(w(t, "broke"), "hobb", "close", az=0, world_az=True)],
  life=[2, 1])

t = "He promised the kids he'd fix the clock tower."
B(t, "town_square", {"hobb": [0, -8.0, 0], "k1": [-4.5, -5, -140], "k2": [4.5, -5, 140], "k5": [-7.5, -7, -110]},
  [orb("hobb", w(t, "promised")), pose("hobb", w(t, "promised"), "flex_r", face="joy"),
   pose("k1", w(t, "kids"), "both_arms_up", face="joy"), pose("k2", w(t, "kids"), "both_arms_up", face="joy"),
   pose("hobb", w(t, "clock"), "point", face="happy")],
  frames=TOWER,
  shots=[sh("w0", "hobb", "medium", az=0, height="chest"),
         sh(w(t, "fix"), "hobb", "medium", az=0, world_az=True, height="ground", pose_at=w(t, "clock"))],
  life=[2, 1])

t = "He never did."
B(t, "park", {"hobb": [-2, 0.5, 0]},
  [face("hobb", "w0", "happy"), {"who": "hobb", "do": "nod", "at": "w1"}],
  orbs={"hobb": "glow"},
  shots=[sh("w0", "hobb", "medium", az=15, height="high")],
  life=[2, 0])

t = "His light turned black right over the square,"
B(t, "town_square", {"hobb": [0, -2.0, 0], "k1": [-4, 2.5, -140], "k2": [4, 2.5, 140], "c1": [-7, -1, -100],
                     "c2": [7, -1.5, 100]},
  [orb("hobb", w(t, "black"), "black"), pose("hobb", w(t, "black"), "hands_on_head", face="terror"),
   shock("k1", w(t, "black") + "+0.2"), shock("k2", w(t, "black") + "+0.25"),
   pose("c1", w(t, "right"), "point", face="shock", keep=True)],
  orbs={"hobb": "glow"},
  shots=[sh("w0", "hobb", "close", az=0, height="chest"),
         sh(w(t, "right"), ["hobb", "c1", "c2"], "wide", az=0, world_az=True, height="top")],
  life=[2, 1])

t = "and the mayor threw him out of town that night."
B(t, "town_square", {"mayor": [-4, -3, -60], "hobb": [3.6, -1.5, 90], "g1": [-1.0, -5.5, 90], "g2": [0.5, 2.0, 90]},
  [pose("mayor", "w1", "point", face="evil", keep=True),
   {"who": "hobb", "do": "walk", "to": [16, -1], "at": w(t, "threw")},
   {"who": "g1", "do": "walk", "to": [11, -2.5], "at": w(t, "threw") + "+0.3"},
   {"who": "g2", "do": "walk", "to": [11, 3.0], "at": w(t, "him")}],
  orbs={"hobb": "black"}, look="night",
  shots=[sh("w0", "mayor", "close", az=0, height="chest"),
         sh(w(t, "out"), "hobb", "medium", az=-70, world_az=True, height="chest", follow=True)],
  life=[0, 0])

# ------------------------------------------------------------------ 4. Noob's secret
t = "But I had a secret."
B(t, "town_square", {"noob": [0, 2, 0]},
  [face("noob", "w0", "neutral"), {"who": "noob", "do": "look", "turn": -35, "at": "w1"},
   {"who": "noob", "do": "look", "turn": 30, "at": w(t, "secret")}],
  orbs={"noob": "glow"}, hats={"noob": 1},
  shots=[sh("w0", "noob", "close", az=10, height="chest", punch=True)],
  life=[3, 1])

t = "Under my hat, every single day,"
B(t, "town_square", {"noob": [-10, 2, -90]},
  [{"who": "noob", "do": "walk", "to": [6, 2], "at": "w0"}, face("noob", "w0", "neutral")],
  orbs={"noob": "glow"}, hats={"noob": 1},
  shots=[sh("w0", "noob", "close", az=10, height="chest", follow=True),
         sh(w(t, "every"), "noob", "medium", az=-30, height="chest", follow=True)],
  life=[2, 2])

t = "I was hiding a light."
B(t, "bedroom", {"noob": [0, -1, 0]},
  [{"who": "noob", "do": "hat", "on": 0, "at": w(t, "hiding")},
   pose("noob", w(t, "hiding"), "hands_on_head", face="rest3"),
   orb("noob", w(t, "hiding") + "+0.05", "glow", sfx=False)],
  orbs={"noob": "glow"}, hats={"noob": 1}, look="hall_night",
  shots=[sh("w0", "noob", "close", az=0, height="chest"),
         sh(w(t, "light") + "-0.2", "noob", "close", az=-20, height="ground")],
  life=[0, 0])

t = "Because I made a promise to my best friend, Pip."
B(t, "bedroom", {"noob": [-2.7, -0.4, -55], "pip": [2.7, -1.6, 55]},
  [pose("noob", w(t, "promise"), "hold_forward", face="joy"), pose("pip", w(t, "promise") + "+0.15", "hold_forward"),
   orb("noob", w(t, "promise") + "+0.2"), face("pip", w(t, "best"), "happy"), face("noob", w(t, "best"), "joy"),
   pose("pip", w(t, "pip"), "wave", face="joy")],
  look="room",
  shots=[sh("w0", "noob", "medium", az=-35, world_az=True, height="chest"),
         sh(w(t, "best"), "pip", "close", az=15, world_az=True, height="chest", punch=True)],
  life=[0, 0])

t = "Pip is scared of the dark."
B(t, "bedroom", {"pip": [0, -1, 0]},
  [pose("pip", "w0", "hands_on_head", face="terror"), {"who": "pip", "do": "look", "turn": -30, "at": w(t, "dark")}],
  look="hall_night",
  props=[{"prop": "duck_night_light", "name": "nightlight", "pos": [2.6, -3.2, 0], "yaw": -30}],
  shots=[sh("w0", "pip", "close", az=0, height="ground", punch=True)],
  life=[0, 0])

t = "He still sleeps with a nightlight shaped like a duck."
B(t, "bedroom", {"pip": [0, -2, 0]},
  [{"who": "pip", "do": "sleep", "on": "bed", "at": 0.0}],
  look="hall_night",
  props=[{"prop": "duck_night_light", "name": "night-lights", "pos": [-4.3, -5.4, 0], "yaw": -30, "scale": 1.7}],
  shots=[sh("w0", ["pip", "prop:night-lights"], "wide", az=-30, world_az=True, height="high"),
         sh(w(t, "nightlight"), ["pip", "prop:night-lights"], "medium", az=-20, world_az=True, height="high")],
  life=[0, 0])

t = "And I promised I'd never tell anyone."
B(t, "bedroom", {"noob": [0, -1, 0]},
  [pose("noob", "w1", "flex_r", face="rest3"), {"who": "noob", "do": "nod", "at": w(t, "never")},
   orb("noob", w(t, "promised"), "glow", k=1.4, dur=0.3, sfx=False)],
  orbs={"noob": "glow"}, look="room",
  shots=[sh("w0", "noob", "close", az=-10, height="chest")],
  life=[0, 0])

t = "Pip was the only one who knew."
B(t, "town_square", {"noob": [-2.2, 3, -30], "pip": [2.2, 3, 30]},
  [{"who": "pip", "do": "look", "nod": -20, "at": "w1"}, face("pip", "w2", "smug"), face("noob", w(t, "knew"), "happy"),
   pose("pip", w(t, "only"), "point", face="smug")],
  orbs={"noob": "glow"}, hats={"noob": 1},
  shots=[sh("w0", ["noob", "pip"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "who"), "pip", "close", az=0, height="chest")],
  life=[3, 1])

# ------------------------------------------------------------------ 5. the poster
t = "Then the mayor put up a poster."
B(t, "town_square", {"mayor": [-3.2, 0.5, -60], "g1": [-6.5, -1, -20]},
  [pose("mayor", "w2", "hold_forward", face="evil"), pose("mayor", w(t, "poster"), "point", face="smug", keep=True),
   {"who": "mayor", "do": "sfx", "name": "wood_knock", "gain": 0.5, "at": w(t, "up")},
   {"who": "mayor", "do": "sfx", "name": "wood_knock", "gain": 0.5, "at": w(t, "up") + "+0.25"}],
  props=[{"prop": "promise_poster", "name": "poster", "pos": [1.5, -1.5, 0], "yaw": 0}],
  shots=[sh("w0", ["mayor", "prop:poster"], "medium", az=20, height="chest"),
         sh(w(t, "poster") + "-0.2", "prop:poster", "medium", az=0, height="chest", punch=True)],
  life=[2, 1])

t = "Find a hidden light, win a year of free pizza."
B(t, "town_square", {"c1": [-4.5, 3.5, 160], "c2": [-1.2, 4.5, 175], "pip": [3.0, 4.0, -165]},
  [face("c1", "w0", "shock"), face("c2", "w1", "love"), face("pip", w(t, "pizza"), "love"),
   {"who": "pip", "do": "look", "nod": -10, "at": w(t, "win")}],
  props=[{"prop": "promise_poster", "name": "poster", "pos": [0, -1.5, 0], "yaw": 0},
         {"prop": "pizza_box", "name": "pizza", "pos": [3.8, -1.2, 0], "yaw": 10},
         {"prop": "pizza_box", "name": "pizza2", "pos": [3.8, -1.2, 0.5], "yaw": -5}],
  shots=[sh("w0", "prop:poster", "close", az=0, height="chest"),
         sh(w(t, "win"), ["pip", "prop:pizza"], "medium", az=-140, world_az=True, height="chest")],
  life=[0, 0])

t = "The next morning, Pip wouldn't look at me."
B(t, "town_square", {"noob": [-1.6, 3, -20], "pip": [2.6, 1.5, 40]},
  [{"who": "pip", "do": "turn", "yaw": -130, "at": w(t, "wouldn't")}, face("pip", w(t, "wouldn't"), "sad"),
   face("noob", w(t, "look"), "worried")],
  orbs={"noob": "glow"}, hats={"noob": 1}, look="dusk",
  shots=[sh("w0", "noob", "medium", az=25, world_az=True, height="chest"),
         sh(w(t, "look"), "noob", "close", az=0, height="chest")],
  life=[2, 1])

# ------------------------------------------------------------------ 6. caught
t = "And the mayor's guards pulled off my hat in the middle of the square."
B(t, "town_square", {"noob": [0, 2, 0], "g1": [-4.6, 1.5, -80], "g2": [4.6, 1.5, 80],
                     "c1": [-8, -2, 30], "c2": [8, -2.5, -30], "c3": [-5, -4.5, 10], "c4": [5, -4.5, -10]},
  [{"who": "g1", "do": "walk", "to": [-3.4, 2.0], "at": "w0"}, {"who": "g2", "do": "walk", "to": [3.4, 2.0], "at": "w0"},
   pose("g2", w(t, "pulled"), "both_arms_up"),
   {"who": "noob", "do": "hat", "on": 0, "at": w(t, "pulled") + "+0.15"},
   {"who": "g2", "do": "hold", "item": "noob_hat", "at": w(t, "pulled") + "+0.2"},
   face("noob", w(t, "pulled"), "shock"), pose("noob", w(t, "hat"), "cover", face="terror"),
   orb("noob", w(t, "pulled") + "+0.15", "glow", sfx=True)],
  orbs={"noob": "glow"}, hats={"noob": 1},
  shots=[sh("w0", ["noob", "g1", "g2"], "medium", az=0, height="chest"),
         sh(w(t, "pulled"), "noob", "close", az=0, height="ground", punch=True),
         sh(w(t, "middle"), ["noob", "c1", "c2", "c3", "c4"], "wide", az=0, height="high")],
  life=[0, 0])

GATHER = {"noob": [0, 2, 0], "c1": [-6.5, -1, -30], "c2": [6.5, -1.5, 30], "c3": [-3.5, -4, -15], "c4": [3.5, -4.5, 15],
          "c5": [-10.6, 3.0, -60], "c6": [10.6, 3.4, 60], "c7": [-2.2, -8.5, -5], "c8": [3.0, -9.0, 5]}
GATHER2 = {k: v for k, v in GATHER.items() if k not in ("c7", "c8")}

t = "The whole town gasped."
B(t, "town_square", dict(GATHER),
  [shock(c, "w%d" % (k % 3)) for k, c in enumerate(["c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"])]
  + [pose(c, w(t, "gasped"), "hands_on_face", face="shock") for c in ("c3", "c4", "c7")],
  orbs={"noob": "glow"},
  shots=[sh("w0", ["c1", "c3", "c4", "c2"], "wide", az=0, world_az=True, height="chest", punch=True)],
  life=[0, 0])

t = "\"Tell us the promise,\" the mayor said, \"and the light goes black.\""
B(t, "town_square", {"mayor": [0, -5, 0], "noob": [3.4, 3.4, 150], "g1": [-4.5, -4.5, -20], "g2": [4.5, -4.5, 20]},
  [pose("mayor", "w0", "hips", face="evil", keep=True), {"who": "mayor", "do": "walk", "to": [0, -2.6], "at": "w1"},
   pose("mayor", w(t, "black"), "both_arms_up", face="furious")],
  orbs={"noob": "glow"},
  shots=[sh("w0", "mayor", "medium", az=0, height="chest", follow=True, punch=True),
         sh(w(t, "said") + "+0.3", "mayor", "close", az=-25, height="chest"),
         sh(w(t, "goes"), "mayor", "xclose", az=-40, height="chest")],
  life=[0, 0])

t = "Everyone was staring."
B(t, "town_square", dict(GATHER),
  [face(c, "w0", "sus") for c in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8")] + [face("noob", "w0", "worried")],
  orbs={"noob": "glow"},
  shots=[sh("w0", ["c1", "c3", "c4", "c2"], "wide", az=0, world_az=True, height="high", punch=True)],
  life=[0, 0])

t = "Pip was holding a pizza box."
B(t, "town_square", {"pip": [0, 3, 0], "c1": [-4, 1, 30], "c2": [4, 1, -30]},
  [{"who": "pip", "do": "hold", "item": "pizza_box", "at": 0.0}, face("pip", "w0", "worried"),
   {"who": "pip", "do": "look", "nod": 15, "at": w(t, "pizza")}],
  shots=[sh("w0", "pip", "medium", az=10, height="chest"),
         sh(w(t, "pizza"), "pip", "close", az=40, height="chest")],
  life=[0, 0])

t = "I looked at him... and I said nothing."
B(t, "town_square", {"noob": [-1.5, 2, -60], "pip": [2.5, 3, 70]},
  [{"who": "pip", "do": "hold", "item": "pizza_box", "at": 0.0}, face("pip", "w0", "worried"),
   face("noob", "w0", "sad"), {"who": "noob", "do": "turn", "yaw": 0, "at": "w4"},
   face("noob", w(t, "nothing"), "neutral"), {"who": "noob", "do": "look", "nod": -8, "at": w(t, "nothing")}],
  orbs={"noob": "glow"},
  shots=[sh("w0", ["noob", "pip"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "and"), "noob", "close", az=10, world_az=True, height="chest")],
  life=[0, 0])

t = "My light got brighter."
B(t, "town_square", {"noob": [0, 2, 0], "c3": [-4, -4.5, 25], "c4": [4, -4.5, -25]},
  [orb("noob", w(t, "brighter"), "glow", k=2.6, dur=0.6), {"who": "noob", "do": "sfx", "name": "rise", "gain": 0.6,
                                                             "at": w(t, "got")},
   face("c3", w(t, "brighter"), "shock"), face("c4", w(t, "brighter"), "shock")],
  orbs={"noob": "glow"},
  shots=[sh("w0", "noob", "close", az=15, height="ground", punch=True)],
  life=[0, 0])

t = "\"Tell us!\" the mayor yelled."
B(t, "town_square", {"mayor": [0, -2.6, 0], "g1": [-3, -4.5, 20], "noob": [0, 2.5, 180]},
  [pose("mayor", "w0", "both_arms_up", face="furious"), {"who": "mayor", "do": "hop", "at": "w1"},
   pose("mayor", w(t, "yelled"), "point", face="furious", keep=True)],
  orbs={"noob": ["glow", 2.6]},
  shots=[sh("w0", "mayor", "xclose", az=0, height="ground", punch=True),
         sh(w(t, "mayor"), "mayor", "medium", az=40, height="chest")],
  life=[0, 0])

t = "I said nothing again."
B(t, "town_square", {"noob": [0, 2, 0]},
  [face("noob", "w0", "sleep"), orb("noob", w(t, "nothing"), "glow", k=4.5, dur=0.7),
   {"who": "noob", "do": "sfx", "name": "rise", "gain": 0.7, "at": w(t, "nothing")}],
  orbs={"noob": ["glow", 2.6]},
  shots=[sh("w0", "noob", "close", az=-10, height="chest"),
         sh(w(t, "again"), "noob", "medium", az=20, height="ground")],
  life=[0, 0])

t = "It got so bright the whole square turned gold."
B(t, "town_square", dict(GATHER, mayor=[0, -11.5, 0]),
  [orb("noob", "w0", "glow", k=9.0, dur=1.0)]
  + [pose(c, w(t, "bright"), "cover", face="shock") for c in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8")]
  + [pose("mayor", w(t, "bright"), "cover", face="furious")],
  orbs={"noob": ["glow", 4.5]}, look="gold",
  shots=[sh("w0", "noob", "medium", az=0, height="chest"),
         sh(w(t, "whole"), ["noob", "c1", "c2", "c3", "c4", "mayor"], "wide", az=0, height="high")],
  life=[0, 0])

t = "Then Pip dropped the pizza."
B(t, "town_square", {"pip": [0, 3, 0], "noob": [-4, 1.5, -40]},
  [{"who": "pip", "do": "hold", "item": "pizza_box", "at": 0.0, "until": w(t, "dropped") + "+0.1"},
   face("pip", w(t, "dropped"), "cry"), pose("pip", w(t, "pizza"), "hands_on_face", face="cry")],
  props=[{"prop": "pizza_box", "name": "pizza", "pos": [0.4, 4.4, 0.0], "show": w(t, "dropped") + "+0.1",
          "path": [[w(t, "dropped") + "+0.1", 0.4, 4.6, 0, 2.6, 0], [w(t, "dropped") + "+0.45", 0.4, 4.9, 30, 0.05, 25],
                   [w(t, "dropped") + "+0.6", 0.4, 5.0, 35, 0.05, 0]]},
         {"prop": "pizza_slice", "name": "slice", "pos": [1.6, 5.4, 0.1], "show": w(t, "dropped") + "+0.5"}],
  orbs={"noob": ["glow", 9.0]}, look="gold",
  sfx=[["thud", w(t, "dropped") + "+0.45", 0.7]],
  shots=[sh("w0", "pip", "medium", az=0, height="chest"),
         sh(w(t, "dropped") + "+0.05", ["pip", "prop:pizza"], "medium", az=0, height="ground")],
  life=[0, 0])

t = "\"I'm scared of the dark!\" he shouted."
B(t, "town_square", {"pip": [0, 3, 0], "c1": [-5, 0, 40], "c2": [5, 0, -40]},
  [pose("pip", "w0", "both_arms_up", face="scream"), {"who": "pip", "do": "hop", "at": "w1"},
   pose("pip", w(t, "shouted"), "point", face="cry", keep=True), shock("c1", w(t, "dark")), shock("c2", w(t, "dark"))],
  look="gold",
  shots=[sh("w0", "pip", "close", az=0, height="ground", punch=True),
         sh(w(t, "he"), "pip", "medium", az=25, height="chest")],
  life=[0, 0])

t = "\"That's the secret! I'm scared of the dark!\""
B(t, "town_square", dict(GATHER, pip=[3.5, 3.5, 20]),
  [pose("pip", "w0", "hands_on_head", face="scream"), shock("c3", "w1"), shock("c4", "w1"), shock("c7", "w2"),
   face("noob", w(t, "secret"), "shock"), pose("pip", w(t, "scared"), "both_arms_up", face="scream")],
  orbs={"noob": ["glow", 9.0]}, look="gold",
  shots=[sh("w0", ["pip", "noob"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "i'm"), ["c1", "c3", "c5"], "wide", az=0, world_az=True, height="chest")],
  life=[0, 0])

# ------------------------------------------------------------------ 7. the burst + the reveal
t = "My light burst into a million sparkles."
B(t, "town_square", dict(GATHER),
  [orb("noob", w(t, "burst"), "burst", n=260, radius=14.0, burst_dur=2.0, size=0.55, gain=1.0),
   pose("noob", w(t, "burst"), "both_arms_up", face="joy")]
  + [shock(c, w(t, "into")) for c in ("c1", "c2", "c5", "c6")]
  + [pose(c, w(t, "million"), "both_arms_up", face="joy") for c in ("c3", "c4", "c7", "c8")],
  orbs={"noob": ["glow", 9.0]}, look="gold",
  shots=[sh("w0", "noob", "close", az=0, height="ground"),
         sh(w(t, "into"), ["noob", "c1", "c2", "c3", "c4", "c5", "c6"], "wide", az=0, height="high")],
  life=[0, 0])

t = "A kept promise."
B(t, "town_square", {"noob": [-2.5, 2, -15], "pip": [2.5, 2, 15]},
  [pose("noob", "w0", "both_arms_up", face="joy"), pose("pip", "w0", "hands_on_face", face="teary"),
   pose("pip", w(t, "promise"), "point", face="joy")],
  look="gold", effects_sparkle=True,
  sfx=[["sparkle", "w0", 0.4]],
  shots=[sh("w0", ["noob", "pip"], "medium", az=0, world_az=True, height="chest")],
  life=[0, 0])

t = "And in all that light, everyone saw something under the mayor's tall hat."
B(t, "town_square", dict(GATHER2, mayor=[0, -11.5, 0]),
  [{"who": c, "do": "turn", "yaw": 180 if c != "noob" else 180, "at": w(t, "everyone")} for c in ("noob",)]
  + [pose(c, w(t, "saw"), "point", face="shock", keep=True) for c in ("c3", "c4")]
  + [face("mayor", w(t, "something"), "worried"), {"who": "mayor", "do": "acc_off", "at": w(t, "hat") + "+0.05"},
     orb("mayor", w(t, "hat") + "+0.05", "black", sfx=True), face("mayor", w(t, "hat") + "+0.1", "terror")],
  props=[{"prop": "top_hat", "name": "hat", "pos": [0, -11.5, 5.75], "show": w(t, "hat") + "+0.05",
          "path": [[w(t, "hat") + "+0.05", 0, -11.5, 0, 5.75, 0], [w(t, "hat") + "+0.3", 1.5, -12, 90, 10.5, 70],
                   [w(t, "hat") + "+1.2", 4.5, -13, 200, 2.0, 160]]}],
  look="gold",
  shots=[sh("w0", ["noob", "c3", "c4", "mayor"], "wide", az=0, world_az=True, height="high"),
         sh(w(t, "under"), "mayor", "medium", az=0, height="chest", pose_at=w(t, "hat") + "+0.4")],
  life=[0, 0])

t = "A black light."
B(t, "town_square", {"mayor": [0, -8, 0]},
  [pose("mayor", "w0", "hands_on_head", face="terror")],
  orbs={"mayor": "black"}, acc_off=["mayor"], look="gold",
  shots=[sh("w0", "mayor", "xclose", az=-10, height="high", punch=True)],
  life=[0, 0])

t = "He broke a promise years ago."
B(t, "town_square", {"mayor": [0, -8, 0], "c3": [-5, -6, -120], "c4": [5, -6, 120]},
  [pose("mayor", "w0", "hands_on_face", face="cry"), pose("c3", w(t, "promise"), "point", face="furious", keep=True),
   pose("c4", w(t, "years"), "point", face="angry", keep=True)],
  orbs={"mayor": "black"}, acc_off=["mayor"],
  shots=[sh("w0", "mayor", "medium", az=0, world_az=True, height="chest")],
  life=[0, 0])

t = "That's why he banned them."
B(t, "town_square", {"mayor": [0, -6, 0], "c1": [-5, -1, 150], "c2": [5, -1, -150]},
  [{"who": "mayor", "do": "backwards", "dist": 3.5, "dur": 1.2, "at": "w0"}, face("mayor", "w0", "terror"),
   pose("c1", "w1", "point", face="furious", keep=True), pose("c2", "w2", "point", face="angry", keep=True)],
  orbs={"mayor": "black"}, acc_off=["mayor"],
  shots=[sh("w0", "mayor", "medium", az=0, height="chest", follow=True)],
  life=[0, 0])

# ------------------------------------------------------------------ 8. that night
NIGHT_RING = {"c1": [-7, 0, -25], "c2": [7, 0, 25], "c3": [-4, -4, -15], "c4": [4, -4, 15], "c5": [-10.5, 3, -45],
              "c6": [10.5, 3, 45], "c7": [-2.5, -7.5, -5], "c8": [3, -8, 5], "c9": [-13, -3.5, -35],
              "c10": [13, -4, 35], "c11": [-7, -10.5, -15], "c12": [7, -11, 15]}
t = "That night, the whole town made promises again."
order = ["c7", "c3", "c4", "c1", "c2", "c8", "c5", "c6", "c11", "c12", "c9", "c10"]
B(t, "town_square", dict(NIGHT_RING),
  [orb(c, "%.2f" % 0 if False else (w(t, "whole") + "+%.2f" % (0.17 * k)), "glow", sfx=(k % 3 == 0))
   for k, c in enumerate(order)]
  + [pose(c, w(t, "promises"), "both_arms_up", face="joy") for c in ("c3", "c4", "c7", "c8")],
  look="night",
  shots=[sh("w0", ["c1", "c2", "c3", "c4", "c7", "c8"], "wide", az=0, world_az=True, height="high"),
         sh(w(t, "promises"), ["c3", "c4"], "medium", az=0, world_az=True, height="ground")],
  life=[0, 0])

t = "Pip promised he'd never sell out a friend."
B(t, "town_square", {"noob": [-2.2, 3, -20], "pip": [2.2, 3, 20], "c3": [-5.5, -2, -20], "c4": [5.5, -2, 20]},
  [orb("pip", w(t, "promised")), pose("pip", w(t, "promised"), "flex_r", face="joy"),
   pose("noob", w(t, "friend"), "both_arms_up", face="joy"), face("noob", w(t, "never"), "happy")],
  orbs={"c3": "glow", "c4": "glow"}, look="night",
  shots=[sh("w0", ["noob", "pip"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "sell"), "pip", "close", az=0, height="chest")],
  life=[0, 0])

t = "And I promised to fix the clock tower for Mr Hobb."
B(t, "clock_top", {"noob": [-2.5, 0, -15], "hobb": [2.6, 0, 15]},
  [orb("noob", w(t, "promised")), pose("noob", w(t, "fix"), "flex_r", face="joy"),
   pose("hobb", w(t, "hobb"), "both_arms_up", face="teary")],
  orbs={"hobb": "black"}, look="dusk",
  shots=[sh("w0", ["noob", "hobb"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "for"), "hobb", "close", az=0, height="chest")],
  life=[0, 0])

t = "Now our sky has more lights than stars."
B(t, "town_square", dict(NIGHT_RING, noob=[-2.2, 3, 10], pip=[2.2, 3, -10]),
  [{"who": c, "do": "look", "nod": -30, "at": "w0"} for c in ("noob", "pip", "c3", "c4", "c7", "c8")],
  orbs=dict({c: "glow" for c in NIGHT_RING}, noob="glow", pip="glow"),
  props=[{"prop": "sky_lights", "name": "lights sky", "pos": [0, -10, 14]}],
  look="night",
  shots=[sh("w0", ["noob", "pip"], "medium", az=0, height="ground"),
         sh(w(t, "more"), ["noob", "pip", "c1", "c2", "c5", "c6"], "wide", az=0, height="ground"),
         sh(w(t, "than"), "prop:lights sky", "wide", az=0, height="ground")],
  life=[0, 0])

for b in beats:
    b.pop("effects_sparkle", None)
plan = {"cast": CAST, "extras_pool": POOL, "belly": False, "anim_style": "smooth", "cam_style": "cine",
        "face_set": "altiwyre", "face_rest": {"noob": "joy", "mayor": "smug"},
        "beats": beats}
# user, 2026-12-18: use the whole Altiwyre pack, but never rest1 (the classic dot-eye smile)
json.dump(plan, open(OUT, "w"), indent=1)
print(len(beats), "beats")
