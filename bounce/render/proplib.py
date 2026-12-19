"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def plate(k):
    k.cyl(0.75, 0.08, (0, 0, 0.05), "#f8fafc", r2=0.65, rough=0.7)
    k.cyl(0.76, 0.02, (0, 0, 0.08), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def pizza_box_closed(k):     # closed box for carrying (lid shut, red logo on top)
    k.box((2.4, 2.4, 0.42), (0, 0, 0.21), "#d4a373", rough=0.8, bevel=0.03)
    k.box((2.42, 2.42, 0.06), (0, 0, 0.44), "#c8945f", rough=0.8)
    k.box((1.3, 0.55, 0.03), (0, 0.2, 0.48), "#dc2626", rough=0.7)
    k.box((0.7, 0.18, 0.03), (0, -0.35, 0.48), "#dc2626", rough=0.7)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


def clock_face(k):
    """A town-clock face, radius 1, centre at z = 1, facing +y: cream dial, iron rim, 12 bold ticks (bigger at
    12/3/6/9). Scale it up (a tower clock is ~5). Hands are separate props (clock_hand)."""
    k.cyl(1.0, 0.3, (0, -0.15, 1.0), "#fdf6e3", rot=(90, 0, 0), sides=40, rough=0.6)
    k.torus(1.0, 0.07, (0, 0.02, 1.0), "#2b2b33", rot=(90, 0, 0), seg=40, ring=8, rough=0.4)
    k.cyl(1.12, 0.22, (0, -0.25, 1.0), "#b7863a", rot=(90, 0, 0), sides=40, rough=0.45)     # gold bezel behind
    for i in range(12):
        ph = math.radians(i * 30)
        big = i % 3 == 0
        r = 0.8 if big else 0.84
        k.box((0.07 if not big else 0.11, 0.04, 0.2 if big else 0.12),
              (-math.sin(ph) * r, 0.02, 1.0 + math.cos(ph) * r), "#1f2937", rot=(0, -i * 30, 0), bevel=0.0)
    for i in range(60):
        if i % 5:
            ph = math.radians(i * 6)
            k.box((0.025, 0.03, 0.05), (-math.sin(ph) * 0.9, 0.02, 1.0 + math.cos(ph) * 0.9), "#475569",
                  rot=(0, -i * 6, 0), bevel=0.0)


def clock_hand(k):
    """A clock hand, pivot at the origin, pointing up local +z (length 1), flat in local y. Place it with yaw 90
    on a face that looks toward +y: then path pitch = -(clock angle), e.g. minute 40 -> pitch 120."""
    k.box((0.06, 0.09, 1.0), (0, 0, 0.38), "#1f2937", rough=0.35, bevel=0.01)
    k.box((0.06, 0.16, 0.16), (0, 0, 0.88), "#1f2937", rot=(45, 0, 0), rough=0.35, bevel=0.0)
    k.cyl(0.09, 0.1, (0.06, 0, 0), "#b7863a", rot=(0, 90, 0), rough=0.35)


def birdseed(k):
    """A paper sack of birdseed, top rolled open, seeds spilling (held in the fist)."""
    k.box((0.8, 0.5, 1.0), (0, 0, 0.5), "#d6b98c", rough=0.9, bevel=0.05)
    k.box((0.82, 0.52, 0.12), (0, 0, 1.0), "#c4a574", rough=0.9, bevel=0.03)
    k.box((0.5, 0.02, 0.35), (0, 0.26, 0.55), "#16a34a", rough=0.7, bevel=0.0)
    for (x, y) in ((-0.2, 0.05), (0.1, -0.1), (0.25, 0.12), (-0.05, 0.15)):
        k.box((0.08, 0.08, 0.06), (x, y, 1.05), "#e8c26a", rough=0.8, bevel=0.0)


def gold_key(k):
    """A big golden clock key: round bow, long shaft, square bit (held upright)."""
    k.torus(0.28, 0.07, (0, 0, 1.25), "#facc15", rot=(90, 0, 0), rough=0.25)
    k.box((0.1, 0.1, 1.0), (0, 0, 0.55), "#facc15", rough=0.25, bevel=0.02)
    k.box((0.3, 0.1, 0.22), (0.12, 0, 0.15), "#facc15", rough=0.25, bevel=0.02)


def watch(k):
    """A chunky stopwatch (held up to look at)."""
    k.cyl(0.32, 0.14, (0, 0, 0.35), "#e5e7eb", rot=(90, 0, 0), rough=0.3)
    k.cyl(0.26, 0.02, (0, 0.08, 0.35), "#ffffff", rot=(90, 0, 0), rough=0.4)
    k.box((0.03, 0.02, 0.2), (0, 0.1, 0.43), "#dc2626", bevel=0.0)
    k.box((0.12, 0.12, 0.1), (0, 0, 0.72), "#9ca3af", bevel=0.02)


def backpack(k):
    """A school backpack lying on its back (a trip hazard)."""
    k.box((1.4, 1.8, 0.7), (0, 0, 0.35), "#2563eb", rough=0.7, bevel=0.15)
    k.box((1.0, 0.8, 0.3), (0, 0.4, 0.75), "#1d4ed8", rough=0.7, bevel=0.1)
    for x in (-0.45, 0.45):
        k.box((0.18, 1.4, 0.08), (x, -0.1, 0.03), "#111827", rough=0.8, bevel=0.0)


def car(k):
    """A chunky family car, front toward +x, 11 x 5.4 x 4.6 studs (minivan-blue), sitting on the ground."""
    body, dark, glass = "#3b82f6", "#1f2937", "#9cc7e8"
    k.box((11.0, 5.2, 1.9), (0, 0, 1.65), body, bevel=0.3)                   # lower body
    k.box((6.4, 4.8, 1.9), (-0.8, 0, 3.5), body, bevel=0.3)                  # cabin
    k.box((0.12, 4.2, 1.4), (2.45, 0, 3.5), glass, rot=(0, -20, 0), rough=0.1, bevel=0.0)    # windshield
    k.box((0.12, 4.2, 1.3), (-4.0, 0, 3.5), glass, rough=0.1, bevel=0.0)
    for s in (-1, 1):
        for x in (-2.6, 0.6):
            k.box((2.6, 0.1, 1.3), (x, s * 2.42, 3.55), glass, rough=0.1, bevel=0.0)
        for x in (3.4, -3.4):
            k.cyl(1.0, 0.8, (x, s * 2.4, 1.0), dark, rot=(90, 0, 0), sides=20)
            k.cyl(0.45, 0.84, (x, s * 2.4, 1.0), "#d1d5db", rot=(90, 0, 0), sides=14)
        k.box((0.15, 0.9, 0.5), (5.5, s * 1.8, 1.9), "#fff7c2", emit=1.5, bevel=0.0)   # headlights
        k.box((0.15, 0.9, 0.5), (-5.5, s * 1.8, 1.9), "#ef4444", emit=0.8, bevel=0.0)
    k.box((11.3, 5.0, 0.4), (0, 0, 0.75), dark, bevel=0.1)                   # bumpers line


# ------------------------------------------------------------------ promise lights kit (2026-12-16)

def duck_night_light(k):
    """A little glowing duck night-light on a round base (Pip's)."""
    k.cyl(0.42, 0.14, (0, 0, 0.07), "#f8fafc", rough=0.5)
    k.sphere(0.36, (0, 0, 0.42), "#ffe066", scale=(1.25, 0.95, 0.85), emit=3.2)        # body
    k.sphere(0.24, (0.28, 0, 0.78), "#ffe066", emit=3.2)                               # head
    k.box((0.2, 0.16, 0.08), (0.52, 0, 0.74), "#fb923c", emit=1.2, bevel=0.02)         # beak
    k.sphere(0.045, (0.42, 0.13, 0.84), "#111111")
    k.sphere(0.045, (0.42, -0.13, 0.84), "#111111")
    k.sphere(0.13, (-0.38, 0, 0.56), "#ffe066", scale=(1.0, 0.7, 0.6), emit=3.2)       # tail


def noob_hat(k):
    """A soft bucket hat (hides the light). Origin = where it sits on the head top."""
    k.cyl(0.7, 0.78, (0, 0, 0.32), "#2f4858", r2=0.6, rough=0.85)
    k.sphere(0.6, (0, 0, 0.66), "#2f4858", scale=(1, 1, 0.35), rough=0.85)
    k.cyl(1.08, 0.08, (0, 0, -0.04), "#2f4858", r2=0.74, rough=0.85, bevel=0.02)
    k.cyl(0.705, 0.14, (0, 0, 0.08), "#1f2f3a", rough=0.8)                             # band


def top_hat(k):
    """The mayor's tall black top hat (flies off at the reveal)."""
    k.cyl(0.55, 1.3, (0, 0, 0.65), "#141414", rough=0.4)
    k.cyl(0.88, 0.07, (0, 0, 0.03), "#141414", rough=0.4, bevel=0.02)
    k.cyl(0.56, 0.2, (0, 0, 0.2), "#6d28d9", rough=0.5)


def promise_poster(k):
    """A notice board on two posts with the mayor's poster: FIND A HIDDEN LIGHT / WIN A YEAR OF FREE PIZZA."""
    import sets_school as SS
    wood = "#8b5a2b"
    for x in (-2.3, 2.3):
        k.box((0.35, 0.35, 6.4), (x, 0, 3.2), wood, rough=0.8)
    k.box((5.4, 0.3, 4.4), (0, 0, 4.4), "#6b4423", rough=0.8)                       # board
    k.box((4.6, 0.08, 3.8), (0, 0.2, 4.4), "#fff7e0", rough=0.9, bevel=0.0)          # paper
    k.box((4.6, 0.1, 0.55), (0, 0.22, 6.0), "#dc2626", rough=0.7, bevel=0.0)         # red header bar
    k.sphere(0.42, (-1.3, 0.3, 4.55), "#ffd34d", emit=3.0)                            # a drawn light
    k.cyl(0.62, 0.06, (1.35, 0.27, 4.55), "#f59e0b", rot=(90, 0, 0), bevel=0.0)      # pizza
    k.cyl(0.52, 0.06, (1.35, 0.3, 4.55), "#fbbf24", rot=(90, 0, 0), bevel=0.0)
    for (dx, dz) in ((-0.2, 0.15), (0.2, -0.1), (0.05, 0.3), (-0.15, -0.25)):
        k.cyl(0.09, 0.05, (1.35 + dx, 0.34, 4.55 + dz), "#b91c1c", rot=(90, 0, 0), bevel=0.0)
    for body, z, size, col in (("WANTED", 6.0, 0.42, "#ffffff"), ("FIND A HIDDEN LIGHT", 5.35, 0.36, "#1f2937"),
                               ("WIN A YEAR OF", 3.45, 0.34, "#1f2937"), ("FREE PIZZA!", 2.95, 0.46, "#dc2626")):
        t = SS.text(body, (0, 0.31, z), size, col, rot=(math.radians(90), 0, math.radians(180)), extrude=0.02)
        t.parent = k.root


def sky_lights(k):
    """The ending sky: hundreds of small promise lights drifting over the town (place it at the town centre)."""
    import random as _r
    rng = _r.Random(7)
    cols = ("#ffe08a", "#ffd166", "#fff1b8", "#ffc46b", "#fde68a")
    for i in range(170):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(6, 75) ** 0.9
        x, y = math.cos(a) * r, -abs(math.sin(a)) * r * 1.2 - 4
        z = rng.uniform(0, 38)                 # placed 14 studs up: spheres from z 14 to 52
        k.sphere(rng.uniform(0.22, 0.5), (x, y, z), rng.choice(cols), emit=rng.uniform(5, 9))



# ------------------------------------------------------------------ fire kit (Starfire, 2026-12-18)
# Living flames are camera-facing planes with a moving flame shader. Every flame's time node is listed in FIRE_TIME
# (blender_render sets it each frame) and every flame plane in BILLBOARDS (blender_render points it at the camera).
FIRE_TIME = []
BILLBOARDS = []
_FLAME_MATS = {}
PALETTES = {
    "orange": [(0.0, "#000000"), (0.1, "#5c0801"), (0.3, "#c8300a"), (0.55, "#ff6a10"), (0.78, "#ffa526"), (0.93, "#ffd46a"), (1.0, "#fff1c4")],
    "blue": [(0.0, "#000000"), (0.1, "#050c45"), (0.3, "#1230e0"), (0.55, "#2a74ff"), (0.78, "#55b8ff"), (0.93, "#a8eaff"), (1.0, "#effcff")],
}


TOON_PALETTES = {
    "orange": [(0.0, "#d42a0a"), (0.32, "#ff6a12"), (0.58, "#ffab1f"), (0.82, "#ffe36b")],
    "blue": [(0.0, "#1638d8"), (0.32, "#2f7dff"), (0.58, "#6cc6ff"), (0.82, "#d8f6ff")],
}


def _fm(N, L, op, a, b=None, clamp=False):
    n = N.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L.new(v, n.inputs[i])
    return n.outputs[0]


LOWPOLY_FIRE = True
FLICKERS = []          # (object, base_scale, phase): wobbled every frame by blender_render's _fire_time
LOWPOLY_COLS = {
    "orange": ("#f25a1c", "#ff9d24", "#ffe14d"),
    "blue": ("#2f63ff", "#58a8ff", "#bdf0ff"),
}
_LP_MATS = {}


def lowpoly_mat(hexcol):
    """Flat-coloured glowing facets: each flat side gets its own shade, so the low-poly shape reads."""
    if hexcol in _LP_MATS:
        return _LP_MATS[hexcol]
    m = bpy.data.materials.new("lpfire_" + hexcol)
    m.use_nodes = True
    m["no_haze"] = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    lw = N.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.55
    shade = _fm(N, L, "SUBTRACT", 1.0, _fm(N, L, "MULTIPLY", lw.outputs["Facing"], 0.42))
    rgb = N.new("ShaderNodeRGB")
    rgb.outputs[0].default_value = S.hexcol(hexcol)
    mul = N.new("ShaderNodeVectorMath")
    mul.operation = "SCALE"
    L.new(rgb.outputs[0], mul.inputs[0])
    L.new(shade, mul.inputs["Scale"])
    em = N.new("ShaderNodeEmission")
    L.new(mul.outputs[0], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.25
    out = N.new("ShaderNodeOutputMaterial")
    L.new(em.outputs[0], out.inputs["Surface"])
    _LP_MATS[hexcol] = m
    return m


def _lp_tongue(bm, rng, cx, cy, rad, hgt, slot, sides=5):
    """One chunky low-poly flame tongue (a faceted teardrop) added to bm, base at (cx, cy, 0)."""
    prof = ((0.0, 0.62), (0.24, 1.0), (0.52, 0.68), (0.78, 0.3))
    lean = (rng.uniform(-0.25, 0.25) * rad, rng.uniform(-0.25, 0.25) * rad)
    rot0 = rng.uniform(0, 6.28)
    rings = []
    for j, (t, rf) in enumerate(prof):
        ring = []
        for i in range(sides):
            a = rot0 + 2 * math.pi * i / sides + j * 0.45
            r = rad * rf * rng.uniform(0.85, 1.12)
            ring.append(bm.verts.new((cx + math.cos(a) * r + lean[0] * t, cy + math.sin(a) * r + lean[1] * t,
                                      hgt * t)))
        rings.append(ring)
    tip = bm.verts.new((cx + lean[0] * 1.4, cy + lean[1] * 1.4, hgt))
    bot = bm.verts.new((cx, cy, 0.0))
    fs = [bm.faces.new([bot, rings[0][(i + 1) % sides], rings[0][i]]) for i in range(sides)]
    for j in range(len(rings) - 1):
        a, b = rings[j], rings[j + 1]
        for i in range(sides):
            fs.append(bm.faces.new([a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]]))
    top = rings[-1]
    fs += [bm.faces.new([top[i], top[(i + 1) % sides], tip]) for i in range(sides)]
    for f in fs:
        f.material_index = slot
        f.smooth = False


def lowpoly_flame(name, color, seed, parent, loc, w, h):
    """A chunky low-poly 3D flame w wide and h tall, base at loc: a big outer tongue, orange ones round it, yellow
    ones low in front of the base (visible from any side). Flickers and slowly turns (FLICKERS)."""
    rng = random.Random(int(seed * 100) + len(FLICKERS) * 7)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    _lp_tongue(bm, rng, 0, 0, 0.62, 1.0, 0)
    for i in range(3):
        a = rng.uniform(0, 6.28) / 3 + 2.09 * i
        _lp_tongue(bm, rng, math.cos(a) * 0.42, math.sin(a) * 0.42, 0.4, rng.uniform(0.55, 0.72), 1)
    for i in range(4):
        a = rng.uniform(0, 1.5) + 1.57 * i
        _lp_tongue(bm, rng, math.cos(a) * 0.62, math.sin(a) * 0.62, 0.26, rng.uniform(0.3, 0.42), 2, sides=4)
    bm.to_mesh(me)
    bm.free()
    for c in LOWPOLY_COLS[color]:
        me.materials.append(lowpoly_mat(c))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    base = (w * 0.45, w * 0.45, h * 0.9)
    ob.scale = base
    ob.visible_shadow = False
    FLICKERS.append((ob, base, rng.uniform(0, 6.28)))
    return ob


def flame_material(color="orange", seed=0.0, gain=3.6):
    if LOWPOLY_FIRE:
        return ("lowpoly", color, seed)
    return flame_material_soft(color, seed, gain)


def flame_material_soft(color="orange", seed=0.0, gain=3.6):
    """Flame on a 2x2 plane (local y = up): a flickering teardrop of fire, hot white core to dark red edge."""
    key = (color, round(seed, 2), gain)
    if key in _FLAME_MATS:
        return _FLAME_MATS[key]
    m = bpy.data.materials.new("flame_%s_%d" % (color, len(_FLAME_MATS)))
    m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m["no_haze"] = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    T = N.new("ShaderNodeValue")
    FIRE_TIME.append(T)
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    x, y = sep.outputs[0], sep.outputs[1]
    h = _fm(N, L, "MULTIPLY", _fm(N, L, "ADD", y, 1.0), 0.5)                          # 0 bottom .. 1 top
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(_fm(N, L, "MULTIPLY", x, 1.7), comb.inputs[0])
    L.new(_fm(N, L, "SUBTRACT", _fm(N, L, "MULTIPLY", y, 1.3), _fm(N, L, "MULTIPLY", T.outputs[0], 2.4)), comb.inputs[1])
    noi = N.new("ShaderNodeTexNoise")
    noi.noise_dimensions = "4D"
    noi.inputs["Scale"].default_value = 2.1
    noi.inputs["Detail"].default_value = 0.6
    L.new(comb.outputs[0], noi.inputs["Vector"])
    L.new(_fm(N, L, "ADD", _fm(N, L, "MULTIPLY", T.outputs[0], 0.7), seed), noi.inputs["W"])
    nz = noi.outputs["Fac"]
    wob = _fm(N, L, "MULTIPLY", _fm(N, L, "SUBTRACT", nz, 0.5), _fm(N, L, "MULTIPLY", h, 0.9))
    xd = _fm(N, L, "ADD", x, wob)
    width = _fm(N, L, "ADD", _fm(N, L, "MULTIPLY", _fm(N, L, "POWER", _fm(N, L, "SUBTRACT", 1.0, h, clamp=True), 0.9), 0.62), 0.02)
    mx = _fm(N, L, "POWER", _fm(N, L, "SUBTRACT", 1.0, _fm(N, L, "DIVIDE", _fm(N, L, "ABSOLUTE", xd), width), clamp=True), 1.2)
    mb = _fm(N, L, "MINIMUM", _fm(N, L, "DIVIDE", h, 0.16), 1.0)
    mt = _fm(N, L, "POWER", _fm(N, L, "SUBTRACT", 1.0, h, clamp=True), 0.55)
    flick = _fm(N, L, "ADD", 0.45, _fm(N, L, "MULTIPLY", nz, 1.1))
    shape = _fm(N, L, "MULTIPLY", _fm(N, L, "MULTIPLY", _fm(N, L, "MULTIPLY", mx, mb), mt), _fm(N, L, "MULTIPLY", flick, 1.7))
    comb2 = N.new("ShaderNodeCombineXYZ")                                              # licking tongues: fast fine noise
    L.new(_fm(N, L, "MULTIPLY", x, 3.2), comb2.inputs[0])
    L.new(_fm(N, L, "SUBTRACT", _fm(N, L, "MULTIPLY", y, 2.2), _fm(N, L, "MULTIPLY", T.outputs[0], 4.2)), comb2.inputs[1])
    noi2 = N.new("ShaderNodeTexNoise")
    noi2.noise_dimensions = "4D"
    noi2.inputs["Scale"].default_value = 1.8
    noi2.inputs["Detail"].default_value = 0.4
    noi2.inputs["Roughness"].default_value = 0.4
    L.new(comb2.outputs[0], noi2.inputs["Vector"])
    L.new(_fm(N, L, "ADD", _fm(N, L, "MULTIPLY", T.outputs[0], 1.3), seed + 50.0), noi2.inputs["W"])
    cut = _fm(N, L, "MULTIPLY", _fm(N, L, "MULTIPLY", noi2.outputs["Fac"], _fm(N, L, "ADD", 0.25, _fm(N, L, "MULTIPLY", h, 1.25))), 1.35)
    I = _fm(N, L, "SUBTRACT", _fm(N, L, "MULTIPLY", shape, 1.5), cut, clamp=True)
    # cartoon look: flat colour bands with clean edges (no soft realistic gradient)
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    pal = TOON_PALETTES[color]
    els[0].position, els[0].color = pal[0][0], S.hexcol(pal[0][1])
    els[1].position, els[1].color = pal[1][0], S.hexcol(pal[1][1])
    for pos, col in pal[2:]:
        e = els.new(pos)
        e.color = S.hexcol(col)
    L.new(I, ramp.inputs["Fac"])
    em = N.new("ShaderNodeEmission")
    L.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0 + gain * 0.25
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader")
    L.new(_fm(N, L, "GREATER_THAN", I, 0.1), mix.inputs[0])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    out = N.new("ShaderNodeOutputMaterial")
    L.new(mix.outputs[0], out.inputs["Surface"])
    _FLAME_MATS[key] = m
    return m


def glow_material(color="orange", gain=1.0):
    """Soft round light haze (camera-facing plane, additive) around a fire."""
    key = ("glow", color, gain)
    if key in _FLAME_MATS:
        return _FLAME_MATS[key]
    m = bpy.data.materials.new("fireglow_%s" % color)
    m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m["no_haze"] = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    tc = N.new("ShaderNodeTexCoord")
    ln = N.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    L.new(tc.outputs["Object"], ln.inputs[0])
    f = _fm(N, L, "POWER", _fm(N, L, "SUBTRACT", 1.0, ln.outputs["Value"], clamp=True), 2.2)
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = S.hexcol("#ff7a1c" if color == "orange" else "#3d8bff")
    L.new(_fm(N, L, "MULTIPLY", f, gain), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    add = N.new("ShaderNodeAddShader")
    L.new(tr.outputs[0], add.inputs[0])
    L.new(em.outputs[0], add.inputs[1])
    out = N.new("ShaderNodeOutputMaterial")
    L.new(add.outputs[0], out.inputs["Surface"])
    _FLAME_MATS[key] = m
    return m


def flame_plane(name, mat, parent, loc, w, h):
    """One flame: a w x h camera-facing plane whose bottom sits at loc (or a low-poly 3D flame)."""
    if isinstance(mat, tuple):
        return lowpoly_flame(name, mat[1], mat[2], parent, loc, w, h)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for vx, vy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        bm.verts.new((vx, vy, 0))
    bm.faces.new(bm.verts)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = (loc[0], loc[1], loc[2] + h / 2)
    ob.scale = (w / 2, h / 2, 1)
    ob.visible_shadow = False
    try:
        ob.visible_diffuse = ob.visible_glossy = False
    except Exception:
        pass
    BILLBOARDS.append(ob)
    return ob


def fire_light(k, loc, color="orange", energy=900.0, radius=1.0):
    ld = bpy.data.lights.new(k.name + "_light", "POINT")
    ld.color = (1.0, 0.55, 0.2) if color == "orange" else (0.35, 0.6, 1.0)
    ld.energy = energy
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(k.name + "_light", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = k.root
    lo.location = loc
    return lo


def _flames(k, color, spots, seed=1):
    """spots: [(x, y, z, w, h), ...] -> flames sharing a few materials (different seeds so they don't match)."""
    rng = random.Random(seed)
    for i, (x, y, z, w, h) in enumerate(spots):
        flame_plane("%s_flame%d" % (k.name, i), flame_material(color, seed=rng.choice((0.0, 3.1, 7.7, 12.4))),
                    k.root, (x, y, z), w, h)


def _pit(k, color, big=False):
    stone = ("#6b6f76", "#5a5e64", "#7c8087")
    for i in range(18):                                   # ring of chunky stones
        a = 2 * math.pi * i / 18
        k.box((1.5, 1.1, 0.9), (math.cos(a) * 4.2, math.sin(a) * 4.2, 0.45), stone[i % 3],
              rot=(0, 0, math.degrees(a) + 90), rough=0.9)
    k.cyl(3.7, 0.25, (0, 0, 0.12), "#2a1a12", rough=1.0)                               # ash bed
    rng = random.Random(4)
    for i in range(14):                                   # glowing coals
        a, r = rng.uniform(0, 6.28), rng.uniform(0.3, 3.0)
        k.box((0.7, 0.6, 0.35), (math.cos(a) * r, math.sin(a) * r, 0.35), "#ff6a1a" if color == "orange" else "#4fa3ff",
              rot=(0, 0, rng.uniform(0, 90)), emit=2.5)
    sc = 2.4 if big else 1.4
    spots = [(0, 0, 0.2, 4.4 * sc, 7.5 * sc), (-1.6, 0.6, 0.2, 3.0 * sc, 5.2 * sc), (1.7, -0.4, 0.2, 3.2 * sc, 5.6 * sc),
             (0.6, 1.5, 0.2, 2.6 * sc, 4.4 * sc), (-0.8, -1.6, 0.2, 2.8 * sc, 4.8 * sc)]
    _flames(k, color, spots, seed=3)
    flame_plane(k.name + "_glow", glow_material(color, 0.9), k.root, (0, 0, -3 * sc), 14 * sc, 14 * sc)
    fire_light(k, (0, 0, 4 * sc), color, energy=2500.0 * sc * sc, radius=2.0)


def fire_pit(k):
    """The fire pit in the middle of town: stone ring, coals, a big living fire (origin = ground centre)."""
    _pit(k, "orange")


def fire_pit_inferno(k):
    """The pit erupting for an Inferno: twice as tall, blinding."""
    _pit(k, "orange", big=True)


def _ring(k, color, R=34.0):
    n = int(R * 1.7)
    spots = []
    rng = random.Random(int(R))
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n
        rr = R + rng.uniform(-0.8, 0.8)
        spots.append((math.cos(a) * rr, math.sin(a) * rr, 0.0, rng.uniform(5.5, 7.5), rng.uniform(8.0, 12.5)))
    _flames(k, color, spots, seed=11)
    for i in range(max(6, int(R / 3))):
        a = 2 * math.pi * i / max(6, int(R / 3))
        flame_plane("%s_glow%d" % (k.name, i), glow_material(color, 0.7), k.root, (math.cos(a) * R, math.sin(a) * R, -6.0), 22, 22)
    for i in range(8):
        a = 2 * math.pi * i / 8
        fire_light(k, (math.cos(a) * R, math.sin(a) * R, 4.0), color, energy=1800.0, radius=3.0)


def fire_ring(k):
    """A wall of fire around the whole town (radius 34 studs, centre = town centre)."""
    _ring(k, "orange")


def fire_ring_near(k):
    """The ring closing in: radius 20."""
    _ring(k, "orange", 20.0)


def fire_ring_close(k):
    """The ring ten steps away: radius 12."""
    _ring(k, "orange", 12.0)


def fire_ring_blue(k):
    """The ring turning blue at the end (radius 12)."""
    _ring(k, "blue", 12.0)


def hall_fire(k):
    """Flames and dark smoke pouring off a building front (origin = ground at the door; spreads 10 wide)."""
    spots = [(-4, 0, 0, 5, 9), (0, 0, 0, 6, 11), (4, 0, 0, 5, 9), (-2, -1, 7, 5, 8), (2.5, -1, 8, 5, 9), (0, -1.5, 13, 6, 9)]
    _flames(k, "orange", spots, seed=21)
    for i, (x, z, r) in enumerate(((-3, 22, 2.0), (1, 25, 2.4), (3.5, 21, 1.8), (-1, 29, 2.7), (2, 33, 2.3))):
        k.sphere(r, (x, -2, z), ("#6e6a68", "#7d7977", "#615d5b")[i % 3], rough=1.0)
    fire_light(k, (0, 2, 6), "orange", energy=6000.0, radius=4.0)


def handprint(k):
    """A black burned handprint on a door (flat on the local x-z plane, facing -y; origin = palm centre)."""
    c = "#0b0908"
    k.box((0.95, 0.06, 1.0), (0, 0, 0), c, bevel=0.02)
    for i, (dx, l) in enumerate(((-0.36, 0.62), (-0.12, 0.78), (0.12, 0.82), (0.36, 0.66))):
        k.box((0.2, 0.06, l), (dx, 0, 0.5 + l / 2 - 0.05), c, bevel=0.02)
    k.box((0.22, 0.06, 0.62), (-0.62, 0, -0.05), c, rot=(0, -40, 0), bevel=0.02)
    k.box((1.25, 0.03, 1.5), (0, 0.02, 0.35), "#3a1406", rough=1.0, emit=0.0, bevel=0.0)   # scorch halo
    for dx, dz in ((-0.5, -0.55), (0.45, -0.5), (0.0, 1.15)):
        k.box((0.12, 0.05, 0.12), (dx, -0.02, dz), "#ff6a1a", emit=4.0, bevel=0.0)       # still-glowing embers


def broom(k):
    """A street broom (held)."""
    k.cyl(0.07, 4.2, (0, 0, 0), "#9a6b3c", rough=0.8)
    k.box((1.1, 0.35, 0.35), (0, 0, -2.15), "#6b4a2b", rough=0.8)
    k.box((1.2, 0.4, 0.75), (0, 0, -2.65), "#d9b45a", rough=1.0)


def badge_grey(k):
    """The grey Dud badge (held up / pinned)."""
    k.cyl(0.42, 0.08, (0, 0, 0), "#8e9196", rot=(90, 0, 0), rough=0.4)
    k.cyl(0.3, 0.1, (0, -0.01, 0), "#6b6e73", rot=(90, 0, 0), rough=0.5)


def candle_holder(k):
    """A brass candle holder with a candle (stands on a surface; origin = its base)."""
    k.cyl(0.55, 0.12, (0, 0, 0.06), "#c08a2e", rough=0.3)
    k.cyl(0.12, 1.1, (0, 0, 0.65), "#c08a2e", rough=0.3)
    k.cyl(0.4, 0.12, (0, 0, 1.2), "#c08a2e", rough=0.3, r2=0.3)
    k.cyl(0.18, 0.9, (0, 0, 1.7), "#f5efe0", rough=0.7)


def candle_holder_melted(k):
    """The same holder melted into a glowing puddle."""
    k.sphere(0.9, (0, 0, 0.05), "#d69a3a", scale=(1.4, 1.0, 0.18), rough=0.2, emit=0.8)
    k.sphere(0.3, (0.2, 0.1, 0.25), "#c08a2e", scale=(1, 1, 0.8), rough=0.3)
    k.box((0.25, 0.3, 0.12), (-0.5, 0.2, 0.15), "#f5efe0", rot=(0, 0, 30), rough=0.7)


def ash_pile(k):
    """Grey ash heaps for sweeping."""
    rng = random.Random(9)
    for i in range(7):
        k.sphere(rng.uniform(0.5, 1.0), (rng.uniform(-2, 2), rng.uniform(-1.2, 1.2), 0), rng.choice(("#5b5856", "#6d6a67", "#4a4644")),
                 scale=(1.3, 1.0, 0.35), rough=1.0)


def fireball(k):
    """A thrown ball of fire (orange)."""
    k.sphere(0.45, (0, 0, 0), "#ffcf6b", emit=12.0)
    _flames(k, "orange", [(0, 0, -1.0, 2.2, 3.0)], seed=31)
    fire_light(k, (0, 0, 0), "orange", energy=500.0, radius=0.5)


def fireball_blue(k):
    """Noob's tiny blue flame, thrown."""
    k.sphere(0.25, (0, 0, 0), "#dff6ff", emit=14.0)
    _flames(k, "blue", [(0, 0, -0.6, 1.2, 1.8)], seed=37)
    fire_light(k, (0, 0, 0), "blue", energy=250.0, radius=0.4)


def grow_flame(k):
    """A single big standing flame (for small fires anywhere)."""
    _flames(k, "orange", [(0, 0, 0, 3.0, 5.0)], seed=41)
    fire_light(k, (0, 0, 2.5), "orange", energy=600.0, radius=1.0)

BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack plate tray pizza_box pizza_box_closed nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon clock_face clock_hand birdseed gold_key watch backpack car duck_night_light noob_hat top_hat promise_poster sky_lights fire_pit fire_pit_inferno fire_ring fire_ring_near fire_ring_close fire_ring_blue hall_fire handprint broom badge_grey candle_holder candle_holder_melted ash_pile fireball fireball_blue grow_flame").split()}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
