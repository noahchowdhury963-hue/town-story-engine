"""Writes bounce/clips/your_huss/plan.json (staging for "Your HUSS Decides").

A HUSS = both arms up, a scream face and a hop (strong people grow a notch with the "grow" verb).
A squeaky huss = a tiny shrink-and-back with a pop. Launched = "fly" straight up out of frame.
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


def spot(x, y):
    return {"x": x, "y": y, "yaw": 0}


def w(text, word, n=0):
    """'wN' of the n-th occurrence of `word` in the beat text."""
    ws = [re.sub(r"[^a-z']", "", x.lower()) for x in text.split()]
    hits = [i for i, x in enumerate(ws) if x == word.lower()]
    return "w%d" % hits[n]


def huss(who, at, face="scream", grow=None, sound=True):
    d = [{"who": who, "do": "pose", "pose": "both_arms_up", "face": face, "at": at},
         {"who": who, "do": "hop", "at": at}]
    if grow:
        d.append({"who": who, "do": "grow", "to": grow, "dur": 0.35, "at": at, "sfx": False})
    if sound:
        d.append({"who": who, "do": "sfx", "name": "punch", "gain": 0.35, "at": at})
    return d


def squeak(who, at, base=1.0):
    return [{"who": who, "do": "pose", "pose": "hold_forward", "face": "worried", "at": at},
            {"who": who, "do": "grow", "to": base * 0.8, "dur": 0.12, "at": at, "sfx": False},
            {"who": who, "do": "grow", "to": base, "dur": 0.25, "at": at + "+0.35", "sfx": False},
            {"who": who, "do": "sfx", "name": "ui_pop", "gain": 0.45, "at": at}]


def launch(who, at):
    return [{"who": who, "do": "face", "face": "terror", "at": at},
            {"who": who, "do": "pose", "pose": "both_arms_up", "at": at},
            {"who": who, "do": "fly", "h": 90, "dur": 1.0, "at": at},
            {"who": who, "do": "sfx", "name": "whoosh", "gain": 0.7, "at": at}]


TOWER_FRAME = [{"name": "tower", "pos": [0, -25, 0], "size": [12, 10, 46]}]

# the square on Friday: everyone in a row facing us, the (giant) mayor on the steps behind them
ROW = {"lunch": [-3.0, 3.0, 10], "doctor": [2.5, 4.0, 5], "pip": [8.5, 3.0, 0], "noob": [15.0, 4.0, -5],
       "mom": [20.5, 3.0, -10]}
KIDS = {"kai": [-10.5, 1.0, 15], "lily": [-3.25, 2.0, 5], "zoe": [3.25, 1.0, -5], "dex": [10.5, 2.0, -15]}

# ------------------------------------------------------------------ 0-6 the rule
t = "In this town, your HUSS decides your strength."
B(t, "town_square", {k: [v[0], v[1] - 7.0, v[2]] for k, v in KIDS.items()},
  [{"who": k, "do": "run", "to": [v[0], v[1]], "at": 0} for k, v in KIDS.items()]
  + huss("kai", w(t, "huss"), grow=1.3) + huss("lily", w(t, "huss") + "+0.05") + huss("zoe", w(t, "huss") + "+0.1", sound=False)
  + huss("dex", w(t, "huss") + "+0.1", sound=False)
  + [{"who": "kai", "do": "pose", "pose": "flex_r", "face": "smug", "at": w(t, "strength")}],
  life=[3, 1],
  shots=[sh(0, ["kai", "lily", "zoe", "dex"], "wide", height="ground"), sh(w(t, "huss"), "kai", "medium", az=10),
         sh(w(t, "strength"), "kai", "close", az=-15)])

K2 = {k: [v[0], v[1], v[2]] for k, v in KIDS.items()}
B("HUSS!", "town_square", K2, huss("lily", 0, grow=1.3), life=[2, 1], sizes={"kai": 1.3},
  shots=[sh(0, "lily", "close", az=10)])
B("HUSS!", "town_square", K2, huss("zoe", 0, grow=1.3), life=[2, 1], sizes={"kai": 1.3, "lily": 1.3},
  shots=[sh(0, "zoe", "close", az=-10)])
B("HUSS!", "town_square", K2, huss("kai", 0, grow=1.7) + huss("lily", 0, sound=False) + huss("zoe", 0, sound=False)
  + huss("dex", 0, sound=False, grow=1.3), life=[2, 1], sizes={"kai": 1.3, "lily": 1.3, "zoe": 1.3},
  shots=[sh(0, ["kai", "lily", "zoe", "dex"], "wide", height="ground")])

t = "The louder you huss, the stronger you get."
B(t, "town_square", {"kai": [-4, 2, 10], "theo": [5, 3, -20]},
  huss("theo", w(t, "louder"), face="talk") + huss("kai", w(t, "huss"), grow=2.0)
  + [{"who": "kai", "do": "pose", "pose": "flex_r", "face": "smug", "at": w(t, "stronger")},
     {"who": "theo", "do": "pose", "pose": "rest", "face": "shock", "at": w(t, "stronger")}],
  sizes={"kai": 1.3}, life=[2, 1], not_shown={"louder": "Kai's huss is the big one: he grows"},
  shots=[sh(0, "kai", "medium", az=10), sh(w(t, "stronger"), ["kai", "theo"], "wide", height="ground", az=-10)])

t = "And every Friday, the quietest huss in town gets launched into the sky."
B(t, "town_square", {"theo": [0, -8, 0], "kai": [-7, 2, 20], "lily": [6, 3, -20]},
  squeak("theo", w(t, "quietest")) + launch("theo", w(t, "launched"))
  + [{"who": "kai", "do": "face", "face": "shock", "at": w(t, "launched") + "+0.3"},
     {"who": "lily", "do": "pose", "pose": "hands_on_face", "face": "terror", "at": w(t, "launched") + "+0.3"}],
  frames=TOWER_FRAME, life=[2, 1], not_shown={"friday": "the town gathers at the clock tower"},
  shots=[sh(0, "prop:tower", "wide", height="ground"), sh(w(t, "quietest"), "theo", "medium"),
         sh(w(t, "launched"), spot(0, -6), "wide", height="ground")])

B("Forever.", "town_square", {"kai": [-2.5, 2, 10], "lily": [2.5, 2, -10]},
  [{"who": "kai", "do": "face", "face": "terror", "at": 0},
   {"who": "lily", "do": "pose", "pose": "hands_on_face", "face": "cry", "at": 0}],
  life=[1, 0], shots=[sh(0, ["kai", "lily"], "medium", height="ground")])

# ------------------------------------------------------------------ 7-18 the world: mom, lunch lady, recess
CAR = {"prop": "car", "name": "car", "pos": [-1.5, -4.0, 0], "yaw": 0}
t = "My mom goes HUSS!"
B(t, "driveway", {"mom": [5, 1, -15]}, huss("mom", w(t, "huss")), props=[CAR], life=[0, 0],
  shots=[sh(0, "mom", "medium", az=10), sh(w(t, "huss"), "mom", "close", az=-10)])
B("HUSS!", "driveway", {"mom": [5, 1, -15]}, huss("mom", 0, grow=1.15), props=[CAR], life=[0, 0],
  shots=[sh(0, "mom", "medium", height="ground", az=25)])
B("HUSS!", "driveway", {"mom": [5, 1, -15]}, huss("mom", 0, grow=1.3), props=[CAR], life=[0, 0], sizes={"mom": 1.15},
  shots=[sh(0, "mom", "close", az=-15)])

t = "before breakfast and lifts the car with one hand."
lift = w(t, "lifts")
B(t, "driveway", {"mom": [-1.5, 0.2, 0]},
  [{"who": "mom", "do": "hold", "item": "mug", "at": 0, "until": lift},
   {"who": "mom", "do": "face", "face": "happy", "at": 0},
   {"who": "mom", "do": "pose", "pose": "wave", "face": "smug", "at": lift},
   {"who": "mom", "do": "sfx", "name": "metal_heavy", "gain": 0.6, "at": lift}],
  props=[dict(CAR, pos=[-1.5, 0.2, 0], path=[[0, -1.5, -4.0, 0, 0], [lift, -1.5, -4.0, 0, 0],
                                              [lift + "+0.45", -1.5, 0.2, 0, 8.6]])],
  sizes={"mom": 1.3}, life=[0, 0], not_shown={"breakfast": "she holds her morning coffee mug"},
  shots=[sh(0, "mom", "medium", az=15), sh(lift, ["mom", "prop:car"], "wide", height="ground", az=10)])

LADY = {"lunch": [0, 2.0, 0]}
t = "The lunch lady goes HUSS!"
B(t, "cafeteria", dict(LADY), huss("lunch", w(t, "huss")), life=[1, 1],
  shots=[sh(0, "lunch", "medium"), sh(w(t, "huss"), "lunch", "close", az=10)])
B("HUSS!", "cafeteria", dict(LADY), huss("lunch", 0, grow=1.15), life=[1, 1],
  shots=[sh(0, "lunch", "medium", height="ground", az=-25)])
B("HUSS!", "cafeteria", dict(LADY), huss("lunch", 0, grow=1.3), life=[1, 1], sizes={"lunch": 1.15},
  shots=[sh(0, "lunch", "close", az=15)])

t = "and carries ten pizza boxes at once."
BOXES = [{"prop": "pizza_box", "name": "boxes" if k == 0 else "box%d" % k, "pos": [-2.4, 2.0, 2.4 + 0.55 * k], "yaw": 0}
         for k in range(10)]
B(t, "cafeteria", dict(LADY),
  [{"who": "lunch", "do": "pose", "pose": "wave", "face": "smug", "at": 0}],
  props=BOXES, sizes={"lunch": 1.3}, life=[1, 1], not_shown={"ten": "a tower of ten pizza boxes"},
  shots=[sh(0, ["lunch", "prop:boxes"], "medium", height="ground", az=0)])

PG = {"lily": [-7.5, 1.0, 15], "ben": [-2.5, 2.0, 5], "zoe": [2.5, 1.0, -5], "dex": [7.5, 2.0, -15]}
t = "At recess, every kid chants HUSS!"
B(t, "playground", dict(PG),
  [{"who": k, "do": "face", "face": "happy", "at": 0} for k in PG]
  + [x for k in PG for x in huss(k, w(t, "huss"), sound=(k == "ben"))],
  life=[1, 1], shots=[sh(0, list(PG), "wide", az=0), sh(w(t, "huss"), ["ben", "zoe"], "medium", height="ground")])
B("HUSS!", "playground", dict(PG), [x for k in PG for x in huss(k, 0, sound=(k == "lily"))], life=[2, 2],
  shots=[sh(0, ["lily", "ben"], "medium", az=15)])
B("HUSS!", "playground", dict(PG), [x for k in PG for x in huss(k, 0, sound=(k == "dex"))], life=[2, 2],
  shots=[sh(0, ["zoe", "dex"], "medium", az=-15)])
B("and flexes.", "playground", dict(PG),
  [{"who": k, "do": "pose", "pose": "flex_r" if n % 2 else "flex_l", "face": "smug", "at": "w1"} for n, k in enumerate(PG)],
  life=[2, 2], shots=[sh(0, list(PG), "wide", height="ground")])

# ------------------------------------------------------------------ 19-24 me
NB = {"noob": [0, 1.5, 0]}
t = "My huss sounds like a sneezing hamster."
B(t, "school_front", {"noob": [0, 1.5, 0], "zoe": [-5, 0, 25], "dex": [5, 0, -25]},
  squeak("noob", w(t, "huss")) + [{"who": "zoe", "do": "pose", "pose": "cover", "face": "grin", "at": w(t, "sneezing")},
                                  {"who": "dex", "do": "pose", "pose": "facepalm", "face": "grin", "at": w(t, "sneezing")}],
  life=[1, 0], not_shown={"sneezing": "a tiny squeak and the kids giggle", "hamster": "a tiny squeak and the kids giggle"},
  shots=[sh(0, "noob", "medium", az=10), sh(w(t, "sneezing"), ["zoe", "noob", "dex"], "wide")])
B("Huss.", "school_front", dict(NB), squeak("noob", "w0"), life=[0, 0], shots=[sh(0, "noob", "xclose")])

t = "I'm Noob, and I'm the weakest kid in town."
B(t, "school_front", {"noob": [0, 1.5, 0], "kai": [-5.5, 0, 25], "ben": [5.5, 0, -25]},
  [{"who": "noob", "do": "wave", "at": "w1", "face": "happy"},
   {"who": "noob", "do": "face", "face": "sad", "at": w(t, "weakest")},
   {"who": "kai", "do": "pose", "pose": "flex_r", "face": "smug", "at": w(t, "weakest")},
   {"who": "ben", "do": "pose", "pose": "flex_l", "face": "smug", "at": w(t, "weakest")}],
  sizes={"kai": 1.5, "ben": 1.4}, life=[2, 1],
  shots=[sh(0, "noob", "medium"), sh(w(t, "weakest"), ["kai", "noob", "ben"], "wide", height="ground")])

t = "I can't even lift my backpack."
B(t, "school_front", dict(NB),
  [{"who": "noob", "do": "pose", "pose": "hold_forward", "face": "pain", "at": "w2"},
   {"who": "noob", "do": "hop", "at": "w3"}, {"who": "noob", "do": "face", "face": "sob", "at": "w5"}],
  props=[{"prop": "backpack", "name": "backpack", "pos": [0, 3.2, 0], "yaw": 0}], life=[1, 1],
  not_shown={"lift": "he heaves at it and it doesn't budge"},
  shots=[sh(0, ["noob", "prop:backpack"], "medium", az=20)])

PN = {"pip": [-2.6, 1.5, 20], "noob": [2.6, 1.5, -20]}
t = "My best friend Pip has the second loudest huss at school."
B(t, "school_front", dict(PN),
  [{"who": "pip", "do": "wave", "at": w(t, "pip"), "face": "happy"}] + huss("pip", w(t, "loudest"), grow=1.4)
  + [{"who": "noob", "do": "face", "face": "joy", "at": w(t, "loudest")}],
  life=[1, 1], not_shown={"second": "Pip's big huss"},
  shots=[sh(0, ["pip", "noob"], "medium"), sh(w(t, "loudest"), "pip", "medium", height="ground", az=10)])

t = "He says he'll never leave me behind."
B(t, "school_front", dict(PN),
  [{"who": "pip", "do": "face", "face": "talk", "at": 0}, {"who": "pip", "do": "nod", "at": w(t, "never")},
   {"who": "pip", "do": "pose", "pose": "point", "at": w(t, "leave")},
   {"who": "noob", "do": "face", "face": "love", "at": w(t, "leave")}],
  sizes={"pip": 1.4}, life=[1, 1], not_shown={"says": "Pip talks to him", "behind": "Pip promises, Noob smiles"},
  shots=[sh(0, "pip", "close", az=15), sh(w(t, "leave"), ["pip", "noob"], "medium")])

# ------------------------------------------------------------------ 25-26 the loophole
t = "But there's one rule nobody remembers."
B(t, "school_front", dict(NB), [{"who": "noob", "do": "pose", "pose": "think", "face": "sus", "at": "w1"}],
  life=[2, 1], not_shown={"rule": "Noob thinks of it", "remembers": "Noob thinks of it"},
  shots=[sh(0, "noob", "close", az=15)])

t = "If somebody husses back at you, their strength becomes yours."
B(t, "school_front", {"lily": [-3.0, 1.5, -50], "dex": [3.0, 1.5, 50]},
  huss("lily", "w0", face="happy") + huss("dex", w(t, "husses"), face="joy")
  + [{"who": "lily", "do": "grow", "to": 1.6, "dur": 0.5, "at": w(t, "strength")},
     {"who": "lily", "do": "pose", "pose": "flex_r", "face": "shock", "at": w(t, "strength")}],
  life=[1, 1], shots=[sh(0, ["lily", "dex"], "medium", az=0, world_az=True),
                      sh(w(t, "strength"), "lily", "medium", height="ground", az=-25, world_az=True)])

# ------------------------------------------------------------------ 27-32 the mayor, dad launched
MY = {"mayor": [0, -10, 0]}
t = "The loudest huss in town belongs to the mayor."
B(t, "town_square", {"mayor": [0, -10, 0], "kai": [-7, 2, 25], "lily": [7, 2, -25]},
  [{"who": "mayor", "do": "face", "face": "smug", "at": w(t, "mayor")},
   {"who": "mayor", "do": "pose", "pose": "hips", "at": w(t, "mayor")}],
  frames=TOWER_FRAME, life=[2, 1], not_shown={"loudest": "the mayor takes the stage"},
  shots=[sh(0, "prop:tower", "wide", height="ground"), sh(w(t, "mayor"), "mayor", "medium")])

t = "When he husses, the windows shake and he grows as tall as the clock tower."
B(t, "town_square", dict(MY),
  huss("mayor", w(t, "husses"), face="furious")
  + [{"who": "mayor", "do": "sfx", "name": "metal_heavy", "gain": 0.6, "at": w(t, "shake")},
     {"who": "mayor", "do": "grow", "to": 7.0, "dur": 1.0, "at": w(t, "grows")},
     {"who": "mayor", "do": "pose", "pose": "hips", "face": "evil", "at": w(t, "grows")}],
  frames=TOWER_FRAME, life=[0, 0], not_shown={"windows": "the camera shakes with the huss", "shake": "the camera shakes"},
  shots=[sh(0, "mayor", "medium", punch=w(t, "shake")),
         sh(w(t, "grows") + "+0.6", ["mayor", "prop:tower"], "wide", height="ground", pose_at=w(t, "grows") + "+1.1")])

DAD = {"mayor": [-5, -8, 30], "dad": [4, 2, -30]}
t = "Last Friday, he pointed at my dad."
B(t, "town_square", dict(DAD),
  [{"who": "mayor", "do": "point", "xy": [4, 2], "face": "evil", "at": w(t, "pointed")},
   {"who": "dad", "do": "face", "face": "shock", "at": w(t, "dad")}],
  life=[2, 1], not_shown={"friday": "the town square on huss day"},
  shots=[sh(0, "mayor", "medium", az=10), sh(w(t, "dad"), "dad", "close", az=-10)])

t = "Dad hussed as hard as he could."
B(t, "town_square", dict(DAD), huss("dad", w(t, "hussed"), face="furious"), life=[1, 0],
  shots=[sh(0, "dad", "medium", height="ground", az=-15)])

B("It came out cracked.", "town_square", dict(DAD),
  [{"who": "dad", "do": "pose", "pose": "hands_on_face", "face": "worried", "at": "w2"},
   {"who": "dad", "do": "sfx", "name": "ui_error", "gain": 0.5, "at": "w2"}],
  life=[1, 0], not_shown={"cracked": "his huss breaks and he covers his mouth"},
  shots=[sh(0, "dad", "close", az=-10)])

t = "The mayor laughed, and Dad got launched into the sky."
B(t, "town_square", {"mayor": [-5, -8, 30], "dad": [4, 2, -30], "noob": [8.5, 4, -35]},
  [{"who": "mayor", "do": "pose", "pose": "hips", "face": "joy", "at": w(t, "laughed")},
   {"who": "mayor", "do": "hop", "at": w(t, "laughed")}] + launch("dad", w(t, "launched"))
  + [{"who": "noob", "do": "pose", "pose": "hands_on_head", "face": "scream", "at": w(t, "launched") + "+0.3"}],
  life=[2, 1], not_shown={"laughed": "the mayor's big laughing face"},
  shots=[sh(0, "mayor", "close", az=10), sh(w(t, "launched"), spot(5, 3), "wide", height="ground")])

# ------------------------------------------------------------------ 33-38 practice
BR = {"noob": [0, -4, 0]}
NIGHT = "night"
t = "So I practiced every night."
B(t, "bedroom", dict(BR), [{"who": "noob", "do": "pose", "pose": "flex_r", "face": "furious", "at": w(t, "practiced")}],
  look=NIGHT, life=[0, 0], shots=[sh(0, "noob", "medium", az=10)])
B("Huss in the mirror.", "bedroom", {"noob": [0, -6.5, 0]}, squeak("noob", "w0"),
  look=NIGHT, life=[0, 0], shots=[sh(0, "noob", "medium", az=0)])
t = "Huss at the dinner table."
B(t, "dining_room", {"noob": [-2.0, -1.0, 15], "mom": [3.0, -1.5, -25]},
  squeak("noob", "w0") + [{"who": "mom", "do": "face", "face": "sus", "at": "w2"}],
  look=NIGHT, life=[0, 0], shots=[sh(0, ["noob", "mom"], "medium", az=0)])
t = "Huss under my blanket so Mom wouldn't hear."
B(t, "bedroom", {"noob": [-8.6, -3.6, 0], "mom": [5, 0, -20]},
  [{"who": "noob", "do": "sleep", "on": "bed", "at": 0},
   {"who": "noob", "do": "sfx", "name": "ui_pop", "gain": 0.4, "at": "w0"},
   {"who": "mom", "do": "pose", "pose": "hips", "face": "sus", "at": w(t, "mom")}],
  look=NIGHT, life=[0, 0], not_shown={"hear": "Mom peeks in", "huss": "a muffled pop from under the blanket"},
  shots=[sh(0, "noob", "medium", az=20), sh(w(t, "mom"), "mom", "medium", az=0, world_az=True)])
B("It didn't work.", "bedroom", dict(BR), [{"who": "noob", "do": "pose", "pose": "facepalm", "face": "sad", "at": "w1"}],
  look=NIGHT, life=[0, 0], not_shown={"work": "he gives up, sad"}, shots=[sh(0, "noob", "close", az=-10)])
t = "My huss got even squeakier."
B(t, "bedroom", dict(BR), squeak("noob", w(t, "huss")) + squeak("noob", w(t, "squeakier")),
  look=NIGHT, life=[0, 0], shots=[sh(0, "noob", "medium", az=15)])

# ------------------------------------------------------------------ 39-56 Friday in the square
GM = {"mayor": [-15, -6.0, -30]}
SQ = dict(ROW, **GM)
G3 = {"mayor": 3.0}
t = "Then Friday came."
B(t, "town_square", dict(SQ), [{"who": "mayor", "do": "face", "face": "evil", "at": 0}], sizes=dict(G3),
  frames=TOWER_FRAME, life=[2, 1], not_shown={"friday": "huss day in the square, the giant mayor waiting"},
  shots=[sh(0, "prop:tower", "wide", height="ground")])

t = "The whole town stood in the square, chanting HUSS!"
B(t, "town_square", dict(SQ),
  [x for k in ROW if k != "noob" for x in huss(k, w(t, "huss"), sound=(k == "pip"))]
  + [{"who": "noob", "do": "face", "face": "worried", "at": 0}], sizes=dict(G3), life=[2, 0],
  shots=[sh(0, list(ROW), "wide", az=0), sh(w(t, "chanting"), ["pip", "noob", "mom"], "medium", height="ground")])
B("HUSS!", "town_square", dict(SQ), [x for k in ROW if k != "noob" for x in huss(k, 0, sound=(k == "mom"))],
  sizes=dict(G3), life=[2, 1], shots=[sh(0, ["doctor", "pip"], "medium", az=15)])
B("HUSS!", "town_square", dict(SQ), [x for k in ROW if k != "noob" for x in huss(k, 0, sound=(k == "mom"))]
  + huss("mayor", 0, face="evil"), sizes=dict(G3), life=[2, 1],
  shots=[sh(0, "mayor", "wide", height="ground")])

t = "One by one, everybody hussed."
order = ["lunch", "doctor", "pip", "mom"]
B(t, "town_square", dict(SQ),
  [x for n, k in enumerate(order) for x in huss(k, "w0+%.2f" % (0.35 * n), sound=True)], sizes=dict(G3), life=[1, 0],
  shots=[sh(0, list(ROW), "wide", height="ground", az=0)])

B("The lunch lady.", "town_square", dict(SQ), [{"who": "lunch", "do": "face", "face": "smug", "at": 0},
                                               {"who": "lunch", "do": "hold", "item": "tray", "at": 0}],
  sizes=dict(G3), life=[0, 0], shots=[sh(0, "lunch", "close", az=10)])
B("HUSS!", "town_square", dict(SQ), huss("lunch", 0, grow=1.3), sizes=dict(G3), life=[0, 0],
  shots=[sh(0, "lunch", "medium", height="ground", az=20)])
B("The doctor.", "town_square", dict(SQ), [{"who": "doctor", "do": "face", "face": "smug", "at": 0}],
  sizes=dict(G3), life=[0, 0], not_shown={"doctor": "the doctor in his white coat"}, shots=[sh(0, "doctor", "close", az=10)])
B("HUSS!", "town_square", dict(SQ), huss("doctor", 0, grow=1.3), sizes=dict(G3), life=[0, 0],
  shots=[sh(0, "doctor", "medium", height="ground", az=-15)])
B("Pip.", "town_square", dict(SQ), [{"who": "pip", "do": "face", "face": "smug", "at": 0}],
  sizes=dict(G3), life=[0, 0], shots=[sh(0, "pip", "close", az=10)])
B("HUSS!", "town_square", dict(SQ), huss("pip", 0, grow=1.25), sizes=dict(G3), life=[0, 0],
  shots=[sh(0, "pip", "medium", az=-15)])
B("HUSS!", "town_square", dict(SQ), huss("pip", 0, grow=1.5), sizes=dict(G3, pip=1.25), life=[0, 0],
  shots=[sh(0, "pip", "medium", height="ground", az=20)])
B("HUSS!", "town_square", dict(SQ), huss("pip", 0, grow=1.75), sizes=dict(G3, pip=1.5), life=[0, 0],
  shots=[sh(0, ["pip", "noob"], "medium", height="ground", az=0)])

SQ2 = dict(SQ, noob=[15.0, 7.5, 0])
P3 = dict(G3, pip=1.75)
t = "Then it was my turn."
B(t, "town_square", dict(SQ), [{"who": "noob", "do": "walk", "to": [15.0, 7.5], "at": "w1"},
                               {"who": "noob", "do": "face", "face": "worried", "at": 0}],
  sizes=dict(P3), life=[0, 0], not_shown={"turn": "Noob steps out of the line"},
  shots=[sh(0, "noob", "medium", az=10, follow=True)])
B("I opened my mouth.", "town_square", dict(SQ2), [{"who": "noob", "do": "face", "face": "scream", "at": "w1"}],
  sizes=dict(P3), life=[0, 0], not_shown={"mouth": "his scream face"}, shots=[sh(0, "noob", "xclose")])
B("Huss.", "town_square", dict(SQ2), squeak("noob", "w0"), sizes=dict(P3), life=[0, 0], shots=[sh(0, "noob", "close", az=-10)])
B("Silence.", "town_square", dict(SQ2), [{"who": k, "do": "face", "face": "blank", "at": 0} for k in ROW if k != "noob"],
  sizes=dict(P3), life=[0, 0], not_shown={"silence": "everyone stares, blank"},
  shots=[sh(0, list(ROW), "wide", az=0)])
t = 'The mayor smiled and said, "Launch him."'
B(t, "town_square", dict(SQ2),
  [{"who": "mayor", "do": "face", "face": "smug", "at": w(t, "smiled")},
   {"who": "mayor", "do": "point", "xy": [15.0, 7.5], "face": "evil", "at": w(t, "launch")},
   {"who": "noob", "do": "face", "face": "terror", "at": w(t, "him")}],
  sizes=dict(P3), life=[0, 0], not_shown={"launch": "the mayor points: launch him", "said": "he points and says it"},
  shots=[sh(0, "mayor", "medium", height="ground"), sh(w(t, "him"), "noob", "close", az=10)])

# ------------------------------------------------------------------ 57-64 the microphone
MIC = {"prop": "microphone", "name": "microphone", "pos": [-5.5, -11.0, 0], "yaw": 0, "scale": 1.5}
t = "That's when I saw the microphone behind his back."
B(t, "town_square", dict(SQ2),
  [{"who": "noob", "do": "pose", "pose": "point", "face": "shock", "at": w(t, "saw")}],
  sizes=dict(P3), props=[MIC], life=[0, 0], not_shown={"behind": "the mic stand hidden behind the giant mayor"},
  shots=[sh(0, "noob", "close", az=15), sh(w(t, "microphone"), "prop:microphone", "medium", az=-30)])
t = "The mayor's huss was never loud."
B(t, "town_square", dict(SQ2), [{"who": "mayor", "do": "face", "face": "worried", "at": w(t, "never")}],
  sizes=dict(P3), props=[MIC], life=[0, 0], not_shown={"loud": "the mayor looks worried: caught"},
  shots=[sh(0, "mayor", "medium", height="ground")])
B("It was the microphone.", "town_square", dict(SQ2), [{"who": "noob", "do": "face", "face": "furious", "at": 0}],
  sizes=dict(P3), props=[MIC], life=[0, 0], shots=[sh(0, "prop:microphone", "close", az=-25)])

t = "I grabbed it and smashed it on the ground."
smash = w(t, "smashed")
B(t, "town_square", {"noob": [-1.5, -9.5, 50], "mayor": GM["mayor"]},
  [{"who": "noob", "do": "face", "face": "furious", "at": 0},
   {"who": "noob", "do": "pose", "pose": "both_arms_up", "at": w(t, "grabbed")},
   {"who": "noob", "do": "pose", "pose": "point", "at": smash},
   {"who": "noob", "do": "sfx", "name": "metal_heavy", "gain": 0.9, "at": smash + "+0.3"}],
  sizes=dict(P3), props=[dict(MIC, path=[[0, -5.5, -11.0, 0, 0, 0], [smash, -5.5, -11.0, 0, 0, 0],
                                         [smash + "+0.3", -5.5, -11.0, 0, 0, 90]])],
  life=[0, 0], effects=[], not_shown={"grabbed": "Noob runs at it and knocks it over", "ground": "it crashes down"},
  shots=[sh(0, ["noob", "prop:microphone"], "wide", az=-10, world_az=True),
         sh(smash, ["noob", "prop:microphone"], "medium", height="ground", az=-20, world_az=True)])

t = "The mayor hussed again."
B(t, "town_square", dict(SQ2), huss("mayor", w(t, "hussed"), face="furious", sound=False), sizes=dict(P3), life=[0, 0],
  shots=[sh(0, "mayor", "wide", height="ground")])
B("It came out tiny.", "town_square", dict(SQ2),
  [{"who": "mayor", "do": "face", "face": "shock", "at": "w2"}, {"who": "mayor", "do": "sfx", "name": "ui_pop", "gain": 0.4, "at": "w3"}],
  sizes=dict(P3), life=[0, 0], not_shown={"tiny": "a tiny pop comes out"}, shots=[sh(0, "mayor", "medium", height="ground")])
B("Huss.", "town_square", dict(SQ2), squeak("mayor", "w0", base=3.0), sizes=dict(P3), life=[0, 0],
  shots=[sh(0, "mayor", "wide")])
t = "He shrank back to normal size."
B(t, "town_square", dict(SQ2),
  [{"who": "mayor", "do": "grow", "to": 1.0, "dur": 0.8, "at": w(t, "shrank")},
   {"who": "mayor", "do": "face", "face": "terror", "at": w(t, "shrank")},
   {"who": "noob", "do": "face", "face": "shock", "at": w(t, "normal")}],
  sizes=dict(P3), life=[0, 0], shots=[sh(0, ["mayor", "noob"], "wide", height="ground")])

# ------------------------------------------------------------------ 65-77 the town husses back
CL = {"noob": [0, -6.0, 0], "pip": [-9.0, -4.5, -50], "mom": [9.5, -2.0, 25], "mayor": [15, -9, 30],
      "lunch": [-12, 4, 15], "doctor": [-6, 6, 5], "dad_x": None}
CL.pop("dad_x")
t = "Then Pip stepped next to me and hussed back at me."
B(t, "town_square", dict(CL, pip=[-15, -4.5, -90]),
  [{"who": "pip", "do": "walk", "to": [-9.0, -4.5], "at": w(t, "stepped")}] + huss("pip", w(t, "hussed"), face="joy"),
  sizes={"pip": 1.75}, life=[0, 0],
  shots=[sh(0, "pip", "medium", az=-50, world_az=True, follow=True),
         sh(w(t, "hussed"), ["pip", "noob"], "medium", az=-30, world_az=True)])
CL2 = dict(CL)
B("HUSS!", "town_square", dict(CL2), huss("pip", 0, face="furious"), sizes={"pip": 1.75}, life=[0, 0],
  shots=[sh(0, "pip", "close", az=20, world_az=True)])
t = "I got taller."
B(t, "town_square", dict(CL2), [{"who": "noob", "do": "grow", "to": 1.6, "dur": 0.5, "at": w(t, "taller")},
                                {"who": "noob", "do": "face", "face": "shock", "at": w(t, "taller")}],
  sizes={"pip": 1.75}, life=[0, 0], shots=[sh(0, "noob", "medium", height="ground")])
B("Mom hussed.", "town_square", dict(CL2), huss("mom", "w1", face="furious", grow=1.3), sizes={"pip": 1.75, "noob": 1.6},
  life=[0, 0], shots=[sh(0, "mom", "medium", az=-20, world_az=True)])
B("HUSS!", "town_square", dict(CL2), huss("mom", 0, face="scream"), sizes={"pip": 1.75, "noob": 1.6, "mom": 1.3},
  life=[0, 0], shots=[sh(0, "mom", "close", az=-25, world_az=True)])
t = "I got bigger."
B(t, "town_square", dict(CL2), [{"who": "noob", "do": "grow", "to": 2.4, "dur": 0.5, "at": w(t, "bigger")},
                                {"who": "noob", "do": "pose", "pose": "flex_r", "face": "joy", "at": w(t, "bigger")}],
  sizes={"pip": 1.75, "noob": 1.6, "mom": 1.3}, life=[0, 0], shots=[sh(0, "noob", "wide", height="ground")])

TOWN = {"noob": [0, -7.0, 0], "pip": [-11, 3.0, 20], "mom": [11, 3.0, -20], "lunch": [-15, 7, 15],
        "doctor": [-5, 8, 5], "kai": [2, 8, -5], "lily": [15, 7, -15]}
S5 = {"pip": 1.75, "mom": 1.3, "noob": 2.4}
t = "Then the whole town hussed with me."
B(t, "town_square", dict(TOWN),
  [x for k in TOWN if k != "noob" for x in huss(k, w(t, "hussed"), sound=(k == "pip"))] + huss("noob", w(t, "me"), face="joy"),
  sizes=dict(S5), life=[2, 0],
  shots=[sh(0, ["pip", "doctor", "kai", "mom"], "wide", height="ground")])
for n, size in enumerate((3.4, 4.4, 5.4)):
    B("HUSS!", "town_square", dict(TOWN),
      [x for k in TOWN if k != "noob" for x in huss(k, 0, sound=(k == "kai"))]
      + huss("noob", 0, face="joy", grow=size), sizes=dict(S5, noob=(2.4, 3.4, 4.4)[n]), life=[2, 0],
      shots=[[sh(0, ["doctor", "kai"], "medium", height="ground")], [sh(0, "noob", "wide", height="ground", az=20)],
             [sh(0, ["noob", "pip", "mom"], "wide", height="ground")]][n])
t = "I grew as tall as the clock tower."
B(t, "town_square", {"noob": [0, -7.0, 0]},
  [{"who": "noob", "do": "grow", "to": 9.0, "dur": 1.0, "at": w(t, "grew")},
   {"who": "noob", "do": "pose", "pose": "flex_r", "face": "smug", "at": w(t, "tall")}],
  sizes={"noob": 5.4}, frames=TOWER_FRAME, life=[0, 0],
  shots=[sh(0, ["noob", "prop:tower"], "wide", height="ground", pose_at=w(t, "tall"))])

t = "And this time, the mayor got launched."
B(t, "town_square", {"mayor": [6, 2, -20], "pip": [-4, 3, 20]},
  [{"who": "mayor", "do": "face", "face": "terror", "at": 0},
   {"who": "pip", "do": "pose", "pose": "point", "face": "smug", "at": w(t, "mayor")}] + launch("mayor", w(t, "launched")),
  life=[2, 0], shots=[sh(0, "mayor", "close", az=-10), sh(w(t, "launched"), spot(6, 2), "wide", height="ground")])

t = "Up went the mayor, and down from the sky fell my dad."
B(t, "town_square", {"mayor": [0, -2, 0], "dad": [3, 2, -15], "noob": [-3, 3, 15]},
  launch("mayor", "w0")
  + [{"who": "dad", "do": "land", "dur": 0.8, "at": w(t, "fell") + "-0.4"},
     {"who": "dad", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": w(t, "fell")},
     {"who": "dad", "do": "sfx", "name": "bodyfall", "gain": 0.8, "at": w(t, "fell") + "+0.4"},
     {"who": "noob", "do": "face", "face": "joy", "at": w(t, "dad")}],
  flying={"dad": 40}, life=[1, 0], not_shown={"fell": "Dad comes down out of the sky and lands"}, shots=[sh(0, spot(0, -2), "wide", height="ground"), sh(w(t, "fell") + "+0.3", ["dad", "noob"], "medium", height="chest", pose_at=w(t, "dad") + "+0.7")])

# ------------------------------------------------------------------ 78-79 the button
FIN = {"noob": [0, 2, 0], "dad": [5.5, 1, -20], "mom": [-5.5, 1, 20], "pip": [-11, 3, 25], "kai": [11, 3, -25]}
t = "Now every Friday, the whole town husses together."
B(t, "town_square", dict(FIN), [x for k in FIN for x in huss(k, w(t, "husses"), face="joy", sound=(k == "noob"))],
  life=[3, 2], not_shown={"friday": "the whole town in the square, every week"},
  shots=[sh(0, list(FIN), "wide", height="ground")])
t = "And somewhere up in the sky, you can still hear a sneezing hamster."
B(t, "town_square", {"mayor": [0, -2, 0]},
  squeak("mayor", w(t, "sneezing")) + [{"who": "mayor", "do": "face", "face": "cry", "at": 0}],
  flying={"mayor": 22}, life=[0, 0], not_shown={"hear": "his tiny squeaky huss with a pop", "hamster": "his tiny squeak"},
  shots=[sh(0, "mayor", "medium", height="ground"), sh(w(t, "sneezing"), "mayor", "close", height="ground", az=15)])

CAST = {"noob": "noob", "pip": "remy", "mom": "mom", "dad": "dad", "mayor": "mayor", "lunch": "lunchlady",
        "doctor": "doctor", "kai": "kai", "lily": "lily", "zoe": "zoe", "dex": "dex", "ben": "ben", "theo": "theo"}
for b in beats:
    b.pop("effects", None)
plan = {"cast": CAST, "belly": False, "beats": beats}
json.dump(plan, open(OUT, "w"), indent=1)
print(len(beats), "beats")
