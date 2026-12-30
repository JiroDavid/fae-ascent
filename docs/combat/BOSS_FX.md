# Effects of the ten new bosses, two boars and the ordinary enemies

Status: built 2026-12-30, never seen in Studio. Every look, size and colour is untried.

| File | What it holds |
|---|---|
| `src/shared/Data/BossFx.luau` | per creature: palette, limbs that strike, contact, per attack and per mark bits, entrance, phase change, death, breath, glow parts, budget |
| `src/shared/Rules/BossFx.luau` | when: warning, release, hit, marks, heat curve, particle share (tests `tests/bossfx.spec.luau`) |
| `src/client/BossFx.luau` | how: particles, floor decals, beams, the ribbon of `BladeTrail`, lights, glow |

Hooked in through `MobBeats.step` and `MobBeats.forget`, so MobView and the lab's clip stage both show it. No locked file
needs a patch. On in the lab; in the game only with a BoolValue `BossFxMode` in ReplicatedStorage (not in
`default.project.json`). For covered creatures the old fist dust of MobBeats and the glint and blow dust of MobSteel are
off, so nothing is drawn twice. MobWarn's floor shapes are unchanged.

## The rule

Nothing shown as an effect is a block. Only particles with a picture, decals on the floor (on a part that is itself
invisible), beams and the blade ribbon. What has no picture yet is left out, not replaced by a shape.

## One attack

1. Clip starts: the creature's small gather.
2. Glint, at the clip's `glint`/`flash1` or 0.4 s before the release: the answer, the same word as the sound
   (`Data/BossSounds`). Parry = white glint on the limb. Dodge = orange flash with a short light. Jump = two rings on the
   floor. Out = nothing extra.
3. Trail: `BladeTrail`'s ribbon (its brush texture, gone in 0.15 s, at most half opaque), laid from the clip sampled
   every 1/400 s of its own time, so 7 looks a frame at 60 and 13 at 30. The ribbon reads where the body stands back from
   the drawn part. Only between `trail_on` and `trail_off` (or release to last hit).
4. Contact at every `hit`: soft low dust rolling the way the blow went, chips in the colour of the floor under it
   (raycast), a crack 6 to 9 studs that fades within 2 s. From weight 0.5 also a 0.14 s light, a ring of dust running
   outward and a stronger shake.
5. Debris is gone within 1 s, leaves within 0.6 s.

With the Effects setting off only step 2 is drawn. No new hit stop: the game's own comes from `HitReact`.

## Languages

| Creature | Material language | Entrance / phase change |
|---|---|---|
| Drowned Toll | teal rings over the floor, green mist, drops; rings on every `stroke` | wake `stroke3` / roar `stroke3` |
| Hesta | sparks, chimney smoke on each stroke, hammer face heats and cools | up `stroke1` / roar `heat` |
| Slagback | ash and stone, slag splashes, lantern and throat brighten before club, roll, spit, flare | wake `shake1` / roar2 `shed1` |
| Antler King | torn turf, leaves, breath in the cold | roar / roar2 `shed` |
| Vaelith | pale steel trail with a breath of wine, stone chips, cloth strips at `tear1`, roots cracking the floor in three lines | roar / roar2 `burst1` |
| Aurel | one thin line along the cut, a second one 0.24 s later | salute / roar2 `burst1` |
| Matron | dust scales, silk threads, wing glints | roar3 `stroke1` / roar2 `stroke1` |
| Heir | dust scales, wing glints on blink (`flash1`), vanish and appear | up `notice1` / roar2 `tear1` |
| Cradle | spores, falling bark, a red pulse at the core | wake / roar2 |
| Assayer | stone dust, coins, a chalk line on the floor at the verdict | wake / roar2 |
| Boars | turf, bristles, bark flakes, snort | none |

Colours are only the ones of the style bible and CREATURES.md (tested). The two answer colours (white, orange) are shared.

## Budget

Per creature 150 live particles (enforced) and 2 trails (two limbs at most). For all together: 40 emitters, 3 lights
(none casts a shadow), 24 beams and 16 floor cracks. Nothing is drawn past 130 studs from the camera.

