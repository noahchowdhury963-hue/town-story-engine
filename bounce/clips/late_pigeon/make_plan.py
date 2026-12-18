"""Writes bounce/clips/late_pigeon/plan.json (staging for "Late = PIGEON")."""
import json
import math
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


def P(pid, x, y, yaw=0, scale=0.35, **kw):          # a pigeon
    d = {"id": pid, "at": [x, y, yaw], "style": "pigeon", "scale": scale}
    d.update(kw)
    return d


def flock(seed, n, x0, x1, y0, y1, words, scale=0.35):
    import random
    r = random.Random(seed)
    out = []
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        out.append(P("f%d_%d" % (seed, i), x, y, r.uniform(-180, 180), scale,
                     pecks=[r.choice(words) + "+%.1f" % r.uniform(0, 0.6) for _ in range(2)],
                     walk=[[r.choice(words), x + r.uniform(-2, 2), y + r.uniform(-1.5, 1.5)]], speed=2.0))
    return out


def hands(cx, y_min, y_hr, cz, R, minute, hour, keys=None, name="hand"):
    """Clock hands as lib props. minute/hour: clock angle in degrees (0 = 12 o'clock); keys: [[t, minute_angle]]."""
    mk = [[0, cx, y_min, 90, cz, -minute]] + [[t, cx, y_min, 90, cz, -a] for t, a in (keys or [])]
    return [{"prop": "clock_hand", "name": name, "pos": [cx, y_min, cz], "scale": 0.85 * R, "path": mk},
            {"prop": "clock_hand", "name": "hour_hand", "pos": [cx, y_hr, cz], "scale": 0.55 * R,
             "path": [[0, cx, y_hr, 90, cz, -hour]]}]


# town square clock: face front y -19.7, centre z 31, radius 5
def town_hands(minute, hour, keys=None):
    return hands(0.0, -19.45, -19.55, 31.0, 5.0, minute, hour, keys, name="clock_hands")


CLOCK_FRAME = [{"name": "clock", "pos": [0, -19.7, 25.5], "size": [11, 1, 11]}]
TOWER_FRAME = [{"name": "tower", "pos": [0, -25, 0], "size": [12, 10, 46]}]
EIGHT = (0, 240)                 # 8:00 on the (fast) town clock
DINE_CLOCK = [{"prop": "clock_face", "name": "clock", "pos": [-12.0, -12.7, 5.5], "scale": 2.0}] + \
    hands(-12.0, -12.45, -12.52, 7.5, 2.0, 50, 200)

# 0 hook: late kid sprints for the school, the bell, poof -> pigeon
B("In this town, if you're late, you turn into a pigeon.", "school_front",
  {"dex": [14, 1.5, 90], "lily": [-6, 2.5, 20], "theo": [-10, 0.5, 30]},
  [{"who": "dex", "do": "run", "to": [-2, 1.5], "at": 0},
   {"who": "dex", "do": "face", "face": "terror", "at": "w4"},
   {"who": "dex", "do": "turkey", "id": "dexp", "at": "w9"},
   {"who": "lily", "do": "shock", "at": "w9+0.2"},
   {"who": "theo", "do": "pose", "pose": "hands_on_face", "face": "scream", "at": "w9+0.3"}],
  turkeys=[P("dexp", 0, 1.5, 90, 0.5, trail="dex", show="w9", walk=[["w9+0.3", -3, 3]])],
  sfx=[["ding", "w5", 0.7], ["ding", "w6", 0.6]], life=[3, 1],
  shots=[sh(0, "dex", "medium", az=-30, follow=True), sh("w5", "dex", "close", az=-20),
         sh("w9", spot(-1, 1.5), "medium", height="ground")])

# 1 Kai: eight seconds late, poof, feathers
B("Kai was eight seconds late for school. Poof. Feathers.", "school_front",
  {"kai": [12, 1.0, 90], "zoe": [8, 4.5, -30]},
  [{"who": "kai", "do": "run", "to": [0, 1.0], "at": 0},
   {"who": "kai", "do": "face", "face": "terror", "at": "w2"},
   {"who": "kai", "do": "turkey", "id": "kaip", "at": "w7"},
   {"who": "zoe", "do": "shock", "at": "w7+0.2"}],
  turkeys=[P("kaip", 0, 1.0, 90, 0.5, trail="kai", show="w7", pecks=["w8+0.2"])],
  sfx=[["ding", "w4", 0.6]], life=[2, 0],
  not_shown={"feathers": "the poof's sparkle burst and the pigeon"},
  shots=[sh(0, "kai", "medium", az=-25, follow=True), sh("w2", "kai", "close", az=-15),
         sh("w7", spot(0, 1.0), "medium", height="ground"), sh("w8", "zoe", "close")])

