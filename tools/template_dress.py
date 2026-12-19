"""Dress a character in real Roblox classic clothing (shirt + pants template pictures, 585x559) without Roblox
installed: each face of the R6 body is painted from its own box on the template, the way Roblox maps them.

    from template_dress import dress
    body = dress(tpl_avatar_json_dict, size, skin="#F5CD30", shirt=<PIL image or None>, pants=<PIL image or None>)

Check: python tools/template_dress.py check   -> rebuilds kai from his real shirt/pants next to his real body.png
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from screenshot_avatars import tri_raster, hexrgb  # noqa: E402

# boxes on the classic template (x, y, w, h). L/R are the character's own left/right side of that body part.
TORSO = dict(U=(231, 8, 128, 64), R=(165, 74, 64, 128), F=(231, 74, 128, 128), L=(361, 74, 64, 128),
             B=(427, 74, 128, 128), D=(231, 204, 128, 64))
RIGHT = dict(L=(19, 355, 64, 128), B=(85, 355, 64, 128), R=(151, 355, 64, 128), F=(217, 355, 64, 128),
             U=(217, 289, 64, 64), D=(217, 485, 64, 64))           # right arm / right leg
LEFT = dict(F=(308, 355, 64, 128), L=(374, 355, 64, 128), B=(440, 355, 64, 128), R=(506, 355, 64, 128),
            U=(308, 289, 64, 64), D=(308, 485, 64, 64))            # left arm / left leg
BOXES = {"Torso": TORSO, "Right Arm": RIGHT, "Right Leg": RIGHT, "Left Arm": LEFT, "Left Leg": LEFT}


def _sample(a, box, u, v):
    x, y, w, h = box
    sx, sy = a.shape[1] / 585.0, a.shape[0] / 559.0                 # allow scaled templates
    px = (x + np.clip(u, 0.002, 0.998) * w) * sx
    py = (y + np.clip(v, 0.002, 0.998) * h) * sy
    x0 = np.clip(px - 0.5, 0, a.shape[1] - 1.001); y0 = np.clip(py - 0.5, 0, a.shape[0] - 1.001)
    xi, yi = x0.astype(int), y0.astype(int)
    fx, fy = (x0 - xi)[:, None], (y0 - yi)[:, None]
    p = a[yi, xi] * (1 - fx) + a[yi, xi + 1] * fx
    q = a[yi + 1, xi] * (1 - fx) + a[yi + 1, xi + 1] * fx
    return p * (1 - fy) + q * fy


def dress(tpl, size, skin, shirt=None, pants=None, skin_parts=None):
    """skin_parts: optional {part: hex} to colour parts differently (e.g. a white shirt colour on a noob)."""
    W, H = size
    out = np.zeros((H, W, 4), float)
    arr = lambda im: None if im is None else np.asarray(im.convert("RGBA")).astype(float) / 255
    P_, S_ = arr(pants), arr(shirt)
    for pname, p in tpl["parts"].items():
        if pname not in BOXES:
            continue
        base = np.array(hexrgb((skin_parts or {}).get(pname, skin)), float) / 255
        V, N, UV = np.array(p["verts"]), np.array(p["normals"]), np.array(p["uvs"])
        lo, hi = V.min(0), V.max(0)
        span = np.maximum(hi - lo, 1e-6)
        for f in p["faces"]:
            r = tri_raster(UV[f], W, H)
            if r is None or not len(r[0]):
                continue
            px, bary = r
            X = bary @ V[f]
            n = N[f].mean(0)
            ax = int(np.argmax(np.abs(n)))
            sx = (X[:, 0] - lo[0]) / span[0]
            ty = (hi[1] - X[:, 1]) / span[1]
            sz = (X[:, 2] - lo[2]) / span[2]
            if ax == 2:
                side, u, v = ("F", 1 - sx, ty) if n[2] < 0 else ("B", sx, ty)
            elif ax == 0:
                side, u, v = ("R", 1 - sz, ty) if n[0] > 0 else ("L", sz, ty)
            else:
                side, u, v = ("U", 1 - sx, 1 - sz) if n[1] > 0 else ("D", 1 - sx, sz)
            col = np.tile(base, (len(px), 1))
            layers = [P_, S_] if pname == "Torso" else [P_] if "Leg" in pname else [S_]
            for a in layers:
                if a is None:
                    continue
                s = _sample(a, BOXES[pname][side], u, v)
                al = s[:, 3:4]
                col = s[:, :3] * al + col * (1 - al)
            out[px[:, 1], px[:, 0], :3] = col
            out[px[:, 1], px[:, 0], 3] = 1
    return Image.fromarray((out.clip(0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def tint(im, hexcol, keep=0.0):
    """Recolour a clothing template to a new main colour but keep all its Roblox shading, seams and prints."""
    a = np.asarray(im.convert("RGBA")).astype(float)
    lum = a[..., :3] @ [0.299, 0.587, 0.114]
    m = a[..., 3] > 40
    ref = np.percentile(lum[m], 70) if m.any() else 128          # most cloth sits at the target colour
    k = np.clip(lum / max(ref, 1), 0, 1.25)[..., None]           # highlights stay close to it, never neon
    new = np.clip(np.array(hexrgb(hexcol), float) * k, 0, 255)
    a[..., :3] = a[..., :3] * keep + new * (1 - keep)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


if __name__ == "__main__" and sys.argv[1:2] == ["check"]:
    ROOT = os.path.dirname(HERE)
    sys.path.insert(0, ROOT)
    import classic_cast as cc
    d = os.path.join(ROOT, "assets", "avatars_classic", "kai")
    tpl = json.load(open(os.path.join(d, "avatar.json")))
    real = Image.open(os.path.join(d, "body.png")).convert("RGBA")
    rec = json.load(open(os.path.join(ROOT, "avatars_classic", "kai.json")))
    mine = dress(tpl, real.size, rec["body_colors"]["torso"], cc.template(rec["shirt"], "ShirtTemplate"),
                 cc.template(rec["pants"], "PantsTemplate"))
    c = Image.new("RGBA", (real.width * 2, real.height))
    c.paste(real, (0, 0)); c.paste(mine, (real.width, 0))
    c.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/kai_check.png")