## Textures

Our own, drawn by `art/fx_textures_boss.py` into `art/out/fx/` (not in git), white and grey on alpha; `_sheet.jpg` shows
each on dark and light. Every id in `Data/BossFx.TEXTURES` is 0. Upload, then write the ids there.

| Id field | File | Waits for it | Seen until then |
|---|---|---|---|
| `crack_small`, `crack_mid`, `crack_large` | `fx_crack_*.png` | every floor crack, roots | nothing |
| `crack_open_4x4` | `fx_crack_open_4x4.png` | the widest cracks tearing open | they appear at once |
| `chip_2x2` | `fx_chip_2x2.png` | stone and turf chips of every blow | nothing |
| `splinter_2x2` | `fx_splinter_2x2.png` | wood splinters, bark flakes (Vaelith `burst1`, Cradle) | nothing |
| `cloth_4x4` | `fx_cloth_4x4.png` | the torn bandages at Vaelith `tear1` | nothing |
| `dust_ring` | `fx_dust_ring.png` | the racing ring of heavy blows | ten small puffs outward |
| `smoke_puff_4x4` | `fx_smoke_puff_4x4.png` | all dust, also `MobBeats` footfalls | `SkillFx.TEX.puff` / engine smoke |
| `leaf` | `fx_leaf.png` | single leaves | the Elderwood leaf card 98514387800402 |
| `drop` | `fx_drop.png` | thrown drops (Toll, slag, slime, spit) | nothing |
| `water_splash_4x4` | `fx_water_splash_4x4.png` | where drops land | nothing |
| `coin` | `fx_coin.png` | the Assayer's coins | nothing |
| `bristle_2x2` | `fx_bristle_2x2.png` | boar bristles | nothing |
| `dust_scale`, `spore` | `fx_dust_scale.png`, `fx_spore.png` | Matron and Heir, Cradle motes | spark |
| `ember` | `fx_ember.png` | Hesta and Slagback glow sparks | streak spark |
| `silk_strand` | `fx_silk_strand.png` | silk threads | the thin brush beam |
| `chalk_stroke` | `fx_chalk_stroke.png` | the verdict line | the brush beam |
| `slash_arc` | `fx_slash_arc.png` | hits of weight 0.7 up | trail only |

The trail needs no upload. If silk or chalk runs across its beam in Studio, upload the `_v` file in its place.

## Ordinary enemies

`Data/BossFx.ORDINARY`: wolf, boar, slime, spitter, wendigo, oni. Only what they lacked: the contact and what it throws
up, a trail for claws, vines and club. No warning, entrance or shake of their own, and nothing of MobBeats or MobSteel
is turned off. Bandits already have MobSteel. Thorn golem, bramble witch and the swallowed bandit are old bosses and
were not touched. Same switch as the bosses.

## To be tried

- `SurfaceAppearance.EmissiveStrength`: the reference lists no write security and a LocalScript measurement of
  2026-11-18 wrote it, but it is not tried here. The write is in a `pcall`. No creature is uploaded yet, so today the
  part's own colour warms instead.
- The ribbon on a boss: that the sampled curve sits on the drawn blade, and its width per creature.
- With ids in: which way the beams lay silk and chalk, the direction `OffsetStudsU/V` walks the opening crack, and the
  sense of the slash arc's rotation.
- The far end of each limb is taken from the part's longest side. It was checked against clip poses with the rig sizes,
  not against the meshes.
- Toll: its hands move slowly (palm about 12 studs/s), so its trail there may hardly show.
- Aurel, Heir and Toll hold several blows high over the floor; those leave no floor mark by design.
- No clips yet for the assayer, none exported for slagback: their effects are written from guessed attack and mark
  names and have never run against real marks. Red_cradle's clips arrived and their names match.

## In the lab

Set `LabStage` to a creature and `LabClip` to a clip (`lab/client/LabStage.client.luau`). Look at: roar and roar2 of
each, one heavy slam (anvil, leap), a parry and a dodge attack with the player attribute `Effects` false and true, and
whether body and floor warning stay readable under mist (Toll, Matron `dust`, Heir `veil`).
