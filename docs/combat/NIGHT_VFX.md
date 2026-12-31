# Slash and hit effects: what would lift ours most (night of 2026-12-31)

Nothing here was tried in Studio. Numbers are starting points; film each one.

## Measured in the fire dagger reference (ay1kzR9n5CA.mp4, 60 fps, stepped)
- A slash is at full length on its first visible frame. No visible grow-in.
- Full brightness holds 7 to 11 frames (0.12 to 0.18 s); the long one near 18.2 s holds 18 (0.30 s).
- Then it thins to hairlines and is gone 8 to 14 frames later. Total about 0.25 to 0.4 s.
- Cross-section: thin yellow white core, orange body, red fringe made of several separate hairlines. Thin straight
  streaks stay a few frames after the big arc. 5 to 10 small embers, no smoke.
- The arc is far larger than the blade, about 2 to 3 character heights in radius (estimate, the arc leaves the frame).
- It has no target, so it says nothing about impacts.

Ours: `BladePath.LIFE` 0.15, transparency starts to rise at 30% of life (0.045 s at the tip), and the ribbon ends at the
blade tip. That is shorter than LESSONS rule 9 (0.08 s) and much shorter and smaller than the reference.

## Ranked

### 1. Longer-standing ribbon (cost: 3 numbers, no new parts)
`src/shared/Rules/BladePath.luau`
- `LIFE` 0.15 -> 0.24. `CORE` 0.04 -> 0.06.
- `see`: `gone = math.clamp((x - 0.45) / 0.55, 0, 1)`, keep `^ 0.8`. Tip then stands about 0.11 s and is gone by 0.24 s.
- Thin while fading (`BladeTrail.draw`): `(1 - 0.7 * old)` -> `(1 - 0.85 * old ^ 1.5)`.
- `BladeTrail.LINGER`: cindren 0.5 -> 0.8, forgekin 0.55 -> 0.85 (otherwise they would live 0.45 s or more). Keep both
  below 1, `feed` uses `linger < 1` to pick the fine sampling.
- `tests/feel.spec.luau:101-103` still holds on paper (not run with the change).

### 2. Arc bigger than the blade, made of hairlines (cost: 1 to 2 lanes, up to 63 beams each while live)
`BladeTrail.LANES`: `at` above 1 already works (the place is `guard + blade * at`). Add to the greatswords, katana, dual
blades and scythe, mine only:
- `{ at = 1.18, wide = 0.035, clear = 0.25, tone = 0.3, glow = 0.8, edge = true }`
- `{ at = 1.38, wide = 0.025, clear = 0.55, tone = 0, glow = 0.6 }`
- scythe and greatsword: body lane `wide` x 1.25 as well.
Cindren colours that match the reference: core (255,235,170), body (255,120,20), fringe (200,20,10).
Keep `LANES.plain` without the outer hairs (wood and iron stay plain). The hairs must not suggest more reach than the
hitbox by much: check 1.38 against the range in play.

### 3. Leftover streaks on heavy cuts (cost: 4 beams for 0.25 s)
New `Fx.streakLines(at, way, color, long)` in `SkillFx`, built on `Fx.line`, called from `ContactFx.play` and on the last
hit of a combo even on a miss:
- 4 lines parallel to `cut`, offsets sideways -1.2, -0.3, 0.5, 1.4 studs, delay 0 to 0.05 s.
- length 9 to 16 studs, width 0.10 to 0.18, time 0.22 (the existing tween shrinks width with Quad In).
- colour race hue lerped 0.4 to white.

### 4. Impact stack with a fixed order (cost: small, `ContactFx.play`)
Already there: line, sparks (two emitters), `Fx.contact`, camera punch, trauma, FOV, hit stop. Add or change:

| Time from hit | What | Numbers |
|---|---|---|
| 0 | cross flash: a second `Fx.line` across the first | 60 to 80 deg to the cut, length 0.6 x `size.line`, width `grain * 1.6`, 0.08 s; heavy and finisher only |
| 0 | cut line | time 0.14 -> 0.18, width `grain * 1.2` -> `grain * 2`, length heavy 6.5 -> 9, finisher 9 -> 13 |
| 0 to 0.05 | Highlight | white, `FillTransparency` 0.1 |
| 0.05 to 0.15 | Highlight | race hue, tween 0.5 -> 1 |
| 0 | ring facing the camera (`still(..., "dust_ring", ...)`) | size 1.0 -> 5.5 studs, 0.14 s, clear 0.3; heavy only |
| 0.03 | 4 to 8 chips or embers along `cut` with `Fx.fling` | size 0.3, far 5, life 0.35 |

Highlight: today `MobView` (near line 1307) makes one at 0.35 for 0.06 s on non boss mobs. Make it the two step version.
Bosses get none (a flat slab), keep that. Roblox caps live Highlights (about 31, not verified today) and `NightSight`
uses them too, so reuse one per victim.
Hit stop: `Impact.FEEL` (2-4, 6-10, 9-12 frames) is already sensible. Leave it.

