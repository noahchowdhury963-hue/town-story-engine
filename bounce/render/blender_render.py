"""Blender side of the bounce engine: renders a baked scene (JSON from core/anim.py Scene.bake) to PNG frames.

    blender -b --python bounce/render/blender_render.py -- <bake.json> <outdir> [--res 540x960] [--samples 16]
            [--frames a-b] [--blur 0.5] [--dof 0] [--quality auto|preview|final] [--look day|night|interior]

Uses the project's R6 avatars (assets/avatars/<name>, real Roblox meshes) through blender/rbx_import.py.
EEVEE, Standard view transform, Roblox "Future"-like look (render/sets.py LOOKS): sun with a 2 deg penumbra,
blue-violet ambient, compositor bloom + saturation/contrast grade, distance haze, auto depth of field.

--dof   0 (default) = automatic from the look: background blur by shot size (framed height at the camera
          target): wides sharp, mediums ~3 px, close-ups ~6 px by day; night 5/8.5/11 px (at 540 wide).
        >0 = fixed physical f-stop (old behaviour), <0 = off.
--quality  preview (fast, ~0.2 s/frame at 540x960) | final (more shadow rays, raytraced GI, AO). auto = final
          when the width is >= 1080 or --samples >= 32.
--look  override the set's look. bake.json may also carry "look": "<name>" or {key: value} overrides.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BOUNCE = os.path.dirname(HERE)
ROOT = os.path.dirname(BOUNCE)
sys.path.insert(0, os.path.join(ROOT, "blender"))
sys.path.insert(0, HERE)
import rbx_import  # noqa: E402
import sets as bsets  # noqa: E402  (bounce/render/sets.py)

argv = sys.argv[sys.argv.index("--") + 1:]
bake_path, outdir = os.path.abspath(argv[0]), os.path.abspath(argv[1])


def opt(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


RES = [int(v) for v in opt("--res", "540x960").split("x")]
SAMPLES = int(opt("--samples", 16))
BLUR = float(opt("--blur", 0.5))
DOF = float(opt("--dof", 0))          # 0 = auto from the look, >0 fixed f-stop, <0 off
FR = opt("--frames", None)
QUALITY = opt("--quality", "auto")
if QUALITY == "auto":
    QUALITY = "final" if (RES[0] >= 1080 or SAMPLES >= 32) else "preview"
FACES = os.path.join(ROOT, "assets", "generated", "faces")

data = json.load(open(bake_path))
frames = data["frames"]
# per-joint euler order (limbs "XZY" = Roblox CFrame.Angles(raise, twist, swing)); old bakes: all "XYZ"
JOINT_ORDER = data.get("joint_order", {})
SET_NAME = data.get("set", "baseplate")
LOOK = bsets.look_for(SET_NAME, opt("--look", None) or data.get("look"))
if data.get("cine"):            # cinematic grade: deep background blur, punchier contrast, stronger key + shadows
    if LOOK.get("dof") and max(px for _, px in LOOK["dof"]) > 0:
        LOOK["dof"] = ((24.0, 2.0), (14.0, 7.0), (8.0, 12.0), (4.0, 16.0))
    LOOK["contrast"] = LOOK.get("contrast", 0) + 0.10
    LOOK["sat"] = LOOK.get("sat", 1.0) * float(os.environ.get("CINE_SAT", 1.16))
    if not (LOOK.get("night") or "night" in str(LOOK.get("name"))):
        LOOK["exposure"] = LOOK.get("exposure", 0.0) + float(os.environ.get("CINE_EXP", -0.35))
    if LOOK.get("name") in ("day", "room", "interior", "hall", "dusk", "aerial"):   # warm daylight, not blue
        if LOOK.get("sun"):
            LOOK["sun"]["color"] = os.environ.get("CINE_SUN", "#ffe0b0")
        if LOOK.get("ambient"):
            LOOK["ambient"]["color"] = os.environ.get("CINE_AMB", "#c4bfe6")
        if LOOK.get("haze"):
            LOOK["haze"]["color"] = "#d8e4ec"
    if LOOK.get("sun") and LOOK["sun"].get("energy"):
        LOOK["sun"]["energy"] *= 1.25
    if LOOK.get("ambient"):
        LOOK["ambient"]["strength"] *= 0.8
    if LOOK.get("haze"):
        LOOK["haze"]["max"] = LOOK["haze"].get("max", 0.5) * 0.75

NATURAL = bool(os.environ.get("NATURAL") or data.get("natural"))
if NATURAL:     # natural daylight (2026-12-19 look test): softer colour, neutral sun, less glow, AgX highlights
    LOOK["sat"] = LOOK.get("sat", 1.0) * float(os.environ.get("NAT_SAT", 1.15))
    LOOK["contrast"] = LOOK.get("contrast", 0.0) + float(os.environ.get("NAT_CON", 0.04))
    LOOK["bloom"] = min(LOOK.get("bloom", 0.0), 0.12)
    LOOK["bloom_threshold"] = 1.2
    LOOK["lift"] = (0.0, 0.0, 0.0)
    if not (LOOK.get("night") or "night" in str(LOOK.get("name"))) and LOOK.get("name") not in ("gold", "dusk"):
        if LOOK.get("sun"):
            LOOK["sun"]["color"] = "#fff6ea"
            LOOK["sun"]["angle"] = 4.0
            LOOK["sun"]["energy"] = LOOK["sun"].get("energy", 2.75) * 1.15
        if LOOK.get("ambient"):
            LOOK["ambient"]["color"] = "#c9d8ee"
        if LOOK.get("haze"):
            LOOK["haze"]["color"] = "#dfe8f0"
    LOOK["exposure"] = LOOK.get("exposure", 0.0) + float(os.environ.get("NAT_EXP", 0.0))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.resolution_percentage = 100
scene.render.fps = data["fps"]
scene.frame_start, scene.frame_end = 1, len(frames)
if FR:
    a, b = FR.split("-")
    scene.frame_start, scene.frame_end = int(a), int(b)
ee = scene.eevee
ee.taa_render_samples = SAMPLES
final = QUALITY == "final"
for attr, val in (("use_shadows", True), ("use_raytracing", final), ("shadow_ray_count", 3 if final else 1),
                  ("shadow_step_count", 12 if final else 6), ("use_fast_gi", True),
                  ("fast_gi_distance", 6.0), ("shadow_resolution_scale", 1.0 if final else 0.5),
                  ("bokeh_max_size", 60.0), ("gi_diffuse_bounces", 2)):
    try:
        setattr(ee, attr, val)
    except Exception:
        pass
try:
    ee.ray_tracing_options.resolution_scale = "2"
except Exception:
    pass
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
if NATURAL:
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = os.environ.get("NAT_LOOK", "AgX - High Contrast")
    except Exception as e:
        print("AgX not available:", e)
scene.view_settings.exposure = 0.0
scene.render.use_motion_blur = BLUR > 0
if BLUR > 0:
    scene.render.motion_blur_shutter = BLUR
    try:
        ee.motion_blur_steps = 2
    except Exception:
        pass
scene.render.image_settings.file_format = "PNG"
try:
    bpy.context.preferences.system.anisotropic_filter = "FILTER_16"   # keeps the stud grid crisp to the horizon
except Exception:
    pass
scene.render.film_transparent = False

# ------------------------------------------------------------------ camera (first: billboards track it)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = 24.0
cam.data.clip_start = 0.1
cam.data.clip_end = 5000
cam.rotation_mode = "QUATERNION"

# ------------------------------------------------------------------ set
SET = bsets.build(SET_NAME, scene, LOOK)
for p in data.get("props", []):
    bsets.prop(p, data["fps"])
bsets.finish(LOOK)

# ------------------------------------------------------------------ actors
rigs = {}
for name, avatar in data["actors"].items():
    cdir = os.path.join(ROOT, "assets", "avatars_classic", avatar)      # real catalogue shirts/pants
    adir = cdir if os.path.isdir(cdir) and not os.environ.get("PAINTED") else os.path.join(ROOT, "assets", "avatars", avatar)
    rig = rbx_import.import_avatar(adir, name)
    rig["root"].rotation_mode = "XYZ"
    rigs[name] = rig
    for ob in rig["collection"].objects:
        if ob.type == "MESH":
            ob.visible_shadow = True

# hand props (phone / camera) on the right hand, shown in their windows; belly shell for heavy characters
HELD = {}
BELLY = {}


def _hand_item(kind, arm):
    import bmesh  # noqa
    def bx(name, size, loc, color, emit=0.0):
        me = bpy.data.meshes.new(name)
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(bsets.emit_mat(name, color, emit) if emit else bsets.mat(name, color, 0.35))
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        ob.parent = arm
        ob.location = loc
        return ob
    if kind not in ("phone", "camera"):           # prop library item, gripped per core/propinfo.py
        import proplib
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
        import propinfo
        loc, rot = propinfo.grip(kind)
        root = proplib.build(kind, parent=arm)
        root.location = loc
        root.rotation_euler = tuple(math.radians(a) for a in rot)
        return [root] + list(root.children_recursive)
    if kind == "phone":       # held at the hand, screen toward the face
        return [bx("phone", (0.55, 0.12, 0.95), (0, 0.18, -1.2), "#15161a"),
                bx("phone_screen", (0.45, 0.03, 0.8), (0, 0.11, -1.2), "#7dd3fc", 1.2),
                bx("phone_case", (0.58, 0.06, 0.98), (0, 0.26, -1.2), "#f472b6")]
    return [bx("camera_body", (1.0, 0.6, 0.65), (-0.3, 0.45, -1.15), "#2b2d33"),
            bx("camera_lens", (0.45, 0.45, 0.45), (-0.3, 0.9, -1.15), "#111111"),
            bx("camera_ring", (0.5, 0.06, 0.5), (-0.3, 1.12, -1.15), "#c0c4cc"),
            bx("camera_flash", (0.3, 0.1, 0.18), (-0.55, 0.78, -0.8), "#f8fafc", 0.6)]


for aname, items in (data.get("held") or {}).items():
    arm = rigs[aname]["parts"].get("Right Arm")
    if arm is None:
        continue
    for kind, t0, t1 in items:
        HELD.setdefault(aname, []).append((_hand_item(kind, arm), t0, t1))

for aname, rig in rigs.items():
    if any("girth" in fr["actors"].get(aname, {}) for fr in frames[:: max(1, len(frames) // 40)] + frames[-1:]):
        tor = rig["parts"]["Torso"]
        shell = bpy.data.objects.new(tor.name + "_belly", tor.data)      # same mesh + shirt texture, widened
        scene.collection.objects.link(shell)
        shell.parent = rig["joints"]["Torso"]
        shell.location = tor.location
        shell.rotation_euler = tor.rotation_euler
        shell.hide_render = True
        BELLY[aname] = shell
        rig["collection"].objects.link(shell) if shell.name not in rig["collection"].objects else None

# promise lights (baked "orb" [mode 0 off/1 glow/2 black, brightness, seconds since the mode changed]),
# the bucket hat that hides one ("hat"), and an actor's own hat accessory taken off ("acc_off")
ORBS, HATS, ACCS = {}, {}, {}


import random


def _orb_nodes(nm):
    m = bpy.data.materials.new(nm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m["no_haze"] = True
    return m, nt, nt.nodes, nt.links


def _math(N, L, op, a, b=None, clamp=False):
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


def _radial(N, L):
    """Object-space radius r (0 at the centre, 1 at the plane edge) and angle (radians)."""
    tc = N.new("ShaderNodeTexCoord")
    ln = N.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    L.new(tc.outputs["Object"], ln.inputs[0])
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    ang = _math(N, L, "ARCTAN2", sep.outputs[1], sep.outputs[0])
    return ln.outputs["Value"], ang, tc


def _falloff(N, L, r, p):
    return _math(N, L, "POWER", _math(N, L, "SUBTRACT", 1.0, r, clamp=True), p)


def _glow_mat(nm, col, additive=True, power=2.6, smoky=False):
    """Camera-facing soft glow: additive light (or a darkening smoke when additive=False)."""
    m, nt, N, L = _orb_nodes(nm)
    r, ang, tc = _radial(N, L)
    fall = _falloff(N, L, r, power)
    if smoky:                                    # churning smoke: 4D noise breaks the disc up
        noi = N.new("ShaderNodeTexNoise")
        noi.noise_dimensions = "4D"
        noi.inputs["Scale"].default_value = 2.2
        noi.inputs["Detail"].default_value = 5.0
        L.new(tc.outputs["Object"], noi.inputs["Vector"])
        m["noise"] = noi.name
        fall = _math(N, L, "MULTIPLY", fall, _math(N, L, "MULTIPLY", _math(N, L, "POWER", noi.outputs["Fac"], 1.5), 2.4))
    out = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = bsets.hexcol(col)
    tr = N.new("ShaderNodeBsdfTransparent")
    gain = _math(N, L, "MULTIPLY", fall, 1.0)
    gain_node = gain.node
    if additive:
        L.new(gain, em.inputs["Strength"])
        add = N.new("ShaderNodeAddShader")
        L.new(tr.outputs[0], add.inputs[0])
        L.new(em.outputs[0], add.inputs[1])
        L.new(add.outputs[0], out.inputs["Surface"])
    else:
        em.inputs["Strength"].default_value = 1.0
        mix = N.new("ShaderNodeMixShader")
        L.new(_math(N, L, "MINIMUM", gain, 0.92), mix.inputs[0])
        L.new(tr.outputs[0], mix.inputs[1])
        L.new(em.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], out.inputs["Surface"])
    return m, em, gain_node


def _ray_mat(nm, col, n_rays):
    """Soft light rays (n_rays spokes) fading out from the centre; 'phase' turns them."""
    m, nt, N, L = _orb_nodes(nm)
    r, ang, _ = _radial(N, L)
    ph = N.new("ShaderNodeValue")
    a = _math(N, L, "ADD", _math(N, L, "MULTIPLY", ang, float(n_rays)), ph.outputs[0])
    a2 = _math(N, L, "ADD", _math(N, L, "MULTIPLY", ang, float(n_rays + 3)), _math(N, L, "MULTIPLY", ph.outputs[0], -1.7))
    s1 = _math(N, L, "POWER", _math(N, L, "ADD", 0.5, _math(N, L, "MULTIPLY", _math(N, L, "SINE", a), 0.5)), 7.0)
    s2 = _math(N, L, "POWER", _math(N, L, "ADD", 0.5, _math(N, L, "MULTIPLY", _math(N, L, "SINE", a2), 0.5)), 11.0)
    rays = _math(N, L, "ADD", s1, _math(N, L, "MULTIPLY", s2, 0.6))
    fall = _falloff(N, L, r, 1.8)
    inner = _math(N, L, "MINIMUM", _math(N, L, "MULTIPLY", r, 4.0), 1.0)      # no rays inside the ball
    v = _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", rays, fall), inner)
    gain = _math(N, L, "MULTIPLY", v, 1.0)
    out = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = bsets.hexcol(col)
    L.new(gain, em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    add = N.new("ShaderNodeAddShader")
    L.new(tr.outputs[0], add.inputs[0])
    L.new(em.outputs[0], add.inputs[1])
    L.new(add.outputs[0], out.inputs["Surface"])
    return m, em, gain.node, ph


def _ball_mat(nm):
    """The ball itself: swirling 4D noise inside, bright fresnel rim; colours / strength set per frame."""
    m, nt, N, L = _orb_nodes(nm)
    tc = N.new("ShaderNodeTexCoord")
    noi = N.new("ShaderNodeTexNoise")
    noi.noise_dimensions = "4D"
    noi.inputs["Scale"].default_value = 2.6
    noi.inputs["Detail"].default_value = 4.0
    L.new(tc.outputs["Object"], noi.inputs["Vector"])
    lw = N.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = N.new("ShaderNodeMix")
    ramp.data_type = "RGBA"
    swirl = _math(N, L, "POWER", noi.outputs["Fac"], 2.2)
    edge = lw.outputs["Facing"]
    mixf = _math(N, L, "MINIMUM", _math(N, L, "ADD", _math(N, L, "MULTIPLY", edge, 0.8),
                                       _math(N, L, "MULTIPLY", swirl, 0.9)), 1.0)
    L.new(mixf, next(s for s in ramp.inputs if s.identifier == 'Factor_Float'))
    em = N.new("ShaderNodeEmission")
    L.new(next(s for s in ramp.outputs if s.identifier == 'Result_Color'), em.inputs["Color"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 1.0
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    out = N.new("ShaderNodeOutputMaterial")
    L.new(mix.outputs[0], out.inputs["Surface"])
    return m, dict(em=em, a=next(s for s in ramp.inputs if s.identifier == 'A_Color'), b=next(s for s in ramp.inputs if s.identifier == 'B_Color'), noise=noi, mix=mix)


def _orb_obj(nm, mesh_op, mat, parent, billboard=False, **kw):
    mesh_op(**kw)
    o = bpy.context.active_object
    o.name = nm
    if mesh_op is not bpy.ops.mesh.primitive_plane_add:
        bpy.ops.object.shade_smooth()
    for c in list(o.users_collection):
        c.objects.unlink(o)
    scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    o.location = (0, 0, 0)
    o.visible_shadow = False
    try:
        o.visible_diffuse = o.visible_glossy = False
    except Exception:
        pass
    o.hide_render = True
    if billboard:
        c = o.constraints.new("TRACK_TO")
        c.target = cam
        c.track_axis = "TRACK_Z"
        c.up_axis = "UP_Y"
    return o


def _orb_kit(aname, rig):
    joint = rig["joints"]["Head"]
    piv = bpy.data.objects.new("%s_orbpiv" % aname, None)
    scene.collection.objects.link(piv)
    piv.parent = joint
    piv.location = (0, 0, 2.45)
    sph, ico, pln = bpy.ops.mesh.primitive_uv_sphere_add, bpy.ops.mesh.primitive_ico_sphere_add, bpy.ops.mesh.primitive_plane_add
    k = {}
    m, k["ball"] = _ball_mat("%s_orb_ball" % aname)
    k["ball_o"] = _orb_obj("%s_orb_ball" % aname, sph, m, piv, segments=40, ring_count=24, radius=0.38)
    mc = bsets.emit_mat("%s_orb_core" % aname, "#fffdf2", 14.0)
    k["core_m"] = mc
    k["core_o"] = _orb_obj("%s_orb_core" % aname, sph, mc, piv, segments=24, ring_count=14, radius=0.17)
    m, k["glow_em"], k["glow_g"] = _glow_mat("%s_orb_glow" % aname, "#ffc24a")
    k["glow_o"] = _orb_obj("%s_orb_glow" % aname, pln, m, piv, billboard=True, size=2.0)
    m, k["rays_em"], k["rays_g"], k["rays_ph"] = _ray_mat("%s_orb_rays" % aname, "#ffe08a", 8)
    k["rays_o"] = _orb_obj("%s_orb_rays" % aname, pln, m, piv, billboard=True, size=2.0)
    m, k["smoke_em"], k["smoke_g"] = _glow_mat("%s_orb_smoke" % aname, "#0a0612", additive=False, power=1.1, smoky=True)
    k["smoke_o"] = _orb_obj("%s_orb_smoke" % aname, pln, m, piv, billboard=True, size=2.0)
    m, k["rim_em"], k["rim_g"] = _glow_mat("%s_orb_rim" % aname, "#7a3cff")
    k["rim_o"] = _orb_obj("%s_orb_rim" % aname, pln, m, piv, billboard=True, size=2.0)
    # sparkles (glow) / wisps (black): tiny bits on tilted orbits
    k["bits"] = []
    rng = random.Random(sum(map(ord, aname)) * 31)
    for j in range(9):
        mb = bsets.emit_mat("%s_orb_bit%d" % (aname, j), "#fff6c8", 22.0)
        o = _orb_obj("%s_orb_bit%d" % (aname, j), ico, mb, piv, subdivisions=1, radius=0.045)
        k["bits"].append(dict(o=o, m=mb, r=rng.uniform(0.55, 0.95), sp=rng.uniform(0.35, 0.8) * rng.choice((-1, 1)),
                              ph=rng.uniform(0, 6.283), tilt=rng.uniform(-0.9, 0.9), tw=rng.uniform(3.0, 7.0),
                              rise=rng.uniform(0.0, 1.0)))
    ld = bpy.data.lights.new("%s_orblight" % aname, "POINT")
    ld.color = (1.0, 0.8, 0.45)
    ld.energy = 0.0
    ld.shadow_soft_size = 0.4
    try:
        ld.use_shadow = False
    except Exception:
        pass
    lo = bpy.data.objects.new("%s_orblight" % aname, ld)
    scene.collection.objects.link(lo)
    lo.parent = piv
    k.update(piv=piv, lamp=lo)
    return k


def _emit_strength(mat, v, col=None):
    for n in mat.node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs["Strength"].default_value = v
            if col:
                n.inputs["Color"].default_value = bsets.hexcol(col)


def _hat_kit(aname, rig):
    import proplib
    root = proplib.build("noob_hat", parent=rig["joints"]["Head"])
    root.location = (0, 0, 0.98)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.74, minor_radius=0.05, major_segments=40, minor_segments=8)
    ring = bpy.context.active_object
    for c in list(ring.users_collection):
        c.objects.unlink(ring)
    scene.collection.objects.link(ring)
    ring.data.materials.append(bsets.emit_mat("hat_leak", "#ffd36b", 6.0))
    ring.parent = root
    ring.location = (0, 0, -0.06)
    ring.visible_shadow = False
    return dict(objs=[root] + list(root.children_recursive), ring=ring)


_probe = frames[:: max(1, len(frames) // 60)] + frames[-1:]
for aname, rig in rigs.items():
    if any("orb" in fr["actors"].get(aname, {}) for fr in _probe):
        ORBS[aname] = _orb_kit(aname, rig)
    if any("hat" in fr["actors"].get(aname, {}) for fr in _probe):
        HATS[aname] = _hat_kit(aname, rig)
    if any("acc_off" in fr["actors"].get(aname, {}) for fr in _probe):
        ACCS[aname] = [o for o in rig["collection"].objects if o.type == "MESH" and "Accessory" in o.name]


# fire on a person (Starfire): baked "fire" [mode, size k, seconds since the mode changed]
# modes 0 off, 1 orange flame in the right hand, 2 blue flame in the hand, 3 orange Inferno body fire, 4 blue Inferno
FIRES = {}


def _follow_empty(nm, target, off):
    e = bpy.data.objects.new(nm, None)
    scene.collection.objects.link(e)
    c = e.constraints.new("COPY_LOCATION")
    c.target = target
    c.use_offset = True
    e.location = off
    return e


def _fire_kit(aname, rig):
    import proplib as pl
    fist = bpy.data.objects.new("%s_fist" % aname, None)
    scene.collection.objects.link(fist)
    fist.parent = rig["joints"]["Right Arm"]
    fist.location = (0, 0, -2.05)
    hand = _follow_empty("%s_handfire" % aname, fist, (0, 0, 0.1))
    body = _follow_empty("%s_bodyfire" % aname, rig["joints"]["Torso"], (0, 0, 0))
    k = dict(hand=hand, body=body, sets={})
    for col in ("orange", "blue"):
        hp = [pl.flame_plane("%s_hf_%s%d" % (aname, col, i), pl.flame_material(col, seed=s), hand, (0, 0, 0), w, h)
              for i, (s, w, h) in enumerate(((0.0, 1.1, 1.9), (5.3, 0.7, 1.3)))]
        bp = [pl.flame_plane("%s_bf_%s%d" % (aname, col, i), pl.flame_material(col, seed=s, gain=4.5), body, (x, y - 1.8, z), w, h)
              for i, (x, y, z, s, w, h) in enumerate(((-2.0, -0.6, -3.4, 0.0, 4.4, 10.0), (2.0, -0.6, -3.4, 3.1, 4.4, 10.0),
                                                        (0.0, -1.4, -3.4, 7.7, 6.5, 14.0), (-1.1, -1.0, 0.3, 12.4, 3.2, 7.0),
                                                        (1.1, -1.0, 0.4, 3.1, 3.2, 6.5), (-2.6, 0.2, -1.0, 5.3, 2.4, 5.5),
                                                        (2.6, 0.2, -1.0, 9.1, 2.4, 5.5), (-0.7, 0.9, -3.4, 2.2, 1.8, 3.6),
                                                        (0.8, 0.9, -3.4, 6.6, 1.8, 3.4)))]
        bp.append(pl.flame_plane("%s_bg_%s" % (aname, col), pl.glow_material(col, 1.1), body, (0, -1.6, -6.0), 13.0, 13.0))
        hp.append(pl.flame_plane("%s_hg_%s" % (aname, col), pl.glow_material(col, 1.6), hand, (0, -0.3, -0.9), 2.6, 2.6))
        k["sets"][col] = dict(hand=hp, body=bp)
    ld = bpy.data.lights.new("%s_firelight" % aname, "POINT")
    ld.energy = 0.0
    ld.shadow_soft_size = 0.5
    lo = bpy.data.objects.new("%s_firelight" % aname, ld)
    scene.collection.objects.link(lo)
    k["lamp"] = lo
    return k


for aname, rig in rigs.items():
    if any("fire" in fr["actors"].get(aname, {}) for fr in _probe):
        FIRES[aname] = _fire_kit(aname, rig)


def _fire_update(name, st, vis, t_now):
    F = FIRES[name]
    mode, kv, since = st.get("fire", [0, 0.0, 99.0])
    pop = min(1.0, since / 0.25) if since < 99 else 1.0
    pop = max(pop, 0.02)
    k = max(0.05, kv)
    for col in ("orange", "blue"):
        on_hand = vis and ((mode == 1 and col == "orange") or (mode == 2 and col == "blue"))
        on_body = vis and ((mode == 3 and col == "orange") or (mode == 4 and col == "blue"))
        for o in F["sets"][col]["hand"]:
            o.hide_render = not on_hand
        for o in F["sets"][col]["body"]:
            o.hide_render = not on_body
    breath = 1.0 + 0.08 * math.sin(t_now * 9.0) + 0.05 * math.sin(t_now * 23.0)
    lamp = F["lamp"]
    lamp.data.energy = 0.0
    if mode in (1, 2):
        s = k * pop * breath
        F["hand"].scale = (s, s, s)
        lamp.location = F["hand"].matrix_world.translation
        lamp.data.color = (1.0, 0.55, 0.2) if mode == 1 else (0.3, 0.6, 1.0)
        lamp.data.energy = 140.0 * k * k * pop
    elif mode in (3, 4):
        s = k * pop * breath
        F["body"].scale = (s, s, s)
        lamp.location = F["body"].matrix_world.translation
        lamp.data.color = (1.0, 0.5, 0.15) if mode == 3 else (0.3, 0.55, 1.0)
        lamp.data.energy = 2600.0 * k * pop


def _orb_update(name, st, vis, t_now):
    hat = st.get("hat", 0) if name in HATS else 0
    if name in HATS:
        for o in HATS[name]["objs"]:
            o.hide_render = (not vis) or not hat
    if name in ACCS:
        for o in ACCS[name]:
            o.hide_render = (not vis) or bool(st.get("acc_off", 0))
    if name not in ORBS:
        return
    O = ORBS[name]
    mode, kv, since = st.get("orb", [0, 0.0, 99.0])
    if name in HATS:
        HATS[name]["ring"].hide_render = (not vis) or not (hat and mode == 1)
    show = vis and mode in (1, 2) and not hat
    glow, black = show and mode == 1, show and mode == 2
    for key, on in (("ball_o", show), ("core_o", glow), ("glow_o", glow), ("rays_o", glow),
                    ("smoke_o", black), ("rim_o", black)):
        O[key].hide_render = not on
    for b in O["bits"]:
        b["o"].hide_render = not show
    O["lamp"].data.energy = 0.0
    if not show:
        return
    u = min(1.0, since / 0.32)                                 # pop in: overshoot then settle
    pop = 1.0 if since >= 0.32 else (math.sin(u * math.pi * 0.5) * 1.18 if u < 0.8 else 1.18 - 0.18 * (u - 0.8) / 0.2)
    pop = max(pop, 0.02)
    O["piv"].location = (0, 0, 2.45 + 0.09 * math.sin(t_now * 2 * math.pi / 1.7))
    k = max(0.0, kv)
    breath = 1.0 + 0.06 * math.sin(t_now * 2 * math.pi / 1.3) + 0.025 * math.sin(t_now * 17.0)
    B = O["ball"]
    B["noise"].inputs["W"].default_value = t_now * (0.55 if glow else 0.9)
    if glow:
        B["a"].default_value = bsets.hexcol("#ffae2e")
        B["b"].default_value = bsets.hexcol("#fff6d2")
        B["em"].inputs["Strength"].default_value = (3.2 + 0.7 * k) * breath
        B["mix"].inputs[0].default_value = 0.82
        O["ball_o"].scale = (pop * (0.9 + 0.1 * min(k, 3.0)),) * 3
        _emit_strength(O["core_m"], (16.0 + 4.0 * k) * breath)
        O["core_o"].scale = (pop * breath,) * 3
        g = min(2.5, 1.25 * (1.0 + 0.2 * k ** 0.75)) * pop
        O["glow_o"].scale = (g, g, g)
        O["glow_g"].inputs[1].default_value = (1.5 + 0.35 * k) * breath
        rr = min(3.3, 2.0 * (1.0 + 0.13 * k ** 0.8)) * pop
        O["rays_o"].scale = (rr, rr, rr)
        O["rays_g"].inputs[1].default_value = (0.8 + 0.3 * k) * (0.85 + 0.15 * math.sin(t_now * 5.3))
        O["rays_ph"].outputs[0].default_value = t_now * 0.45
        O["lamp"].data.color = (1.0, 0.8, 0.45)
        O["lamp"].data.energy = 48.0 * max(k, 0.3) ** 0.6 * pop * breath
    else:                                                      # black: churning dark ball, purple edge, smoke
        B["a"].default_value = bsets.hexcol("#040208")
        B["b"].default_value = bsets.hexcol("#2c0f5c")
        B["em"].inputs["Strength"].default_value = 1.2 + 0.3 * math.sin(t_now * 3.1)
        B["mix"].inputs[0].default_value = 1.0
        O["ball_o"].scale = (pop * (1.05 + 0.04 * math.sin(t_now * 7.0)),) * 3
        s = 1.35 * pop * (1.0 + 0.05 * math.sin(t_now * 2.3))
        O["smoke_o"].scale = (s, s, s)
        O["smoke_g"].inputs[1].default_value = 2.6
        sm = O["smoke_o"].active_material
        sm.node_tree.nodes[sm["noise"]].inputs["W"].default_value = t_now * 0.7
        rm = 1.25 * pop
        O["rim_o"].scale = (rm, rm, rm)
        O["rim_g"].inputs[1].default_value = 2.4 + 0.6 * math.sin(t_now * 4.0)
        O["lamp"].data.color = (0.55, 0.3, 1.0)
        O["lamp"].data.energy = 7.0 * pop
    for b in O["bits"]:
        if glow:
            a = b["ph"] + b["sp"] * t_now * 2 * math.pi
            r = b["r"] * pop * (1.0 + 0.08 * min(k, 4.0))
            x, y = r * math.cos(a), r * math.sin(a)
            b["o"].location = (x, y * math.cos(b["tilt"]), y * math.sin(b["tilt"]) + 0.05 * math.sin(t_now * 3 + b["ph"]))
            tw = abs(math.sin(t_now * b["tw"] + b["ph"])) ** 3
            b["o"].scale = (0.35 + 1.0 * tw,) * 3
            _emit_strength(b["m"], 10.0 + 30.0 * tw, "#fff6c8")
        else:                                                  # wisps drift up around the ball and fade
            a = b["ph"] + 0.35 * b["sp"] * t_now * 2 * math.pi
            cyc = (t_now * 0.45 + b["rise"]) % 1.0
            r = (0.45 + 0.35 * cyc) * pop
            b["o"].location = (r * math.cos(a), r * math.sin(a), -0.2 + 0.9 * cyc)
            b["o"].scale = (0.9 * (1.0 - cyc) + 0.15,) * 3
            _emit_strength(b["m"], 4.0 * (1.0 - cyc), "#6a30d8")


# cooties bug kit (baked "bug" 0..3): green spots climb the body (0-1), antennae pop out (2), wings flap (3)
BUGS = {}


def _bug_kit(aname, rig):
    import bmesh
    import random as _r
    from mathutils import Vector as _V
    rng = _r.Random(sum(map(ord, aname)) * 7919)
    spot_m = bsets.mat("cootie_spot", "#5fd13f", 0.45)
    dark_m = bsets.mat("cootie_spot_dk", "#3c9a2a", 0.5)
    me = bpy.data.meshes.new("cootie_spot")                         # one shared flattened-sphere mesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(spot_m)
    spots = []
    plan = [("Left Arm", 0.00, 0.40, 8), ("Torso", 0.25, 0.70, 10), ("Right Arm", 0.40, 0.80, 7),
            ("Left Leg", 0.50, 0.85, 5), ("Right Leg", 0.55, 0.90, 5), ("Head", 0.70, 1.00, 6)]
    for part, u0, u1, n in plan:
        ob = rig["parts"].get(part)
        if ob is None:
            continue
        bb = [_V(c) for c in ob.bound_box]
        lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
        hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
        for k in range(n):
            fz = (k + rng.uniform(0.1, 0.9)) / n                    # bottom -> top, so they "climb"
            if part == "Head":
                fz = 0.25 + 0.5 * fz
            z = lo.z + (hi.z - lo.z) * (0.06 + 0.88 * fz)
            face = rng.choice(("front", "front", "left", "right", "back")) if part != "Head" else rng.choice(("left", "right", "back", "front_side"))
            fx, fy = rng.uniform(0.15, 0.85), rng.uniform(0.15, 0.85)
            x = lo.x + (hi.x - lo.x) * fx
            y = lo.y + (hi.y - lo.y) * fy
            r = rng.uniform(0.11, 0.2) * (0.8 if part == "Head" else 1.0)
            sc = [r, r, r]
            if face in ("front", "front_side"):
                y, sc[1] = hi.y + 0.01, r * 0.3
                if face == "front_side":
                    x = lo.x + (hi.x - lo.x) * rng.choice((0.12, 0.88))
            elif face == "back":
                y, sc[1] = lo.y - 0.01, r * 0.3
            elif face == "left":
                x, sc[0] = lo.x - 0.01, r * 0.3
            else:
                x, sc[0] = hi.x + 0.01, r * 0.3
            s = bpy.data.objects.new("%s_spot" % aname, me)
            s.data = me
            scene.collection.objects.link(s)
            s.parent = ob
            s.location = (x, y, z)
            s.scale = sc
            if rng.random() < 0.3:                                  # a few darker spots (per-object material)
                s.material_slots[0].link = "OBJECT"
                s.material_slots[0].material = dark_m
            s.hide_render = True
            spots.append((s, u0 + (u1 - u0) * fz))
    head = rig["parts"].get("Head")
    ant = []
    if head is not None:
        bb = [_V(c) for c in head.bound_box]
        top = max(c.z for c in bb)
        cy = (min(c.y for c in bb) + max(c.y for c in bb)) / 2
        stem_m, tip_m = bsets.mat("cootie_ant", "#1f2937", 0.5), bsets.mat("cootie_tip", "#5fd13f", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_antpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = head
            piv.location = (sx * 0.35, cy + 0.1, top - 0.15)
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 22), 0)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=1.5, location=(0, 0, 0.75))
            st = bpy.context.active_object
            st.data.materials.append(stem_m)
            st.parent = piv
            st.location = (0, 0, 0.75)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.2, location=(0, 0, 1.55))
            tp = bpy.context.active_object
            tp.data.materials.append(tip_m)
            tp.parent = piv
            tp.location = (0, 0, 1.55)
            for o in (st, tp):
                o.hide_render = True
            ant.append((piv, [st, tp]))
    tor = rig["parts"].get("Torso")
    wings = []
    if tor is not None:
        bb = [_V(c) for c in tor.bound_box]
        back = min(c.y for c in bb)
        ztop = max(c.z for c in bb)
        wing_m = bsets.emit_mat("cootie_wing", "#d9f7ff", 0.35)
        vein_m = bsets.mat("cootie_vein", "#7dd3fc", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_wingpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = tor
            piv.location = (sx * 0.25, back - 0.15, ztop - 0.35)
            parts = []
            for j, (L, Wd, dz) in enumerate(((2.6, 1.3, 0.35), (1.9, 0.9, -0.75))):   # big upper + small lower wing
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.5)   # oval wing
                w = bpy.context.active_object
                bpy.ops.object.shade_smooth()
                w.scale = (L, 0.05, Wd)
                w.location = (sx * (L / 2 + 0.1), 0, dz)
                w.rotation_euler = (0, math.radians(sx * (-18 if j == 0 else 15)), 0)
                w.data.materials.append(wing_m)
                w.parent = piv
                bpy.ops.mesh.primitive_cube_add(size=1.0)
                v = bpy.context.active_object
                v.scale = (L * 0.9, 0.07, 0.07)
                v.location = w.location
                v.rotation_euler = w.rotation_euler
                v.data.materials.append(vein_m)
                v.parent = piv
                parts += [w, v]
            for o in parts:
                o.hide_render = True
            wings.append((piv, parts, sx))
    BUGS[aname] = dict(spots=spots, ant=ant, wings=wings)


for aname, rig in rigs.items():
    if any(fr["actors"].get(aname, {}).get("bug", 0) > 0 for fr in frames):
        _bug_kit(aname, rig)


def _bug_update(name, st, vis, t_now):
    k = BUGS[name]
    g = st.get("bug", 0.0)
    for s, thr in k["spots"]:
        s.hide_render = (not vis) or min(g, 1.0) < thr + 1e-3 or g <= 0.0
    a = max(0.0, min(1.0, (g - 1.4) / 0.5))                          # antennae grow out (with a little overshoot)
    for piv, objs in k["ant"]:
        sc = a * (1.0 + 0.25 * math.sin(math.pi * a)) if a < 1 else 1.0
        piv.scale = (1.0, 1.0, max(0.001, sc))
        for o in objs:
            o.hide_render = (not vis) or a <= 0.02
    w = max(0.0, min(1.0, (g - 2.4) / 0.5))
    for piv, objs, sx in k["wings"]:
        flap = 28.0 * math.sin(t_now * 2 * math.pi * 7.0)              # buzz
        piv.rotation_euler = (0, math.radians(sx * flap), math.radians(sx * 35))
        piv.scale = (max(0.001, w), 1.0, max(0.001, w))
        for o in objs:
            o.hide_render = (not vis) or w <= 0.02


# holes: anyone below the floor stands in a visible pit (dark hole + cracked rim chunks) that follows them
HOLES = {}


def _make_hole(aname):
    import random as _r
    rng = _r.Random(hash(aname) & 0xffff)
    root = bpy.data.objects.new(aname + "_hole", None)
    scene.collection.objects.link(root)
    pit = bpy.data.meshes.new("pit")
    n, R = 20, 1.0
    vs = [(0.0, 0.0, 0.0)] + [(R * math.cos(2 * math.pi * k / n) * rng.uniform(0.9, 1.1),
                                R * math.sin(2 * math.pi * k / n) * rng.uniform(0.9, 1.1), 0.0) for k in range(n)]
    fs = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    pit.from_pydata(vs, [], fs)
    pit.materials.append(bsets.mat("pit", "#1b1512", 0.95))
    po = bpy.data.objects.new("pit", pit)
    scene.collection.objects.link(po)
    po.parent = root
    po.location = (0, 0, 0.03)
    objs = [po]
    rim = [bsets.mat("rim_a", "#8a7f78", 0.85), bsets.mat("rim_b", "#5c534d", 0.85)]
    for k in range(14):                                   # broken floor chunks tilted around the edge
        a = 2 * math.pi * k / 14 + rng.uniform(-0.15, 0.15)
        me = bpy.data.meshes.new("chunk")
        sx, sy, sz = rng.uniform(0.18, 0.32), rng.uniform(0.12, 0.22), rng.uniform(0.06, 0.12)
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(rng.choice(rim))
        c = bpy.data.objects.new("chunk", me)
        scene.collection.objects.link(c)
        c.parent = root
        r = 1.05 + rng.uniform(-0.05, 0.12)
        c.location = (r * math.cos(a), r * math.sin(a), 0.07)
        c.rotation_euler = (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), a)
        objs.append(c)
    HOLES[aname] = (root, objs)


for aname in rigs:
    if any(fr["actors"].get(aname, {}).get("loc", (0, 0, 0))[2] < -0.08 for fr in frames):
        _make_hole(aname)

GROUND = {}      # (round x, round y) -> top of the floor there (sidewalks and paths sit above z = 0)


def _ground_z(x, y):
    """Height of the walkable surface around (x, y): rays straight down at the hole's rim (outside the body),
    ignoring characters; the highest floor hit below 0.6 wins. Cached per 0.25 stud."""
    key = (round(x * 4), round(y * 4))
    if key in GROUND:
        return GROUND[key]
    dg = bpy.context.evaluated_depsgraph_get()
    rig_objs = {o.name for r in rigs.values() for o in r["collection"].objects}
    best = 0.0
    for dx, dy in ((1.9, 0), (-1.9, 0), (0, 1.9), (0, -1.9)):
        ok, loc, _n, _i, ob, _m = scene.ray_cast(dg, (x + dx, y + dy, 0.6), (0, 0, -1), distance=1.2)
        if ok and ob is not None and ob.name not in rig_objs and not ob.name.startswith(("pit", "chunk")):
            best = max(best, loc[2])
    GROUND[key] = best
    return best

# face swaps: one image node per head material, swapped by a frame handler
face_nodes = {}
for name, rig in rigs.items():
    head = rig["parts"]["Head"]
    if rig.get("data", {}).get("fixed_face"):          # imported heads with their own face baked in the atlas
        continue
    for slot in head.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                face_nodes[name] = (n, n.image)
face_imgs = {}


FACE_SET = data.get("face_set")


def face_image(fname):
    if fname == "rest1":                              # never the classic dot-eye smile (user, 2026-12-18)
        fname = "joy"
    if fname not in face_imgs:
        p = os.path.join(FACES, fname + ".png")
        if FACE_SET:                                   # the plan's face pack first, the built-in faces as fallback
            ps = os.path.join(os.path.dirname(FACES), "faces_" + FACE_SET, fname + ".png")
            if os.path.exists(ps):
                p = ps
        face_imgs[fname] = bpy.data.images.load(p, check_existing=True) if os.path.exists(p) else None
    return face_imgs[fname]


for _n, _fn in (data.get("default_faces") or {}).items():      # face pack: resting face replaces the avatar's own
    if _n in face_nodes:
        _img = face_image(_fn)
        if _img is not None:
            face_nodes[_n] = (face_nodes[_n][0], _img)
            face_nodes[_n][0].image = _img


# ------------------------------------------------------------------ compositor: bloom + grade


def build_compositor(lk):
    """Exposure -> bloom (glare) -> to sRGB -> saturation, contrast, lift -> back to linear.
    Grading in display space matches Roblox ColorCorrection (contrast pivots on mid grey)."""
    ng = bpy.data.node_groups.new("bounce_comp", "CompositorNodeTree")
    try:
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    except Exception:
        pass
    N, L = ng.nodes, ng.links.new
    rl = N.new("CompositorNodeRLayers")
    cur = rl.outputs["Image"]
    if lk.get("exposure"):
        ex = N.new("CompositorNodeExposure")
        ex.inputs["Exposure"].default_value = lk["exposure"]
        L(cur, ex.inputs["Image"])
        cur = ex.outputs["Image"]
    if lk.get("bloom"):
        g = N.new("CompositorNodeGlare")
        g.inputs["Type"].default_value = "Bloom"
        try:
            g.inputs["Quality"].default_value = "High" if final else "Medium"
        except Exception:
            pass
        g.inputs["Threshold"].default_value = lk.get("bloom_threshold", 0.9)
        g.inputs["Smoothness"].default_value = 0.25
        g.inputs["Strength"].default_value = lk["bloom"]
        g.inputs["Size"].default_value = lk.get("bloom_size", 0.55)
        L(cur, g.inputs["Image"])
        cur = g.outputs["Image"]
    to = N.new("CompositorNodeConvertColorSpace")
    to.from_color_space, to.to_color_space = "Linear Rec.709", "sRGB"
    L(cur, to.inputs["Image"])
    cur = to.outputs["Image"]
    if abs(lk.get("sat", 1.0) - 1.0) > 1e-3:
        hs = N.new("CompositorNodeHueSat")
        hs.inputs["Saturation"].default_value = lk["sat"]
        L(cur, hs.inputs["Image"])
        cur = hs.outputs["Image"]
    if abs(lk.get("contrast", 0.0)) > 1e-3:
        bc = N.new("CompositorNodeBrightContrast")
        bc.inputs["Contrast"].default_value = 100.0 * lk["contrast"]
        L(cur, bc.inputs["Image"])
        cur = bc.outputs["Image"]
    lift = lk.get("lift") or (0, 0, 0)
    if any(abs(v) > 1e-4 for v in lift):
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "ADD"
        mx.inputs[0].default_value = 1.0
        L(cur, mx.inputs[6])
        mx.inputs[7].default_value = (lift[0], lift[1], lift[2], 1.0)
        cur = mx.outputs[2]
    back = N.new("CompositorNodeConvertColorSpace")
    back.from_color_space, back.to_color_space = "sRGB", "Linear Rec.709"
    L(cur, back.inputs["Image"])
    out = N.new("NodeGroupOutput")
    L(back.outputs["Image"], out.inputs[0])
    scene.compositing_node_group = ng
    try:
        scene.render.use_compositing = True
    except Exception:
        pass


build_compositor(LOOK)


# ------------------------------------------------------------------ DOF


def cam_quat(pos, target, roll):
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat("-Z", "Y")
    q = q @ Euler((0, 0, math.radians(roll))).to_quaternion()
    return q


def _interp(table, h):
    """table: ((framed_height, px), ...) descending heights."""
    if h >= table[0][0]:
        return table[0][1]
    for (h0, p0), (h1, p1) in zip(table, table[1:]):
        if h >= h1:
            u = (h0 - h) / (h0 - h1)
            return p0 + (p1 - p0) * u
    return table[-1][1]


def auto_fstop(D, fov_deg, px540, behind=12.0):
    """f-stop that blurs a background `behind` studs past the focus plane by px540 px (at 540 wide)."""
    if px540 <= 0.05:
        return 0.0
    f = 12.0 / math.tan(math.radians(fov_deg) / 2)     # mm, 24 mm sensor height
    Dm, Db = D * 1000.0, (D + behind) * 1000.0
    coc_mm = px540 * (RES[0] / 540.0) / RES[1] * 24.0
    N = f * f * (Db - Dm) / (coc_mm * Db * max(Dm - f, 1.0))
    return max(0.02, min(64.0, N))


dof_table = LOOK.get("dof")
use_dof = DOF > 0 or (DOF == 0 and bool(dof_table))
cam.data.dof.use_dof = use_dof
if DOF > 0:
    cam.data.dof.aperture_fstop = DOF

# ------------------------------------------------------------------ keyframes (one per frame for everything)
dof_log = []
for i, fr in enumerate(frames):
    f = i + 1
    c = fr["cam"]
    cam.location = c["pos"]
    cam.rotation_quaternion = cam_quat(c["pos"], c["target"], c["roll"])
    cam.data.angle = math.radians(c["fov"])
    cam.data.shift_x, cam.data.shift_y = c["sx"], c["sy"]
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.keyframe_insert("shift_x", frame=f)
    cam.data.keyframe_insert("shift_y", frame=f)
    if use_dof:
        D = (Vector(c["pos"]) - Vector(c["target"])).length
        cam.data.dof.focus_distance = D
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
        if DOF == 0:
            h = 2 * D * math.tan(math.radians(c["fov"]) / 2)
            px = _interp(dof_table, h)
            N = auto_fstop(D, c["fov"], px)
            cam.data.dof.aperture_fstop = N if N > 0 else 64.0
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
            dof_log.append((f, round(h, 1), round(px, 1), round(N, 2)))
    for name, st in fr["actors"].items():
        rig = rigs[name]
        r = rig["root"]
        r.location = st["loc"]
        r.rotation_euler = (0, 0, st["yaw"])
        if "scale" in st:                       # plan_story "grow": the whole body scales about the feet
            r.scale = (st["scale"],) * 3
            r.keyframe_insert("scale", frame=f)
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_euler", frame=f)
        r.hide_render = not st.get("vis", True)
        r.keyframe_insert("hide_render", frame=f)
        for part, e in st["joints"].items():
            j = rig["joints"][part]
            j.rotation_mode = JOINT_ORDER.get(part, "XYZ")
            j.rotation_euler = e
            j.keyframe_insert("rotation_euler", frame=f)
if dof_log:
    print("DOF (frame, framed h, px, f-stop):", dof_log[:: max(1, len(dof_log) // 8)])


# visibility of children follows root via a handler (hide_render does not inherit)
def _apply_frame(scn, *_):
    i = max(0, min(len(frames) - 1, scn.frame_current - 1))
    fr = frames[i]
    for name, st in fr["actors"].items():
        vis = st.get("vis", True)
        for ob in rigs[name]["collection"].objects:
            ob.hide_render = not vis
        t_now = (scn.frame_current - 1) / data["fps"]
        for objs, t0, t1 in HELD.get(name, []):
            show = vis and t0 <= t_now <= t1
            for o in objs:
                o.hide_render = not show
        if name in HOLES:
            root, objs = HOLES[name]
            depth = -st["loc"][2]
            show = vis and depth > 0.08
            for o in objs:
                o.hide_render = not show
            if show:
                rad = 1.35 + 0.25 * min(1.0, depth / 2.0) + 0.25 * st.get("girth", 0.0)
                root.location = (st["loc"][0], st["loc"][1], HOLE_Z.get((name, scn.frame_current), 0.0))
                root.scale = (rad, rad, 1.0)
        if name in BUGS:
            _bug_update(name, st, vis, t_now)
        if name in ORBS or name in HATS or name in ACCS:
            _orb_update(name, st, vis, t_now)
        if name in FIRES:
            _fire_update(name, st, vis, t_now)
        if name in BELLY:
            g = st.get("girth", 0.0)
            BELLY[name].hide_render = (not vis) or g < 0.03
            BELLY[name].scale = (1.0 + 0.22 * g, 1.0 + 1.25 * g, 0.92 - 0.05 * g)   # x wide, y = belly out
        fn = st.get("face")
        if name in face_nodes:
            node, orig = face_nodes[name]
            node.image = (face_image(fn) if fn else None) or orig   # None = the avatar's own face
    bsets.update_effects(scn.frame_current, data, fr)
    bsets.update_cutaways(fr["cam"]["pos"], fr["cam"].get("target"))
    bsets.apply_shot_hides(fr.get("cut", 0), (scn.frame_current - 1) / data["fps"])   # per shot, never mid-shot


bsets.build_effects(data)
bsets.precompute_shot_hides(frames, data["fps"])
HOLE_Z = {}                         # (actor, frame) -> floor height under that actor's hole
for _fi, _fr in enumerate(frames):
    for _n in HOLES:
        _st = _fr["actors"].get(_n)
        if _st and _st["loc"][2] < -0.08:
            HOLE_Z[(_n, _fi + 1)] = _ground_z(_st["loc"][0], _st["loc"][1])
bpy.app.handlers.frame_change_pre.append(_apply_frame)


# living flames (proplib fire kit): face the camera, and move with time
import proplib as _pl
for _o in _pl.BILLBOARDS:
    if _o.name in bpy.data.objects and not _o.constraints.get("flame_face"):
        _c = _o.constraints.new("TRACK_TO")
        _c.name = "flame_face"
        _c.target = cam
        _c.track_axis = "TRACK_Z"
        _c.up_axis = "UP_Y"


def _fire_time(scn, *_):
    t = (scn.frame_current - 1) / data["fps"]
    for n in _pl.FIRE_TIME:
        try:
            n.outputs[0].default_value = t
        except ReferenceError:
            pass
    for ob, base, ph in _pl.FLICKERS:            # low-poly flames: stretch, squash and turn
        try:
            sz = 1.0 + 0.13 * math.sin(t * 8.0 + ph) + 0.06 * math.sin(t * 19.0 + ph * 2.0)
            sx = 1.0 - 0.06 * math.sin(t * 8.0 + ph) + 0.04 * math.sin(t * 13.0 + ph)
            ob.scale = (base[0] * sx, base[1] * (2.0 - sx), base[2] * sz)
            ob.rotation_euler[2] = ph + t * 1.1
        except ReferenceError:
            pass


bpy.app.handlers.frame_change_pre.append(_fire_time)

# linear interpolation between the per-frame keys (motion blur samples between frames)
for ob in list(bpy.data.objects) + [cam.data]:
    ad = getattr(ob, "animation_data", None)
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                if fc.data_path == "hide_render":
                    continue
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        except AttributeError:  # Blender 5 layered actions
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            if fc.data_path == "hide_render":
                                for kp in fc.keyframe_points:
                                    kp.interpolation = "CONSTANT"
                                continue
                            for kp in fc.keyframe_points:
                                kp.interpolation = "LINEAR"

if os.environ.get("BR_ISOLATE"):   # stills only: characters alone on a transparent background (e.g. green screen)
    keep = set()
    for _r in rigs.values():
        for _o in _r["collection"].all_objects:
            keep.add(_o.name)
    for _o in scene.objects:
        if _o.type in ("LIGHT", "CAMERA") or _o.name in keep:
            continue
        _o.hide_render = True
        _ad = getattr(_o, "animation_data", None)
        if _ad:
            _o.animation_data_clear()
            _o.hide_render = True
    _rigcols = {_r["collection"].name for _r in rigs.values()}
    def _excl(lc):
        for ch in lc.children:
            if ch.collection.name not in _rigcols:
                ch.exclude = True
    _excl(bpy.context.view_layer.layer_collection)
    print("ISOLATE lights:", [(o.name, o.data.type, getattr(o.data, "shadow_soft_size", 0)) for o in scene.objects if o.type == "LIGHT"][:20])
    print("ISOLATE nonrig in scene:", [o.name for o in scene.objects if o.name not in keep and o.type not in ("LIGHT", "CAMERA")][:60])
    def _iso_frame(scn, *_):
        for _o in scn.objects:
            if _o.type not in ("LIGHT", "CAMERA") and _o.name not in keep:
                _o.hide_render = True
    bpy.app.handlers.frame_change_pre.append(_iso_frame)
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    if scene.camera:
        scene.camera.data.dof.use_dof = False
    print("ISOLATE keep:", sorted(keep)[:400])
    print("ISOLATE visible:", sorted(o.name for o in scene.objects if not o.hide_render and o.type not in ("LIGHT", "CAMERA") and o.name not in keep))
os.makedirs(outdir, exist_ok=True)
scene.render.filepath = os.path.join(outdir, "")
scene.render.use_file_extension = True
print("LOOK", LOOK["name"], "quality", QUALITY, "dof", "auto" if DOF == 0 else DOF)
if os.environ.get("BR_PROBE"):
    sc_ = scene; sc_.frame_set(40); exec(open(os.environ["BR_PROBE"]).read())
bpy.ops.render.render(animation=True)
print("RENDERED", scene.frame_start, scene.frame_end, "->", outdir)
