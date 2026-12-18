#!/bin/bash
# Full-quality cloud render of a clip in the NoobRants house style, then sound/captions and a smooth 48 fps copy.
#   bash bounce/tools/cloud_render.sh <name> <version-label> [segments]
#   e.g. bash bounce/tools/cloud_render.sh promise_lights v8          (all segments)
#        bash bounce/tools/cloud_render.sh promise_lights v9 3,7,12   (redo only some)
#        bash bounce/tools/cloud_render.sh promise_lights v9 none     (only sound/captions + 48 fps)
# Output: bounce/clips/<name>/<name>_<version-label>.mp4   Log lines "segment i bNN ok", last line ALLDONE.
# Run detached:  nohup setsid bash -c "bash bounce/tools/cloud_render.sh NAME v1 > LOG 2>&1; echo \$? > DONEFILE" &
# Resume after a container restart: see "Finish a render after a restart" in .claude/skills/noobrants-video/SKILL.md.
cd "$(dirname "$0")/../.." || exit 1
NAME=$1; VER=$2; SEGS=$3
C=bounce/clips/$NAME
[ -f $C/plan.json ] || { echo "no $C/plan.json"; exit 1; }
if [ "$SEGS" = "none" ]; then
  :   # every segment already drawn: only join, sound and the 48 fps copy
elif [ -n "$SEGS" ]; then
  python3 bounce/tools/story_render.py $C --res 540x960 --samples 8 --jobs 4 --segs "$SEGS" || exit 1
else
  python3 bounce/tools/story_render.py $C --res 540x960 --samples 8 --jobs 4 || exit 1
fi
python3 bounce/tools/story_render.py $C --only-post || exit 1
ffmpeg -y -loglevel error -i $C/out.mp4 -vf minterpolate=fps=48 -c:v libx264 -profile:v main -level 4.0 -crf 23 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $C/${NAME}_${VER}.mp4 || exit 1
echo ALLDONE