# 2 the bus driver: a pigeon drives the bus (riding the hood)
B("The bus driver was late once, and now a pigeon drives the bus.", "school_front",
  {"theo": [-4, 2.5, 20], "lily": [4, 2.5, -20]},
  [{"who": "theo", "do": "shock", "at": "w9"}, {"who": "lily", "do": "point", "xy": [-10, -9.5], "at": "w10"}],
  props=[{"bus": True, "name": "bus", "pos": [-46, -9.5], "yaw": 0, "path": [[0, -46, -9.5, 0], ["w6", -22, -9.5, 0]]}],
  turkeys=[P("driver", -30.5, -9.5, -90, 0.7, z=6.45, walk=[[0, -6.5, -9.5]], speed=13.4, pecks=["w9"])],
  not_shown={"driver": "the pigeon riding the bus is the driver"}, life=[0, 0],
  shots=[sh(0, spot(-20, -9.5), "wide", height="chest"), sh("w6", spot(-6.5, -9.5), "wide", height="chest", az=20),
         sh("w11", "theo", "close")])

# 3 the park is full of pigeons that used to be people; some were dentists
B("Every pigeon in the park used to be a person. Some of them were dentists.", "park",
  {"doctor": [3, 1.5, -20]},
  [{"who": "doctor", "do": "face", "face": "sad", "at": "w9"},
   {"who": "doctor", "do": "turkey", "id": "docp", "at": "w13"}],
  turkeys=flock(3, 14, -12, 12, -2, 6, ["w0", "w4", "w8"]) + [P("docp", 3, 1.5, -20, 0.45, show="w13")],
  life=[2, 1], not_shown={"person": "the pigeons and the dentist about to poof", "dentists": "the doctor in a white coat poofs"},
  shots=[sh(0, spot(0, 2), "wide", height="high"), sh("w4", spot(-4, 3), "medium", height="ground"),
         sh("w9", "doctor", "medium"), sh("w13", spot(3, 1.5), "medium", height="ground")])

# 4 I'm Noob, slowest walker in town
B("I'm Noob, and I am slow. The slowest walker in town.", "school_front",
  {"noob": [6, 1.0, 90]},
  [{"who": "noob", "do": "walk", "to": [1.5, 1.0], "at": 0},
   {"who": "noob", "do": "face", "face": "happy", "at": "w1"}],
  life=[4, 0],
  shots=[sh(0, "noob", "medium", az=0), sh("w5", "noob", "wide", az=30, height="ground"),
         sh("w8", "noob", "close", az=10)])

# 5 mom drives me to school, one second left
B("Every morning, my mom drives me to school, and every morning we make it with one second left.", "school_front",
  {"noob": [-1, -6.5, 0], "mom": [-6, -6.5, 30]},
  [{"who": "noob", "do": "hide", "at": 0}, {"who": "mom", "do": "hide", "at": 0},
   {"who": "noob", "do": "show", "at": "w11"}, {"who": "mom", "do": "show", "at": "w11"},
   {"who": "noob", "do": "run", "to": [3, 0], "at": "w12"},
   {"who": "mom", "do": "wave", "at": "w13"},
   {"who": "noob", "do": "face", "face": "happy", "at": "w17"}],
  props=[{"prop": "car", "name": "car", "pos": [-40, -11, 0], "yaw": 0,
          "path": [[0, -40, -11, 0], ["w10", -3, -11, 0]]}],
  sfx=[["ding", "w17", 0.7]], life=[2, 1],
  not_shown={"drives": "the car pulls up to the school", "second": "the bell rings as he gets there"},
  shots=[sh(0, spot(-24, -11), "wide", height="chest"), sh("w6", spot(-6, -11), "medium"),
         sh("w11", "noob", "medium", az=-20), sh("w15", "noob", "close", az=10)])

