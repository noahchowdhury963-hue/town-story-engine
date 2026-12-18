"""Writes bounce/clips/everyone_clone/plan.json (staging for "Everyone Has A CLONE").

Every clone is a second actor with the same character (role "<name>_c"). A clone that obeys copies its person at
the same moment; a clone that "moved first" leads and the real person copies it one second later, behind it.
"""
import json
import re
import sys

OUT = sys.argv[1]
beats = []
LAG = 1.0


def B(text, set_, place, do=(), **kw):
    b = {"text": text, "set": set_, "place": place, "do": list(do)}
    b.update(kw)
    beats.append(b)
    return b


def sh(at, on, size="medium", az=0, height="chest", **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


def spot(x, y):
    return {"x": x, "y": y, "yaw": 0}


def later(at, dt):
    """Shift an 'at' value by dt seconds."""
    if isinstance(at, (int, float)):
        return at + dt
    m = re.match(r"(w\d+)\s*([+-][\d.]+)?$", at)
    off = float(m.group(2)) if m.group(2) else 0.0
    return "%s%+.2f" % (m.group(1), off + dt)


def copy(acts, src, dst, lag=0.0, dx=0.0, dy=0.0):
    """The same actions for `dst`, `lag` seconds later, with walk targets moved by (dx, dy)."""
    out = []
    for d in acts:
        if d.get("who") != src:
            continue
        e = dict(d, who=dst)
        if "at" in e:
            e["at"] = later(e["at"], lag)
        if "until" in e:
            e["until"] = later(e["until"], lag)
        if "to" in e and isinstance(e["to"], list):
            e["to"] = [e["to"][0] + dx, e["to"][1] + dy]
        out.append(e)
    return out


def pair(acts, who, lead_clone=False, lag=LAG, dx=0.0, dy=0.0):
    """acts are written for the leader; returns leader + follower actions."""
    a, b = (who + "_c", who) if lead_clone else (who, who + "_c")
    lead = [dict(d, who=a) for d in acts]
    return lead + copy(lead, a, b, lag if lead_clone else 0.0, dx, dy)


# bedroom wall clock (back wall y -10), 11:59 -> midnight
def bed_clock(minute=354, keys=None):
    cx, cy, cz, R = -2.5, -9.1, 7.6, 1.6
    mk = [[0, cx, cy + 0.25, 90, cz, -minute]] + [[t, cx, cy + 0.25, 90, cz, -a] for t, a in (keys or [])]
    return [{"prop": "clock_face", "name": "clock", "pos": [cx, cy, cz - R], "scale": R},
            {"prop": "clock_hand", "name": "clock_hand", "pos": [cx, cy + 0.25, cz], "scale": 0.85 * R, "path": mk},
            {"prop": "clock_hand", "name": "hour_hand", "pos": [cx, cy + 0.18, cz], "scale": 0.55 * R,
             "path": [[0, cx, cy + 0.18, 90, cz, -(359 if minute > 300 else 0)]]}]


CLOCK_FRAME = [{"name": "wallclock", "pos": [-2.5, -9.1, 6.0], "size": [3.6, 1, 3.6]}]
NIGHT = "night"

# 0 hook: Kai and Lily sprint in with their clones right beside them, every move in perfect sync
h = [{"who": "kai", "do": "run", "to": [0, 3.0], "at": 0}, {"who": "kai", "do": "jump", "at": "w8"},
     {"who": "kai", "do": "face", "face": "joy", "at": "w3"}]
l = [{"who": "lily", "do": "run", "to": [-10, 8.0], "at": 0.1}, {"who": "lily", "do": "wave", "at": "w6"},
     {"who": "lily", "do": "face", "face": "happy", "at": "w3"}]
B("In this town, everyone has a clone that copies every move.", "town_square",
  {"kai": [14, 3.0, 90], "kai_c": [14, -2.2, 90], "lily": [6, 8.0, 90], "lily_c": [6, 13.2, 90]},
  pair(h, "kai", dy=-5.2) + pair(l, "lily", dy=5.2),
  life=[3, 2],
  shots=[sh(0, ["kai", "kai_c"], "medium", az=-10, follow=True), sh("w6", ["lily", "lily_c"], "medium", az=0),
         sh("w8", ["kai", "kai_c"], "wide", height="ground", az=0)])

# 1 if your clone moves first, you become the copy
B("But if your clone ever moves first, you become the copy.", "school_front",
  {"theo": [-2.6, 1.0, 0], "theo_c": [2.6, 1.0, 0]},
  [{"who": "theo_c", "do": "wave", "at": "w5"}, {"who": "theo_c", "do": "face", "face": "evil", "at": "w5"},
   {"who": "theo", "do": "face", "face": "shock", "at": "w6"},
   {"who": "theo", "do": "wave", "at": "w5+1.0"}, {"who": "theo", "do": "face", "face": "terror", "at": "w8"},
   {"who": "theo", "do": "sfx", "name": "ui_glitch", "gain": 0.5, "at": "w8"}],
  life=[2, 1],
  shots=[sh(0, ["theo", "theo_c"], "medium"), sh("w5", "theo_c", "close", az=-10), sh("w8", "theo", "close", az=10)])

# 2 Forever.
B("Forever.", "school_front", {"theo": [-2.6, 1.0, 0], "theo_c": [2.6, 1.0, 0]},
  [{"who": "theo", "do": "face", "face": "cry", "at": 0}, {"who": "theo_c", "do": "face", "face": "smug", "at": 0}],
  life=[0, 0], shots=[sh(0, "theo", "xclose")])

# 3 You can't talk.
B("You can't talk.", "school_front", {"theo": [-2.6, 1.0, 0], "theo_c": [2.6, 1.0, 0]},
  [{"who": "theo", "do": "pose", "pose": "hands_on_face", "face": "worried", "at": "w1"},
   {"who": "theo_c", "do": "face", "face": "smug", "at": 0}],
  life=[0, 0], not_shown={"talk": "his hands over his mouth, silent"},
  shots=[sh(0, "theo", "close", az=15)])

# 4 You can't eat.
B("You can't eat.", "school_front", {"theo": [-2.6, 1.0, 0], "theo_c": [2.6, 1.0, 0]},
  [{"who": "theo", "do": "hold", "item": "pizza_slice", "at": 0}, {"who": "theo", "do": "face", "face": "sad", "at": "w1"}],
  life=[0, 0], not_shown={"eat": "he holds the pizza and can't bite it"},
  shots=[sh(0, "theo", "medium", az=10)])

# 5 you just follow it around and do whatever it does
f = [{"who": "theo_c", "do": "walk", "to": [-6, 2.5], "at": 0}, {"who": "theo_c", "do": "hop", "at": "w8"},
     {"who": "theo_c", "do": "face", "face": "smug", "at": 0}]
B("You just follow it around and do whatever it does.", "school_front",
  {"theo": [6.2, 1.0, 90], "theo_c": [1.8, 1.0, 90]},
  f + copy(f, "theo_c", "theo", LAG, dx=4.4) + [{"who": "theo", "do": "face", "face": "sad", "at": "w1"}],
  life=[2, 1],
  shots=[sh(0, "theo_c", "medium", az=-40, follow=True), sh("w5", ["theo", "theo_c"], "wide", az=-50)])

# 6 Grandpa Gary sneezes, his clone sneezes (same instant)
s = [{"who": "gary", "do": "pose", "pose": "cover", "face": "scream", "at": "w3"}, {"who": "gary", "do": "hop", "at": "w3"},
     {"who": "gary", "do": "face", "face": "dizzy", "at": "w7"}]
B("When Grandpa Gary sneezes, his clone sneezes.", "park",
  {"gary": [-2.6, 1.0, 10], "gary_c": [2.6, 1.0, -10]},
  pair(s, "gary") + [{"who": "gary", "do": "sfx", "name": "whoosh", "gain": 0.5, "at": "w3"}],
  life=[2, 1], not_shown={"sneezes": "both jerk forward and cover their faces at the same moment"},
  shots=[sh(0, "gary", "close", az=10), sh("w3", ["gary", "gary_c"], "medium"), sh("w6", "gary_c", "close", az=-10)])

# 7 Kai's clone moved first at lunch; real Kai had to copy it
k = [{"who": "kai_c", "do": "walk", "to": [-5, 1.0], "at": "w2"}, {"who": "kai_c", "do": "face", "face": "evil", "at": "w3"}]
B("When Kai's clone moved first at lunch, real Kai had to copy it.", "cafeteria",
  {"kai": [6.4, 1.0, 90], "kai_c": [2.0, 1.0, 90]},
  k + copy(k, "kai_c", "kai", LAG, dx=4.4) + [{"who": "kai", "do": "face", "face": "terror", "at": "w7"}],
  life=[2, 1],
  shots=[sh(0, ["kai", "kai_c"], "wide", az=-50), sh("w3", "kai_c", "medium", az=-40, follow=True),
         sh("w7", "kai", "medium", az=-40, follow=True)])

# 8 now he only eats pizza crusts
e = [{"who": "kai_c", "do": "eat", "item": "pizza_slice", "at": 0, "until": "w5+0.6"}]
B("Now he only eats pizza crusts.", "cafeteria",
  {"kai": [2.6, 1.0, -10], "kai_c": [-2.6, 1.0, 10]},
  e + copy(e, "kai_c", "kai", 0.6) + [{"who": "kai", "do": "face", "face": "sad", "at": "w2"},
                                     {"who": "kai_c", "do": "face", "face": "smug", "at": "w2"}],
  life=[0, 0], not_shown={"crusts": "he copies his clone eating pizza"},
  shots=[sh(0, ["kai", "kai_c"], "medium"), sh("w3", "kai", "close", az=10)])

# 9 clones always stay three steps away
w = [{"who": "zoe", "do": "walk", "to": [-4, 2.0], "at": 0}]
B("Clones always stay three steps away.", "school_front",
  {"zoe": [6, 2.0, 90], "zoe_c": [10.4, 2.0, 90], "ben": [-8, -3.0, -90], "ben_c": [-12.4, -3.0, -90]},
  pair(w, "zoe", dx=4.4) + pair([{"who": "ben", "do": "walk", "to": [2, -3.0], "at": 0.1}], "ben", dx=-4.4),
  life=[0, 1], not_shown={"steps": "the gap between each kid and the clone walking behind", "three": "the gap"},
  shots=[sh(0, spot(0, 1.2), "wide", height="high"), sh("w3", ["zoe", "zoe_c"], "wide", az=-55)])

# 10 touch your own clone and it goes poof
B("Because if you ever touch your own clone, it goes poof.", "school_front",
  {"dex": [-2.05, 1.0, -25], "dex_c": [2.05, 1.0, 25]},
  [{"who": "dex", "do": "pose", "pose": "point", "at": "w5"},
   {"who": "dex_c", "do": "face", "face": "shock", "at": "w5"},
   {"who": "dex_c", "do": "vanish", "at": "w9"}, {"who": "dex", "do": "face", "face": "shock", "at": "w9+0.2"}],
  life=[1, 0],
  shots=[sh(0, ["dex", "dex_c"], "medium", az=0, world_az=True), sh("w5", ["dex", "dex_c"], "close", az=0, world_az=True),
         sh("w9", "dex", "medium", az=30)])

# 11 I'm Noob, and my clone is slow
n = [{"who": "noob", "do": "wave", "at": "w1"}]
B("I'm Noob, and my clone is slow.", "school_front",
  {"noob": [-2.6, 1.0, 0], "noob_c": [2.6, 1.0, 0]},
  pair(n, "noob") + [{"who": "noob_c", "do": "wave", "at": "w1+1.0"}][:0] +
  [{"who": "noob", "do": "face", "face": "happy", "at": 0}, {"who": "noob_c", "do": "face", "face": "blank", "at": 0}],
  life=[2, 1],
  shots=[sh(0, "noob", "close", az=10), sh("w3", ["noob", "noob_c"], "medium")])
beats[-1]["do"] = [{"who": "noob", "do": "wave", "at": "w1"}, {"who": "noob_c", "do": "wave", "at": "w1+1.0"},
                   {"who": "noob", "do": "face", "face": "happy", "at": 0},
                   {"who": "noob_c", "do": "face", "face": "blank", "at": 0}]

# 12 I jump, it jumps one second later
B("I jump, it jumps one second later.", "school_front",
  {"noob": [-2.6, 1.0, 0], "noob_c": [2.6, 1.0, 0]},
  [{"who": "noob", "do": "jump", "at": "w1-0.2"}, {"who": "noob_c", "do": "jump", "at": "w1+0.8"},
   {"who": "noob", "do": "face", "face": "joy", "at": 0}, {"who": "noob_c", "do": "face", "face": "blank", "at": 0}],
  life=[1, 1],
  shots=[sh(0, ["noob", "noob_c"], "wide", height="ground")])

# 13 Pip thinks it's funny
p = [{"who": "pip", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w4"}]
B("My best friend Pip thinks it's funny.", "school_front",
  {"pip": [-2.6, 1.0, 10], "pip_c": [2.6, 1.0, -10], "noob": [-6.5, 1.5, 30]},
  pair(p, "pip") + [{"who": "noob", "do": "face", "face": "happy", "at": "w4"}],
  life=[1, 1],
  shots=[sh(0, ["pip", "noob"], "medium"), sh("w4", ["pip", "pip_c"], "medium", az=10)])

# 14 Mom doesn't.
B("Mom doesn't.", "driveway", {"mom": [-2.6, 1.0, 0], "mom_c": [2.6, 1.0, 0]},
  pair([{"who": "mom", "do": "pose", "pose": "arms_crossed", "face": "angry", "at": 0}], "mom"),
  life=[0, 0], shots=[sh(0, ["mom", "mom_c"], "medium")])

# 15 "If you look a clone in the eyes," she said, "it has to copy you.
B("\"If you look a clone in the eyes,\" she said, \"it has to copy you.", "driveway",
  {"mom": [-2.6, 1.0, 20], "mom_c": [2.6, 1.0, 20], "noob": [-6.5, 3.0, -40]},
  pair([{"who": "mom", "do": "point", "xy": [-6.5, 3.0], "at": "w2"}], "mom") +
  [{"who": "mom", "do": "face", "face": "talk", "at": "w4"}, {"who": "noob", "do": "face", "face": "worried", "at": "w5"},
   {"who": "noob", "do": "nod", "at": "w11"}],
  life=[0, 0], not_shown={"eyes": "she points at Noob while she says it"},
  shots=[sh(0, "mom", "close", az=10), sh("w5", "noob", "close", az=-10), sh("w8", ["mom", "mom_c"], "medium")])

# 16 No matter what.
B("No matter what.\"", "driveway", {"mom": [-2.6, 1.0, 20], "mom_c": [2.6, 1.0, 20]},
  pair([{"who": "mom", "do": "nod", "at": "w1"}, {"who": "mom", "do": "face", "face": "sus", "at": 0}], "mom"),
  life=[0, 0], shots=[sh(0, "mom", "xclose")])

# 17 One morning, I brushed my teeth.
BED = {"noob": [-2.6, -3.0, 0], "noob_c": [2.6, -3.0, 0]}
B("One morning, I brushed my teeth.", "bedroom", dict(BED),
  [{"who": "noob", "do": "hold", "item": "toothbrush", "at": 0}, {"who": "noob", "do": "loop", "at": "w2"},
   {"who": "noob_c", "do": "hold", "item": "toothbrush", "at": 0}, {"who": "noob_c", "do": "loop", "at": "w2", "until": "w3+0.3"},
   {"who": "noob", "do": "face", "face": "happy", "at": 0}],
  life=[0, 0], not_shown={"teeth": "brushing with the toothbrush"},
  shots=[sh(0, ["noob", "noob_c"], "medium"), sh("w3", "noob", "close", az=10)])

# 18 My clone didn't.
B("My clone didn't.", "bedroom", dict(BED),
  [{"who": "noob", "do": "hold", "item": "toothbrush", "at": 0}, {"who": "noob", "do": "loop", "at": 0, "until": "w2+0.5"},
   {"who": "noob_c", "do": "face", "face": "blank", "at": 0}],
  life=[0, 0], shots=[sh(0, ["noob", "noob_c"], "medium", az=-10)])

# 19 It just smiled at me.
B("It just smiled at me.", "bedroom", dict(BED),
  [{"who": "noob", "do": "hold", "item": "toothbrush", "at": 0},
   {"who": "noob_c", "do": "turn", "yaw": 45, "at": "w1"}, {"who": "noob_c", "do": "face", "face": "evil", "at": "w2"},
   {"who": "noob", "do": "face", "face": "shock", "at": "w3+0.2"}],
  sfx=[["ui_glitch", "w2", 0.4]], life=[0, 0],
  shots=[sh(0, "noob_c", "close", az=-10), sh("w4", "noob", "close", az=10)])

# 20 At lunch, Pip didn't laugh at my jokes.  (Pip stands behind his clone)
CAF = {"pip_c": [-0.5, 1.5, 0], "pip": [2.2, -1.6, 0], "noob": [-5.5, 2.0, 40]}
B("At lunch, Pip didn't laugh at my jokes.", "cafeteria", dict(CAF),
  [{"who": "noob", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w1"},
   {"who": "pip", "do": "face", "face": "blank", "at": 0}, {"who": "pip_c", "do": "face", "face": "blank", "at": 0}],
  life=[1, 1], not_shown={"jokes": "Noob clowning around", "laugh": "Pip doesn't react"},
  shots=[sh(0, "noob", "medium", az=-20), sh("w4", "pip", "close", az=10)])

# 21 He didn't eat.
B("He didn't eat.", "cafeteria", dict(CAF),
  [{"who": "pip", "do": "hold", "item": "pizza_slice", "at": 0}, {"who": "pip", "do": "face", "face": "blank", "at": 0}],
  life=[0, 0], not_shown={"eat": "he just holds his pizza"},
  shots=[sh(0, "pip", "close", az=10)])

# 22 He just copied the Pip standing in front of him.
c = [{"who": "pip_c", "do": "pose", "pose": "hands_on_head", "at": "w1"}, {"who": "pip_c", "do": "pose", "pose": "point", "at": "w5"}]
B("He just copied the Pip standing in front of him.", "cafeteria", dict(CAF),
  c + copy(c, "pip_c", "pip", LAG) + [{"who": "pip_c", "do": "face", "face": "smug", "at": 0},
                                     {"who": "pip", "do": "face", "face": "sad", "at": "w3"}],
  life=[0, 0],
  shots=[sh(0, ["pip", "pip_c"], "medium", az=-25), sh("w5", ["pip", "pip_c"], "medium", az=-30)])

# 23 His clone had moved first.
B("His clone had moved first.", "cafeteria", dict(CAF),
  [{"who": "pip_c", "do": "face", "face": "evil", "at": 0}, {"who": "noob", "do": "face", "face": "shock", "at": "w3"}],
  life=[0, 0], shots=[sh(0, "pip_c", "close"), sh("w3", "noob", "close", az=-20)])

# 24 In the town square, the mayor waved at the crowd.  (the mayor out front is his clone)
SQ = {"mayor_c": [-1.0, -8.0, 0], "mayor": [2.2, -11.0, 0]}
B("In the town square, the mayor waved at the crowd.", "town_square",
  dict(SQ, lily=[-9, 3.0, 30], zoe=[9, 3.0, -30]),
  [{"who": "mayor_c", "do": "wave", "at": "w6"}, {"who": "mayor_c", "do": "face", "face": "joy", "at": "w5"},
   {"who": "lily", "do": "wave", "at": "w7+0.3"}, {"who": "zoe", "do": "wave", "at": "w7+0.4"}],
  followers=[{"leader": "lily", "n": 4, "cols": 2, "gap": 3.8, "back": 3.0, "row": 3.8},
             {"leader": "zoe", "n": 4, "cols": 2, "gap": 3.8, "back": 3.0, "row": 3.8}],
  life=[1, 0],
  shots=[sh(0, spot(0, -6), "wide", height="chest"), sh("w5", "mayor_c", "medium", az=10)])

# 25 A second later, the real mayor waved behind him.
B("A second later, the real mayor waved behind him.", "town_square", dict(SQ),
  [{"who": "mayor_c", "do": "wave", "at": "w0"}, {"who": "mayor", "do": "wave", "at": "w0+1.0"},
   {"who": "mayor", "do": "face", "face": "sad", "at": "w3"}, {"who": "mayor_c", "do": "face", "face": "smug", "at": 0}],
  life=[1, 2],
  shots=[sh(0, ["mayor", "mayor_c"], "medium"), sh("w5", "mayor", "close", az=15)])

# 26 Then the lunch lady.
B("Then the lunch lady.", "cafeteria", {"lunch_c": [-1.0, 1.5, 0], "lunch": [2.0, -1.5, 0]},
  [{"who": "lunch_c", "do": "pose", "pose": "hips", "face": "smug", "at": 0},
   {"who": "lunch", "do": "pose", "pose": "hips", "face": "sad", "at": 0.6}],
  life=[0, 0], shots=[sh(0, ["lunch", "lunch_c"], "medium")])

# 27 Then the doctor.
B("Then the doctor.", "doctor_office", {"doc_c": [-1.0, 1.5, 0], "doctor": [2.0, -1.5, 0]},
  [{"who": "doc_c", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": 0},
   {"who": "doctor", "do": "pose", "pose": "arms_crossed", "face": "sad", "at": 0.6}],
  life=[0, 0], shots=[sh(0, ["doctor", "doc_c"], "medium")])

# 28 Every day, more real people were copying.  (clones lead, the real ones follow a second behind)
m = []
for who, y, x0, x1 in (("kai", 1.0, 14, -2), ("lily", 4.5, -16, 2), ("theo", -2.5, 18, 6)):
    lead = [{"who": who + "_c", "do": "walk", "to": [x1, y], "at": 0.1}]
    m += lead + copy(lead, who + "_c", who, LAG, dx=3.6 if x1 < x0 else -3.6)
B("Every day, more real people were copying.", "town_square",
  {"kai_c": [14, 1.0, 90], "kai": [17.6, 1.0, 90], "lily_c": [-16, 4.5, -90], "lily": [-19.6, 4.5, -90],
   "theo_c": [18, -2.5, 90], "theo": [21.6, -2.5, 90]},
  m + [{"who": "kai", "do": "face", "face": "sad", "at": 0}, {"who": "lily", "do": "face", "face": "sad", "at": 0}],
  life=[0, 1],
  shots=[sh(0, spot(2, 1), "wide", height="high"), sh("w3", spot(0, 1), "wide", height="chest")])

# 29 And every time, my clone was standing nearby.
B("And every time, my clone was standing nearby.", "town_square",
  {"noob_c": [7.5, 3.0, 30], "kai_c": [-2, 1.0, 90], "kai": [1.6, 1.0, 90]},
  [{"who": "kai_c", "do": "walk", "to": [-8, 1.0], "at": 0}, {"who": "kai", "do": "walk", "to": [-4.4, 1.0], "at": LAG},
   {"who": "noob_c", "do": "face", "face": "smug", "at": "w4"}],
  life=[1, 1],
  shots=[sh(0, "kai", "medium", az=-40), sh("w4", "noob_c", "medium", az=10)])

# 30 Smiling.
B("Smiling.", "town_square", {"noob_c": [7.5, 3.0, 30]},
  [{"who": "noob_c", "do": "face", "face": "evil", "at": 0}], life=[0, 1], sfx=[["ui_glitch", 0.1, 0.4]],
  shots=[sh(0, "noob_c", "xclose")])

# 31 Then I came home, and Mom was setting the table.  (the clone mom in front, the real mom behind her)
DINE = {"mom_c": [-2.0, -0.6, 0], "mom": [2.2, -2.6, 0]}
B("Then I came home, and Mom was setting the table.", "dining_room",
  dict(DINE, noob=[13, 2.0, 90]),
  [{"who": "noob", "do": "walk", "to": [7, 2.0], "at": 0}, {"who": "noob", "do": "face", "face": "happy", "at": "w2"},
   {"who": "mom_c", "do": "hold", "item": "plate", "at": 0}, {"who": "mom", "do": "hold", "item": "plate", "at": 0}],
  props=[{"prop": "plate", "on": "dining_table", "x": -6}, {"prop": "plate", "on": "dining_table", "x": 6}],
  look=NIGHT, life=[0, 0],
  shots=[sh(0, "noob", "medium", az=-20, follow=True), sh("w5", "mom_c", "medium")])

# 32 She put down a plate.
B("She put down a plate.", "dining_room", dict(DINE),
  [{"who": "mom_c", "do": "hold", "item": "plate", "at": 0, "until": "w2+0.3"},
   {"who": "mom", "do": "hold", "item": "plate", "at": 0}, {"who": "mom_c", "do": "face", "face": "smug", "at": 0}],
  props=[{"prop": "plate", "on": "dining_table", "x": -2}], look=NIGHT, life=[0, 0],
  shots=[sh(0, ["mom_c", "prop:plate"], "medium")])

# 33 Behind her, another Mom put down a plate one second later.
B("Behind her, another Mom put down a plate one second later.", "dining_room", dict(DINE),
  [{"who": "mom", "do": "hold", "item": "plate", "at": 0, "until": "w6+0.3"},
   {"who": "mom", "do": "face", "face": "sad", "at": "w2"}, {"who": "mom_c", "do": "face", "face": "smug", "at": 0}],
  props=[{"prop": "plate", "on": "dining_table", "x": -2}, {"prop": "plate", "on": "dining_table", "x": 2}],
  look=NIGHT, life=[0, 0],
  shots=[sh(0, ["mom", "mom_c"], "medium", az=15), sh("w5", "mom", "close", az=20)])

# 34 The real one.
B("The real one.", "dining_room", dict(DINE),
  [{"who": "mom", "do": "face", "face": "teary", "at": 0}], look=NIGHT, life=[0, 0],
  shots=[sh(0, "mom", "xclose", az=15)])

# 35 My mom had become the copy.
B("My mom had become the copy.", "dining_room", dict(DINE, noob=[7, 2.0, 60]),
  [{"who": "noob", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w1"}], look=NIGHT, life=[0, 0],
  shots=[sh(0, "noob", "close", az=-15), sh("w4", ["mom", "mom_c"], "medium")])

# 36 She looked at me, and she couldn't say a word.
B("She looked at me, and she couldn't say a word.", "dining_room", dict(DINE, noob=[7, 2.0, 60]),
  [{"who": "mom", "do": "look", "turn": -35, "at": "w1"}, {"who": "mom", "do": "face", "face": "sob", "at": "w5"},
   {"who": "noob", "do": "face", "face": "teary", "at": "w5"}],
  look=NIGHT, life=[0, 0], not_shown={"say": "she stays silent, crying"},
  shots=[sh(0, "mom", "close", az=20), sh("w6", "noob", "close", az=-15)])

# 37 That's when I realized.
B("That's when I realized.", "dining_room", {"noob": [7, 2.0, 30]},
  [{"who": "noob", "do": "face", "face": "shock", "at": "w2"}], look=NIGHT, life=[0, 0],
  sfx=[["whoosh", "w2", 0.5]], shots=[sh(0, "noob", "xclose")])

# 38 My clone was never slow.  (it zips across the square, fast)
B("My clone was never slow.", "town_square", {"noob_c": [12, 2.0, 90]},
  [{"who": "noob_c", "do": "run", "to": [-4, 2.0], "at": 0}, {"who": "noob_c", "do": "face", "face": "evil", "at": 0},
   {"who": "noob_c", "do": "jump", "at": "w3+0.2"}],
  life=[1, 1], shots=[sh(0, "noob_c", "medium", az=-30, follow=True)])

# 39 It was practicing.
B("It was practicing.", "park", {"noob_c": [0, 1.0, 0]},
  [{"who": "noob_c", "do": "hop", "at": 0.05}, {"who": "noob_c", "do": "pose", "pose": "flex_r", "at": "w1"},
   {"who": "noob_c", "do": "hop", "at": "w2"}, {"who": "noob_c", "do": "face", "face": "smug", "at": 0}],
  life=[0, 0], not_shown={"practicing": "hopping and posing on its own, no Noob in sight"},
  shots=[sh(0, "noob_c", "medium", az=15)])

# 40 It was teaching every clone in town how to move first.
B("It was teaching every clone in town how to move first.", "town_square",
  {"noob_c": [0, -4, 0]},
  [{"who": "noob_c", "do": "pose", "pose": "point", "at": "w1"}, {"who": "noob_c", "do": "face", "face": "evil", "at": "w1"},
   {"who": "noob_c", "do": "walk", "to": [0, 2.5], "at": 0}],
  followers=[{"leader": "noob_c", "n": 10, "cols": 5, "gap": 4.2, "back": 3.8, "row": 4.4, "gait": "walk",
              "avatars": ["kai", "lily", "theo", "zoe", "dex", "mayor", "lunchlady", "doctor", "mom", "gary"]}],
  life=[0, 0], not_shown={"teaching": "a crowd of clones follows its every move"},
  shots=[sh(0, "noob_c", "medium", az=10), sh("w4", spot(0, -6), "wide", height="high")])

# 41 And tonight, at midnight, it was my turn.  (bedroom at night, clock at 11:59)
B("And tonight, at midnight, it was my turn.", "bedroom",
  {"noob": [-4.0, -1.0, -60], "noob_c": [2.0, -4.0, 0]},
  [{"who": "noob", "do": "face", "face": "terror", "at": "w4"}, {"who": "noob_c", "do": "face", "face": "evil", "at": "w5"}],
  props=bed_clock(), frames=CLOCK_FRAME, look=NIGHT, life=[0, 0],
  shots=[sh(0, "prop:wallclock", "medium"), sh("w3", "noob_c", "close", az=-10), sh("w6", "noob", "close", az=20)])

# 42 I sat on my bed and watched the clock.
B("I sat on my bed and watched the clock.", "bedroom",
  {"noob": [-4.2, -1.0, -60], "noob_c": [-1.5, -3.0, 50]},
  [{"who": "noob", "do": "sit", "on": "bed", "at": "w1"}, {"who": "noob", "do": "look", "turn": 30, "at": "w5"},
   {"who": "noob", "do": "face", "face": "worried", "at": "w1"}],
  props=bed_clock(), frames=CLOCK_FRAME, look=NIGHT, life=[0, 0],
  shots=[sh(0, "noob", "medium", az=30), sh("w6", "prop:wallclock", "medium")])

SITB = {"noob": [-5.9, -3.0, -90], "noob_c": [-1.5, -3.0, 50]}
SIT = [{"who": "noob", "do": "sit", "on": "bed", "at": 0}]

# 43 Eleven fifty-nine.
B("Eleven fifty-nine.", "bedroom", dict(SITB), SIT,
  props=bed_clock(), frames=CLOCK_FRAME, look=NIGHT, life=[0, 0], sfx=[["wood_knock", "w1", 0.3]],
  shots=[sh(0, "prop:wallclock", "close")])

# 44 My clone stood three steps away.
B("My clone stood three steps away.", "bedroom", dict(SITB),
  SIT + [{"who": "noob_c", "do": "face", "face": "evil", "at": 0}, {"who": "noob", "do": "face", "face": "terror", "at": "w2"}],
  props=bed_clock(), look=NIGHT, life=[0, 0], not_shown={"steps": "the gap between them", "three": "the gap"},
  shots=[sh(0, "noob_c", "medium", az=-20), sh("w3", "noob", "close", az=40)])

# 45 Its foot started to lift.
B("Its foot started to lift.", "bedroom", dict(SITB),
  SIT + [{"who": "noob_c", "do": "walk", "to": [-1.9, -3.0], "at": "w2"}, {"who": "noob_c", "do": "face", "face": "evil", "at": 0}],
  props=bed_clock(), look=NIGHT, life=[0, 0], not_shown={"foot": "it starts to step toward him"},
  shots=[sh(0, "noob_c", "medium", az=25, world_az=True)])

# 46 Then I remembered what Mom said.
B("Then I remembered what Mom said.", "bedroom", dict(SITB, noob_c=[-1.9, -3.0, 90]),
  SIT + [{"who": "noob", "do": "face", "face": "worried", "at": 0}, {"who": "noob", "do": "pose", "pose": "think", "at": "w2"}],
  props=bed_clock(), look=NIGHT, life=[0, 0], not_shown={"mom": "Noob remembering (she isn't here)"},
  shots=[sh(0, "noob", "close", az=30)])

# 47-57 the stare-down: Noob stands, stares, and walks it into a hug
ST = {"noob": [-4.9, -3.0, -50], "noob_c": [0.6, -3.0, 50]}
B("I looked it right in the eyes.", "bedroom", dict(ST),
  [{"who": "noob", "do": "face", "face": "angry", "at": "w1"}, {"who": "noob_c", "do": "face", "face": "evil", "at": 0}],
  props=bed_clock(), look=NIGHT, life=[0, 0], sfx=[["whoosh", "w1", 0.4]],
  not_shown={"eyes": "an extreme close-up on Noob's stare"},
  shots=[sh(0, "noob", "xclose", az=30), sh("w4", "noob_c", "xclose", az=-30)])

B("It froze.", "bedroom", dict(ST),
  [{"who": "noob_c", "do": "face", "face": "shock", "at": 0}], props=bed_clock(), look=NIGHT, life=[0, 0],
  sfx=[["ui_glitch", 0.1, 0.5]], shots=[sh(0, "noob_c", "close", az=-30)])

B("It had to copy me.", "bedroom", dict(ST),
  [{"who": "noob", "do": "pose", "pose": "arms_crossed", "face": "angry", "at": "w1", "keep": True},
   {"who": "noob_c", "do": "pose", "pose": "arms_crossed", "face": "worried", "at": "w1+0.3", "keep": True}],
  props=bed_clock(), look=NIGHT, life=[0, 0], shots=[sh(0, ["noob", "noob_c"], "medium", az=0, world_az=True)])

B("I took a step.", "bedroom", dict(ST),
  [{"who": "noob", "do": "walk", "to": [-4.6, -3.0], "at": "w1"}, {"who": "noob", "do": "face", "face": "angry", "at": 0}],
  props=bed_clock(), look=NIGHT, life=[0, 0], shots=[sh(0, "noob", "medium", az=-25, world_az=True)])

B("It took a step.", "bedroom", dict(ST, noob=[-4.6, -3.0, -50]),
  [{"who": "noob_c", "do": "walk", "to": [0.3, -3.0], "at": "w1"}, {"who": "noob_c", "do": "face", "face": "worried", "at": 0}],
  props=bed_clock(), look=NIGHT, life=[0, 0], shots=[sh(0, "noob_c", "medium", az=25, world_az=True)])

B("Two steps.", "bedroom", {"noob": [-4.6, -3.0, -50], "noob_c": [0.3, -3.0, 50]},
  [{"who": "noob", "do": "walk", "to": [-4.3, -3.0], "at": 0}],
  props=bed_clock(), look=NIGHT, life=[0, 0], not_shown={"steps": "both step closer"},
  shots=[sh(0, "noob", "medium", az=-25, world_az=True)])

B("One step.", "bedroom", {"noob": [-4.3, -3.0, -50], "noob_c": [0.3, -3.0, 50]},
  [{"who": "noob_c", "do": "walk", "to": [0.0, -3.0], "at": 0}],
  props=bed_clock(), look=NIGHT, life=[0, 0], shots=[sh(0, "noob_c", "close", az=25, world_az=True)])

HG = {"noob": [-4.3, -3.0, -50], "noob_c": [0.0, -3.0, 50]}
B("I opened my arms.", "bedroom", dict(HG),
  [{"who": "noob", "do": "pose", "pose": "hold_forward", "at": "w1", "keep": True}, {"who": "noob", "do": "face", "face": "angry", "at": 0}],
  props=bed_clock(), look=NIGHT, life=[0, 0], shots=[sh(0, "noob", "medium", az=0, world_az=True)])

B("It had to open its arms too.", "bedroom", dict(HG),
  [{"who": "noob", "do": "pose", "pose": "hold_forward", "at": 0, "keep": True},
   {"who": "noob_c", "do": "pose", "pose": "hold_forward", "at": "w3", "keep": True},
   {"who": "noob_c", "do": "face", "face": "terror", "at": "w4"}],
  props=bed_clock(), look=NIGHT, life=[0, 0], shots=[sh(0, "noob_c", "medium", az=0, world_az=True)])

HUG = {"noob": [-2.85, -3.0, -90], "noob_c": [-1.45, -3.0, 90]}
B("We hugged.", "bedroom", dict(HUG),
  [{"who": "noob", "do": "hug", "to": "noob_c", "at": 0.05, "until": "w1+0.9"}],
  props=bed_clock(), look=NIGHT, life=[0, 0], shots=[sh(0, ["noob", "noob_c"], "medium", az=0, world_az=True)])

B("Poof.", "bedroom", dict(HUG),
  [{"who": "noob_c", "do": "vanish", "at": 0.05}, {"who": "noob", "do": "face", "face": "shock", "at": 0.2}],
  props=bed_clock(), look=NIGHT, life=[0, 0], shots=[sh(0, spot(-2.4, -3.0), "medium")])

# 58 The clock struck midnight.
B("The clock struck midnight.", "bedroom", {"noob": [-2.85, -3.0, -60]},
  [{"who": "noob", "do": "face", "face": "shock", "at": 0}],
  props=bed_clock(359, keys=[["w2", 360]]), frames=CLOCK_FRAME, look=NIGHT, life=[0, 0],
  sfx=[["ding", "w2", 0.8]], not_shown={"struck": "the hand hits twelve and the bell rings (sound)"},
  shots=[sh(0, "prop:wallclock", "close")])

# 59 all over town every fake clone went poof; every real person took one step forward
POOF = {"mayor_c": [-1.0, -8.0, 0], "mayor": [2.2, -11.0, 0], "kai_c": [-7, 1.0, 0], "kai": [-7, -2.4, 0],
        "lily_c": [6.5, 1.5, 0], "lily": [6.5, -1.9, 0], "theo_c": [0.5, 3.5, 0], "theo": [0.5, 0.1, 0]}
po = []
for i, who in enumerate(("kai", "lily", "theo", "mayor")):
    x, y = POOF[who][:2]
    po += [{"who": who + "_c", "do": "vanish", "at": "w6+%.2f" % (0.15 * i)},
           {"who": who, "do": "walk", "to": [x, y + 1.6], "at": "w15+%.2f" % (0.1 * i)},
           {"who": who, "do": "face", "face": "joy", "at": "w15+0.4"}]
B("And all over town, every fake clone went poof, and every real person took one step forward.", "town_square",
  dict(POOF), po, life=[0, 0],
  not_shown={"town": "the town square", "person": "the real people behind each clone"},
  shots=[sh(0, spot(0, -2), "wide", height="high"), sh("w6", spot(0, -2), "wide", height="chest"),
         sh("w13", "kai", "medium", az=10), sh("w17", "mayor", "medium", az=30)])

# 60 Mom hugged me so hard I couldn't breathe.
B("Mom hugged me so hard I couldn't breathe.", "bedroom", {"noob": [-1.0, -2.0, 0], "mom": [1.4, -2.0, 0]},
  [{"who": "mom", "do": "hug", "to": "noob", "at": "w1", "until": "w7"}, {"who": "mom", "do": "face", "face": "sob", "at": "w1"},
   {"who": "noob", "do": "face", "face": "dizzy", "at": "w5"}],
  look=NIGHT, life=[0, 0], not_shown={"breathe": "squeezed, dizzy face"},
  shots=[sh(0, ["noob", "mom"], "medium"), sh("w5", "noob", "close", az=10)])

# 61 Pip ate four slices of pizza.
B("Pip ate four slices of pizza.", "cafeteria", {"pip": [0, 1.0, 0], "noob": [-4, 1.5, 30]},
  [{"who": "pip", "do": "eat", "item": "pizza_slice", "at": "w1", "until": "w5+1"},
   {"who": "pip", "do": "face", "face": "joy", "at": 0}, {"who": "noob", "do": "face", "face": "happy", "at": "w3"}],
  props=[{"prop": "pizza_box", "name": "slices", "pos": [2.2, 2.0, 0], "yaw": 0}],
  life=[1, 1], not_shown={"four": "the open pizza box next to him"},
  shots=[sh(0, "pip", "medium"), sh("w3", "pip", "close", az=-10)])

# 62 And my new clone copies me perfectly.
g = [{"who": "noob", "do": "wave", "at": "w2"}, {"who": "noob", "do": "jump", "at": "w5"},
     {"who": "noob", "do": "face", "face": "joy", "at": 0}]
B("And my new clone copies me perfectly.", "school_front",
  {"noob": [-2.6, 1.0, 0], "noob_c": [2.6, 1.0, 0]}, pair(g, "noob"), life=[2, 1],
  shots=[sh(0, ["noob", "noob_c"], "medium"), sh("w5", ["noob", "noob_c"], "wide", height="ground")])

# 63 Except it still won't brush its teeth.
B("Except it still won't brush its teeth.", "bedroom", dict(BED),
  [{"who": "noob", "do": "hold", "item": "toothbrush", "at": 0}, {"who": "noob", "do": "loop", "at": 0.1}, {"who": "noob", "do": "face", "face": "happy", "at": 0},
   {"who": "noob_c", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": "w2", "keep": True}],
  life=[0, 0], not_shown={"teeth": "Noob brushes, the clone refuses"},
  shots=[sh(0, ["noob", "noob_c"], "medium"), sh("w4", "noob_c", "close", az=-10)])

CAST = {"noob": "noob", "pip": "remy", "mom": "mom", "gary": "gary", "kai": "kai", "mayor": "mayor",
        "lily": "lily", "theo": "theo", "zoe": "zoe", "dex": "dex", "ben": "ben", "lunch": "lunchlady",
        "doctor": "doctor"}
for r, a in list(CAST.items()):
    CAST[r + "_c"] = a
CAST["doc_c"] = "doctor"
plan = {"cast": CAST, "belly": False, "beats": beats}
json.dump(plan, open(OUT, "w"), indent=1)
print(len(beats), "beats")
