# Lessons from playing Umbral and Undra

Both races scored 7 to 8 on still sheets. Played in the lab, the worst faults were ones no Blender sheet can show. For the next six races.

Umbral and Undra were on the old 15 joint body. Players are six blocks now (`docs/START_HERE.md`): the lessons on play and effects
hold, 16 and 17 below name tools of the old body.

## Look at it in play, early

1. Play a move in the lab as soon as its clip and effect exist, before polishing it. Sheets show poses. They do not show effects, the camera, the enemy or what stays behind.
2. Judge from the game camera first. The caster hides about the lower half of whatever is straight ahead: place slashes from chest height up, or wide to the sides.
3. Record with `video_capture` and cut a contact sheet at 10 to 20 frames a second. Record the skills back to back too: what is left of one lies over the next.
4. Ignore the one frame of about 0.85 s roughly 8 s after joining. It comes without any move being used. Wait 12 s before measuring frame time.

## Effects

5. What lingers is worse than what flashes. Umbral's smoke filled the screen for 6 s and Undra's shield cage hid her for 8 s. A field or shield may be bright for half a second, then it must be a thin mark. Look at every `linger` kind you use; they are drawn in `StatusFx.client.luau`, not in your KitFx.
6. Neon at transparency 0.25 is a blow-out on anything wider than a few studs. Large ground marks sit at 0.85 or more.
7. Nothing may run along the way you came from: the camera is about a dozen studs behind and gets it in the lens. Keep dash streaks and delayed cuts within 9 to 11 studs of where the dash ends.
8. Big glass balls mirror the sun as a white blot. Use thin neon or ForceField.
9. A slash needs about 0.08 s at full strength before it fades. At 0.05 s nobody sees it.
10. Black on black vanishes. A dark race needs one lit edge per shape, and a night grade must turn colder and greyer, not darker.
11. Write your own `impact`. The old shared white star covered the enemy and every slash, whatever the race.
12. Spark particles read as glitter. For water, embers or splinters set `Orientation = VelocityParallel` and `Squash`.
13. Set `glow` in `Data/Races.luau` first, or trail and weapon light are violet.
14. Summons stand to the sides, never behind the caster, and each takes its own side of the enemy. Copies of the character must lose their lights and trails.

### Shared shapes

- Cuts, rings and ribbons come from `Fx.slash`, `Fx.halo` (a ring across a frame, `open` above 1 falls shut), `Fx.wave` (a ring over the ground) and `Fx.feather`. They are tapered beams. The old `fx_slash`, `fx_crescent` and `fx_ring` meshes look like flat cut-out paper, do not use them for blows.
- `glow = 0` gives an opaque dark sheet (ink, stone); the edge stays lit.
- Rays to the ground take `Fx.groundOnly(caster)`, or the effect lands on somebody's head.
- `Fx.fade` and `Fx.morph` already follow the lab speed, time and delay. Never divide by `c.speed` for them.
- `pullOn` in a kit says which hit pulls, `grantsOn` which hit leaves its field.
- A blade that points 15 to 20 degrees right of the target still reads from the shoulder camera and looks like it hits what is in front. At 35 to 60 degrees it looked like a miss (Cindren, judged in play).
- A thrust is hidden behind the caster. What shows it are the rings along it, so make those wide.

## Animation

15. Choose the ready stance first (`stance` in the kit). Every clip starts and ends in it. Hands and blades must stand clear of the body seen from behind.
16. (Old body.) Run `filmstrip.py <race> combo` before polishing single hits. The pose at `open` is where the next hit begins; its wind-up should continue that movement.
17. (Old body.) Turn on `c.heels = True`. Deep lunges put the shin into the floor. If `--check` still reports more than 0.3 studs, the hips are too low: change the pose.
18. Raise hips and hands together, never the hips alone, or the hands miss their places.
19. The enemy stands behind the attacker on the screen. Small reactions are not seen; use `heavy` or `launch` on the hits that matter.
20. Contrast between races comes from rhythm more than speed. Umbral hits in 10 to 24 frames with sharp stops. Undra takes 17 to 31 and the staff head never stops moving between hits.

## Working together

21. Shared files are `clip.py`, `Casts`, `StatusFx`, `StatusService`, `SkillFx`. Change them only so that other races keep working, and run all tests.
22. A running playtest does not take edits. Stop and start Play.

## Still weak

- Undra C: from behind, the second wave reads as a small dark dome and not as a wall.
- Undra r: the left leg is up to 0.28 studs in the floor and its foot up to 0.24 from its place. The staff butt passes through the body for one to three frames in m1_1, m1_4, Q, E, R and X.
- Umbral X: one frame with the left leg 0.32 studs in the floor. The clones stand still between attacks, they have no animation of their own.
- m1_5 of both holds its end pose long when the combo is not continued.
