# Monster and boss animation: which pipeline

Study of 2026-12-30, after Jiro's scores ("arms look so stiff, when he does the thrust the arms arent fully outstretched"). Tested on Aurel's `attack_measure` and on a two cut combo into it. Nothing here is wired into the game or seen in Studio.

## Verdict

Keep our own Python solver and clip format. Blender stays the modeller and the renderer. Change how the solver is fed (the "B" method, `art/mobs/trial/thrust.py`). Use CC0 donor clips as pose reference, not as finished clips. A different animation program would not have fixed the fault, because the fault was in our maths.

## Why the old thrust looked bent

Hand places were written as fixed points in space. The lunge and torso twist then carried the real shoulder towards that point, so the elbow folded again. In the old clip the elbow goes 75, 146, 81, 116 degrees over frames 44 to 50 (180 is straight) and is at 116 on the hit. Every channel also eased to a stop at every key, and hand and chest arrived together.

## The test

Side by side: `art/out/work/study_pipeline/old_vs_B.mp4` (old left, new right; thrust, thrust at one third speed, combo, combo at one third speed). Sheets: `sheet_thrust_side.jpg`, `sheet_thrust_front.jpg`, `sheet_combo_side.jpg`, `sheet_combo_front.jpg`. Numbers: `numbers.json`. All read from the stored clip, so they include the key thinning the game sees.

Thrust, at the hit (0.83 s):

| | old | B |
|---|---|---|
| Elbow angle (180 straight) | 116 | 175 |
| Arm extension (share of full) | 0.85 | 1.00 |
| Lowest extension, hit to hit + 8 frames | 0.85 | 1.00 |
| Half way frame: hips drop, hip yaw, chest, arm | 42, 44, 45, 45 | 43, 44, 45, 48 |
| Blade tip travel in 0.4 s after the hit (follow through), studs | 1.4 | 3.9 |
| Peak tip speed, studs/s | 221 | 98 |
| Tip distance ahead, studs | 11.9 | 12.2 |
| Foot slide, floor faults, cape through body | 0, none, 0 | 0, none, 0 |

Combo (old method and B given the same key poses): extension on the three hits 0.49, 1.00, 0.90 became 1.00, 1.00, 1.00.

What did not improve, or needs Jiro's eye:

- The difference is clear at and after the hit and small elsewhere. This fixes stiffness at the blow. It does not by itself make a boss fly around the arena: that needs new choreography, server travel and effects.
- The elbow still goes 137 to 175 degrees in the last frame. That is the lock out. Judge at full speed.
- Old peak tip speed is higher because the old arm jumped there in one or two frames. If B reads soft, shorten the unfold (the `rext` keys at `h - 5` and `h - 2`).
- Hips to chest lead is still only 1 frame. The clear gain is that the arm now comes 3 frames after the chest.
- Reach changes (thrust +0.4 studs, first cut of the combo +1.0). If B goes live, update hit data from the new numbers.
- The combo is a test. It is not an attack in `Mobs.luau`.

## The other route tested: retarget a free clip

`donor.py` reads Quaternius `Sword_Dash`; `retarget.py` puts it on Aurel's rig with its peak on the hit mark. Result: `sheet_retarget.jpg`, `numbers_retarget.json`. The mapping works and the body is far more dramatic (deep lunge, free arm thrown back). As a finished clip it fails: it is a slash, not a thrust, the blade points back at the hit (tip 5 studs behind), feet slide 0.56 studs, and the tip peaks at 992 studs/s. The library has no thrust. Use it where the move matches, then fix blade, feet and timing by hand.

## Steps for other attacks and creatures (two legs)

1. Write the move as before in `clips_<kind>.py`: key poses, steps, travel, marks. Marks and travel are gameplay; B keeps them.
2. Give hands as a direction and a share of full reach from the solved shoulder, never only as a point in space (`relative()` and `shoulder()` in `thrust.py`). On a thrust or a straight blow use 0.999.
3. Order the body: feet and hips, then chest, then upper arm, then blade (`CHAIN`). Keep the arm coiled until about 5 frames before the hit.
4. Use monotone cubic curves between keys so speed carries through. Keep sharp eases only on the strike.
5. Never hold a frozen wind up: deepen the coil a little while waiting.
6. After the hit add a damped spring (`ring()`) on chest, head, blade and free arm, and throw the free arm against the strike.
7. Run `python3 -B art/mobs/trial/thrust.py`, then `python3 -B art/mobs/trial/film_trial.py` (about 1.5 minutes, background Blender).
8. Check the numbers, then look at the sheets and the film, then test in Studio.

