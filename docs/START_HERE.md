# Start here

For any agent working on Fae Ascent. Where this disagrees with an older note, this wins. Run everything from the repo root.

## The body
- **Players and human NPCs are six stiff blocks** (R6 look): torso, head, two arms, two legs, and the weapon on a joint of its
  own. Clips are made by `art/combat/r6/` into `src/shared/Data/Clips6*.luau`; `src/client/Body6.luau` draws them.
- Human NPCs: `art/combat/r6/bandit6.py` writes `Data/MobClips/bandit*.luau`.
- **Monsters and bosses have rigs of their own** (`art/mobs/`, `Data/MobClips`, `docs/combat/ENEMIES.md`, skill `fae-enemy`).
- The 15 joint (R15) clips (`art/combat/races/*.py`, `Data/Clips/`) are **old for players**. The game still converts them where a
  move has no block clip. Never draw a new player or human move that way. Their timing and posing rules still hold.

## Where the block body lives
| What | File |
|---|---|
| Format, eases, marks | `art/combat/clip.py`, `art/combat/r6/clip6.py`, `body6.py` |
| Greatsword, dagger, hammer clips and the tool | `art/combat/r6/moves6.py` (`heavy6`, `skills6`, `hammer6`) |
| The other races and movement | `art/combat/r6/races6/<race>_combo/_skills/_air.py`, `move_*.py` |
| Finishers | `art/combat/r6/finish6.py`, `pair6.py`, `docs/combat/FINISHERS.md` |
| Briefs | `docs/combat/BLOCK_BODY.md`, `BLOCK_AIR.md`, `BLOCK_MOVE.md`, `BLOCK_FX.md` |

## Reading the repo
- **Never read or grep `src/shared/Data/Clips*`** (nor `FinisherClips`, `MobClips`): megabytes of numbers. They are generated,
  never edited by hand.
- Skills with the detail: `fae-animation`, `fae-enemy`, `fae-assets`, `fae-lab-test`, `fae-ui` in `.claude/skills/`.
- Other agents work in the same tree. Re-read a shared file right before a small edit, never rewrite or restore one.

## Commands
```
export PATH=$PATH:~/.rokit/bin; lune run tests/run.luau          # 0 failed
python3 art/combat/r6/moves6.py --check --gate                   # exit 1 past the limits; add --race <r> --part <p>
python3 art/combat/r6/gate6.py --all                             # every block clip file
/mnt/e/tools/fae-py/bin/python3 art/combat/r6/moves6.py --sheet m1_1 --views game,side --out x.jpg
tools/pair.sh art/refs/cuts/<name>.mp4 <contact> ours.mp4 <contact> pair.jpg
tools/sheet.sh ours.mp4 sheet.jpg <start> <seconds>
tools/beat.sh ours.mp4 <start> <seconds>                         # holds and the strike, still camera only
```
Python with numpy and Pillow is `/mnt/e/tools/fae-py/bin/python3` (sheets need it). Never a path under `/tmp`.

## Evidence
- Before a move: find its reference in `art/refs/cuts/INDEX.tsv`, read its rhythm with `beat.sh`, write down wind up, strike and
  hold frames. `tools/cuts.sh` makes the cuts again if they are missing.
- At most 12 tiles, one event per sheet, cropped to the fighter (`CROP`), and a second sheet on the hands for weapon work.
- Lab films with workspace `LabClean` on. 30 fps only from 4 frames before contact to 8 after.
- No move is finished without its pair sheet against a reference.

## Ownership and done
- Roblox Studio and the live Blender have one owner at a time: use them only when your task says so. The python tools start a
  hidden Blender or none.
- Done means: tests and gate pass, filmed from the game camera, and judged by somebody who did not build it
  (`docs/combat/CRITIC.md`, also for the 8 to 12 done lines agreed before a big piece). What was not seen is "not verified".
