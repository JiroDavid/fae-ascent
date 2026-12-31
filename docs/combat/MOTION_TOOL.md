# Motion measuring tool (`tools/motion/`)

Turns a piece of film, or one of our block clips, into numbered frame strips, curves over time and proposed event frames,
and lays the two over each other. **The strip is the truth. The curves are a help, and on fast swings the proposed frames are
often missing or wrong.**

## Commands (from the repo root, each picks its own python)
```
R="/mnt/e/Roblox Games/anime-refs/2026-12-31"
python3 tools/motion/motion.py ref "$R/Gnymut_TPQQ.mp4" 0 4 --name gny_katana --roi 720:400:0:40
python3 tools/motion/motion.py ref "$R/i-GoYqVXyag.mp4" 17.2 20.4 --name igo_overhead
python3 tools/motion/motion.py ours m1_3 --name ours_m1_3
python3 tools/motion/motion.py ours umbral_m1_1 --race umbral --name ours_umbral_m1_1     # --part combo|skills|air
python3 tools/motion/motion.py overlay gny_katana ours_m1_3 --name cmp --ref-contact 82
```
- Times are seconds or m:ss. `--fps 30` halves the work. `--who 0.3,0.6` says where the fighter is (shares of the picture) in
  the first frame and after a cut. `--roi w:h:x:y` (source pixels) keeps HUD, captions, a second panel or a second person out.
  `Gnymut_TPQQ.mp4` has two films stacked: without `--roi` the other one shows in the tiles.
- `overlay`: contact of our clip is its `hit1` mark (`--strike 2` for `hit2`). Give the reference contact by eye with
  `--ref-contact`, reading the number off the strip.

## Output: `art/out/work/night31/motion/<name>/`
| File | What |
|---|---|
| `strip_N.jpg` | every frame, numbered, cropped to the fighter, 60 a page; event frames framed (blue wind up, yellow strike, red contact, purple freeze, green end) |
| `pose_N.jpg` | the same with the skeleton (his left blue, his right red) and confidence `c`. Reference only |
| `graph.png` | hip and shoulder turn, wrist speed, hip height, travel, foot plants, confidence, wrist paths. A break in a line is a gap |
| `motion.json` | all of it per frame (`null` = not measured), plus `events`, `picture_peaks`, `cuts` |
| `overlay_graph.png`, `overlay_strip.jpg` | reference blue, ours orange, time zero = contact; pairs of tiles at the same moments (`--offsets`, in 60ths) |

Frame numbers count from the start time given: seconds in the film = start + frame / fps.
Lengths are in trunk lengths (hip line to shoulder line), so a tall fighter and a block body compare.

## How it works
- Reference: YOLOX-m (person box) and RTMW3D-x (3D joints) through `rtmlib` and `onnxruntime`, CPU, 6 threads, about 0.5 s a
  frame here (a 4 s clip at 60 fps took about 2.5 minutes). Dark films are brightened with one gamma for the whole piece. The
  camera's movement is taken out with optical flow on the background. A joint that is unsure, or a limb longer than a body
  has, is left out; a five frame median takes out single jumps; nothing is filled in.
- Ours: exact part positions from the clip code (`art/combat/r6`), drawn with `draw6.py` from the game view.

## How well it really works (tested 2026-12-31, overlays looked at by the builder, nobody else)
| | Where Winds Meet, calm and clear (`Gnymut` first 1.8 s) | Fast swing with big effects | Elden Ring, dark (`i-GoY` 17.2 to 20.4 s) |
|---|---|---|---|
| Strip to read by eye | very good | good body, weapon smeared | good after brightening |
| Skeleton | follows the body well | lost: bursts of no joints or wrong ones | about right in wide stances, scrambled in turns |
| Legs, hip height | usable | mostly gaps | rough |
| Arms and wrists | jittery even when still | gaps | often wrong, weapon hides them |
| Hip and shoulder turn | steady while he does not turn | swaps left and right | swaps left and right |

Measured shares on the two tests: hip and shoulder turn 72 to 82 percent of frames, wrists 44, hip height 38 (`Gnymut`) and 73.
A frame that has a number is not thereby right.

**Read the strip by eye for:** every event frame on a reference, the weapon and its tip (not tracked at all), wrists whenever
the weapon crosses the body, any turn past sideways, anything under effects, and freezes (effects keep moving in a freeze).

- Proposed events on the references were mostly empty or marked `low`, and one "contact" (frame 36 of `gny_katana`) was
  detector noise during a slow raise. Treat them as places to look. `picture_peaks` (where the picture changed most, no pose)
  landed near the visible flashes on `Gnymut`, but effects and camera moves count too.
- On our own clips the events are good: `m1_3` contact proposed at 37 against the `hit1` mark at 36. A clip that begins in the
  middle of a move (the Umbral combo) gets no wind up.
- Turn is measured against the camera. A turning camera is counted as turning fighter.
- Travel: sideways is camera corrected. Depth on film comes from apparent size and is only a sign, not a distance. Ours
  has no root lunge in it (the kit adds that in the game).
- On the six block body shoulders and hips are one part, so the two turn curves of ours are the same.
- Foot plants on film are "the ankle is still against the background", with gaps wherever the ankle is unsure.
- Not tested: a cut inside a piece (the detector for it has not been seen to fire), two fighters close together, a
  greatsword, war hammer swing confirmed as such, `--part skills|air`.

## Install and licences
New venv `/mnt/e/tools/motion-py` (1.2 GB with models in `models/`), nothing added to `fae-py`. Again:
`python3 -m venv /mnt/e/tools/motion-py && /mnt/e/tools/motion-py/bin/pip install rtmlib onnxruntime pillow`; the models
download on the first run. Pulled in: rtmlib 0.0.16 (Apache 2.0), onnxruntime 1.32 (MIT), opencv-python and
opencv-contrib-python 5.1 (Apache 2.0), numpy, protobuf (BSD), flatbuffers (Apache 2.0), packaging (Apache/BSD), tqdm
(MPL/MIT), Pillow (MIT-CMU). No torch, nothing AGPL (Ultralytics YOLO was left out for that).

Models: YOLOX-m HumanArt from the OpenMMLab server, RTMW3D-x from a Hugging Face copy (`Soykaf/RTMW3D-x`, the address rtmlib
ships with). MMPose is Apache 2.0, but the data sets these were trained on have their own terms, some research only. Here
they only measure film for us to look at; no model, output pose or footage goes into the game. Not checked by a lawyer.
