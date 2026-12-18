"""Writes bounce/clips/never_run/plan.json (staging for "Never RUN")."""
import json, sys

OUT = sys.argv[1]
SC = 3.2
beats = []


def B(text, set_, place, do=(), **kw):
    b = {"text": text, "set": set_, "place": place, "do": list(do)}
    b.update(kw)
    beats.append(b)
    return b


def G(x, y, yaw=0, style="gatekeeper", **kw):
    d = {"id": "giant", "at": [x, y, yaw], "style": style, "scale": SC}
    d.update(kw)
    return d


def face_box(x, y, name="gface"):        # the giant's face (as in gktest)
    return {"name": name, "pos": [x, y + 1.8 * SC, 6.0 * SC], "size": [2.4 * SC, 2.0 * SC, 2.0 * SC]}


def body_box(x, y, name="gbody"):
    return {"name": name, "pos": [x, y, 0], "size": [4.0 * SC, 2.5 * SC, 7.4 * SC]}


def sh(at, on, size="medium", az=0, height="chest", **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


def spot(x, y):
    return {"x": x, "y": y, "yaw": 0}


DOORS_OPEN = [{"prop": "maze_door", "name": "doorL", "pos": [-10.6, -15.5, 0], "yaw": 0},
              {"prop": "maze_door", "name": "doorR", "pos": [10.6, -15.5, 0], "yaw": 0}]

# 0 hook: the giant comes out of the gate, kids scatter
B("In this town, a giant lives in the maze. Every year, he takes one kid. Nobody comes back.", "maze_gate",
  {"kai": [-4, -2, 180], "lily": [3, -1, 180], "zoe": [-1.5, 3, 0]},
  [{"who": "kai", "do": "face", "face": "terror", "at": "w4"},
   {"who": "kai", "do": "run", "to": [-14, 10], "at": "w9"},
   {"who": "lily", "do": "run", "to": [14, 9], "at": "w9+0.2"},
   {"who": "zoe", "do": "pose", "pose": "hands_on_face", "face": "scream", "at": "w9"}],
  turkeys=[G(0, -26, walk=[["w2", 0, -12]], pecks=["w10"])],
  frames=[face_box(0, -12)], props=DOORS_OPEN, look="dusk", life=[0, 0],
  shots=[sh(0, "zoe", "wide", az=0, height="ground"), sh("w8", "prop:gface", "medium"),
         sh("w13", "zoe", "close")])

# 1 the maze wraps around the town (aerial)
B("The maze wraps all the way around our town.", "maze_aerial", {},
  frames=[{"name": "maze_ring", "pos": [0, 0, 0], "size": [470, 470, 36]}], life=[0, 0],
  shots=[sh(0, "prop:maze_ring", "wide", height="top")])

# 2 walls move at night, scraping
B("Its walls move at night. You can hear them scraping while you sleep.", "maze_hall",
  {"theo": [0, 6, 0]},
  [{"who": "theo", "do": "shock", "at": "w4"}, {"who": "theo", "do": "look", "turn": -60, "at": "w7"}],
  props=[{"prop": "maze_slab", "name": "slab", "pos": [-18, -6, 0], "yaw": 90,
          "path": [["w1", -18, -6, 90], ["w8", -2, -6, 90]]}],
  sfx=[["metal_heavy", "w3", 0.5], ["metal_heavy", "w7", 0.5]],
  not_shown={"sleep": "night in the maze; the scraping walls are the picture"}, life=[0, 0],
  shots=[sh(0, "theo", "wide", az=30), sh("w4", "theo", "close"), sh("w7", "prop:slab", "wide", az=20)])

# 3 Tommy taken last year; his mom leaves pizza
B("Last year, he took Tommy Briggs. Tommy's mom still leaves a pizza at the gate every Friday. Just in case.",
  "maze_gate",
  {"tommy": [0, -3, 0], "tmom": [-6, 6, 180]},
  [{"who": "tommy", "do": "face", "face": "terror", "at": "w2"},
   {"who": "tommy", "do": "hide", "at": "w5"},
   {"who": "tmom", "do": "walk", "to": [-1, -9], "at": "w6"},
   {"who": "tmom", "do": "face", "face": "sad", "at": "w9"}],
  props=[{"prop": "pizza_box", "name": "pizza", "pos": [-1, -11, 0], "yaw": 0, "show": "w9"}] + DOORS_OPEN,
  turkeys=[G(0, -9, pecks=["w3"], hide="w5")],
  frames=[face_box(0, -9)], look="dusk", life=[0, 0],
  shots=[sh(0, "tommy", "wide", az=0, height="ground"), sh("w5", "tmom", az=20, follow=True),
         sh("w13", "prop:pizza", "medium", az=180), sh("w17", "tmom", "close", az=0)])

# 4 only grandpa Gary came back
B("Only one person ever came back out. My grandpa Gary. He went in when he was ten. He came out the next morning.",
  "maze_gate",
  {"gary": [0, 0, 0]},
  [{"who": "gary", "do": "face", "face": "smug", "at": "w7"},
   {"who": "gary", "do": "pose", "pose": "think", "at": "w10"}],
  props=DOORS_OPEN, look="day", life=[0, 2],
  shots=[sh(0, "gary", "wide"), sh("w6", "gary", "close"), sh("w10", "gary", az=-30)])

# 5 won't say how; rocks in his chair; "Never run."
B('He won\'t say how. He just rocks in his chair and says one thing. "Never run."', "driveway",
  {"gary": [0, 1, 0], "leo": [-4, 3, 30]},
  [{"who": "gary", "do": "rock_race", "to": [0, 2.5], "dur": 6.0, "at": "w3"},
   {"who": "leo", "do": "face", "face": "sus", "at": "w9"},
   {"who": "gary", "do": "face", "face": "angry", "at": "w12"}],
  not_shown={"run": "Grandpa's warning: nobody runs"}, life=[0, 0],
  shots=[sh(0, "gary"), sh("w6", "gary", "wide"), sh("w12", "gary", "close")])

# 6 I'm Leo, the slowest kid
B("I'm Leo. I'm the slowest kid in town. I came last in every race since kindergarten.", "maze_gate",
  {"leo": [-6, -6, -90], "kai": [-6, -1.5, -90], "lily": [-6, -10.5, -90]},
  [{"who": "kai", "do": "run", "to": [14, -1.5], "at": "w5"},
   {"who": "lily", "do": "run", "to": [14, -10.5], "at": "w5"},
   {"who": "leo", "do": "walk", "to": [2, -6], "at": "w5"},
   {"who": "leo", "do": "face", "face": "pain", "at": "w9"}],
  props=DOORS_OPEN, look="day", life=[0, 0],
  shots=[sh(0, "leo", az=20), sh("w5", "leo", "wide", az=-50, follow=True), sh("w10", "leo", "close", az=-20)])

# 7 Pip is the fastest
B("My best friend Pip is the fastest. He's never lost a race in his life.", "maze_gate",
  {"pip": [-14, -5, -90], "leo": [6, 1, -20]},
  [{"who": "pip", "do": "run", "to": [3, -5], "at": 0},
   {"who": "pip", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w8"},
   {"who": "leo", "do": "face", "face": "happy", "at": "w9"}],
  props=DOORS_OPEN, look="day", life=[0, 0],
  shots=[sh(0, "pip", "wide", az=-15, follow=True), sh("w7", "pip", "close")])

# 8 first night of fall, the gate opens, kids lined up
B("Every year, on the first night of fall, the gate opens. The whole town lines up the kids.", "maze_gate",
  {"leo": [-6, -3, 0], "pip": [-2, -3, 0], "kai": [2, -3, 0], "lily": [6, -3, 0], "zoe": [-10, -3, 0],
   "rosa": [-15, 9, 180], "tmom": [15, 9, 180]},
  [{"who": "leo", "do": "face", "face": "worried", "at": "w12"},
   {"who": "pip", "do": "face", "face": "worried", "at": "w13"}],
  props=[{"prop": "maze_door", "name": "doorL", "pos": [-3.6, -15.5, 0], "yaw": 0,
          "path": [["w7", -3.6, -15.5, 0], ["w9", -10.6, -15.5, 0]]},
         {"prop": "maze_door", "name": "doorR", "pos": [3.6, -15.5, 0], "yaw": 0,
          "path": [["w7", 3.6, -15.5, 0], ["w9", 10.6, -15.5, 0]]}],
  sfx=[["metal_heavy", "w8", 0.7]], look="night", life=[0, 0],
  not_shown={"fall": "the season (autumn night), not a fall"},
  shots=[sh(0, spot(0, -14), "wide", az=180), sh("w10", spot(0, -3), "wide"), sh("w13", "leo", az=20)])

# 9 the giant walks down the line, sniffs every kid
B("The giant walks down the line, slowly. He sniffs every single kid.", "maze_gate",
  {"leo": [-6, -3, 0], "pip": [-2, -3, 0], "kai": [2, -3, 0], "lily": [6, -3, 0], "zoe": [-10, -3, 0]},
  [{"who": "kai", "do": "face", "face": "terror", "at": "w4"},
   {"who": "lily", "do": "face", "face": "scared", "at": "w2"},
   {"who": "zoe", "do": "face", "face": "terror", "at": "w9"}],
  turkeys=[G(14, -9, -90, walk=[["w1", 2, -9]], pecks=["w7", "w9"])],
  frames=[face_box(4, -9)], props=DOORS_OPEN, look="night", life=[0, 0],
  shots=[sh(0, spot(4, -3), "wide", az=-30), sh("w6", "lily", "close", az=-20), sh("w9", "kai", "close")])

# 10 he sniffed me twice, kept walking
B("This year, he sniffed me. Twice. Then he kept walking.", "maze_gate",
  {"leo": [-6, -3, 0], "pip": [-2, -3, 0]},
  [{"who": "leo", "do": "face", "face": "terror", "at": "w2"},
   {"who": "leo", "do": "face", "face": "relieved", "at": "w8"}],
  turkeys=[G(-6, -9, 0, pecks=["w3", "w5"], walk=[["w6", -2, -9]])],
  sfx=[["whoosh", "w3", 0.4], ["whoosh", "w5", 0.4]], props=DOORS_OPEN, look="night", life=[0, 0],
  shots=[sh(0, "leo", "medium", az=20), sh("w3", "leo", "close"), sh("w6", "leo", "medium", az=-30)])

# 11 stopped at Pip, picked him up like a sandwich, walked back into the maze
B("And he stopped at Pip. He picked him up like a sandwich. And he walked back into the maze.", "maze_gate",
  {"pip": [-2, -3, 0], "leo": [-6, -3, 0]},
  [{"who": "pip", "do": "face", "face": "terror", "at": "w3"},
   {"who": "pip", "do": "fly", "h": 9.0, "dur": 0.8, "at": "w6"},
   {"who": "pip", "do": "pose", "pose": "both_arms_up", "face": "scream", "at": "w7"},
   {"who": "pip", "do": "hide", "at": "w12+0.3"},
   {"who": "leo", "do": "shock", "at": "w7"}],
  turkeys=[G(-2, -9, 0, pecks=["w5"], walk=[["w12", -2, -36]])],
  frames=[body_box(-2, -9)], props=DOORS_OPEN, look="night", life=[0, 0],
  shots=[sh(0, "pip", "close"), sh("w5", "prop:gbody", "wide", world_az=True), sh("w10", "leo", "close"),
         sh("w12", "leo", "close", az=-20)])

# 12 gate slammed; Pip's mom screamed; everyone went home; that's the rule
B("The gate slammed shut. Pip's mom screamed. Everyone else went home. That's the rule.", "maze_gate",
  {"rosa": [-2, 2, 180], "kai": [4, 2, 180], "lily": [8, 3, 180], "leo": [-7, 1, 180]},
  [{"who": "rosa", "do": "pose", "pose": "hands_on_face", "face": "scream", "at": "w4"},
   {"who": "kai", "do": "walk", "to": [10, 18], "at": "w8"},
   {"who": "lily", "do": "walk", "to": [16, 16], "at": "w8"},
   {"who": "leo", "do": "turn", "yaw": 0, "at": "w9"},
   {"who": "leo", "do": "face", "face": "angry", "at": "w12"}],
  props=[{"prop": "maze_door", "name": "doorL", "pos": [-10.6, -15.5, 0], "yaw": 0,
          "path": [[0, -10.6, -15.5, 0], ["w2", -3.6, -15.5, 0]]},
         {"prop": "maze_door", "name": "doorR", "pos": [10.6, -15.5, 0], "yaw": 0,
          "path": [[0, 10.6, -15.5, 0], ["w2", 3.6, -15.5, 0]]}],
  sfx=[["metal_heavy", "w3", 0.9]], look="night", life=[0, 0],
  not_shown={"home": "everyone walks off toward the town houses behind the camera"},
  shots=[sh(0, spot(0, -10), "wide", az=180), sh("w4", "rosa", "close", az=0), sh("w8", "kai", "wide", az=0, world_az=True),
         sh("w12", "leo", "close")])

# 13 I didn't go home; Grandpa's basement full of maps
B("I didn't go home. I went to Grandpa's house. His basement is full of maps. Hundreds of them.", "map_room",
  {"leo": [-6, 4, -90], "gary": [2, -2, 0]},
  [{"who": "leo", "do": "walk", "to": [-1, 2], "at": 0},
   {"who": "leo", "do": "face", "face": "shock", "at": "w12"}],
  life=[0, 0],
  shots=[sh(0, "leo", "medium", az=20, follow=True), sh("w8", "gary", "wide"), sh("w14", "leo", "close")],
  not_shown={"house": "the map room is Grandpa's basement"})

# 14 every map is different
B("Every map of the maze he ever drew. And every single one is different.", "map_room",
  {"gary": [0, 0, 0], "leo": [-3.5, 2, 30]},
  [{"who": "gary", "do": "draw", "until": "w9", "at": 0},
   {"who": "leo", "do": "face", "face": "sus", "at": "w10"}],
  not_shown={"maze": "the maps on every wall are of the maze"}, life=[0, 0],
  shots=[sh(0, "gary", "medium"), sh("w8", "leo", "close")])

# 15 "The walls move. Maps won't save you."
B('"The walls move," Grandpa said. "Maps won\'t save you."', "map_room",
  {"gary": [0, 0, 0], "leo": [-3.5, 2, 30]},
  [{"who": "gary", "do": "face", "face": "angry", "at": 0},
   {"who": "gary", "do": "point", "xy": [-3.5, 2], "at": "w5"}],
  not_shown={"walls": "Grandpa talks about the maze walls"}, life=[0, 0],
  shots=[sh(0, "gary", "close"), sh("w5", "gary", "medium", az=20)])

# 16 how he got out; stopped rocking; the giant can't see
B('So I asked him how he got out. He stopped rocking. "The giant can\'t see," he said.', "driveway",
  {"gary": [0, 1, 0], "leo": [-4, 3, 30]},
  [{"who": "gary", "do": "rock_race", "to": [0, 2], "dur": 2.0, "at": 0},
   {"who": "gary", "do": "face", "face": "sus", "at": "w9"},
   {"who": "leo", "do": "face", "face": "shock", "at": "w14"}],
  life=[0, 0], shots=[sh(0, "leo", "close"), sh("w7", "gary"), sh("w10", "gary", "close")])

# 17 he only hears; the loudest sound is running feet
B('"He only hears. And the loudest sound in that maze is running feet."', "maze_hall",
  {"kid": [0, 20, 180]},
  [{"who": "kid", "do": "run", "to": [0, -2], "at": "w5"}],
  turkeys=[G(0, -30, 0, walk=[["w9", 0, -14]])],
  frames=[face_box(0, -14)], sfx=[["step_grass", "w8", 0.6], ["step_grass", "w9", 0.6], ["step_grass", "w10", 0.6]],
  life=[0, 0], look="night",
  shots=[sh(0, "prop:gface", "medium"), sh("w5", "kid", "medium", az=0, follow=True), sh("w9", "prop:gface", "medium")])

# 18 fun fact: tiny door
B("Fun fact: a giant that big can't fit through a door that small. And there's one tiny door in the whole maze.",
  "maze_deadend",
  {},
  props=[{"prop": "door_leaf", "name": "tdoor", "pos": [-1.8, -10.2, 0], "yaw": 0}],
  frames=[{"name": "tinydoor", "pos": [0, -10, 0], "size": [3.6, 1, 5.6]}],
  life=[0, 0],
  shots=[sh(0, spot(0, -8), "wide"), sh("w9", "prop:tinydoor", "medium"), sh("w15", "prop:tinydoor", "close")])

# 19 Grandpa found it once, never again
B("Grandpa found it once. He never found it again.", "map_room",
  {"gary": [0, 0, 0]},
  [{"who": "gary", "do": "face", "face": "sad", "at": "w4"}],
  life=[0, 0], shots=[sh(0, "gary"), sh("w4", "gary", "close")])

# 20 climbed the wall, dropped into the maze, walked slowly
B("That night, I climbed the wall and dropped into the maze. I walked. Slowly.", "maze_hall",
  {"leo": [0, 14, 180]},
  [{"who": "leo", "do": "drop", "height": 14, "at": "w7"},
   {"who": "leo", "do": "walk", "to": [0, 4], "at": "w10", "speed": 0.5},
   {"who": "leo", "do": "face", "face": "worried", "at": "w10"}],
  look="night", life=[0, 0],
  shots=[sh(0, spot(0, 14), "wide", height="ground"), sh("w8", "leo", "wide", az=0, follow=True)])

# 21 walls scraped; left, right, dead end
B("The walls scraped around me. Left turn. Right turn. Dead end.", "maze_hall",
  {"leo": [0, 10, 180]},
  [{"who": "leo", "do": "walk", "to": [0, -4], "at": 0},
   {"who": "leo", "do": "look", "turn": -50, "at": "w5"},
   {"who": "leo", "do": "look", "turn": 50, "at": "w7"},
   {"who": "leo", "do": "face", "face": "sad", "at": "w9"}],
  props=[{"prop": "maze_slab", "name": "slab", "pos": [-18, -12, 0], "yaw": 90,
          "path": [[0, -18, -12, 90], ["w4", -2, -12, 90]]}],
  sfx=[["metal_heavy", "w2", 0.5]], look="night", life=[0, 0],
  shots=[sh(0, "leo", "wide", az=0, follow=True), sh("w5", "leo", "close"), sh("w9", "leo", "medium", az=30)])

# 22 footsteps, fast ones; Pip running; something bigger behind
B("Then I heard it. Footsteps. Fast ones. Pip. He was running. And somewhere behind him, something much bigger was running too.",
  "maze_hall",
  {"leo": [0, -4, 180], "pip": [0, -34, 0]},
  [{"who": "leo", "do": "face", "face": "shock", "at": "w3"},
   {"who": "pip", "do": "run", "to": [0, -10], "at": "w5"},
   {"who": "leo", "do": "face", "face": "terror", "at": "w17"}],
  turkeys=[G(0, -60, 0, walk=[["w12", 0, -32]], style="gatekeeper:reach:red", speed=9)],
  sfx=[["step_grass", "w4", 0.7], ["step_grass", "w5", 0.7], ["step_grass", "w6", 0.7]],
  look="night", life=[0, 0],
  shots=[sh(0, "leo", "close"), sh("w5", "pip", "medium", follow=True), sh("w8", "pip", "close", follow=True),
         sh("w12", spot(0, -14), "wide", az=180, height="ground"), sh("w17", "leo", "close")])

# 23 grabbed Pip's arm, "Stop. Walk."
B('I grabbed Pip\'s arm. "Stop," I whispered. "Walk." Pip has never walked anywhere in his life. But he did.',
  "maze_hall",
  {"leo": [2.0, -4.5, -40], "pip": [-2.0, -4.5, 40]},
  [{"who": "leo", "do": "point", "xy": [-2.0, -4.5], "at": "w0"},
   {"who": "pip", "do": "face", "face": "terror", "at": "w2"},
   {"who": "leo", "do": "face", "face": "worried", "at": "w4"},
   {"who": "pip", "do": "walk", "to": [-2.0, 6], "at": "w16"},
   {"who": "leo", "do": "walk", "to": [2.0, 6], "at": "w16"}],
  look="night", life=[0, 0],
  shots=[sh(0, "leo", "close"), sh("w4", "pip", "close"), sh("w10", "pip", "close", az=20),
         sh("w16", ["leo", "pip"], "wide", az=0, world_az=True)])

# 24 the giant came around the corner, stopped right above us, sniffed, walked past (boys flat against the wall)
B("The giant came around the corner. He stopped right above us. He sniffed. And sniffed. And then he walked right past.",
  "maze_hall",
  {"leo": [-8.0, 1.5, 0], "pip": [-8.0, -2.0, 0]},
  [{"who": "leo", "do": "face", "face": "terror", "at": "w5"},
   {"who": "pip", "do": "face", "face": "terror", "at": "w5"},
   {"who": "pip", "do": "pose", "pose": "hands_on_face", "at": "w10"},
   {"who": "leo", "do": "face", "face": "relieved", "at": "w19"}],
  turkeys=[G(-14, -30, -90, walk=[["w0", 2.5, -30], ["w2", 2.5, 0], ["w17", 2.5, 34]], pecks=["w12", "w14"])],
  frames=[face_box(2.5, 0)], sfx=[["whoosh", "w12", 0.4], ["whoosh", "w14", 0.4]], look="night", life=[0, 0],
  shots=[sh(0, spot(0, -22), "wide", az=-25, height="ground"), sh("w6", ["leo", "pip"], "medium", az=40),
         sh("w10", "prop:gface", "medium"), sh("w12", "pip", "close"), sh("w17", ["leo", "pip"], "medium", az=40)])

# 25 walked all night; wall with a sign; no running; a tiny door
B("We walked all night. Slowly. Until we hit a wall with a sign. No running. And under the sign, a door. A tiny one.",
  "maze_deadend",
  {"leo": [2.0, 18, 180], "pip": [-2.0, 18.5, 180]},
  [{"who": "leo", "do": "walk", "to": [2.0, -4], "at": 0},
   {"who": "pip", "do": "walk", "to": [-2.0, -3.5], "at": 0},
   {"who": "leo", "do": "turn", "yaw": 0, "at": "w18"},
   {"who": "leo", "do": "face", "face": "joy", "at": "w20"}],
  props=[{"prop": "door_leaf", "name": "tdoor", "pos": [-1.8, -10.2, 0], "yaw": 0}],
  frames=[{"name": "tinydoor", "pos": [0, -10, 0], "size": [3.6, 1, 5.6]},
          {"name": "nosign", "pos": [0, -9.8, 7.5], "size": [5, 1, 1.6]}],
  look="night", life=[0, 0],
  not_shown={"running": "the NO RUNNING sign over the tiny door"},
  shots=[sh(0, ["leo", "pip"], "wide", az=35, follow=True), sh("w9", "prop:nosign", "medium"),
         sh("w15", "prop:tinydoor", "medium"), sh("w20", "leo", "close")])

# 26 crawled through; the giant's hand stuck at the wrist
B("We crawled through it. The giant's hand came through right after us. It got stuck at the wrist. He's still stuck there now.",
  "maze_exit",
  {"leo": [1.0, -6.5, 0], "pip": [-0.8, -8.6, 0]},
  [{"who": "leo", "do": "walk", "to": [2.5, -1], "at": 0},
   {"who": "pip", "do": "walk", "to": [-2.5, -1], "at": "w1"},
   {"who": "leo", "do": "face", "face": "shock", "at": "w8"},
   {"who": "pip", "do": "face", "face": "laugh", "at": "w19"}],
  props=[{"prop": "door_leaf", "name": "tdoor", "pos": [-1.8, -7.8, 0], "yaw": 100}],
  frames=[{"name": "tinydoor", "pos": [0, -8, 0], "size": [3.6, 1, 5.6]}],
  sfx=[["wood_knock", "w11", 0.8], ["wood_knock", "w13", 0.8], ["wood_knock", "w14", 0.8]],
  not_shown={"hand": "the giant's hand bangs inside the tiny door (knocks); no hand prop exists"},
  look="dusk", life=[0, 0],
  shots=[sh(0, "prop:tinydoor", "medium"), sh("w6", ["leo", "pip"], "medium", az=0, world_az=True),
         sh("w11", "prop:tinydoor", "close"), sh("w19", "pip", "close")])

# 27 sun coming up; a pizza shop
B("On the other side, the sun was coming up. And there was a pizza shop.", "maze_exit",
  {"leo": [2.5, -1, 0], "pip": [-2.5, -1, 0]},
  [{"who": "leo", "do": "turn", "yaw": -60, "at": "w9"},
   {"who": "pip", "do": "turn", "yaw": -40, "at": "w9"},
   {"who": "pip", "do": "face", "face": "love", "at": "w12"}],
  look="dusk", life=[0, 0],
  shots=[sh(0, ["leo", "pip"], "wide", az=0, height="ground", world_az=True), sh("w9", spot(15, 0), "wide")])

# 28 Tommy behind the counter; found the door last year; never went home; selling the pizzas
B("Tommy Briggs was behind the counter. He'd found the door last year. He just never went home. His mom's Friday pizzas? He'd been selling them.",
  "maze_exit",
  {"tommy": [14, -2.5, 0], "leo": [10, 6, 150], "pip": [17, 6, -150]},
  [{"who": "tommy", "do": "wave", "at": "w2"},
   {"who": "leo", "do": "face", "face": "shock", "at": "w4"},
   {"who": "tommy", "do": "face", "face": "smug", "at": "w13"},
   {"who": "tommy", "do": "hold", "item": "pizza_slice", "at": "w18"},
   {"who": "pip", "do": "face", "face": "shock", "at": "w23"}],
  look="dusk", life=[0, 0], not_shown={"home": "he stayed at the pizza shop instead"},
  shots=[sh(0, "tommy", "medium", az=0, world_az=True), sh("w7", "leo", "close"), sh("w13", "tommy", "close", world_az=True),
         sh("w19", "tommy", "medium", world_az=True), sh("w23", "pip", "close")])

json.dump({"cast": {"leo": "red", "pip": "remy", "gary": "gary", "rosa": "rosa", "tmom": "mom", "tommy": "jax",
                    "kai": "kai", "lily": "lily", "zoe": "zoe", "theo": "theo", "kid": "dex"},
           "belly": False, "beats": beats}, open(OUT, "w"), indent=1)
print(len(beats), "beats")
