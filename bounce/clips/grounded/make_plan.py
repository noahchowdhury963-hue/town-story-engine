"""Writes bounce/clips/grounded/plan.json (staging for "GROUNDED")."""
import json, sys

OUT = sys.argv[1]
H = 3.2          # normal flying height
TOP = -4.5       # standing on top of the bleachers (negative sink = raised)
BL = [0, -5.5]   # bleachers centre (school_front, in front of the school)

beats = []


def B(text, set_, place, do=(), **kw):
    b = {"text": text, "set": set_, "place": place, "do": list(do)}
    b.update(kw)
    beats.append(b)
    return b


def flyer(who, t, h=H):
    return {"who": who, "do": "fly", "h": h, "at": t}


# 0 hook: kids flying to school; one can't keep up, drops, starts sinking
B("In this town, everyone can fly. If you can't, you get grounded. Forever.", "school_front",
  {"kai": [-14, -3.0, -90], "lily": [-18, -1.8, -90], "zoe": [-22, -3.8, -90], "dex": [-3, 2.0, 0]},
  [{"who": "kai", "do": "run", "to": [16, -3.0], "at": 0}, {"who": "lily", "do": "run", "to": [12, -1.8], "at": 0},
   {"who": "zoe", "do": "run", "to": [8, -3.8], "at": 0},
   {"who": "dex", "do": "pose", "pose": "both_arms_up", "face": "scream", "at": "w7"},
   {"who": "dex", "do": "land", "at": "w8"},
   {"who": "dex", "do": "sink", "to": 1.2, "at": "w11", "slam": True},
   {"who": "dex", "do": "face", "face": "terror", "at": "w11"}],
  flying={"kai": H, "lily": H + 0.8, "zoe": H - 0.4, "dex": H},
  life=[0, 0])

# 1 grounded means the ground eats you
B("And grounded means the ground eats you.", "school_front",
  {"dex": [-3, 2.0, 0, 1.2], "mia": [3.5, -1.0, 0]},
  [{"who": "dex", "do": "face", "face": "terror", "at": 0},
   {"who": "dex", "do": "sink", "to": 7.0, "at": "w5", "slam": True, "dur": 0.6},
   {"who": "mia", "do": "shock", "at": "w5+0.2"}],
  flying={"mia": 1.6}, life=[0, 1])

# 2 Jax got tired, landed, swallowed
B("Jax got tired once. He landed for one second. Just one. The sidewalk swallowed him whole.", "school_front",
  {"jax": [-6, 1.0, -90], "ivy": [9, -2.0, 0]},
  [{"who": "jax", "do": "walk", "to": [-1, 1.0], "at": 0},
   {"who": "jax", "do": "face", "face": "sleep", "at": "w2"},
   {"who": "jax", "do": "land", "at": "w4"},
   {"who": "jax", "do": "face", "face": "shock", "at": "w9"},
   {"who": "jax", "do": "sink", "to": 7.0, "at": "w12", "slam": True, "dur": 0.5},
   {"who": "ivy", "do": "pose", "pose": "hands_on_face", "face": "terror", "at": "w12+0.2"}],
  flying={"jax": H, "ivy": 2.0}, life=[0, 1])

# 3 knocking under the bus stop
B("You can still hear him knocking under the bus stop.", "school_front",
  {"jax": [-1, 1.0, 0, 6.5], "ivy": [2.5, 2.0, 0], "theo": [-4.5, 2.5, 0]},
  [{"who": "ivy", "do": "look", "turn": 10, "nod": 25, "at": 0},
   {"who": "theo", "do": "shock", "at": "w5"}],
  sfx=[["thud", "w5", 0.6], ["thud", "w6", 0.6], ["thud", "w7", 0.6]], bus="w6", life=[0, 1])

# 4 me: never flown
B("I'm Leo. And I've never flown a day in my life.", "driveway",
  {"leo": [0, 2, 0]},
  [{"who": "leo", "do": "wave", "at": 0},
   {"who": "leo", "do": "hop", "at": "w5"},
   {"who": "leo", "do": "hop", "at": "w7"},
   {"who": "leo", "do": "face", "face": "sad", "at": "w9"}],
  life=[0, 0])

