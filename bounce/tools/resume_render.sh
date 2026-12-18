#!/bin/bash
# Finish a render that a container restart killed, keeping every frame already drawn.
#   bash bounce/tools/resume_render.sh <name> <version-label> "<render start time, e.g. 2026-12-18 00:10>"
# A segment counts as done only if its bake.json is newer than the start time and all its frames exist.
# Half-done segments continue from their last frame; untouched ones are drawn by story_render.
cd "$(dirname "$0")/../.." || exit 1
NAME=$1; VER=$2; START=$3
C=bounce/clips/$NAME
T0=$(date -d "$START" +%s)
NSEG=$(python3 -c "import json;print(len(json.load(open('$C/plan.json'))['beats']))")
partial=(); todo=()
for ((i=0; i<NSEG; i++)); do
  bk=$C/segs/$i/bake.json
  if [ -f $bk ] && [ $(stat -c %Y $bk) -gt $T0 ]; then
    have=$(ls $C/segs/$i/frames/*.png 2>/dev/null | wc -l)
    need=$(python3 -c "import json;print(len(json.load(open('$bk'))['frames']))")
    [ $have -lt $need ] && partial+=("$i:$have:$need")
  else
    todo+=($i)
  fi
done
echo "partial: ${partial[*]}  todo: ${todo[*]}"
for p in "${partial[@]}"; do
  IFS=: read i have need <<< "$p"
  ( start=$((have>0 ? have : 1))
    SEG=$i python3 bounce/run.py $C/story.py --fps 24 --res 540x960 --samples 8 --sheet-only \
      --out $C/segs/$i --frames $start-$need > /dev/null 2>&1
    echo "segment $i resumed exit $? ($start-$need)" ) &
done
wait
if [ ${#todo[@]} -gt 0 ]; then
  bash bounce/tools/cloud_render.sh $NAME $VER $(IFS=,; echo "${todo[*]}")
else
  bash bounce/tools/cloud_render.sh $NAME $VER none
fi
