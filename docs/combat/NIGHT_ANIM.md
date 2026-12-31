# Night 2026-12-31: why the moves read stiff, and the bar for tonight

Sheets and scripts: `art/out/work/night31/anim/` (`gs_m1_1.jpg`, `um_m1_1.jpg`, `nx_m1_1.jpg`: top two rows game view, bottom
two side view, orange border = hit; `strip.py`, `lead.py`, `pop.py` give the numbers below). H = hit frame, f = 1/60 s.
Not verified: nothing was seen in Studio, and the reference films were not measured by this note.
"Umbral" numbers are the old dagger clips; the faults carry into the katana unless fixed.

## Causes, most important first

### 1. Hips, arm and blade move as one piece
`lead.py`, frame at which each has done half of its turn through the blow:

| clip | hips | fist | tip | H |
|---|---|---|---|---|
| greatsword m1_1 | 29.7 | 30.4 | 31.1 | 32 |
| greatsword m1_3 | 34.1 | 33.9 | 30.8 | 36 |
| umbral m1_1 | 9.4 | 9.2 | 9.5 | 10 |
| umbral m1_2 | 10.0 | 10.1 | 10.2 | 11 |
| noxling m1_1 | 24.2 | 24.7 | 25.4 | 26 |

The docstrings say the hips lead; in the data the lead is 0 to 1.4 f, or negative. The rows in `sweep` give yaw, arm and blade
on the same frames, `heavy6.smooth` interpolates them all alike, and `clip.py lag()` is used by no block clip I grepped
for `.lag(`.
**Fix.** Offset the fields. Half turn frames: heavy: hips H-5, fist H-3, tip H-1. Light: hips H-3, fist H-2, tip H-1. After the
blow: hips stop at H+4, arm H+6, blade H+9. Head stays on the target and turns last.

### 2. The entry blend eats the wind-up
`Body6.luau` `BLEND.chain = 0.13` applies to every kit hit entered from a swing or from the ground (`Body6.finish`, the
`body.blend =` line). `from` is a frozen pose, weighted by `smooth(age/0.13)`: the clip is drawn at about 33% at f3, 52% at f4,
87% at f6, 100% at f8. Umbral m1_1 has H = 10 and its whole coil is f0 to f8, so half of the coil never reaches the screen.
Worse on a late click: `Combat.client.luau` `comboUntil = duration + 0.9` lets hit 2 start up to 0.9 s after hit 1 ended, so
the body goes from guard to the follow through pose of hit 1 and straight into the blow, all inside those 8 frames.
**Fix.** 0.05 s (3 f) for cast to cast and idle to cast, keep 0.13 only from walk or sprint. Light hits: no key that matters
before f4. Combo window 0.3 s after the clip, or blend 0.13 only when the click was late.

### 3. No overshoot, no recoil, then a frozen pose
`heavy6.smooth` never passes a key (by design) and has zero speed at every reversal, so overshoot exists only if keyed, and
it is not: after H the values only creep the same way.
- greatsword m1_1: yaw 93 at f39, 95 at f56 (`moves6.py m1_1`), sheet f34 to f44 identical.
- noxling m1_1: yaw 90, 93, 92 from f33 to f54, sheet f30 to f44 identical: 21 f of 80 still.
- umbral m1_1: yaw 80 to 83 from f13 to f22, sheet f12 to f23 identical: a third of the clip.
- greatsword wind-up, sheet f14 to f24: the blade lies level and does not visibly move.

The hold itself comes from his films (BLOCK_BODY rule 3). What is missing is life in it.
**Fix.** Contact H, overshoot at H+3 to H+4 (hips +8 deg, blade +15 deg, root 0.15 studs lower), recoil back 5 deg / 10 deg by
H+10, then a settle that still moves at least 3 deg per 6 f. Wind-up the same: never under 3 deg per 6 f, and reverse the
hips 4 to 6 f before the arm does.

### 4. One in-between in the fast blows, nothing to carry the eye
Umbral m1_1 goes coil to end pose as f8, f9, f10 (sheet): the arm jumps. Tracks store only position and rotation
(`clip6.pack`), so there is no smear shape; only the trail can fill the gap.
**Fix.** Fast part light 3 to 4 f, heavy 5 to 7 f, with no step over 70 deg of blade per frame unless the trail or a crescent
smear mesh covers it from H-2 to H+3.

### 5. The legs and the step are lost in game
- `Casts.luau` `own = if cast.rule.legs == "walk" then planted else cast.stands`: with `legs = "walk"` (umbral m1_1, m1_2,
  m1_4, noxling m1_1, m1_2) holding a move key replaces the drawn lunge with walk legs (`Body6.luau legsOf`).
- The step is inside the clip only. Greatsword m1_1: front foot goes 0.85 to -2.5, then `guard(90)` slides it and the hips
  (z -1.05 to +0.1) back. The only real travel is the kit's `push` added as velocity; how far that moves is not verified.

**Fix.** Legs from the clip from H-8 to H+10 even while walking. Root travels 1.5 to 2.5 studs (light) or 3 (heavy) between
H-6 and H+2. Recovery steps the back foot up; the planted foot does not slide back.

