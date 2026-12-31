# Weapon types (2026-12-31)

What is in the game, what each new type borrows, and which files an animator, a modeller and an effects artist fill in.

## The types

| Type | Who | Hands | Items `<tier>_<type>` | Kit (move ids) |
|---|---|---|---|---|
| greatsword | Cindren | two | training, iron, fae, warden | `cindren_*`, `Data/Kits/cindren` |
| light_greatsword | Cindren (others borrow at 75%, plain combo) | one | same | `light_greatsword_*`, `Data/Kits/light_greatsword`, Cindren only |
| katana | Umbral | one, scabbard at the left hip | same | `umbral_*`, `Data/Kits/umbral` |
| umbrella | Undra | two | same | `undra_*` |
| fan | Melodin | one (left for now) | same | `melodin_*` |
| dual_blades | every race | two swords | same | `dual_blades_*`, `Data/Kits/dual_blades` |
| spear | every race | two | same | `spear_*`, `Data/Kits/spear` |

Retired: daggers, staff, lute. No item or type has these names. Their swings, gaits, clips and meshes stay as donors.
Saves: `Progression.migrate` version 9 renames `*_daggers` to `*_katana`, `*_staff` to `*_umbrella`, `*_lute` to `*_fan`, upgrades kept.
The wooden dual blades, spear and light greatsword are handed to nobody: Dunmar makes them (2 slime gel, 10 coins).

## How a kit is chosen

`KitIndex.name(race, weaponType)`: the race's own kit when the type is its signature, else `KitIndex.extra[type]` (shared, or bound to one race by `race`). `move.kit` is the race or, for those three, the weapon type. `KitIndex.tint` gives a shared move the element of whoever makes it (server, `Casts.start`, `Combat.client`). Shared and light greatsword ids: `<type>_m1_1..5`, `<type>_jump1/2` (`_air1/2` are the plain jump attack), `<type>_q e r c x`.

## Stand-ins (take each out when the real thing is there)

| Type | Plain combo, guard, gait, swings | Kit moves and clips | Idle and walk | Model |
|---|---|---|---|---|
| katana | blade | Umbral's own (two-knife clips, the left hand is empty) | umbral | blade meshes, fae for the warden |
| light_greatsword | blade | terran (names and text its own, no shield or buffs) | terran | greatsword meshes |
| dual_blades | daggers | umbral (no shadows, bleed or smoke) | dagger_idle | blade meshes twice, fae for the warden |
| spear | staff, without the bolt | undra (no healing or shields) | undra | parts (`Data/Looks`) |
| umbrella | staff | Undra's own | undra | parts |
| fan | lute | Melodin's own, left hand | melodin | parts |
| greatsword (heavy) | own | own | own | own, seen 1.3 times bigger (`WeaponTypes.scale`) |

Also borrowed: the skill tree's attacks for Umbral, Undra and Melodin still play the daggers, staff and lute swings (`Data/Attacks` rows). Icons of the three shared kits' skills fall back to whatever `SkillBar` does for an unknown id (not seen).

## The animator

- Six block clips only. New kit: write `src/shared/Data/Clips6<Type>.luau` (any name matching `Clips6?*` is loaded) from a script in `art/combat/r6/races6/`, like `umbral_combo.py`. Clip names: `dual_blades_m1_1..m1_5, air1, air2, q, e, r, c, x`, `spear_*`, `light_greatsword_*`. A clip that exists replaces the borrowed one, one by one.
- Then give the move its numbers in the kit file, under `moves`: `m1_1 = { name = .., hit = .., open = .., cancel = .., duration = .. }` (any field of the move can be named, `jump1`/`jump2` for the air). Timeline events named after marks (`trail_on`) still read the donor's 15 joint clip: write `timeline` with seconds or `hit1` when the timing changes. `tests/clips6.spec` does not check these three kits against their clips yet.
- Own walk and idle: `<type>_idle`, `<type>_walk` for katana, umbrella, fan, spear, light_greatsword, dual_blades (`client/Body6`, taken by itself).
- Signature types keep the race's clip names (`umbral_*`, `undra_*`, `melodin_*`): redraw those in place for the katana, umbrella and fan. When Melodin's are redrawn with the right hand: take `lefty` off `WeaponTypes.fan` and `Looks.fan`, and change the `== "fan"` checks (`grep -rn '"fan"' src/client src/shared/Data/AimPoses.luau`).
- Plain combo of a type (seen when a race without a kit holds it): take its row out of `Data/WeaponStandIns.moves` and give it rows in `ComboTimings`, `Swings`, `Gaits`, `ChargePoses`.
- Drawing tools: `art/combat/r6/draw6.py` knows the new names, `clip6.LEFT` carries a left track for dual_blades and fan. `moves6.py` TIPS (tip distance for its report) has no new names yet.

## The modeller

- `art/held_weapons.py` then `art/held_weapons_data.py`: `katana`, `light_greatsword`, `dual_blades`, `spear`, `umbrella`, `fan`, each wood, iron, fae (mesh names `HW_<type>_<tier>`). A scabbard for the katana replaces the two plain parts `CharacterService.scabbard` builds (its place is `WeaponTypes.katana.sheath`).
- Longer, bigger greatswords: new meshes can replace `scale = 1.3`.
- Boss set: `art/weapons/warden_set.py` then `warden_data.py`: `HW_<type>_warden` for the new types.
- Then take the row out of `Data/WeaponStandIns.meshes` and check `Data/Looks` (`edge` is where the trail runs), `WeaponMeshes` (wooden fallback) and `tools/weapon_studio.luau`. Tests: `heldweapons`, `items`, `itemmeshes` have a short `PARTS` list to empty.

## The effects artist

- `src/client/KitFx/dual_blades.luau`, `spear.luau`, `light_greatsword.luau` (not there yet): functions `<name>.<fx>(context)`, and `fx = "<name>"` in the kit's timeline overrides. Shared kits must take their colour from `context.colour`, which is the caster's race. Until then they show the generic trails, sounds and hit sparks of the race.
- Katana, umbrella, fan: `KitFx/umbral.luau`, `undra.luau`, `melodin.luau` still draw daggers, water staff and lute.
- Sounds: `Rules/Imbue.voice` (umbrella counts as blunt), `Data/SoundMap.BLUNT` is by race. Trails: `client/BladeTrail` is by race.
- Icons: `client/UiGlyph` has one for each new type; `SkillBar` art per move id for the three shared kits is missing.

## Not checked in Studio

Everything above is checked by the Lune tests only: the scabbard and the draw from the hip, two blades on the back, the parts-built spear, umbrella and fan, the size of the greatswords (ground scraping), and the stand-in clips in the hand.