`thrust.py` also writes `aurel_trial.luau` in the game's clip format. To adopt: move `relative`, `Curve`, `ring` and `solve_b` into a shared module, parameterise the chain per creature, and regenerate. Do not copy the trial file into `MobClips` as it is (it holds two clips only). The current version is tuned around a single right handed weapon; the off arm throw is applied to the last hit only.

## What an agent can do without a human watching each frame

Can: solve and export clips; retarget; bake springs; measure extension, elbow reversals, body order, foot slide, floor and cape faults, reach and tip speed; render sheets and compare them.

Cannot reliably: judge weight, rhythm, menace or "aura". Stills hide timing. Jiro (or a Studio playtest) has to approve one hero attack per boss before the method is applied to the rest.

## What each creature type should use

| Type | Route |
|---|---|
| Humanoid bosses (Aurel, Vaelith, Hesta, Dust Heir, bandits) | B as above. Quaternius clips as pose reference; retarget only for hit reactions, deaths, idles and dodges that match |
| Humanoid walk, run, idle | B principles, or retarget 100STYLE (locomotion only, 100 styles, credit needed). Not tested |
| Heavy giants (golems, Slagback, Antler King) | Hand keyed B with longer leads (body first by 8 to 12 frames), bigger spring, more settle. Not tested |
| Quadrupeds (wolf, boar) | Keep `fourleg.py`; add the same curves, ordering and springs; spine and tail lag. Quaternius animals as timing reference. No free animal capture with a clear commercial licence was verified |
| Floating casters, cloth, tails, tentacles, Matron legs | Procedural: sines and springs in our code. Already how the Aurel cape works (`follow`, `drape`) |
| Slimes and blobs | Squash and stretch channel we already store |
| Drowned Toll hands and other very large set pieces | Hand keyed paths plus camera and effects work. Capture data does not help |

## Sources and licences

Usable in a commercial game:

| Data | Licence | Where checked | Notes |
|---|---|---|---|
| Quaternius Universal Animation Library 1 and 2 (free Standard tier) | CC0 | https://quaternius.com/packs/universalanimationlibrary.html and https://quaternius.itch.io/universal-animation-library-2 , plus `License.txt` in the zip | Hand keyed, not capture. Downloaded tier 2 to `/mnt/e/tools/motion-data/quaternius-ual2/` (26 MB with the unpacked file) |
| Quaternius Ultimate Animated Animals | CC0 | https://quaternius.com/packs/ultimateanimatedanimals.html | 12 animals. Not downloaded |
| 100STYLE | CC BY 4.0, credit "The 100STYLE Dataset - Ian Mason" | https://www.ianxmason.com/100style/ and https://zenodo.org/records/8127870 | Locomotion only, BVH zip 1.5 GB. Not downloaded |

Excluded:

| Data or tool | Why |
|---|---|
| Bandai Namco motion datasets | CC BY-NC 4.0, no commercial use (https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) |
| Ubisoft LAFAN1 | CC BY-NC-ND 4.0 (https://github.com/ubisoft/ubisoft-laforge-animation-dataset/blob/master/license.txt) |
| Mixamo | Royalty free in games, but needs an Adobe account, which this study was not allowed to use (https://helpx.adobe.com/au/creative-cloud/faq/mixamo-faq.html) |
| CMU mocap | mocap.cs.cmu.edu did not answer on 2026-12-30 and second hand copies disagree on commercial use. Do not use until its own page has been read |
| Truebones animal packs, AI4Animation dog data | No licence text found. Not verified |
| Auto-Rig Pro | Paid |

Tools:

| Tool | Licence | Use here |
|---|---|---|
| Our `retarget.py` | ours | Enough for rigid parts |
| Rigify (ships with Blender) | GPL | Makes control rigs for skinned characters. Not needed for our rigid joints. Not tested |
| Rokoko Studio Live add-on | LGPL-3.0 in the sidebar, MIT badge in the readme (https://github.com/Rokoko/rokoko-studio-live-blender) | Has retargeting. Not tested |
| Wiggle 2 spring bones | GPL-3.0 (https://github.com/shteeve3d/blender-wiggle-2) | Can bake to keys. Not needed: our springs run in plain Python. Not tested |
| AI agent driving Blender | Background scripts beat a live MCP window for this: repeatable, testable and they leave the user's Blender alone. No independent evidence was found that any add-on makes an agent animate well | |
