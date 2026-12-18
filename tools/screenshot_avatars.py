"""Build look-alike characters from a screenshot of Roblox characters standing in a row (no Roblox needed).

For each character: the shirt, arms and legs are cut from the screenshot and painted on the classic blocky body,
the head gets the skin colour, and hair/hats/glasses are borrowed from bundled characters (recoloured).

    python tools/screenshot_avatars.py            (builds every character listed in PEOPLE below)
"""
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AV = os.path.join(ROOT, "assets", "avatars_classic")
SHOTS = os.environ.get("SHOTS", "")  # folder holding 4.jpg and 5.jpg
TPL = "remy"  # body template (geometry + uv layout)

YEL, WHI = "#F5CD30", "#F2F3F3"
DARK, BROWN, GREY, BLOND, BLACK = "#1d1b1b", "#5b3b24", "#6d6d70", "#e6cf86", "#161616"
GLASSES = ("teacher", 1, None)

# image, head centre x, skin, accessories [(donor, index, colour or None)]
ROW1 = dict(img="4.jpg", ty=222, u=19)
ROW2 = dict(img="5.jpg", ty=234, u=19)
PEOPLE = [
    ("nc01", ROW1, 100, YEL, [("mom", 0, DARK)]),
    ("nc02", ROW1, 183, WHI, [("remy", 0, DARK)]),
    ("nc03", ROW1, 268, YEL, [("theo", 0, DARK)]),
    ("nc04", ROW1, 352, YEL, [("theo", 0, DARK), ("mayor", 0, BLACK)]),
    ("nc05", ROW1, 435, YEL, [("kai", 0, DARK)]),
    ("nc06", ROW1, 515, WHI, [("red", 1, DARK), ("red", 0, GREY)]),
    ("nc07", ROW1, 600, YEL, [("remy", 0, DARK)]),
    ("nc08", ROW1, 683, YEL, [("dad", 0, BROWN), GLASSES]),
    ("nc09", ROW1, 763, WHI, [("lily", 0, BLOND)]),
    ("nc10", ROW1, 840, WHI, [("nora", 0, BROWN), GLASSES]),
    ("nc11", ROW1, 925, WHI, [("gary", 1, BROWN)]),
    ("nc12", ROW2, 135, YEL, [("red", 1, DARK)]),
    ("nc13", ROW2, 233, YEL, [("ben", 0, DARK)]),
    ("nc14", ROW2, 328, YEL, [("dad_rain", 0, GREY)]),
    ("nc15", ROW2, 433, YEL, [("remy", 0, DARK)]),
    ("nc16", ROW2, 528, WHI, [("rosa", 0, DARK), ("mayor", 0, BLACK)]),
    ("nc17", ROW2, 627, YEL, [("principal", 0, DARK)]),
    ("nc18", ROW2, 716, YEL, [("zoe", 0, DARK)]),
    ("nc19", ROW2, 803, WHI, [("jax", 0, BLOND), GLASSES]),
    ("nc20", ROW2, 885, WHI, [("theo", 0, DARK)]),
]


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def is_sky(px):
    """Sky / baseplate: light and bluish."""
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    return (b > 150) & (b > r + 6) & (px.mean(-1) > 140)


def front_x(img, cx, row):
    """Find the front face of the legs (the screenshot is in slight perspective: a side face shows too)."""
    a = np.asarray(img).astype(float)
    y0, y1 = row["ty"] + 2 * row["u"] + 6, row["ty"] + 4 * row["u"] - 6
    xs = range(max(0, cx - 40), min(a.shape[1], cx + 41))
    solid = [x for x in xs if (~is_sky(a[y0:y1, x])).mean() > 0.7]
    if not solid:
        return cx
    l, r = min(solid), max(solid)
    w = 2 * row["u"]
    if r - l <= w + 2:
        return (l + r) // 2
    return l + w // 2 if (l + r) / 2 < img.width / 2 else r - w // 2


def crops(img, cx, row):
    u, ty = row["u"], row["ty"]
    c = lambda x0, y0, x1, y1: img.crop((int(x0), int(y0), int(x1), int(y1)))
    m = 2  # stay off the edges
    return {
        "Torso": c(cx - u + m, ty + m, cx + u - m, ty + 2 * u - m),
        "Right Arm": c(cx - 2 * u + m, ty + m, cx - u - 1, ty + 2 * u - m),   # viewer's left
        "Left Arm": c(cx + u + 1, ty + m, cx + 2 * u - m, ty + 2 * u - m),
        "Right Leg": c(cx - u + m, ty + 2 * u + 1, cx - 1, ty + 4 * u - m),
        "Left Leg": c(cx + 1, ty + 2 * u + 1, cx + u - m, ty + 4 * u - m),
    }


def desky(im, arm=False):
    """Replace sky showing through a crop with the crop's own cloth colour (nearest row's median)."""
    a = np.asarray(im).astype(float).copy()
    sky = is_sky(a)
    if not arm:  # legs and shirts here are never near-white: bright pale pixels are the floor/sky
        sat = a.max(-1) - a.min(-1)
        sky |= (a.mean(-1) > 170) & (sat < 45)
    if not sky.any() or sky.all():
        return im
    fill = np.median(a[~sky], 0)
    for y in range(a.shape[0]):
        ok = ~sky[y]
        a[y, sky[y]] = np.median(a[y, ok], 0) if ok.sum() > 2 else fill
    return Image.fromarray(a.astype(np.uint8))