### 5. Ground answer for heavy slams and boss knockdowns (cost: about 14 parts and 2 emitters for 1.5 s)
New `Fx.slam(floor, look, color, size)` in `SkillFx`, used by hammer, greatsword finisher hit, jump attack landing:
- `Fx.crackMark(at, size*1.2, size*1.2, rgb(38,30,26), 0.9)`; above size 8 also the `crack_open_4x4` flipbook as
  `BossFx.luau` `crack()` does.
- `Fx.shockDecal(at, color, size*0.7, 0.3)` plus `Fx.wave` at 1.0 x size, 0.35 s.
- 10 rocks: anchored parts 0.5 to 1.4 studs, random three axis tilt, in a ring at 0.5 to 0.8 x size. Start 1 stud under,
  rise in 0.08 s (Back Out), stay 0.8 s, sink in 0.35 s. Ground colour, not race colour.
- `Fx.dust(at, size*0.6, groundColour, 0.6, 6)`.
`KdARoj-IWds` (tutorial) does the same in two tilted rows along the look direction for a travelling crack.

### 6. Spinning crescent from the texture we already own (cost: 1 part, 2 SurfaceGuis, 1 draw per frame)
`BossFx.TEXTURES.slash_arc` (84739624183159) is a ring of hairlines very close to the reference. Today only bosses use it,
as a camera facing particle. New `Fx.crescentSheet(cf, radius, color, spin, time)`:
- invisible part `Vector3.new(2r, 0.05, 2r)`, CFrame in the plane of the swing (from `BladeTrail.way` and the look).
- SurfaceGui Top and Bottom, `LightInfluence = 0`, `Brightness = 2`, each one ImageLabel full size.
- `ImageLabel.Rotation` from `-spin` to `+40` deg over `time` (Quint Out), spin 90. This is our cheap "UV rotation".
- transparency 0.05 for 0.10 s, then to 1 over 0.14 s. Part size x 1.00 -> 1.12.
- two layers: deep colour at 1.06 x radius, white core at 0.92 x radius.
Use it for the spinning jump attack, whirls and ability hits only, not every M1 (LESSONS: a second crescent that is not
on the blade's path looks wrong). Whether Rotation and both faces draw as expected: not verified.

### 7. Scrolling texture on ribbons and cuts (cost: 1 new image to upload, then 2 properties)
Roblox has `Beam.TextureSpeed`; our brush (`art/fx_trail_v4.py`) is the same along its whole length, so scrolling it shows
nothing. Draw `fx5_streak.png` in the same script: 512x128, about 40 hairs, each broken into dashes of 40 to 200 px,
wrapping left to right. On the body lane only: `TextureMode = Wrap`, `TextureLength = 7`, `TextureSpeed = 3`.
MeshPart textures have no UV offset (only via EditableMesh, per the forum, not verified), so scroll on Beams, not meshes.

### 8. Afterimages on dashes and the spin (cost: up to 24 parts for 0.3 s)
`FinisherFx.after(char)` already clones the body. Move it to `Fx.afterimage(char, color, clear)` and call it on dodge,
dash attacks and the jump spin: 3 copies 0.05 s apart, start transparency 0.45 / 0.6 / 0.75, fade 0.22 s, race colour.
Skip on the Low setting.

### 9. Impact frame, rarely (cost: none new)
`FinisherFx.frame()` exists (0.05 s hard, 0.09 s back). Also call it on the third parry that drops a boss. Not on normal
hits (the existing `APART` 0.5 s guard stays). Tutorials `HFzij1UTLhE` and `KdARoj-IWds` use the same ColorCorrection
method; contrast 10 with saturation -1 is very harsh, keep ours. Screen speed lines: skip, the world streaks (3) read
better and do not cover the HUD.

## Techniques from the owner's list: use or not
- **Sword `Trail` object**: no. Our sampled Beam ribbon survives fast swings; a Trail only sees rendered frames.
- **Beam slash**: yes, it is what `Fx.slash` and the ribbon are.
- **Blender slash mesh**: not for blows. A MeshPart has one transparency and a fixed texture, and LESSONS already rejected
  `fx_slash` / `fx_crescent` as paper cut-outs. If wanted for a thrust cone: 200 deg arc, 32 segments, width tapering to 0
  at both ends, UV x along the arc, under 500 triangles, export per `art/fx_kit_v2.py`.
- **Flipbooks**: we own 4x4 smoke, splash, wisp flame and crack opening. A hit flash flipbook is optional (2x2, four
  irregular 4-point cuts, drawn with PIL in `art/fx_textures_boss.py`, life 0.07 s, size 3, one particle).
- **Anime speed lines, shockwave, debris**: items 3, 4, 5.

## Order for one evening
1, 2, 4, 3 change every basic attack. Then 5, 6, 8. Then 7 and 9.
