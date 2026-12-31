# How to make a boss finisher for a weapon

Worked example: `art/combat/r6/finish_kits/greatsword.py`. Research and beat table: `NIGHT_FINISHERS.md`. Flow class: `FLOW6.md`.

One weapon kit = two clips (`break` after three parries, `kill` on the beaten boss), each in three sizes (`person` under 9 studs, `big` 9 to 12, `giant` from 12). Any race holding that weapon uses it. A weapon with no kit still plays the old per-race finisher.

## How it works
- The attacker clip is the same on every boss. It says where the point goes and how deep (`c.depth`), so the wound has a track while the blade is in (`lock`).
- The game finds a part of the drawn boss, puts the attacker's mark so the track starts on its skin, leans, lifts or sinks the boss to the blade height (`FinisherShot.plan`), then moves the boss with the wound every frame (`struck`). Never author the boss's place while the blade is in it: only its lean, roll, head and chest (`c.held`).
- After the release (`hold`) the boss is authored (`c.freed`).

## One sitting
1. Copy `finish_kits/greatsword.py` to `finish_kits/<WeaponType>.py`. Take `STANCE` from that weapon's `night_<weapon>.py`, set `TIP` (studs, fist to point) and the weapon name in `Cut(...)`.
2. Keep the module's two names: `SIZES` and `VERSIONS = {"break": fn, "kill": fn}`, each `fn(size)` returns a `Cut`.
3. Per clip: `beats` (frames at 60: meet, contact, hold, cut, free, length), `c.sweep` rows as in Flow, feet keyed `(x, z, lift, yaw)`, `c.hands` for the left fist, `c.depth`, `c.held`, `c.freed`, `c.lens` (through `camera`), `c.event`.
4. Export, check, film:
```
cd art/combat/r6
/mnt/e/tools/fae-py/bin/python3 -B finish6.py --kit <kit>
/mnt/e/tools/fae-py/bin/python3 -B finish6.py --kit <kit> --check
/mnt/e/tools/fae-py/bin/python3 -B finish6.py --kit <kit> --film /abs/out/dir --only break:person --step 6 --px 260
```
Export before filming: the film runs the game's Luau placement (`finish_kits/dump.luau`) on the exported files. Look at both `_cam_` and `_side_` sheets for all six clips and watch the mp4.
5. Register one line in `FinisherMoves.kits` (`src/shared/Data/FinisherMoves.luau`), then `~/.rokit/bin/lune run tests/run.luau` (`tests/finisherkits.spec.luau` covers every kit). Generated files are never edited by hand.

## Beats
| | break (frames) | kill (frames) |
|---|---|---|
| meet (skip in, boots off the floor, the game moves him) | 12 | 12 |
| contact | 38 | 40 |
| hold (the blade starts out) | 92 | 132 |
| cut (second blow, 0.6 of the damage) | 98 | 139 |
| length | 146 | 190 |

`blows` are contact and cut. The test wants break 2 to 2.6 s and kill 2.6 to 3.3 s.

## Events (drawn by `FinisherFx.beat`)
`dash`, `plant`, `contact`, `sink`, `twist`, `haul`, `slam`, `rip`, `stagger`, `fall`. A new name needs an entry in `BEATS` in `src/client/FinisherFx.luau`. No blood.

## Camera
Frames in the attacker's root space (x his right, -z ahead, floor y -3). Low, on the weapon side, one `cut=True` at contact. `FinisherShot.wide` pushes it out for tall bosses; the client mirrors it if a wall is in the way.

## Numbers to hold
- `--check`: lowest body point about -3.5 or above, blade in himself 0.00, no sliding boot reported, left fist off the handle under 1.6.
- Film: the point enters where the body is drawn, both bodies stay locked, the freeze has visible effort (not a still), the boss answers the direction of the force, nothing hides the wound.

## Server
`FinisherService` must time the same entry the client plays:
```
local entry = FinisherMoves.pick(player:GetAttribute("WeaponType") :: string?, data.height, target.Health)
	or FinisherMoves.get(character.race, data.height, data.boss)
```
`pick` also returns a name, so take only the first value.