# 6 Pip times us with his watch
B("My best friend Pip times us with his watch.", "school_front",
  {"pip": [-1.8, 1.0, 20], "noob": [2.2, 1.0, -20]},
  [{"who": "pip", "do": "hold", "item": "watch", "at": "w3"},
   {"who": "pip", "do": "face", "face": "happy", "at": "w3"},
   {"who": "noob", "do": "wave", "at": "w0"}],
  life=[3, 1],
  shots=[sh(0, ["pip", "noob"], "medium"), sh("w4", "pip", "close", az=15)])

# 7 one morning Pip frowned at his watch
B("One morning, Pip looked at his watch and frowned.", "school_front",
  {"pip": [-1.8, 1.0, 20], "noob": [2.2, 1.0, -20]},
  [{"who": "pip", "do": "hold", "item": "watch", "at": 0},
   {"who": "pip", "do": "face", "face": "confused", "at": "w6"},
   {"who": "noob", "do": "look", "turn": -30, "at": "w3"}],
  life=[2, 1],
  shots=[sh(0, "pip", "medium", az=10), sh("w6", "pip", "close", az=-10)])

# 8 "the town clock is four minutes fast"
B("\"That's weird,\" he said. \"The town clock is four minutes fast.\"", "town_square",
  {"pip": [-2, 2, 20], "noob": [2, 2, -20]},
  [{"who": "pip", "do": "hold", "item": "watch", "at": 0, "until": "w3"},
   {"who": "pip", "do": "point", "xy": [0, -19], "at": "w4"},
   {"who": "noob", "do": "look", "turn": 160, "at": "w5"}],
  props=town_hands(*EIGHT), frames=CLOCK_FRAME, life=[3, 2],
  shots=[sh(0, "pip", "close", az=10), sh("w4", "prop:clock", "medium"), sh("w8", "pip", "medium", az=-15)])

# 9 nobody believed him
B("Nobody believed him.", "town_square",
  {"pip": [0, 2, 0], "kai": [-4, 3, 20], "zoe": [4.5, 3, -20]},
  [{"who": "kai", "do": "pose", "pose": "shrug", "at": "w0"},
   {"who": "zoe", "do": "pose", "pose": "shrug", "face": "smug", "at": "w1"},
   {"who": "pip", "do": "face", "face": "sad", "at": "w1"}],
  props=town_hands(*EIGHT), life=[2, 1],
  shots=[sh(0, ["kai", "zoe"], "medium"), sh("w2", "pip", "close")])

# 10 dinner with Grandpa Gary
B("That night at dinner, Grandpa Gary told me something.", "dining_room",
  {"noob": [-4, -10, 0], "gary": [4, -10, 0]},
  [{"who": "noob", "do": "sit", "on": "chair2", "at": 0}, {"who": "gary", "do": "sit", "on": "chair4", "at": 0},
   {"who": "noob", "do": "eat", "item": "cookie", "at": "w1", "until": "w5"},
   {"who": "gary", "do": "point", "xy": [-4, -10], "at": "w6"}],
  props=DINE_CLOCK, look="night", life=[0, 0],
  shots=[sh(0, ["noob", "gary"], "medium"), sh("w5", "gary", "close")])

# 11 "that clock isn't just a clock... whatever it says is the truth"
B("\"That clock isn't just a clock,\" he said. \"Whatever it says is the truth.", "dining_room",
  {"noob": [-4, -10, 0], "gary": [4, -10, 0]},
  [{"who": "noob", "do": "sit", "on": "chair2", "at": 0}, {"who": "gary", "do": "sit", "on": "chair4", "at": 0},
   {"who": "gary", "do": "point", "xy": [-12, -13], "at": "w1"},
   {"who": "gary", "do": "face", "face": "smug", "at": "w9"},
   {"who": "noob", "do": "face", "face": "confused", "at": "w6"}],
  props=DINE_CLOCK, frames=[{"name": "wallclock", "pos": [-12, -12.7, 5.5], "size": [4.2, 1, 4.2]}],
  look="night", life=[0, 0],
  shots=[sh(0, "gary", "close"), sh("w1", "prop:wallclock", "medium"), sh("w6", "noob", "close", az=15),
         sh("w9", "gary", "close", az=-10)])