# 5 only Pip knows
B("Only one person knows. Pip, my best friend.", "driveway",
  {"leo": [-1.5, 2, 15], "pip": [2, 2, -15, -4.0]},
  [{"who": "pip", "do": "sink", "to": 0, "at": "w2", "dur": 0.6},
   {"who": "pip", "do": "wave", "at": "w4"},
   {"who": "leo", "do": "face", "face": "happy", "at": "w5"}],
  life=[0, 0])

# 6 Pip flies under me holding my sneakers
B("Every morning, he flies right under me and holds up my sneakers. From below, it looks like I'm flying.",
  "school_front",
  {"leo": [-10, 3.0, -90], "pip": [-10.2, -1.2, -90]},
  [{"who": "leo", "do": "walk", "to": [6, 3.0], "at": 0},
   {"who": "pip", "do": "walk", "to": [5.8, -1.2], "at": 0},
   {"who": "pip", "do": "pose", "pose": "both_arms_up", "face": "pain", "at": 0, "keep": True},
   {"who": "leo", "do": "face", "face": "smug", "at": "w13"}],
  flying={"leo": 4.4, "pip": 1.0}, life=[0, 1])

# 7 the mayor checks everyone's flying
B("Fun fact: the mayor checks everyone's flying, every single morning.", "school_front",
  {"mayor": [2, 1.5, -20], "kai": [-12, -2.5, -90], "lily": [-16, -2.5, -90], "mia": [-20, -2.5, -90]},
  [{"who": "kai", "do": "walk", "to": [12, -2.5], "at": 0},
   {"who": "lily", "do": "walk", "to": [8, -2.5], "at": 0},
   {"who": "mia", "do": "walk", "to": [4, -2.5], "at": 0},
   {"who": "mayor", "do": "pose", "pose": "arms_crossed", "face": "sus", "at": "w2", "keep": True},
   {"who": "mayor", "do": "point", "xy": [-3, -0.5], "at": "w5"}],
  flying={"kai": H, "lily": H, "mia": H}, life=[0, 0])

# 8 nobody has seen the mayor fly
B("But nobody has ever seen the mayor fly. He says he's too important.", "school_front",
  {"mayor": [0, 1.0, 0], "zoe": [-4, 2.5, 30], "ben": [4, 2.5, -30]},
  [{"who": "zoe", "do": "look", "turn": 20, "at": "w2"},
   {"who": "mayor", "do": "pose", "pose": "hips", "face": "smug", "at": "w8", "keep": True}],
  flying={"zoe": 2.4, "ben": 2.8}, life=[0, 1])

