"""Writes bounce/clips/starfire/plan.json (staging for "Starfire", the user's script, 2026-12-18).

Fire kit (low-poly 3D flames the user approved): verb "fire" (state orange / blue / inferno / inferno_blue / off, k = size)
and beat key "fires" (start a beat with one). Props: fire_pit, fire_pit_inferno, fire_ring (R34), fire_ring_near (R20),
fire_ring_close (R12), fire_ring_blue (R12), hall_fire, handprint, broom, badge_grey, candle_holder(_melted), ash_pile,
fireball(_blue), grow_flame.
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


def w(text, word, n=0):
    ws = [re.sub(r"[^a-z']", "", x.lower()) for x in text.split()]
    hits = [i for i, x in enumerate(ws) if x == word.lower()]
    return "w%d" % hits[n]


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


def fire(who, at, state="orange", k=1.0, **kw):
    d = {"who": who, "do": "fire", "state": state, "k": k, "at": at}
    d.update(kw)
    return d


def P(prop, x, y, z=0.0, yaw=0, **kw):
    d = {"prop": prop, "pos": [x, y, z], "yaw": yaw}
    d.update(kw)
    return d


PIT = (0.0, -6.0)
PITP = P("fire_pit", PIT[0], PIT[1], name="pit fire")
INFP = P("fire_pit_inferno", PIT[0], PIT[1], name="pit fire")
TOWER = [{"name": "tower hall", "pos": [0, -25, 0], "size": [12, 10, 46]}]
CROWD = {"c1": "ben", "c2": "nora", "c3": "theo", "c4": "ivy", "c5": "tess", "c6": "skye", "c7": "rosa",
         "c8": "mom", "c9": "dad", "c10": "lunchlady", "c11": "fogg", "c12": "gary"}
CAST = {"noob": "noob", "pip": "remy", "rex": "jax", "grandma": "grandma", "mayor": "mayor",
        "e1": "lily", "e2": "kai", "e3": "dex"}
CAST.update(CROWD)
POOL = ["red", "doctor", "pizza_guy", "dad_rain", "mia", "zoe", "milo"]

# around the pit: sides and behind, all turned mostly to the camera
RING = {"c1": [-9.5, -4.0, -40], "c2": [9.5, -4.5, 40], "c3": [-7.0, -11.5, -20], "c4": [7.0, -12.0, 20],
        "c5": [-2.8, -14.0, -5], "c6": [3.0, -14.5, 5], "c7": [-12.5, -9.0, -45], "c8": [12.5, -9.5, 45]}
RING_C = list(RING)

# ------------------------------------------------------------------ 1. the rule
t = "In this town, on your twelfth birthday, you step into a pit of fire."
B(t, "town_square", dict(RING, e2=[0, -1.2, 0]),
  [{"who": "e2", "do": "hop", "at": "w0"}, pose("e2", "w0", "both_arms_up", face="shock"),
   fire("e2", w(t, "pit"), "orange", 1.2), pose("e2", w(t, "fire"), "both_arms_up", face="joy"),
   {"who": "e2", "do": "hop", "at": w(t, "fire")}]
  + [pose(c, "w1", "both_arms_up", face="joy") for c in ("c1", "c2", "c3", "c4")],
  props=[PITP, P("fireball", 0, -6, 1.0, name="burst", hide="w0+0.9",
                  path=[["w0", 0, -6, 0, 1.0, 0, 1.0], ["w0+0.9", 0, -6, 0, 16.0, 0, 2.2]])],
  sfx=[["whoosh", "w0", 0.6]],
  shots=[sh("w0", ["e2", "prop:pit fire"], "medium", az=0, world_az=True, height="ground", punch=True),
         sh(w(t, "birthday"), ["e2", "c1", "c2", "prop:pit fire"], "wide", az=0, world_az=True, height="high"),
         sh(w(t, "pit"), "e2", "medium", az=0, height="chest", punch=True)],
  life=[0, 0])

t = "And the fire you walk out with decides your whole life."
B(t, "town_square", {"e2": [0, -2.5, 0], "c1": [-5, -3, -30], "c2": [5, -3.5, 30]},
  [{"who": "e2", "do": "walk", "to": [0, 2.5], "at": "w0"}, pose("e2", w(t, "out"), "hold_forward", face="joy", keep=True),
   pose("c1", w(t, "decides"), "point", face="shock", keep=True), face("c2", w(t, "whole"), "shock")],
  fires={"e2": ["orange", 1.2]}, props=[PITP],
  shots=[sh("w0", "e2", "medium", az=0, height="chest", follow=True),
         sh(w(t, "decides"), "e2", "close", az=20, height="chest")],
  life=[0, 0])

t = "Embers can light a candle."
B(t, "town_square", {"e1": [0, 2.5, 0]},
  [pose("e1", "w0", "hold_forward", face="happy", keep=True), fire("e1", "w0", "orange", 0.5)],
  props=[P("candle_holder", 1.1, 4.2, scale=1.4, name="candle"),
         P("grow_flame", 1.1, 4.2, 2.95, scale=0.2, name="candle light", show=w(t, "light"))],
  shots=[sh("w0", "e1", "medium", az=-20, height="chest"),
         sh(w(t, "light"), "prop:candle", "close", az=0, world_az=True, height="chest")],
  life=[2, 1])

t = "Flames can cook."
B(t, "town_square", {"e2": [0, 2.5, 0]},
  [pose("e2", "w0", "hold_forward", face="joy", keep=True), fire("e2", "w0", "orange", 1.0)],
  props=[{"pos": [1.1, 4.2, 0], "size": [2.2, 2.0, 2.0], "color": "#7a5236", "name": "table"},
         P("pizza_box_open", 1.1, 4.2, 2.0, name="cook pizza")],
  shots=[sh("w0", ["e2", "prop:cook pizza"], "medium", az=20, height="chest")],
  life=[2, 1])

t = "Blazes can melt metal."
B(t, "town_square", {"e3": [0, 2.5, 0]},
  [pose("e3", "w0", "both_arms_up", face="grin"), fire("e3", "w0", "orange", 2.0),
   pose("e3", w(t, "melt"), "hold_forward", face="evil", keep=True)],
  props=[P("candle_holder_melted", 1.6, 4.4, scale=1.6, name="metal")],
  shots=[sh("w0", "e3", "medium", az=-15, height="chest"),
         sh(w(t, "melt"), ["e3", "prop:metal"], "medium", az=25, height="high")],
  life=[2, 1])

t = "And Inferno..."
B(t, "town_square", dict(RING),
  [face(c, "w1", "shock") for c in RING_C],
  props=[INFP],
  sfx=[["whoosh", "w1", 0.7]],
  shots=[sh("w0", ["prop:pit fire", "c1", "c2"], "wide", az=0, world_az=True, height="ground", punch=True)],
  life=[0, 0])

t = "nobody has been an Inferno in three hundred years."
B(t, "town_square", {"c1": [-3, 2, -20], "c2": [3, 2, 20], "c3": [-6, -1, -30]},
  [pose("c1", "w0", "shrug", face="sad"), pose("c2", w(t, "inferno"), "shrug", face="worried"),
   {"who": "c3", "do": "look", "turn": 25, "at": w(t, "three")}],
  props=[P("fire_pit", 0, -5, name="pit fire")],
  shots=[sh("w0", ["c1", "c2"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "three"), "c2", "close", az=15, height="chest")],
  life=[1, 1])

# ------------------------------------------------------------------ 2. grandma's secret
t = "My grandma says there's one more rank."
B(t, "dining_room", {"grandma": [1.8, 0, 20], "noob": [-2.2, 0.5, -30]},
  [pose("grandma", w(t, "one"), "point", face="smug", keep=True), face("noob", w(t, "rank"), "shock")],
  shots=[sh("w0", ["grandma", "noob"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "one"), "grandma", "close", az=10, height="chest")],
  life=[0, 0], look="room")

t = "A secret one."
B(t, "dining_room", {"grandma": [0, 0, 0]},
  [face("grandma", "w0", "sus"), {"who": "grandma", "do": "look", "turn": -25, "at": "w1"}],
  shots=[sh("w0", "grandma", "xclose", az=-10, height="chest", punch=True)],
  life=[0, 0], look="room")

t = "Higher than Inferno."
B(t, "dining_room", {"grandma": [0, 0, 0]},
  [pose("grandma", "w0", "both_arms_up", face="joy")],
  shots=[sh("w0", "grandma", "medium", az=15, height="ground")],
  life=[0, 0], look="room")

t = "She says she saw it once."
B(t, "dining_room", {"grandma": [1.8, 0, 20], "noob": [-2.2, 0.5, -30]},
  [pose("grandma", w(t, "saw"), "hold_forward", face="teary"), face("noob", w(t, "once"), "shock")],
  shots=[sh("w0", "noob", "close", az=-20, height="chest"),
         sh(w(t, "saw"), "grandma", "close", az=15, height="chest")],
  life=[0, 0], look="room")

t = "But she won't tell anyone where."
B(t, "dining_room", {"grandma": [2.6, 0, 20], "noob": [-2.8, 0.5, -30]},
  [pose("noob", "w0", "point", face="worried", keep=True), pose("grandma", w(t, "tell"), "shrug", face="smug"),
   {"who": "grandma", "do": "turn", "yaw": 120, "at": w(t, "where")}],
  shots=[sh("w0", ["grandma", "noob"], "medium", az=0, world_az=True, height="chest")],
  life=[0, 0], look="room")

# ------------------------------------------------------------------ 3. Noob's birthday
t = "On my twelfth birthday, the whole town stood around the pit."
B(t, "town_square", dict(RING, noob=[0, 3.5, 0]),
  [face("noob", "w0", "worried")] + [face(c, w(t, "town"), "sus") for c in RING_C],
  props=[PITP],
  shots=[sh("w0", "noob", "close", az=0, height="chest"),
         sh(w(t, "whole"), ["c1", "c2", "c3", "c4", "prop:pit fire"], "wide", az=0, world_az=True, height="high")],
  life=[0, 0])

t = "I stepped in, and walked out with a tiny flame in my hand."
B(t, "town_square", dict(RING, noob=[0, -1.6, 180]),
  [{"who": "noob", "do": "turn", "yaw": 0, "at": w(t, "walked") + "-0.3"},
   {"who": "noob", "do": "walk", "to": [0, 1.5], "at": w(t, "walked")},
   fire("noob", w(t, "tiny"), "blue", 0.55, sfx=True),
   pose("noob", w(t, "hand"), "hold_forward", face="shock", keep=True)],
  props=[PITP],
  sfx=[["whoosh", "w0", 0.5]],
  shots=[sh("w0", ["prop:pit fire", "c1", "c2"], "wide", az=0, world_az=True, height="high"),
         sh(w(t, "walked"), "noob", "medium", az=0, world_az=True, height="chest", follow=True),
         sh(w(t, "tiny"), "noob", "medium", az=-20, height="chest")],
  life=[0, 0])

t = "Blue."
B(t, "town_square", {"noob": [0, 1, 0]},
  [pose("noob", "w0", "hold_forward", face="shock", keep=True)],
  fires={"noob": ["blue", 0.55]},
  shots=[sh("w0", "noob", "close", az=-25, height="high", punch=True)],
  life=[0, 0])

t = "\"It's broken,\" they said."
B(t, "town_square", {"c1": [-2.2, 2, -20], "c2": [2.2, 2, 20]},
  [pose("c1", "w0", "point", face="sus", keep=True), face("c2", "w1", "smug")],
  shots=[sh("w0", ["c1", "c2"], "medium", az=0, world_az=True, height="chest")],
  life=[0, 0])

t = "\"Fire isn't blue.\""
B(t, "town_square", {"c3": [0, 2, 0]},
  [pose("c3", "w0", "shrug", face="smug")],
  shots=[sh("w0", "c3", "medium", az=10, height="chest")],
  life=[0, 0])

t = "Then everybody laughed."
B(t, "town_square", dict(RING, noob=[0, 1.5, 0]),
  [face("noob", "w0", "sad")] + [pose(c, w(t, "laughed"), "hands_on_face" if i % 2 else "point", face="grin", keep=True)
                                 for i, c in enumerate(RING_C)],
  fires={"noob": ["blue", 0.55]},
  sfx=[["laugh", "w1", 0.5]] if False else [],
  shots=[sh("w0", ["noob", "c1", "c2", "c3", "c4"], "wide", az=0, world_az=True, height="chest", punch=True)],
  life=[0, 0])

t = "The mayor gave me a grey badge and called me a Dud."
B(t, "town_square", {"mayor": [2.4, 1.0, 10], "noob": [-2.4, 1.5, -10]},
  [{"who": "mayor", "do": "give", "to": "noob", "item": "badge_grey", "at": w(t, "gave")},
   face("noob", w(t, "badge"), "sad"), pose("mayor", w(t, "dud"), "point", face="smug", keep=True)],
  fires={"noob": ["blue", 0.55]},
  shots=[sh("w0", "noob", "medium", az=40, height="chest"),
         sh(w(t, "called"), "mayor", "close", az=-40, height="chest", punch=True)],
  life=[0, 0])

t = "They gave me a broom and sent me to sweep ashes."
B(t, "town_square", {"noob": [-3, 2, -70]},
  [{"who": "noob", "do": "hold", "item": "broom", "at": 0.0}, face("noob", "w0", "sad"),
   {"who": "noob", "do": "walk", "to": [1.5, 2], "at": w(t, "sweep")}],
  props=[P("ash_pile", 3.2, 2.8, name="ashes")],
  shots=[sh("w0", "noob", "medium", az=0, height="chest"),
         sh(w(t, "sweep"), ["noob", "prop:ashes"], "medium", az=-60, world_az=True, height="high")],
  life=[2, 1], not_shown={"gave": "the mayor gave the badge a line earlier; here Noob is already holding the broom"})

t = "But my flame never went out."
B(t, "bedroom", {"noob": [0, -1, 0]},
  [pose("noob", "w0", "hold_forward", face="neutral", keep=True), face("noob", w(t, "never"), "happy")],
  fires={"noob": ["blue", 0.55]}, look="hall_night",
  shots=[sh("w0", "noob", "close", az=-20, height="chest")],
  life=[0, 0])

t = "And every candle holder I held it over..."
B(t, "bedroom", {"noob": [0, -1, 0]},
  [pose("noob", "w0", "hold_forward", face="neutral", keep=True)],
  fires={"noob": ["blue", 0.55]}, look="hall_night",
  props=[P("candle_holder", 1.3, 1.2, scale=1.5, name="candle holder")],
  shots=[sh("w0", "noob", "medium", az=-25, height="chest"),
         sh(w(t, "holder"), "prop:candle holder", "close", az=0, world_az=True, height="chest")],
  life=[0, 0])

t = "melted."
B(t, "bedroom", {"noob": [0, -1, 0]},
  [pose("noob", "w0", "hold_forward", face="shock", keep=True)],
  fires={"noob": ["blue", 0.55]}, look="hall_night",
  props=[P("candle_holder_melted", 1.3, 1.2, scale=1.5, name="candle melted")],
  sfx=[["whoosh", "w0", 0.4]],
  shots=[sh("w0", "prop:candle melted", "close", az=0, world_az=True, height="high", punch=True)],
  life=[0, 0])

# ------------------------------------------------------------------ 4. Pip and Rex
t = "My best friend Pip got Flame."
B(t, "town_square", dict(RING, pip=[0, -1.5, 0]),
  [fire("pip", w(t, "flame"), "orange", 1.0), pose("pip", w(t, "flame"), "both_arms_up", face="joy")]
  + [face(c, w(t, "flame"), "happy") for c in ("c1", "c2")],
  props=[PITP],
  shots=[sh("w0", "pip", "medium", az=0, height="chest"),
         sh(w(t, "flame"), "pip", "close", az=15, height="chest", punch=True)],
  life=[0, 0])

t = "Then it was Rex's turn."
B(t, "town_square", dict(RING, rex=[0, -1.0, 0]),
  [{"who": "rex", "do": "hop", "at": "w0"}, pose("rex", "w0", "hips", face="smug"),
   pose("rex", w(t, "turn"), "flex_r", face="evil")],
  props=[PITP],
  shots=[sh("w0", "rex", "medium", az=0, height="chest"),
         sh(w(t, "rex's"), "rex", "close", az=0, world_az=True, height="chest")],
  life=[0, 0])

t = "The pit lit up so bright, everyone had to cover their eyes."
B(t, "town_square", dict(RING, rex=[0, -1.0, 0]),
  [fire("rex", w(t, "lit"), "inferno", 1.3), pose("rex", w(t, "lit"), "both_arms_up", face="evil")]
  + [pose(c, w(t, "cover"), "cover", face="shock") for c in RING_C],
  props=[INFP], look="gold",
  sfx=[["whoosh", "w1", 0.8]],
  shots=[sh("w0", ["rex", "c1", "c2"], "wide", az=0, world_az=True, height="ground", punch=True),
         sh(w(t, "everyone"), ["c1", "c2"], "wide", az=-30, world_az=True, height="chest")],
  life=[0, 0])

t = "Inferno."
B(t, "town_square", {"rex": [0, -1.0, 0]},
  [pose("rex", "w0", "both_arms_up", face="evil")],
  fires={"rex": ["inferno", 1.3]}, props=[INFP], look="gold",
  shots=[sh("w0", "rex", "medium", az=0, height="ground", punch=True)],
  life=[0, 0])

t = "Everyone cheered."
B(t, "town_square", dict(RING, rex=[0, -1.0, 0]),
  [pose(c, "w0", "both_arms_up", face="joy") for c in RING_C] + [{"who": c, "do": "hop", "at": "w1"} for c in ("c1", "c2", "c3")],
  fires={"rex": ["inferno", 1.3]}, props=[INFP],
  sfx=[["cheer", "w0", 0.6]] if False else [],
  shots=[sh("w0", ["c1", "c2", "c3", "c4", "rex"], "wide", az=0, world_az=True, height="chest")],
  life=[0, 0])

t = "That was the biggest mistake this town ever made."
B(t, "town_square", {"rex": [0, -1, 0]},
  [face("rex", "w0", "evil"), {"who": "rex", "do": "look", "nod": 10, "at": w(t, "mistake")}],
  fires={"rex": ["inferno", 1.0]}, look="dusk",
  shots=[sh("w0", "rex", "close", az=-10, height="ground"),
         sh(w(t, "town"), "rex", "xclose", az=15, height="chest")],
  life=[0, 0])

# ------------------------------------------------------------------ 5. Rex takes over
t = "The next morning, Rex burned down the town hall."
B(t, "town_square", {"rex": [0, -4, 0], "c1": [-8, 2, -30], "c2": [8, 2.5, 30]},
  [fire("rex", w(t, "burned"), "inferno", 1.2), pose("rex", w(t, "burned"), "both_arms_up", face="evil"),
   pose("c1", w(t, "hall"), "hands_on_head", face="terror"), pose("c2", w(t, "hall"), "hands_on_face", face="shock")],
  props=[P("hall_fire", 0, -19.5, show=w(t, "burned") + "+0.2", scale=1.3, name="hall fire")],
  frames=TOWER, sfx=[["whoosh", w(t, "burned"), 0.8]],
  shots=[sh("w0", "rex", "medium", az=0, world_az=True, height="ground"),
         sh(w(t, "town"), "prop:hall fire", "medium", az=0, world_az=True, height="ground")],
  not_shown={"hall": "the town hall is the clock tower, burning"},
  life=[0, 0])

t = "\"I'm the mayor now,\" he said."
B(t, "town_square", {"rex": [0, -6, 0], "mayor": [-6, -2, 40]},
  [pose("rex", "w0", "hips", face="smug"), pose("rex", w(t, "now"), "point", face="evil", keep=True),
   pose("mayor", w(t, "mayor"), "hands_on_head", face="terror")],
  fires={"rex": ["inferno", 1.0]},
  props=[P("hall_fire", 0, -19.5, scale=1.3, name="hall fire")], frames=TOWER,
  shots=[sh("w0", "rex", "medium", az=0, height="ground"),
         sh(w(t, "now"), "rex", "close", az=-15, height="chest", punch=True)],
  life=[0, 0])

DOOR = (0.0, -25.3)          # driveway: the white garage door (faces the camera)
t = "And anyone who wouldn't bow got a black handprint burned on their door."
B(t, "driveway", {"c9": [-2.5, -18, 20], "rex": [3.5, -15, 40]},
  [pose("c9", w(t, "bow"), "hips", face="angry"), pose("rex", w(t, "handprint"), "point", face="evil", keep=True),
   fire("rex", "w0", "orange", 1.2), face("c9", w(t, "burned"), "terror")],
  props=[P("handprint", DOOR[0] + 1.0, DOOR[1], 4.2, yaw=180, scale=2.2, name="handprint door",
           show=w(t, "handprint"))],
  sfx=[["whoosh", w(t, "handprint"), 0.6]],
  shots=[sh("w0", ["c9", "rex"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "handprint"), ["prop:handprint door", "c9"], "medium", az=0, world_az=True, height="chest", punch=True)],
  life=[0, 0], not_shown={"door": "the handprint is on the house's garage door"})

t = "Even Pip's door got one."
B(t, "driveway", {"pip": [-1.5, -17, 15]},
  [pose("pip", "w0", "hands_on_face", face="cry")],
  props=[P("handprint", DOOR[0] + 1.0, DOOR[1], 4.2, yaw=180, scale=2.2, name="handprint door")],
  shots=[sh("w0", ["pip", "prop:handprint door"], "medium", az=0, world_az=True, height="chest")],
  life=[0, 0], not_shown={"door": "the handprint is on the garage door"})

t = "So the town fought back."
B(t, "town_square", dict(RING, c9=[0, 1.5, 0]),
  [pose(c, "w1", "flex_r", face="angry") for c in ("c9", "c1", "c2", "c3", "c4")]
  + [fire(c, "w2", "orange", 0.9, sfx=(c == "c9")) for c in ("c9", "c1", "c2", "c3", "c4")],
  shots=[sh("w0", ["c9", "c1", "c2", "c3", "c4"], "wide", az=0, world_az=True, height="chest")],
  life=[0, 0])

import math
REX0 = (0.0, -8.0)


def facing(x, y, tx=REX0[0], ty=REX0[1]):
    return round(math.degrees(math.atan2(-(tx - x), (ty - y))))


ARMY = {c: [x, y, facing(x, y)] for c, (x, y) in
        {"c1": (-11, -3), "c2": (-8, 1), "c3": (-3.5, 5.5), "c4": (3.5, 5.5), "c5": (8, 1), "c6": (11, -3),
         "c7": (-14.5, 1.5), "c8": (14.5, 1.5)}.items()}


def volley(t0, n=10, seed=1):
    import random
    rng = random.Random(seed)
    out = []
    for i in range(n):
        sx, sy = list(ARMY.values())[i % len(ARMY)][:2]
        tt = "%s+%.2f" % (t0, 0.08 * i)
        t1 = "%s+%.2f" % (t0, 0.08 * i + 0.55)
        out.append(P("fireball", sx, sy, 3.5, name="fire%d" % i, show=tt, hide=t1,
                     path=[[tt, sx, sy, 0, 3.5, 0, 0.8], [t1, rng.uniform(-1, 1), -8, 0, rng.uniform(4, 7), 0, 0.8]]))
    return out


t = "Fifty Flames threw fire at him at once."
B(t, "town_square", dict(ARMY, rex=[0, -8, 0]),
  [pose(c, w(t, "threw"), "hold_forward", face="angry", keep=True) for c in ARMY]
  + [face("rex", w(t, "him"), "smug")],
  fires=dict({c: ["orange", 0.9] for c in ARMY}, rex=["inferno", 1.0]),
  props=volley(w(t, "threw"), 12),
  sfx=[["whoosh", w(t, "threw"), 0.8]],
  shots=[sh("w0", ["c4", "c5"], "medium", az=130, world_az=True, height="chest"),
         sh(w(t, "threw"), "rex", "wide", az=0, world_az=True, height="high")],
  life=[0, 0])

t = "Rex opened his mouth..."
B(t, "town_square", {"rex": [0, -4, 0]},
  [face("rex", w(t, "opened"), "scream"), pose("rex", w(t, "opened"), "both_arms_up", face="scream")],
  fires={"rex": ["inferno", 1.0]},
  shots=[sh("w0", "rex", "close", az=0, height="chest", punch=True)],
  life=[0, 0])

t = "and ate it."
B(t, "town_square", {"rex": [0, -4, 0]},
  [face("rex", "w0", "scream"), face("rex", w(t, "ate") + "+0.2", "smug")],
  fires={"rex": ["inferno", 1.0]},
  props=[P("fireball", 0, 6, 6.0, name="fire eaten", hide=w(t, "ate") + "+0.2",
           path=[["w0", 0, 6, 0, 5.5, 0, 0.7], [w(t, "ate") + "+0.2", 0, -3.8, 0, 5.4, 0, 0.3]])],
  sfx=[["gulp", w(t, "ate"), 0.7]] if False else [["ui_pop", w(t, "ate") + "+0.2", 0.7]],
  shots=[sh("w0", "rex", "close", az=-15, height="chest")],
  life=[0, 0], not_shown={"ate": "a fireball flies into his open mouth"})

t = "Every flame they threw just made him bigger."
B(t, "town_square", dict(ARMY, rex=[0, -8, 0]),
  [{"who": "rex", "do": "grow", "to": 1.5, "dur": 0.5, "at": w(t, "made")},
   {"who": "rex", "do": "grow", "to": 2.1, "dur": 0.5, "at": w(t, "bigger")},
   pose("rex", w(t, "bigger"), "both_arms_up", face="evil")]
  + [pose(c, "w0", "hold_forward", face="angry", keep=True) for c in ("c2", "c3", "c4")]
  + [face(c, w(t, "bigger"), "terror") for c in ARMY],
  fires=dict({c: ["orange", 0.9] for c in ("c2", "c3", "c4")}, rex=["inferno", 1.0]),
  props=volley("w0", 8, seed=4),
  shots=[sh("w0", "rex", "wide", az=0, world_az=True, height="ground")],
  life=[0, 0])

RING_PLACE = {"c1": [-5, 2, -20], "c2": [5, 2, 20], "c3": [-2, -1, -10], "c4": [2.5, -1.5, 10]}
t = "Then he set a ring of fire around the whole town."
B(t, "town_square", dict(RING_PLACE, c3=[-7.5, -1, -30], c4=[7.5, -1.5, 30], rex=[0, -9, 0]),
  [pose("rex", w(t, "set"), "both_arms_up", face="evil"), {"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False}]
  + [face(c, w(t, "ring"), "terror") for c in RING_PLACE],
  fires={"rex": ["inferno", 1.0]},
  props=[P("fire_ring", 0, -4, name="ring fire", show=w(t, "ring"))],
  sfx=[["whoosh", w(t, "ring"), 0.8]],
  shots=[sh("w0", "rex", "wide", az=0, height="ground"),
         sh(w(t, "ring"), ["c1", "c2", "c3", "c4", "prop:ring fire"], "wide", az=0, world_az=True, height="top")],
  life=[0, 0])

t = "And every hour, it moved closer."
B(t, "town_square", dict(RING_PLACE),
  [face(c, w(t, "closer"), "terror") for c in RING_PLACE] + [pose("c3", w(t, "moved"), "hands_on_head", face="terror")],
  props=[P("fire_ring_near", 0, -4, name="ring fire")],
  shots=[sh("w0", ["c1", "c2", "c3", "c4", "prop:ring fire"], "wide", az=0, world_az=True, height="high")],
  life=[0, 0])

t = "\"Bow to me,\" he said, \"or burn with it.\""
B(t, "town_square", {"rex": [0, -8, 0]},
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False},
   pose("rex", "w0", "point", face="furious", keep=True), pose("rex", w(t, "burn"), "both_arms_up", face="evil")],
  fires={"rex": ["inferno", 1.0]},
  props=[P("fire_ring_near", 0, -4, name="ring fire")],
  shots=[sh("w0", "rex", "medium", az=0, height="ground", punch=True),
         sh(w(t, "burn"), "rex", "close", az=20, height="ground")],
  life=[0, 0])

# ------------------------------------------------------------------ 6. the night before
t = "That night, Pip came to my door with burns on his arms."
B(t, "driveway", {"noob": [-2.6, -19, 25], "pip": [5, -12, 130]},
  [{"who": "pip", "do": "walk", "to": [2.0, -18.5], "at": "w1"}, face("pip", w(t, "burns"), "cry"),
   pose("pip", w(t, "arms"), "hold_forward", face="cry"), face("noob", w(t, "burns"), "shock")],
  look="dusk",
  props=[P("handprint", DOOR[0] + 1.0, DOOR[1], 4.2, yaw=180, scale=2.2, name="handprint door"),
         P("ash_pile", 2.8, -16.2, scale=0.5, name="soot")],
  shots=[sh("w0", "noob", "medium", az=0, height="chest"),
         sh(w(t, "came"), "pip", "medium", az=0, height="chest", follow=True),
         sh(w(t, "burns"), "pip", "close", az=25, height="chest")],
  life=[0, 0], not_shown={"door": "Noob's house, by the garage door with the handprint"})

t = "\"It's over,\" he said."
B(t, "driveway", {"pip": [0, -18, 0]},
  [pose("pip", "w0", "hands_on_face", face="sob")], look="dusk",
  shots=[sh("w0", "pip", "close", az=10, height="chest")],
  life=[0, 0])

t = "\"Nothing beats an Inferno.\""
B(t, "driveway", {"pip": [0, -18, 0]},
  [pose("pip", "w0", "shrug", face="sad")], look="dusk",
  shots=[sh("w0", "pip", "medium", az=-20, height="high")],
  life=[0, 0])

t = "And I looked at my tiny blue flame."
B(t, "driveway", {"noob": [0, -18, 0]},
  [pose("noob", "w0", "hold_forward", face="neutral", keep=True), {"who": "noob", "do": "look", "nod": 20, "at": w(t, "looked")}],
  fires={"noob": ["blue", 0.55]}, look="dusk",
  shots=[sh("w0", "noob", "close", az=-25, height="chest")],
  life=[0, 0])

# ------------------------------------------------------------------ 7. the showdown
SHOW = {"c1": [-9, -1, -40], "c2": [9, -1.5, 40], "c3": [-6, 3.5, -20], "c4": [6, 3.0, 20], "c5": [-12.5, 2, -50],
        "c6": [13.5, 3.0, 50]}
t = "By morning, the ring of fire was ten steps away."
B(t, "town_square", dict(SHOW, noob=[0, 2, 0]),
  [face(c, w(t, "ring"), "terror") for c in SHOW] + [face("noob", w(t, "steps"), "worried")],
  fires={"noob": ["blue", 0.55]}, look="dusk",
  props=[P("fire_ring_close", 0, -2, name="ring fire")],
  shots=[sh("w0", ["noob", "c1", "c2", "c3", "c4", "prop:ring fire"], "wide", az=0, world_az=True, height="high"),
         sh(w(t, "ten"), "noob", "close", az=0, height="chest")],
  life=[0, 0], not_shown={"steps": "ten steps = a distance; the ring is right behind them"})

t = "\"The Dud,\" Rex laughed."
B(t, "town_square", {"rex": [0, -7, 0]},
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False},
   pose("rex", "w0", "point", face="grin", keep=True), pose("rex", w(t, "laughed"), "hips", face="grin")],
  fires={"rex": ["inferno", 1.0]}, look="dusk",
  shots=[sh("w0", "rex", "wide", az=0, height="ground", punch=True)],
  life=[0, 0])

t = "\"Did you come to sweep up after me?\""
B(t, "town_square", {"rex": [0, -7, 0]},
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False},
   pose("rex", "w0", "hips", face="smug"), pose("rex", w(t, "sweep"), "point", face="grin", keep=True)],
  fires={"rex": ["inferno", 1.0]}, look="dusk",
  shots=[sh("w0", "rex", "wide", az=15, height="ground")],
  life=[0, 0])

t = "And the whole town laughed with him."
B(t, "town_square", dict(SHOW, noob=[0, 2, 0]),
  [face("noob", "w0", "sad")] + [pose(c, w(t, "laughed"), "hands_on_face" if i % 2 else "point", face="grin", keep=True)
                                 for i, c in enumerate(SHOW)],
  fires={"noob": ["blue", 0.55]}, look="dusk",
  shots=[sh("w0", ["noob", "c1", "c2", "c3", "c4"], "wide", az=0, world_az=True, height="chest")],
  life=[0, 0])

for t, f1, ps in (("\"Go on.", "smug", "hips"), ("Throw it.", "grin", "point"),
                  ("I'll eat it, like all the others.\"", "evil", "both_arms_up")):
    B(t, "town_square", {"rex": [0, -7, 0]},
      [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False},
       pose("rex", "w0", ps, face=f1, keep=(ps == "point"))],
      fires={"rex": ["inferno", 1.0]}, look="dusk",
      shots=[sh("w0", "rex", "wide",
                az={"hips": -15, "point": 10, "both_arms_up": 0}[ps], height="ground")],
      life=[0, 0], not_shown={"eat": "Rex says it"})

t = "So I threw it."
B(t, "town_square", {"noob": [4, 1, 153], "rex": [0, -7, 0]},
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False},
   pose("noob", w(t, "threw"), "hold_forward", face="angry"), fire("noob", w(t, "threw") + "+0.1", "off", sfx=False)],
  fires={"noob": ["blue", 0.55], "rex": ["inferno", 1.0]}, look="dusk",
  props=[P("fireball_blue", 3.4, 0, 4.0, name="throw blue", show=w(t, "threw") + "+0.1",
           path=[[w(t, "threw") + "+0.1", 3.4, 0, 0, 4.0, 0, 1.0], [w(t, "threw") + "+0.9", 0, -6.2, 0, 9.5, 0, 1.0]])],
  sfx=[["whoosh", w(t, "threw"), 0.6]],
  shots=[sh("w0", "noob", "medium", az=-45, height="chest")],
  life=[0, 0])

t = "And Rex ate it."
B(t, "town_square", {"rex": [0, -7, 0]},
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False},
   face("rex", "w0", "scream"), face("rex", w(t, "ate") + "+0.25", "smug")],
  fires={"rex": ["inferno", 1.0]}, look="dusk",
  props=[P("fireball_blue", 0, 3, 9.0, name="blue eaten", hide=w(t, "ate") + "+0.25",
           path=[["w0", 0, 3, 0, 9.0, 0, 1.0], [w(t, "ate") + "+0.25", 0, -6.4, 0, 10.6, 0, 0.5]])],
  sfx=[["ui_pop", w(t, "ate") + "+0.25", 0.7]],
  shots=[sh("w0", "rex", "wide", az=0, height="ground")],
  life=[0, 0], not_shown={"ate": "the blue fireball flies into his mouth"})

t = "For one second, nothing happened."
B(t, "town_square", dict(SHOW, rex=[0, -7, 0]),
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False}, face("rex", "w0", "smug")]
  + [face(c, "w0", "worried") for c in SHOW],
  fires={"rex": ["inferno", 1.0]}, look="dusk",
  props=[P("fire_ring_close", 0, -2, name="ring fire")],
  shots=[sh("w0", ["rex", "c3", "c4"], "wide", az=0, world_az=True, height="high")],
  life=[0, 0])

t = "Then his fire..."
B(t, "town_square", {"rex": [0, -7, 0]},
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False}, face("rex", w(t, "fire"), "worried")],
  fires={"rex": ["inferno", 1.0]}, look="dusk",
  shots=[sh("w0", "rex", "wide", az=-10, height="ground")],
  life=[0, 0])

t = "turned blue."
B(t, "town_square", {"rex": [0, -7, 0]},
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False},
   fire("rex", "w0", "inferno_blue", 1.1), face("rex", "w1", "shock")],
  fires={"rex": ["inferno", 1.0]}, look="dusk",
  shots=[sh("w0", "rex", "wide", az=0, height="ground", punch=True)],
  life=[0, 0])

t = "He screamed."
B(t, "town_square", {"rex": [0, -7, 0]},
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False},
   pose("rex", "w0", "hands_on_head", face="scream")],
  fires={"rex": ["inferno_blue", 1.1]}, look="dusk",
  shots=[sh("w0", "rex", "wide", az=15, height="ground", punch=True)],
  life=[0, 0])

t = "The blue ran down his arms and burned his Inferno away."
B(t, "town_square", {"rex": [0, -7, 0]},
  [{"who": "rex", "do": "grow", "to": 2.1, "dur": 0.0, "at": 0.0, "sfx": False},
   {"who": "rex", "do": "grow", "to": 1.0, "dur": 0.8, "at": w(t, "burned")},
   pose("rex", "w0", "both_arms_up", face="pain"), fire("rex", w(t, "away"), "off"),
   pose("rex", w(t, "away"), "hands_on_face", face="sob")],
  fires={"rex": ["inferno_blue", 1.1]}, look="dusk",
  shots=[sh("w0", "rex", "medium", az=0, height="ground"),
         sh(w(t, "away"), "rex", "medium", az=-20, height="chest")],
  life=[0, 0], not_shown={"ran": "the blue fire spreads down his arms"})

t = "The ring of fire went out like a birthday candle."
B(t, "town_square", dict(SHOW, noob=[0, 2, 0]),
  [face(c, w(t, "out"), "shock") for c in SHOW] + [face("noob", w(t, "out"), "joy")],
  look="dusk",
  props=[P("fire_ring_blue", 0, -2, name="ring fire",
           path=[["w0", 0, -2, 0, 0, 0, 1.0], [w(t, "went"), 0, -2, 0, 0, 0, 1.0],
                 [w(t, "out") + "+0.3", 0, -2, 0, 0, 0, 0.01]], hide=w(t, "out") + "+0.35")],
  sfx=[["whoosh", w(t, "out"), 0.5]],
  shots=[sh("w0", ["noob", "c1", "c2", "c3", "c4", "prop:ring fire"], "wide", az=0, world_az=True, height="high")],
  life=[0, 0])

t = "Nobody laughed."
B(t, "town_square", dict(SHOW, noob=[0, 2, 0]),
  [face(c, "w0", "shock") for c in SHOW],
  look="dusk",
  shots=[sh("w0", ["c3", "c4", "c1"], "medium", az=0, world_az=True, height="chest")],
  life=[0, 0], not_shown={"laughed": "nobody laughed: shocked faces"})

# ------------------------------------------------------------------ 8. Starfire
t = "Then Grandma opened her hand."
B(t, "town_square", {"grandma": [0, 1.5, 0], "noob": [-3.5, 0, -50]},
  [pose("grandma", w(t, "opened"), "hold_forward", face="happy", keep=True),
   fire("grandma", w(t, "hand"), "blue", 0.6), face("noob", w(t, "hand"), "shock")],
  look="dusk",
  shots=[sh("w0", ["grandma", "noob"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "hand"), "grandma", "close", az=-25, height="chest")],
  life=[0, 0])

t = "A tiny blue flame."
B(t, "town_square", {"grandma": [0, 1.5, 0]},
  [pose("grandma", "w0", "hold_forward", face="joy", keep=True)],
  fires={"grandma": ["blue", 0.6]}, look="dusk",
  shots=[sh("w0", "grandma", "medium", az=-20, height="chest")],
  life=[0, 0])

t = "\"Higher than Inferno,\" she said."
B(t, "town_square", {"grandma": [0, 1.5, 0]},
  [pose("grandma", "w0", "hold_forward", face="smug", keep=True)],
  fires={"grandma": ["blue", 0.6]}, look="dusk",
  shots=[sh("w0", "grandma", "medium", az=15, height="chest")],
  life=[0, 0])

t = "\"I saw it in my own hand.\""
B(t, "town_square", {"grandma": [2.4, 1.5, 25], "noob": [-2.4, 1.5, -25]},
  [pose("grandma", "w0", "hold_forward", face="teary", keep=True), pose("noob", w(t, "hand"), "hold_forward", face="joy", keep=True),
   fire("noob", "w0", "blue", 0.55, sfx=False)],
  fires={"grandma": ["blue", 0.6]}, look="dusk",
  shots=[sh("w0", ["grandma", "noob"], "medium", az=0, world_az=True, height="chest")],
  life=[0, 0])

t = "\"It's called Starfire.\""
B(t, "town_square", dict(SHOW, grandma=[0, 1.5, 0]),
  [pose("grandma", w(t, "starfire"), "both_arms_up", face="joy"), fire("grandma", w(t, "starfire"), "blue", 1.2)]
  + [face(c, w(t, "starfire"), "shock") for c in SHOW],
  fires={"grandma": ["blue", 0.6]}, look="dusk",
  shots=[sh("w0", "grandma", "close", az=0, height="chest"),
         sh(w(t, "starfire"), ["grandma", "c3", "c4"], "medium", az=0, world_az=True, height="ground", punch=True)],
  life=[0, 0])

t = "Blue is the hottest fire there is."
B(t, "town_square", {"noob": [0, 1.5, 0]},
  [pose("noob", "w0", "hold_forward", face="joy", keep=True), fire("noob", w(t, "hottest"), "blue", 1.0)],
  fires={"noob": ["blue", 0.55]}, look="night",
  shots=[sh("w0", "noob", "close", az=-20, height="chest")],
  life=[0, 0])

t = "It's how the stars burn."
B(t, "town_square", {"noob": [-1.8, 2, -15], "grandma": [1.8, 2, 15]},
  [{"who": c, "do": "look", "nod": -30, "at": "w0"} for c in ("noob", "grandma")],
  fires={"noob": ["blue", 1.0], "grandma": ["blue", 0.6]}, look="night",
  props=[P("sky_lights", 0, -10, 14, name="stars sky")],
  shots=[sh("w0", ["noob", "grandma"], "medium", az=0, height="ground"),
         sh(w(t, "stars"), "prop:stars sky", "wide", az=0, height="ground")],
  life=[0, 0])

t = "Now Rex sweeps the ashes."
B(t, "town_square", {"rex": [-3, 2, -70]},
  [{"who": "rex", "do": "hold", "item": "broom", "at": 0.0}, face("rex", "w0", "sad"),
   {"who": "rex", "do": "walk", "to": [1.0, 2], "at": w(t, "sweeps")}],
  props=[P("ash_pile", 3.0, 2.8, name="ashes")],
  shots=[sh("w0", ["rex", "prop:ashes"], "medium", az=-60, world_az=True, height="chest")],
  life=[2, 1])

t = "And nobody in this town laughs at a small flame anymore."
B(t, "town_square", dict(RING, noob=[-2.3, 2, -10], pip=[2.6, 2, 15]),
  [pose("noob", "w0", "hold_forward", face="joy", keep=True), pose("pip", w(t, "laughs"), "both_arms_up", face="joy")]
  + [face(c, w(t, "small"), "happy") for c in RING_C],
  fires={"noob": ["blue", 0.7], "pip": ["orange", 0.7]},
  props=[PITP],
  shots=[sh("w0", ["noob", "pip"], "medium", az=0, world_az=True, height="chest"),
         sh(w(t, "small"), "noob", "close", az=-35, height="chest")],
  life=[0, 0])

for b in beats:
    if not b.get("sfx"):
        b.pop("sfx", None)
plan = {"cast": CAST, "extras_pool": POOL, "beats": beats}
json.dump(plan, open(OUT, "w"), indent=1)
print(len(beats), "beats")