# 12 "if the clock says you were on time, you were on time"
B("If the clock says you were on time, you were on time.\"", "dining_room",
  {"noob": [-4, -10, 0], "gary": [4, -10, 0]},
  [{"who": "noob", "do": "sit", "on": "chair2", "at": 0}, {"who": "gary", "do": "sit", "on": "chair4", "at": 0},
   {"who": "gary", "do": "nod", "at": "w6"}, {"who": "noob", "do": "pose", "pose": "think", "at": "w2"}],
  props=DINE_CLOCK, frames=[{"name": "wallclock", "pos": [-12, -12.7, 5.5], "size": [4.2, 1, 4.2]}],
  look="night", life=[0, 0],
  shots=[sh(0, "prop:wallclock", "medium"), sh("w3", "gary", "close", az=10), sh("w7", "noob", "close")])

# 13 mom's car wouldn't start
B("The next morning, Mom's car wouldn't start.", "driveway",
  {"mom": [5.5, -4, -20], "noob": [10, 3, -40]},
  [{"who": "mom", "do": "face", "face": "angry", "at": "w4"},
   {"who": "mom", "do": "pose", "pose": "facepalm", "at": "w5"},
   {"who": "noob", "do": "face", "face": "shock", "at": "w5"}],
  props=[{"prop": "car", "name": "car", "pos": [-1, -6, 0], "yaw": 90,
          "path": [[0, -1, -6, 90], ["w4", -1, -6, 90], ["w4+0.1", -1.2, -6, 92], ["w4+0.2", -0.8, -6, 88],
                   ["w4+0.3", -1.15, -6, 91], ["w4+0.4", -0.9, -6, 89], ["w4+0.5", -1, -6, 90]]}],
  sfx=[["thud", "w4", 0.5], ["thud", "w5", 0.4]], life=[0, 0],
  not_shown={"start": "the car shudders and dies"},
  shots=[sh(0, spot(-1, -6), "wide", height="chest"), sh("w4", "mom", "medium", az=-20), sh("w5", "noob", "close")])

# 14 she grabbed my hand and we ran
B("She grabbed my hand and we ran.", "driveway",
  {"mom": [-1.9, -6, 0], "noob": [1.9, -6, 0]},
  [{"who": "mom", "do": "run", "to": [-1.9, 16], "at": "w4"},
   {"who": "noob", "do": "run", "to": [1.9, 16], "at": "w4+0.05"},
   {"who": "noob", "do": "face", "face": "terror", "at": "w4"}],
  props=[{"prop": "car", "name": "car", "pos": [-10, -14, 0], "yaw": 90}], life=[0, 0],
  not_shown={"hand": "side by side, running together"},
  shots=[sh(0, ["mom", "noob"], "medium", follow=True), sh("w4", ["mom", "noob"], "wide", height="ground", follow=True)])

# 15 one block away when the bell rang
B("We were one block away when the bell rang.", "school_front",
  {"mom": [26, -0.5, 90], "noob": [28, 3.5, 90]},
  [{"who": "mom", "do": "run", "to": [4, -0.5], "at": 0}, {"who": "noob", "do": "run", "to": [6, 3.5], "at": 0},
   {"who": "noob", "do": "face", "face": "terror", "at": "w6"}],
  sfx=[["ding", "w6", 0.8], ["ding", "w7", 0.7]], life=[0, 1],
  not_shown={"bell": "the school bell rings (sound)", "block": "running down the sidewalk"},
  shots=[sh(0, "noob", "wide", az=-30, follow=True), sh("w5", "noob", "medium", az=-20, follow=True)])

# 16 I made it through the door. Mom didn't.
B("I made it through the door. Mom didn't.", "school_front",
  {"noob": [6, -30, 90], "mom": [12, -28, 90]},
  [{"who": "noob", "do": "run", "to": [1.5, -34.5], "at": 0},
   {"who": "noob", "do": "hide", "at": "w5"},
   {"who": "mom", "do": "run", "to": [5, -31], "at": 0},
   {"who": "mom", "do": "face", "face": "terror", "at": "w6"}],
  life=[0, 0], not_shown={"door": "the school's glass front doors (part of the set)"},
  shots=[sh(0, spot(3, -32), "wide", height="chest"), sh("w6", "mom", "close")])