# 9 Pip sneezed, I dropped, the mayor saw
B("Then on Tuesday, Pip sneezed. I dropped three feet. The mayor saw.", "school_front",
  {"leo": [-1, 2.4, 0], "pip": [-1.2, 0.4, 0], "mayor": [6, 0.5, -20]},
  [{"who": "pip", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": "w4"},
   {"who": "pip", "do": "land", "at": "w4"},
   {"who": "leo", "do": "fly", "h": 1.6, "at": "w5", "dur": 0.25},
   {"who": "leo", "do": "face", "face": "scream", "at": "w5"},
   {"who": "mayor", "do": "shock", "at": "w10"},
   {"who": "mayor", "do": "point", "xy": [-1, 2.0], "face": "evil", "at": "w11"}],
  flying={"leo": 4.4, "pip": 1.0}, life=[0, 0])

# 10 the announcement: a thousand dollars
B("The next day, he made an announcement. Whoever finds the walker gets a thousand dollars.", "school_front",
  {"mayor": [0, 0.0, 0], "kai": [-5, 3.0, 30], "lily": [5, 3.0, -30], "leo": [-10, 3.5, 20]},
  [{"who": "mayor", "do": "face", "face": "talk", "at": 0},
   {"who": "mayor", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w13"},
   {"who": "kai", "do": "shock", "at": "w14"},
   {"who": "leo", "do": "face", "face": "worried", "at": "w9"}],
  props=[{"prop": "microphone", "name": "microphone", "pos": [1.3, 0.8, 0], "yaw": 0}],
  flying={"kai": 1.5, "lily": 1.8, "leo": 1.2},
  not_shown={"dollars": "the reward is said by the mayor; no money prop exists"},
  life=[0, 1])

# 11 Pip: skateboard, looks at the money, at me, points
B("Pip has been saving for a skateboard for three years. He looked at the money. Then he looked at me. Then he pointed.",
  "school_front",
  {"pip": [0, 1.5, 0], "leo": [-5, 2.5, 20], "mayor": [6, -1.0, 0]},
  [{"who": "pip", "do": "face", "face": "love", "at": "w4"},
   {"who": "pip", "do": "turn", "yaw": -60, "at": "w10"},
   {"who": "pip", "do": "face", "face": "sus", "at": "w12"},
   {"who": "pip", "do": "turn", "yaw": 30, "at": "w15"},
   {"who": "leo", "do": "face", "face": "worried", "at": "w16"},
   {"who": "pip", "do": "point", "xy": [-5, 2.5], "face": "evil", "at": "w19"},
   {"who": "leo", "do": "face", "face": "shock", "at": "w19+0.2"}],
  props=[{"prop": "skateboard", "name": "skateboard", "pos": [1.8, 2.6, 0], "yaw": 70}],
  not_shown={"money": "the reward is spoken; Pip looks toward the mayor who offered it"},
  life=[0, 0])

# 12 the whole town flew to the school; up the bleachers
B("The whole town flew to the school. The mayor marched me up the bleachers. To the very top.", "school_front",
  {"kai": [-16, 3.0, -90], "lily": [-20, 2.0, -90], "mia": [16, 3.0, 90], "ben": [20, 2.0, 90],
   "leo": [-2.0, 1.0, 180], "mayor": [1.5, 1.0, 180]},
  [{"who": "kai", "do": "walk", "to": [-6, 3.0], "at": 0}, {"who": "lily", "do": "walk", "to": [-9, 2.0], "at": 0},
   {"who": "mia", "do": "walk", "to": [6, 3.0], "at": 0}, {"who": "ben", "do": "walk", "to": [9, 2.0], "at": 0},
   {"who": "leo", "do": "face", "face": "worried", "at": "w7"},
   {"who": "leo", "do": "sink", "to": -2.2, "at": "w8", "dur": 0.8},
   {"who": "mayor", "do": "sink", "to": -2.2, "at": "w8", "dur": 0.8},
   {"who": "leo", "do": "sink", "to": TOP, "at": "w13", "dur": 0.8},
   {"who": "mayor", "do": "sink", "to": TOP, "at": "w13", "dur": 0.8}],
  props=[{"prop": "bleachers", "name": "bleachers", "pos": [0, -3.5, 0], "yaw": 0}],
  flying={"kai": 2.5, "lily": 3.0, "mia": 2.5, "ben": 3.0}, life=[0, 0])

# 13 fly or get grounded; Pip looks away; forty feet
B('"Fly," he said. "Or get grounded." I looked at Pip. He looked away. I looked down. Forty feet.', "school_front",
  {"leo": [-2.2, -4.0, 0, TOP], "mayor": [2.6, -4.0, -20, TOP], "pip": [-6, 3.0, 0]},
  [{"who": "mayor", "do": "point", "xy": [-2.2, -4.0], "face": "evil", "at": 0},
   {"who": "leo", "do": "look", "turn": -20, "at": "w6"},
   {"who": "pip", "do": "look", "turn": -70, "at": "w10"},
   {"who": "leo", "do": "look", "nod": 30, "at": "w12"},
   {"who": "leo", "do": "face", "face": "terror", "at": "w15"}],
  props=[{"prop": "bleachers", "name": "bleachers", "pos": [0, -3.5, 0], "yaw": 0}],
  flying={"pip": 2.0}, life=[0, 0])

# 14 the realisation: never seen the mayor's feet leave the ground
B("That's when I realized something. In my whole life, I'd never seen the mayor's feet leave the ground. Not once.",
  "school_front",
  {"leo": [-2.2, -4.0, 0, TOP], "mayor": [2.6, -4.0, -20, TOP]},
  [{"who": "leo", "do": "pose", "pose": "think", "face": "sus", "at": "w1"},
   {"who": "leo", "do": "face", "face": "smug", "at": "w19"}],
  props=[{"prop": "bleachers", "name": "bleachers", "pos": [0, -3.5, 0], "yaw": 0}],
  life=[0, 0])

# 15 you first, Mayor
B('So I turned around. "You first, Mayor. Show us how."', "school_front",
  {"leo": [-2.2, -4.0, 0, TOP], "mayor": [2.6, -4.0, -20, TOP]},
  [{"who": "leo", "do": "turn", "yaw": -60, "at": "w2"},
   {"who": "leo", "do": "point", "xy": [2.6, -4.0], "face": "smug", "at": "w4"},
   {"who": "mayor", "do": "face", "face": "shock", "at": "w6"}],
  props=[{"prop": "bleachers", "name": "bleachers", "pos": [0, -3.5, 0], "yaw": 0}],
  life=[0, 0])

# 16 the crowd chants
B('The crowd went quiet. Then one kid started chanting. Then everyone. "Mayor! Mayor! Mayor!"', "school_front",
  {"kai": [-7, 3.0, 0], "lily": [-2.5, 4.0, 0], "mia": [2.5, 4.0, 0], "ben": [7, 3.0, 0], "zoe": [-11.5, 3.5, 0],
   "mayor": [2.6, -4.0, 0, TOP]},
  [{"who": "kai", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w5"},
   {"who": "lily", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w9"},
   {"who": "mia", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w9+0.15"},
   {"who": "ben", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w9+0.3"},
   {"who": "zoe", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w10"},
   {"who": "mayor", "do": "face", "face": "worried", "at": "w9"}],
  props=[{"prop": "bleachers", "name": "bleachers", "pos": [0, -3.5, 0], "yaw": 0}],
  flying={"kai": 1.5, "lily": 2.2, "mia": 2.2, "ben": 1.5, "zoe": 2.8},
  followers=[{"leader": "ben", "n": 12, "cols": 4, "gap": 3.8, "back": 3.2, "row": 3.4}],
  life=[0, 0])

# 17 he flapped, dropped like a rock
B("He stepped to the edge. He flapped his arms. He dropped like a rock.", "school_front",
  {"mayor": [2.6, -4.0, 0, TOP], "leo": [-2.2, -4.0, 0, TOP]},
  [{"who": "mayor", "do": "walk", "to": [2.6, -2.5], "at": 0},
   {"who": "mayor", "do": "pose", "pose": "both_arms_up", "face": "scream", "at": "w6"},
   {"who": "mayor", "do": "pose", "pose": "wave", "face": "scream", "at": "w7"},
   {"who": "mayor", "do": "sink", "to": 0, "at": "w12", "dur": 0.35},
   {"who": "mayor", "do": "fall", "at": "w13", "face": "pain"},
   {"who": "leo", "do": "face", "face": "shock", "at": "w13"}],
  props=[{"prop": "bleachers", "name": "bleachers", "pos": [0, -3.5, 0], "yaw": 0}],
  life=[0, 0])

# 18 the ground opened up. Gulp. Gone.
B("The ground opened up. Gulp. Gone.", "school_front",
  {"mayor": [1.8, 1.5, 0], "kai": [-4.5, 3.0, 0], "mia": [5.5, 3.5, 0]},
  [{"who": "mayor", "do": "face", "face": "terror", "at": 0},
   {"who": "mayor", "do": "sink", "to": 1.5, "at": "w2", "slam": True},
   {"who": "mayor", "do": "sink", "to": 7.0, "at": "w4", "dur": 0.35, "slam": True},
   {"who": "kai", "do": "shock", "at": "w4+0.2"}, {"who": "mia", "do": "shock", "at": "w5"}],
  flying={"kai": 1.8, "mia": 2.2}, life=[0, 0])

# 19 the thousand dollars went with him
B("The thousand dollars went with him.", "school_front",
  {"mayor": [1.8, 1.5, 0, 7.0], "pip": [-1.5, 3.0, 20]},
  [{"who": "pip", "do": "pose", "pose": "hands_on_head", "face": "cry", "at": "w1"}],
  not_shown={"dollars": "the reward went down the hole with the mayor; Pip cries over it"},
  life=[0, 0])

# 20 Pip got grounded too. By his mom.
B("And Pip? Pip got grounded too. By his mom.", "driveway",
  {"pip": [-2.2, 2.0, 10], "mom": [2.6, 1.0, -15]},
  [{"who": "pip", "do": "face", "face": "sad", "at": 0},
   {"who": "mom", "do": "pose", "pose": "hips", "face": "angry", "at": "w2", "keep": True},
   {"who": "mom", "do": "point", "xy": [0, -12], "face": "furious", "at": "w6"},
   {"who": "pip", "do": "face", "face": "sob", "at": "w7"}],
  not_shown={"grounded": "here 'grounded' is the parent kind: mom sends Pip inside (the pun)"},
  life=[0, 0])

def sh(at, on, size="medium", az=0, height="chest", **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


def spot(x, y):
    return {"x": x, "y": y, "yaw": 0}


SHOTS = {
    0: [sh(0, "dex", "wide", az=-20), sh("w5", "dex"), sh("w11", "dex", "close")],
    1: [sh(0, "dex"), sh("w5", spot(-3, 2), "medium")],
    4: [sh(0, "leo"), sh("w5", "leo", "wide"), sh("w9", "leo", "close")],
    2: [sh(0, "jax", az=-40, follow=True), sh("w4", "jax", az=-30), sh("w9", "jax", "close", az=-30),
        sh("w12", spot(-1, 1), "medium")],
    6: [sh(0, "leo", "wide", az=-45, follow=True), sh("w8", "pip", az=-40, follow=True),
        sh("w13", "leo", az=-40, follow=True)],
    8: [sh(0, "mayor"), sh("w2", "zoe"), sh("w7", "mayor", "close")],
    9: [sh(0, "leo", "wide"), sh("w4", "pip"), sh("w5", "leo"), sh("w9", "mayor")],
    10: [sh(0, "mayor"), sh("w7", "leo", "close"), sh("w11", "mayor", "close"), sh("w14", ["kai", "lily"], "wide", world_az=True)],
    11: [sh(0, "pip"), sh("w4", ["pip", "prop:skateboard"]), sh("w10", "pip", "close"), sh("w16", "pip", "close"),
         sh("w19", ["pip", "leo"], "wide", world_az=True)],
    13: [sh(0, "mayor"), sh("w6", "leo", "close"), sh("w8", "pip"), sh("w12", "leo", "close"),
         sh("w15", spot(0, 1), "wide", height="top")],
    14: [sh(0, "leo", "close"), sh("w7", "mayor", height="ground"), sh("w17", "leo", "close")],
    15: [sh(0, "leo"), sh("w3", "leo", "close"), sh("w6", "mayor", "close")],
    16: [sh(0, spot(0, 3), "wide"), sh("w5", "kai"), sh("w9", spot(0, 3.5), "wide"), sh("w11", "mayor")],
    17: [sh(0, "mayor"), sh("w6", "mayor"), sh("w12", "mayor", "wide", height="high")],
    18: [sh(0, "mayor"), sh("w2", spot(1.8, 1.5), "wide", height="high"), sh("w4", spot(1.8, 1.5))],
    20: [sh(0, "pip", "close"), sh("w2", "mom"), sh("w6", ["pip", "mom"], world_az=True)],
}
for i, v in SHOTS.items():
    beats[i]["shots"] = v

json.dump({"cast": {"leo": "red", "pip": "milo", "mayor": "mayor", "jax": "jax", "mom": "mom", "kai": "kai",
                    "lily": "lily", "zoe": "zoe", "dex": "dex", "mia": "mia", "ivy": "ivy", "theo": "theo",
                    "ben": "ben"},
           "belly": False, "beats": beats}, open(OUT, "w"), indent=1)
print(len(beats), "beats")
