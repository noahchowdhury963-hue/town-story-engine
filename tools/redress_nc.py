"""Re-dress the 20 screenshot look-alikes (nc01-nc20) in real Roblox classic clothing: a bundled catalogue shirt and
pants with their real seams, folds and prints, recoloured to each person's outfit colours from the screenshots.

    python tools/redress_nc.py
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, ROOT]
import classic_cast as cc  # noqa: E402
from template_dress import dress, tint  # noqa: E402
from screenshot_avatars import PEOPLE  # noqa: E402

AV = os.path.join(ROOT, "assets", "avatars_classic")
REC = os.path.join(ROOT, "avatars_classic")
BLACK_P = ("principal", None)

# name: (shirt from <cast member>, colour or None = as is), (pants from <cast member>, colour or None)
OUTFIT = {
    "nc01": (("ben", "#2d332c"), BLACK_P),
    "nc02": (("kai", "#26272b"), ("dad", "#2a2b2e")),
    "nc03": (("jax", "#232427"), BLACK_P),
    "nc04": (("milo", "#2f3a2d"), ("gary", "#b8a888")),
    "nc05": (("kai", "#23283a"), ("nora", None)),
    "nc06": (("red", "#6e2c34"), ("dad", "#2a3550")),
    "nc07": (("theo", "#252527"), ("kai", "#252527")),
    "nc08": (("lily", "#263330"), BLACK_P),
    "nc09": (("dex", "#7a2630"), BLACK_P),
    "nc10": (("dad_rain", "#5a3a2e"), ("dad", "#25262a")),
    "nc11": (("ivy", "#1f1f22"), BLACK_P),
    "nc12": (("dex", "#4f5e3c"), BLACK_P),
    "nc13": (("ben", "#8a8588"), ("nora", None)),
    "nc14": (("fogg", "#8f9196"), BLACK_P),
    "nc15": (("nora", "#1f2a2c"), ("gary", "#b9a98a")),
    "nc16": (("milo", "#2b2e26"), ("gary", "#b9a98a")),
    "nc17": (("kai", "#1e1e20"), ("lunchlady", "#5a5440")),
    "nc18": (("jax", "#3b3d42"), ("dad", "#2d3038")),
    "nc19": (("dad_rain", "#5b3a30"), BLACK_P),
    "nc20": (("theo", "#27325a"), BLACK_P),
}


def item(who, key, colour):
    rec = json.load(open(os.path.join(REC, who + ".json")))
    im = cc.template(rec["shirt" if key == "ShirtTemplate" else "pants"], key)
    return tint(im, colour) if colour else im


def main(names=None):
    skins = {p[0]: p[3] for p in PEOPLE}
    for name, (shirt, pants) in OUTFIT.items():
        if names and name not in names:
            continue
        d = os.path.join(AV, name)
        tpl = json.load(open(os.path.join(d, "avatar.json")))
        size = Image.open(os.path.join(d, "body.png")).size
        body = dress(tpl, size, skins[name], item(shirt[0], "ShirtTemplate", shirt[1]),
                     item(pants[0], "PantsTemplate", pants[1]))
        body.save(os.path.join(d, "body.png"))
        print(name, "dressed:", shirt, pants, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
