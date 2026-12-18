---
name: noobrants-video
description: The NoobRants house style and the exact recipe that made "Promise LIGHTS" (the video the user approved, Dec 2026). Use it for EVERY new NoobRants / town-story video together with make-town-video, and when the user asks for channel art (profile picture, banner, green screen). Covers the look (smooth Roblox animation, cinematic close shots, warm colour, the user's Altiwyre face pack without the circled face), promise-light style effects, rendering in the cloud, finishing after a container restart, and checking every second before sending.
---

# NoobRants videos: the approved recipe

The user approved **Promise LIGHTS v8** ("Looks great finaly", 2026-12-18) after many rounds. Make every video like it.
Use this skill on top of `make-town-video` (script, cast, voice, check) and `town-story-scripts`.

## 0. The user

- Beginner on a Chromebook: everything is drawn in the cloud. Friendly, short, plain words. Do the work for them.
- Keys only in `keys.env`, never in the chat; never print them.
- You cannot hear audio: say so and ask them to listen.
- Use their script word for word. Their own voice file goes in `bounce/clips/<name>/audio/vo_raw.mp3` (it always wins).
- They are upset by wasted hours and credits. See section 6.

## 1. Always on (already automatic)

These need no action, but check they are still true:

| what | where |
|---|---|
| main character is **Noob** (role and character `noob`) | the plan's `cast` |
| watermark **NoobRants** at the bottom | `settings.json` `"watermark"` |
| music: the user's TEMPOREX "Numbers" track on every video | `assets/music/default.mp3` (picked up by post) |
| no floating signs over heads | don't add sign props over people |
| smooth Roblox Studio animation | `settings.json` `plan_defaults.anim_style = "smooth"` |
| cinematic camera: head-and-shoulders close shots, background blur, warm rich colour | `plan_defaults.cam_style = "cine"` |
| the user's **Altiwyre face pack** | `plan_defaults.face_set = "altiwyre"` (`assets/generated/faces_altiwyre/`) |
| Noob's resting face = pack **joy**, mayor = **smug** | `plan_defaults.face_rest` |
| **never `rest1`** (the classic Roblox smile: big black dot eyes, wide black smile; the user circled it) | blocked in `bounce/core/anim.py` (auto resting faces pick rest2-rest7; rest1 -> joy) and in `blender_render.py` `face_image` |

`plan_defaults` in `settings.json` fills in any of these keys a plan leaves out (`bounce/tools/plan_story.py`,
`Plan.__init__`). A plan can still override one on purpose.

**Faces:** use the pack exactly as the user sent it. Don't swap or "fix" pack faces with engine faces, and don't
re-map smug/evil/grin/sus to something else: those guesses cost two full re-renders. The pack's faces are angry,
blank, cry, dizzy, evil, furious, grin, happy, joy, neutral, pain, rest2-rest7, sad, scream, shock, smug, sob, sus,
talk, teary, terror, worried. (`love` and `sleep` fall back to the engine's own faces.) If the user calls a face
creepy or wrong, **ask them to circle it** (or give the second) before changing anything.

## 2. Staging the way Promise LIGHTS was staged

Write the plan with a small Python file like `bounce/clips/promise_lights/make_plan.py` (helpers `B()` for a beat,
`sh()` for a shot, `w(text, word)` to find a word's index, `pose()`, `face()`, `orb()`), then run
`python3 bounce/clips/<name>/make_plan.py bounce/clips/<name>/plan.json` and `python make_video.py check <name>`
until **0 problems**. Copy that file as a starting point; don't copy its story.

- Mostly `close` and `medium` shots on faces, a new picture every 1-2 s, a few `wide` shots for crowds.
  Shot keys: `{"at": "w3", "on": "noob" or [..], "size": "close", "height": "chest"/"high"/"ground", "az": 15}`
  (`"on"`, not `"who"`; `"world_az": true` for a fixed world angle).
- Big reactions on the key words: `pose` (both_arms_up, point, cover, hands_on_face, hands_on_head, hold_forward,
  flex_r, wave, shrug, hips), `shock`, `face`, `hop`, `nod`, `look`, `turn`, `walk`, `run`.
- Story effects built for Promise LIGHTS and reusable: `orb` over a head (`state` glow / black / burst, `k` =
  brightness; the beat key `"orbs"` starts someone with one), `hat` (bucket hat hides an orb; `"on": 0` takes it off),
  `acc_off` (a hat flies off). The glow orb has a hot core, a soft glow, turning rays and sparkles; the black orb is a
  dark ball with purple smoke, a rim and rising wisps.
- Don't start a person sitting or lying at t=0 in the smooth style if the camera is on them (it is shifted to t=-2,
  but benches can still break: stand them instead).
- Night scenes keep their own exposure (the cine grade skips looks named night).

## 3. Drawing it in the cloud (about 3.5-4 h for ~100 s)

```
nohup setsid bash -c "bash bounce/tools/cloud_render.sh <name> v1 > SCRATCH/<name>.log 2>&1; echo \$? > SCRATCH/<name>.done" >/dev/null 2>&1 &
```

- Output: `bounce/clips/<name>/<name>_v1.mp4` (540x960, 48 fps smooth copy, voice, music, captions, watermark).
  Use a **new version label every time** (`v2`, `v3`...): the user's app can show an old copy when the name repeats.
- Redo only some segments: `cloud_render.sh <name> v2 3,7,12`. Only sound/captions: `cloud_render.sh <name> v2 none`.
- Watch it: a Monitor (30 min max, re-arm on every expiry) that greps the log for `FAILED|Traceback|Error|ALLDONE`
  and reports when the processes are gone, plus a `send_later` reminder a bit after the expected end. Delete the
  reminder once you have sent the video.
- Don't run test renders next to a full render (out of memory). To pause: `pkill -STOP -f "story_render|bounce/run.py|blender"`;
  continue with `-CONT`. A paused render dies if the container restarts.

### Finish a render after a restart

The container restarts sometimes and kills the render. Frames already drawn stay on disk.

```
nohup setsid bash -c "bash bounce/tools/resume_render.sh <name> <label> '<start time, UTC, e.g. 2026-12-18 00:10>' >> SCRATCH/<name>.log 2>&1; echo \$? > SCRATCH/<name>.done" >/dev/null 2>&1 &
```

It keeps segments drawn after the start time, continues half-done ones from their last frame, draws the rest, then
does sound and the 48 fps copy. Re-arm the Monitor. Tell the user in one line what happened and the new finish time.

## 4. Before sending: check every second

```
ffmpeg -i <video> -vf fps=1,scale=270:480 SCRATCH/chk/f%03d.jpg      # then tile 5x5 sheets and look at all of them
```

Look for: the circled `rest1` face anywhere, broken or eyeless faces, wrong places, people cut off, black frames.
Zoom in (crop the frame) on any face you're unsure of. Only then send with SendUserFile, say what you checked, and
ask them to listen to the sound. Keep old versions (`<name>_v1.mp4`...) and name the previous one in your message.

## 5. Channel art

All in `channel/`. They are drawn with the engine (looks like a real Roblox screenshot, not AI art).

- **Profile picture** (`noobrants_profile.png`, 1080x1080): clip `bounce/clips/noob_pfp` (Noob alone, pack `talk`
  face, `xclose`, low camera so sky and clock tower are behind). Render frame 40 at `--res 1080x1350 --samples 32`
  with `SEG=0 python3 bounce/run.py bounce/clips/noob_pfp/story.py --fps 24 --sheet-only --out OUT --frames 40-40`,
  crop the square around the head, and check it as a small circle.
- **Green screen / see-through:** set `BR_ISOLATE=1` (and `BR_PROBE` pointing at a file containing `pass`, which makes
  sure the scenery is hidden at the first frame) when running `blender_render.py` directly on the bake: only the
  characters are drawn, on a transparent background, with no blur. Put that on pure green `#00FF00` for
  `noobrants_profile_greenscreen.png`.
- **Banner** (`noobrants_banner.png`, 2560x1440): clip `bounce/clips/noob_banner` (Noob in front, 4 friends cheering
  in the town square). The camera was set by hand in the bake (`frames[i].cam` pos/target) and the frame rendered
  with `blender_render.py ... --res 2560x1440 --samples 24`. "Noob" (yellow) / "Rants" (white) in Montserrat-900,
  140 px, dark outline and a hard shadow, no glow. Everything important must sit in the phone-safe strip
  x 507-2053, y 508-931; save that strip as `noobrants_banner_phone_view.jpg` to show the user.

## 6. Lessons that cost the user hours (don't repeat them)

- Never say "done" without the every-second check (section 4).
- If a complaint is unclear ("creepy faces", "same as before"), ask them to circle the face or give the second.
  Don't guess and re-render.
- Before any long re-render for a look change, render 1-2 test stills of the scenes in question and check them yourself.
  If the change is a matter of taste, show the stills and get the user's OK.
- When the user says "just make the full video", skip demos. When they ask for a demo, 3-5 s of one moment is enough.
- If they say a new video looks the same as an old one, first check the file really differs, then re-send it under a
  new name.