# 17 Poof. My mom was a pigeon.
B("Poof. My mom was a pigeon.", "school_front",
  {"mom": [5, -31, 0], "noob": [1.5, -33.5, 0]},
  [{"who": "noob", "do": "hide", "at": 0}, {"who": "noob", "do": "show", "at": "w2"},
   {"who": "mom", "do": "turkey", "id": "momp", "at": "w0"},
   {"who": "noob", "do": "face", "face": "shock", "at": "w2"},
   {"who": "noob", "do": "pose", "pose": "hands_on_head", "at": "w5"}],
  turkeys=[P("momp", 5, -31, 0, 0.5, show="w0", pecks=["w5"])], life=[0, 0],
  shots=[sh(0, spot(5, -31), "medium", height="ground"), sh("w2", "noob", "close"),
         sh("w5", spot(4, -31.5), "medium", height="ground")])

# 18 she landed on my shoulder and cooed
B("She landed on my shoulder and cooed.", "school_front",
  {"noob": [1.5, -30, 0]},
  [{"who": "noob", "do": "face", "face": "sad", "at": "w2"}],
  turkeys=[P("momp", 1.5, -30, 0, 0.5, trail="noob", off=[1.05, 0], perch=True, z_keys=[[0, 7.0], ["w2", 4.05]],
             pecks=["w5"])],
  sfx=[["boing", "w2", 0.3]], life=[0, 0],
  not_shown={"landed": "mom-pigeon drops onto his shoulder"},
  shots=[sh(0, "noob", "medium"), sh("w3", "noob", "close", az=20)])

# 19 then I saw the mayor
B("Then I saw the mayor.", "town_square",
  {"noob": [4, 4, -150], "mayor": [0, -10, 0]},
  [{"who": "noob", "do": "face", "face": "shock", "at": "w2"}],
  turkeys=[P("momp", 4, 4, 0, 0.5, trail="noob", off=[1.05, 0], perch=True, z=4.05)],
  props=town_hands(*EIGHT), life=[2, 1],
  shots=[sh(0, "noob", "close", az=20), sh("w3", "mayor", "medium")])

# 20 standing under the town clock, smiling, with birdseed
B("He was standing under the town clock, smiling, with a bag of birdseed.", "town_square",
  {"mayor": [0, -10, 0]},
  [{"who": "mayor", "do": "face", "face": "smug", "at": "w5"},
   {"who": "mayor", "do": "hold", "item": "birdseed", "at": "w9"}],
  turkeys=flock(20, 6, -5, 5, -9, -6, ["w1", "w9"]),
  props=town_hands(*EIGHT), frames=CLOCK_FRAME + TOWER_FRAME, life=[1, 1],
  shots=[sh(0, "prop:tower", "wide", height="ground"), sh("w5", "mayor", "close"),
         sh("w9", "mayor", "medium", az=15)])

# 21 and a big golden key
B("And a big golden key.", "town_square",
  {"mayor": [0, -10, 0]},
  [{"who": "mayor", "do": "hold", "item": "gold_key", "at": 0, "face": "smug"}],
  props=town_hands(*EIGHT), life=[0, 0],
  shots=[sh(0, "mayor", "close", az=10)])

# 22 that's when I realized. Pip was right.
B("That's when I realized. Pip was right.", "town_square",
  {"noob": [2, 3, 0], "pip": [-2, 3, 0]},
  [{"who": "noob", "do": "face", "face": "shock", "at": "w2"},
   {"who": "pip", "do": "nod", "at": "w5"}, {"who": "pip", "do": "face", "face": "smug", "at": "w4"}],
  turkeys=[P("momp", 2, 3, 0, 0.5, trail="noob", off=[1.05, 0], perch=True, z=4.05)],
  props=town_hands(*EIGHT), life=[2, 1],
  shots=[sh(0, "noob", "close"), sh("w4", "pip", "close", az=-10)])

# 23 the mayor was making the clock fast (winds it forward with the key)
B("The mayor was making the clock fast.", "town_square",
  {"mayor": [0, -10, 0]},
  [{"who": "mayor", "do": "hold", "item": "gold_key", "at": 0},
   {"who": "mayor", "do": "face", "face": "smug", "at": "w3"}],
  props=town_hands(354, 238, keys=[["w3", 354], ["w6", 6]]), frames=CLOCK_FRAME, life=[0, 0],
  sfx=[["ding", "w6", 0.3]],
  shots=[sh(0, "mayor", "medium"), sh("w3", "prop:clock", "medium")])

