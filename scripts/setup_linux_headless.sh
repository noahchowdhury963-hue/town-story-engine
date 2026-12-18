#!/usr/bin/env bash
# One-shot setup for a headless Linux machine (no GPU, no desktop), e.g. a cloud container.
# Installs: Python packages, FFmpeg, software OpenGL (so Blender's EEVEE can render on CPU),
# Blender 5.2 as the `bpy` Python module (from PyPI) behind a `blender` command, and the
# offline Kokoro voice. Safe to run again.
#
#   sudo bash scripts/setup_linux_headless.sh
#
# Then:  python3 make_video.py demo
set -euo pipefail
cd "$(dirname "$0")/.."

PY=${PY:-python3}          # needs Python 3.13 for bpy 5.2
BPY_VENV=/opt/blender-bpy

echo "== system packages (ffmpeg + software OpenGL/EGL)"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq ffmpeg libegl1 libegl-mesa0 libgl1-mesa-dri libgles2 \
  libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1 >/dev/null

echo "== project Python packages"
"$PY" -m pip install -q -r requirements.txt

echo "== Blender 5.2 (bpy module) in $BPY_VENV"
if [ ! -x "$BPY_VENV/bin/python" ]; then
  "$PY" -m venv "$BPY_VENV"
fi
"$BPY_VENV/bin/python" -m pip install -q "bpy==5.2.*"

cat > "$BPY_VENV/blender_shim.py" <<'EOF'
"""Minimal `blender` CLI stand-in backed by the bpy PyPI module (Blender as a Python module).
Supports: -b/--background, --factory-startup, -P/--python FILE, --python-expr EXPR, -v/--version, `--` args."""
import runpy, sys
args = sys.argv[1:]
rest = args[args.index("--"):] if "--" in args else []
head = args[:len(args) - len(rest)]
jobs, i = [], 0
while i < len(head):
    a = head[i]
    if a in ("-P", "--python"):
        jobs.append(("file", head[i + 1])); i += 2; continue
    if a == "--python-expr":
        jobs.append(("expr", head[i + 1])); i += 2; continue
    if a in ("-v", "--version"):
        import bpy; print("Blender", bpy.app.version_string); sys.exit(0)
    i += 1  # -b, --factory-startup, etc.: no-ops in module mode
import bpy  # noqa: E402
for kind, val in jobs:
    sys.argv = ["blender"] + head + rest
    if kind == "file":
        runpy.run_path(val, run_name="__main__")
    else:
        exec(compile(val, "<python-expr>", "exec"), {"__name__": "__main__"})
EOF
printf '#!/bin/sh\nexec %s/bin/python %s/blender_shim.py "$@"\n' "$BPY_VENV" "$BPY_VENV" > /usr/local/bin/blender
chmod +x /usr/local/bin/blender

echo "== offline voice (Kokoro) + settings check"
"$PY" setup_check.py --kokoro
echo
echo "Done. Note: if the free Microsoft voice host is blocked on this machine, set \"provider\": \"kokoro\" in settings.json."