def tri_raster(T, W, H):
    """Pixels inside a uv triangle (top-down uv) with barycentrics."""
    P = T * [W, H]
    x0, y0 = np.floor(P.min(0)).astype(int)
    x1, y1 = np.ceil(P.max(0)).astype(int)
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    q = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], -1)
    a, b, c = P
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-9:
        return None
    l1 = ((b[1] - c[1]) * (q[:, 0] - c[0]) + (c[0] - b[0]) * (q[:, 1] - c[1])) / den
    l2 = ((c[1] - a[1]) * (q[:, 0] - c[0]) + (a[0] - c[0]) * (q[:, 1] - c[1])) / den
    l3 = 1 - l1 - l2
    e = -0.02
    ok = (l1 >= e) & (l2 >= e) & (l3 >= e)
    px = np.stack([xs.ravel(), ys.ravel()], -1)[ok]
    inb = (px[:, 0] >= 0) & (px[:, 0] < W) & (px[:, 1] >= 0) & (px[:, 1] < H)
    return px[inb], np.stack([l1, l2, l3], -1)[ok][inb]


def sample(im, s, t):
    a = np.asarray(im).astype(float)
    h, w = a.shape[:2]
    xi = np.clip((s * w).astype(int), 0, w - 1)
    yi = np.clip((t * h).astype(int), 0, h - 1)
    return a[yi, xi]


def paint_body(tpl, parts_img, size):
    W, H = size
    out = np.zeros((H, W, 4), float)
    for pname, p in tpl["parts"].items():
        if pname == "Head" or pname not in parts_img:
            continue
        front = desky(parts_img[pname].convert("RGB"), arm="Arm" in pname)
        soft = front.filter(ImageFilter.GaussianBlur(1.2))
        back = Image.fromarray((np.asarray(soft).astype(float) * 0.9).astype(np.uint8))
        side = soft
        mean = np.asarray(front).reshape(-1, 3).astype(float).mean(0)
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
            if ax == 2 and n[2] < 0:          # front (faces the camera)
                col = sample(front, 1 - sx, ty)
            elif ax == 2:                     # back
                col = sample(back, sx, ty)
            elif ax == 0:                     # sides: the nearest edge column of the front
                edge = 0.0 if n[0] > 0 else 1.0
                col = sample(side, np.full_like(sz, edge) * 0.85 + 0.075 + 0 * sz, ty)
            else:                             # top / bottom
                rowt = 0.02 if n[1] > 0 else 0.98
                col = sample(front, 1 - sx, np.full_like(sx, rowt))
            out[px[:, 1], px[:, 0], :3] = col
            out[px[:, 1], px[:, 0], 3] = 255
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")


def recolour(src, dst, hexcol):
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im).astype(float)
    if hexcol:
        lum = a[..., :3] @ [0.299, 0.587, 0.114]
        m = a[..., 3] > 20
        ref = np.median(lum[m]) if m.any() else 128
        k = (lum / max(ref, 1))[..., None]
        k = 0.55 + 0.45 * np.clip(k, 0, 2.2)
        a[..., :3] = np.clip(hexrgb(hexcol) * k, 0, 255)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(dst)


def build(name, row, hx, skin, accs):
    img = Image.open(os.path.join(SHOTS, row["img"])).convert("RGB")
    cx = front_x(img, hx, row)
    if abs(cx - hx) > 12:
        cx = hx
    tpl_dir = os.path.join(AV, TPL)
    tpl = json.load(open(os.path.join(tpl_dir, "avatar.json")))
    size = Image.open(os.path.join(tpl_dir, "body.png")).size
    out = os.path.join(AV, name)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    body = paint_body(tpl, crops(img, cx, row), size)
    body.save(os.path.join(out, "body.png"))
    shutil.copy(os.path.join(tpl_dir, "face.png"), os.path.join(out, "face.png"))
    av = dict(tpl, name=name, height=1.0, accessories=[])
    av["parts"] = json.loads(json.dumps(tpl["parts"]))
    av["parts"]["Head"]["color"] = list(hexrgb(skin) / 255.0)
    for j, (donor, idx, col) in enumerate(accs):
        dd = os.path.join(AV, donor)
        acc = json.load(open(os.path.join(dd, "avatar.json")))["accessories"][idx]
        acc = dict(acc)
        fn = "acc_%d.png" % j
        recolour(os.path.join(dd, acc["texture"]), os.path.join(out, fn), col)
        acc["texture"] = fn
        if donor == "mayor":  # top hat -> low fedora-like hat
            v = np.array(acc["verts"], float)
            y0 = v[:, 1].min()
            v[:, 1] = y0 + (v[:, 1] - y0) * 0.42
            acc["verts"] = v.round(5).tolist()
        av["accessories"].append(acc)
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    return cx


if __name__ == "__main__":
    if not SHOTS:
        sys.exit("set SHOTS=<folder with the screenshots>")
    only = sys.argv[1:]
    for name, row, hx, skin, accs in PEOPLE:
        if only and name not in only:
            continue
        print(name, "front x", build(name, row, hx, skin, accs))