# 24 every pigeon in the park was a person he made late
B("Every pigeon in the park was a person he made late.", "park",
  {"mayor": [0, 1, 0]},
  [{"who": "mayor", "do": "hold", "item": "birdseed", "at": 0},
   {"who": "mayor", "do": "face", "face": "happy", "at": "w4"}],
  turkeys=flock(24, 14, -10, 10, -1, 6, ["w0", "w5"]),
  life=[1, 1], not_shown={"person": "every pigeon around him", "late": "said, not shown"},
  shots=[sh(0, spot(0, 2), "wide", height="high"), sh("w5", "mayor", "medium", az=-20)])

# 25 he just really likes pigeons
B("He just really likes pigeons.", "park",
  {"mayor": [0, 1, 0]},
  [{"who": "mayor", "do": "face", "face": "love", "at": "w2"},
   {"who": "mayor", "do": "pose", "pose": "both_arms_up", "at": "w3"}],
  turkeys=flock(25, 10, -7, 7, 2.5, 6, ["w0", "w3"]),
  life=[0, 0], shots=[sh(0, "mayor", "close")])

# 26 so I ran
B("So I ran.", "town_square",
  {"noob": [12, 3, 90]},
  [{"who": "noob", "do": "run", "to": [2, 3], "at": 0},
   {"who": "noob", "do": "face", "face": "angry", "at": 0}],
  turkeys=[P("momp", 12, 3, 0, 0.5, trail="noob", off=[1.05, 0], perch=True, z=4.05)],
  props=town_hands(*EIGHT), life=[2, 1],
  shots=[sh(0, "noob", "medium", az=-20, follow=True)])

# 27 the slowest kid in town, ran to the clock tower
B("Me, the slowest kid in town, ran to the clock tower.", "town_square",
  {"noob": [16, 4, 90]},
  [{"who": "noob", "do": "run", "to": [3, -9], "at": 0},
   {"who": "noob", "do": "face", "face": "angry", "at": "w2"}],
  turkeys=[P("momp", 16, 4, 0, 0.5, trail="noob", off=[1.05, 0], perch=True, z=4.05)],
  props=town_hands(*EIGHT), frames=TOWER_FRAME, life=[0, 1],
  shots=[sh(0, "noob", "medium", az=0, follow=True), sh("w6", "prop:tower", "wide", height="ground")])

# 28 the mayor chased me up the stairs
B("The mayor chased me up the stairs.", "town_square",
  {"noob": [3, -6, 90], "mayor": [14, -4, 90]},
  [{"who": "noob", "do": "run", "to": [-2, -11.5], "at": 0},
   {"who": "mayor", "do": "run", "to": [3, -9], "at": 0},
   {"who": "mayor", "do": "face", "face": "angry", "at": 0}],
  turkeys=[P("momp", 3, -6, 0, 0.5, trail="noob", off=[1.05, 0], perch=True, z=4.05)],
  props=town_hands(*EIGHT), life=[0, 0],
  not_shown={"stairs": "the wide stone steps up the clock tower (part of the set)", "up": "running for the steps"},
  shots=[sh(0, "mayor", "medium", az=-30, follow=True), sh("w4", spot(0, -13), "wide", height="chest")])

# 29 Pip tripped him with his backpack
B("Pip tripped him with his backpack.", "town_square",
  {"mayor": [12, -8, 90], "pip": [3, -2, -30]},
  [{"who": "mayor", "do": "run", "to": [-4, -8], "at": 0},
   {"who": "mayor", "do": "fall", "at": "w1+0.3", "face": "shock", "direction": 1},
   {"who": "pip", "do": "face", "face": "smug", "at": "w2"}],
  props=[{"prop": "backpack", "name": "backpack", "pos": [4.5, -8, 0], "yaw": 90}] + town_hands(*EIGHT),
  life=[0, 0],
  shots=[sh(0, ["pip", "prop:backpack"], "medium"), sh("w1", spot(-3, -8), "wide", height="chest")])

# 30 I climbed out onto the giant clock and grabbed the big hand with both arms
CT = dict(cx=0.0, cz=7.2, R=6.5)


def ct_hands(keys=None, minute=40):          # minutes (0-59) -> clock degrees
    return hands(0.0, -1.95, -2.05, 7.2, 6.5, minute * 6, 260, [[t, m * 6] for t, m in (keys or [])],
                 name="big_hand")


def tip(a):                    # minute-hand tip (x, z) at clock angle a (degrees)
    L = 0.85 * 6.5
    return (-L * math.sin(math.radians(-a)) * -1 * -1 * -1, 7.2 + L * math.cos(math.radians(a)))