### 6. Every hit starts from a dead stop
Hit n starts on the held end pose of hit n-1 (`start_from`, frames where nothing moves) and `smooth` gives zero speed on the
first key. The kit path in `Casts.luau` also has no lean towards the next hit (`begin(...)` in `Combat.client.luau` is only
for moves without body clips).
**Fix.** From f0 keep the last blow's direction for 3 to 4 f (blade and hips drift on 5 to 10 deg) while the weight already
drops the other way. The end of one swing is the wind-up of the next: never go back through guard.

### 7. Square arms snap a quarter turn
`body6.arm` (and `arm` in `Body6.luau`) rolls the block to the nearest quarter from scratch each frame. `pop.py` finds frames
where the arm turns 60 to 90 deg more than it swings, for example noxling m1_2 f26 LA 124 deg with 80 of swing, umbral m1_5
f25 RA 87 with 38. A bare cube hides a 90 deg turn; shirt faces and in-between render frames do not (not verified in Studio).
**Fix.** Choose the quarter closest to the previous frame; `body6.arm` already takes an unused `before`.

### 8. Contact is small on screen
From the game view the thrust of the blade is straight away from the camera: at H no blade can be seen (greatsword f32,
noxling f26). `Impact.FEEL` light stop is 2 to 4 f, umbral asks 3 f (`stop = 0.05`), and every umbral m1_1 to m1_4 is
`react = "light"`.
**Fix.** Arc across the screen, contact with the blade 30 to 50 deg off the facing line or above shoulder height. Stop: light
4 f, combo ender 8 to 10 f, finisher 12 f, only on a touch. Camera punch along the cut on the H frame, peak in 1 f, gone in
8 f; victim reacts on the same frame.

### Ruled out
Linear keys: `sweep` writes every frame from a monotone cubic, so `"linear"` there is only the baked curve.
`ComboView.luau` moves no joint: it is the hit counter and blade fire.

## Checklist for every animator tonight
One page. A move that fails a line is not done.

**Before**
1. Reference stepped frame by frame: wind-up, strike, freeze, recovery frames, tip path, hips, steps written down.

**Pose**
2. One clear line of action at coil and at contact, and they bend opposite ways.
3. Torso turns at least 90 deg coil to end on a combo hit (light), 150 deg (heavy). Levels change across the combo.
4. At contact shoulder, arm and weapon are one line, longer than at any other frame. Scythe and greatsword exaggerate it.
5. Silhouette reads from the game view: weapon visible in coil, sweep and hold.

**Timing** (60 fps)
6. Anticipation: light 6 to 10 f, ender 14 to 18 f, heavy 16 to 24 f. Nothing important before f4.
7. Strike: light 3 to 4 f, heavy 5 to 7 f, fastest at H. Easing in Moon Animator terms: Cubic or Quint In into contact
   (`strike`, `snap`), Quint or Exponential Out out of it (`heavy`, `expo`), Back Out for the settle (`back`), Sine or Quad
   InOut for the creep (`inout`). No Linear between poses.
8. Order: hips, chest, arm, blade. Half turn of hips 3 to 5 f before H, tip 1 f before H.
9. Overshoot H+3 to H+4, recoil by H+10, then settle. No pose frozen over 6 f (heavy 10 f): keep 3 deg per 6 f.
10. Arcs: tip and fist travel on curves round the shoulder and hips. No straight cut through the body, no kink at a key.

**Body**
11. Legs act every hit: a step, a stamp or a pivot, on the floor by H-2. No two hits of a combo with the same feet.
12. Weight: root drops 0.3 studs or more into the blow and rises out of it. Root travels 1.5 to 3 studs, no slide back.
13. Free arm throws against the swing. Head on the target.

**Chain and contact**
14. Hit n+1 begins from hit n's end with its motion still running. Recovery cancellable, return to guard only after the window.
15. Trail or smear from H-2 to H+3. Hit stop light 4, ender 8 to 10, finisher 12. Camera and victim on H.

**Proof**
16. Strip every 1 to 2 f from f0 to H+20, game and side view, looked at. Then the whole 5 hit combo with the real blend and
    cancel frames, not single clips. Film against the reference.
17. Check the in-game path (moving and standing). What was not seen is "not verified".

## Sources
- DevForum, impact on R6 (ease per key, follow through and recoil, torso a frame or two off the arm):
  https://devforum.roblox.com/t/how-could-i-improve-on-the-impact-of-these-anims/1741255
- Heavier weapon, longer anticipation, few fast smear frames, too long a wind-up feels like lag:
  https://www.slynyrd.com/blog/2018/9/8/pixelblog-9-melee-attacks
- Attack phases: https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3
- Overlap and drag, weapon last: https://www.animationmentor.com/blog/tutorial-animate-sword-fights-battle-sequences/ (search
  result only, page not opened)

No source found gives Battlegrounds frame numbers. The numbers above are targets from our clips and general practice, to be
checked against his films.