B("I climbed out onto the giant clock and grabbed the big hand with both arms.", "clock_top",
  {"noob": [-9, 0.5, -90]},
  [{"who": "noob", "do": "walk", "to": [6.6, -0.6], "at": 0},
   {"who": "noob", "do": "face", "face": "terror", "at": "w2"},
   {"who": "noob", "do": "turn", "yaw": 90, "at": "w8"},
   {"who": "noob", "do": "pose", "pose": "hold_forward", "at": "w10", "keep": True},
   {"who": "noob", "do": "face", "face": "angry", "at": "w10"}],
  turkeys=[P("momp", -9, 0.5, 0, 0.5, trail="noob", off=[1.05, 0], perch=True, z=4.05)],
  props=ct_hands(), frames=[{"name": "clockface", "pos": [0, -2.4, 0.7], "size": [13, 1, 13]}], life=[0, 0],
  not_shown={"giant": "the giant clock face", "climbed": "walking out on the ledge high above town"},
  shots=[sh(0, "noob", "wide", az=-40, follow=True), sh("w5", "prop:clockface", "wide"),
         sh("w9+0.3", "noob", "medium", az=-45)])

# 31 I pulled it back. One minute. Two. Three. Four.
B("I pulled it back. One minute. Two. Three. Four.", "clock_top",
  {"noob": [6.6, -0.6, 90]},
  [{"who": "noob", "do": "pose", "pose": "hold_forward", "at": 0, "keep": True},
   {"who": "noob", "do": "face", "face": "angry", "at": 0},
   {"who": "noob", "do": "walk", "to": [5.0, -0.6], "at": "w4"},
   {"who": "noob", "do": "face", "face": "scream", "at": "w8"}],
  turkeys=[P("momp", 6.6, -0.6, 0, 0.5, trail="noob", off=[1.05, 0], perch=True, z=4.05)],
  props=ct_hands(keys=[["w4", 40], ["w4+0.25", 39], ["w6", 39], ["w6+0.25", 38], ["w7", 38], ["w7+0.25", 37],
                       ["w8", 37], ["w8+0.25", 36]]),
  frames=[{"name": "clockface", "pos": [0, -2.4, 0.7], "size": [13, 1, 13]}],
  sfx=[["thud", "w4", 0.5], ["thud", "w6", 0.5], ["thud", "w7", 0.5], ["thud", "w8", 0.6]], life=[0, 0],
  not_shown={"minute": "the big hand clunks back a minute at a time"},
  shots=[sh(0, "noob", "close", az=-45), sh("w3", "prop:clockface", "wide"),
         sh("w6", "noob", "medium", az=-40), sh("w8", "prop:clockface", "medium")])

# 32 Ding. The bell rang again, right on time.
B("Ding. The bell rang again, right on time.", "town_square",
  {"pip": [-2, 3, 0], "kai": [3, 4, -20]},
  [{"who": "pip", "do": "look", "turn": 160, "at": "w1"},
   {"who": "kai", "do": "shock", "at": "w0"}],
  props=town_hands(336, 238), frames=CLOCK_FRAME,
  sfx=[["ding", "w0", 0.9], ["ding", "w3", 0.7]], life=[3, 2],
  not_shown={"bell": "the tower bell rings (sound) over the clock"},
  shots=[sh(0, "prop:clock", "medium"), sh("w4", "kai", "close")])

# 33 every pigeon in the park went poof, back into a person
PARK_PEOPLE = {"zoe": [-6, 1, 20], "theo": [-2, 3, 0], "lily": [2.5, 1.5, -10], "dex": [6.5, 3, -30],
               "doctor": [-9.5, 4, 30], "kai": [9.5, 1, -40]}
B("And every pigeon in the park went poof, back into a person.", "park",
  dict(PARK_PEOPLE),
  [{"who": w, "do": "unturkey", "id": "pp_" + w, "at": "w5+%.2f" % (0.12 * i)} for i, w in enumerate(PARK_PEOPLE)] +
  [{"who": w, "do": "face", "face": "joy", "at": "w7"} for w in PARK_PEOPLE],
  turkeys=[P("pp_" + w, xy[0], xy[1], xy[2], 0.45, hide="w5+%.2f" % (0.12 * i)) for i, (w, xy) in
           enumerate(PARK_PEOPLE.items())] + flock(33, 6, -14, 14, -2, 6, ["w0", "w3"]),
  life=[0, 0],
  shots=[sh(0, spot(0, 2), "wide", height="high"), sh("w5", spot(0, 2), "wide", height="chest"),
         sh("w8", "theo", "close")])

# 34 two hundred dentists. The bus driver.
B("Two hundred dentists. The bus driver.", "school_front",
  {"doctor": [-3, 1.5, 15], "doctor_suit": [2, 1.5, -15], "dad": [10, -1, -30]},
  [{"who": "doctor", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w0"},
   {"who": "doctor_suit", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w1"},
   {"who": "dad", "do": "wave", "at": "w3", "face": "joy"}],
  props=[{"bus": True, "name": "bus", "pos": [8, -9.5], "yaw": 0, "sfx": False}],
  followers=[{"leader": "doctor", "n": 8, "cols": 4, "gap": 4.0, "back": 3.5, "row": 4.0, "gait": "walk",
              "avatars": ["doctor", "doctor_suit"]}],
  life=[0, 0], not_shown={"two hundred": "a crowd of dentists", "driver": "the driver waves by his bus"},
  shots=[sh(0, "doctor", "wide", height="high"), sh("w3", "dad", "medium", az=-15)])

# 35 and my mom, still sitting on my shoulder. She was very heavy.
B("And my mom, still sitting on my shoulder. She was very heavy.", "town_square",
  {"noob": [0, 2, 0], "mom": [0.3, 1.3, 0]},
  [{"who": "mom", "do": "fly", "h": 4.7, "dur": 0.01, "at": 0},
   {"who": "mom", "do": "face", "face": "joy", "at": "w1"},
   {"who": "noob", "do": "face", "face": "dizzy", "at": "w7"},
   {"who": "noob", "do": "sink", "by": 0.6, "at": "w10", "slam": True}],
  props=town_hands(336, 238), life=[2, 1],
  not_shown={"sitting": "mom perched on top of him", "shoulder": "mom perched on top of him"},
  shots=[sh(0, "noob", "medium"), sh("w7", "noob", "close", az=10)])

# 36 the mayor was eight seconds late to his own town meeting
B("And the mayor? He was eight seconds late to his own town meeting.", "town_square",
  {"mayor": [16, 4, 90], "gary": [-4, 1, 20], "pip": [-1, 3, 0], "noob": [2.5, 2, -10]},
  [{"who": "mayor", "do": "run", "to": [6, 4], "at": 0},
   {"who": "mayor", "do": "face", "face": "terror", "at": "w4"},
   {"who": "mayor", "do": "turkey", "id": "mayp", "at": "w12"},
   {"who": "gary", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": "w5"},
   {"who": "pip", "do": "face", "face": "joy", "at": "w12+0.3"}],
  turkeys=[P("mayp", 6, 4, 90, 0.5, trail="mayor", show="w12")],
  props=town_hands(336, 238), sfx=[["ding", "w11", 0.7]], life=[0, 0],
  followers=[{"leader": "gary", "n": 8, "cols": 4, "gap": 4.0, "back": 3.5, "row": 4.0, "gait": "walk"}],
  not_shown={"meeting": "the townspeople gathered in the square", "eight": "the bell rings as he arrives"},
  shots=[sh(0, "mayor", "medium", az=-25, follow=True), sh("w5", "gary", "medium"),
         sh("w11", spot(6, 4), "medium", height="ground")])

# 37 now he lives in the park
B("Now he lives in the park.", "park",
  {},
  turkeys=[P("mayp", 0, 2, 0, 0.5, pecks=["w1", "w4"])] + flock(37, 8, -8, 8, -1, 5, ["w0", "w3"]),
  life=[1, 1],
  shots=[sh(0, spot(0, 2), "medium", height="ground")])

plan = {"cast": {"noob": "noob", "pip": "remy", "mom": "mom", "gary": "gary", "kai": "kai", "mayor": "mayor",
                 "dex": "dex", "lily": "lily", "theo": "theo", "zoe": "zoe", "doctor": "doctor",
                 "doctor_suit": "doctor_suit", "dad": "dad"},
        "belly": False, "beats": beats}
json.dump(plan, open(OUT, "w"), indent=1)
print(len(beats), "beats")
