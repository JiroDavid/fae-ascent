# Swallowed Bandit, Needle Drone, Silk Grub: timing and integration

M6, M12 and M11 of CREATURES.md. Models, rigs and clips exist. All three are in Data/Mobs.luau and live in the lab's Redroot sample. Nothing has been seen in Studio.

Times in seconds from the start of the clip. Warn is the release mark: nothing can hurt before it. Recovery is the time from the strike to the end of the clip, the players' window. Reach is the weapon tip from the body in studs at the strike. Lunge is how far the clip expects the server to carry the body forward, between the two times given. Answers are the table's, a proposal for the data entry and not enforced by any code.

## Swallowed Bandit

6 studs, `stand` 3. Walk 3 studs a second, run 9. Slow, ignores light hits.

| Attack (clip) | Tell | Length | Warn | Strike | Reach | Lunge | Recovery | Answer |
|---|---|---|---|---|---|---|---|---|
| Drag Swing (`attack_drag`) | fist scrapes at 0.30 | 2.60 | 0.87 | 0.97 | 4.7, rising | 1.4 (0.87 to 0.97) | 1.63 | dodge |
| Slow Cleaver (`attack_cleaver`) | blade up, glint at 0.55, held | 3.00 | 1.30 | 1.42 | 3.2 | 1.6 (1.30 to 1.42) | 1.58 | parry late |
| Burst (`attack_burst`) | arm lifts and shakes, flash at 0.40 | 3.20 | 1.08 | 1.18 | 5.0, around | none | 2.02 | get out |

The cleaver is the held one, so it warns longer than the usual 0.4 to 0.9. Burst also runs over, at 1.08.

## Needle Drone

6.5 studs, `stand` 3.15. Walk 5, run 14. Marches in pairs.

| Attack (clip) | Tell | Length | Warn | Strike | Reach | Lunge | Recovery | Answer |
|---|---|---|---|---|---|---|---|---|
| Lance (`attack_lance`) | arm drawn back, glint at 0.30 | 2.00 | 0.67 | 0.77 | 6.1, ahead | 1.2 (0.67 to 0.77) | 1.23 | parry |
| Hop Stab (`attack_hop`) | wings open and buzz from 0.20 | 2.40 | 0.77 | 1.18 | 5.9, ahead | 7.0 (0.77 to 1.17) | 1.22 | roll |
| Tail Flick (`attack_tail`) | turns side on, tail low | 2.30 | 0.72 | 0.80 | 4.3, -168 to -40 | none | 1.50 | jump |

## Silk Grub

3 studs long, `stand` 1.12. Walk 3, run 7. Groups of three in the lab. Its walk lifts the pairs of legs one after another; standing feet stay put.

| Attack (clip) | Tell | Length | Warn | Strike | Reach | Lunge | Recovery | Answer |
|---|---|---|---|---|---|---|---|---|
| Nip (`attack_nip`) | stays low and coils sideways | 1.45 | 0.40 | 0.50 | 2.5 | 1.4 (0.40 to 0.50) | 0.95 | parry |
| Curl Roll (`attack_curl`) | shuts into a ball and trembles | 2.60 | 0.72 | 0.85 first contact | its own body | 11.0 (0.72 to 1.55) | 1.05 after the roll | dodge |
| Silk Spit (`attack_spit`) | the front third rears off the floor | 2.00 | 0.87 | 0.87 (`spit1`) | a projectile from the mouth | none | 1.13 | step aside |

The roll can hit anywhere along its path from 0.72 to 1.55. The thread of the spit is an effect the game has to draw.

## Other clips, all three

`idle`, `walk`, `run`, `up` (notice), `hit_light_front/back/left/right`, `stagger`, `kneel` (posture broken, 4.0 s, `fall1` mark), `rise`, `pinned` (loop, used for the finisher victim), `launched`, `death` (`fall1` mark). The grub's kneel, pinned and death put it on its back.

## In the game

- Rows in `Data/Mobs.luau`, targets in `Rules/Balance.luau`, loot in `Data/Loot.luau`, the spit's ball colour in `client/MobBody.luau`.
- Home: `lab/server/Redroot.server.luau` marks three grubs, one drone and one bandit on the sample west of the dummies.
- Answers as built: `guard = "break"` on Drag Swing, Hop Stab and Curl Roll, `guard = "ignore"` on Burst, `jump` on Tail Flick, everything else can be guarded. The spit is the ordinary `shot`; it does not slow.
- The server stretches the Hop Stab's leap to the target (9 studs at most); the clip was drawn over 7.

## Art

- Combat meshes: `swallowed_bandit_*` from the bandit FBX, `hive_D_*` (drone) and `hive_G_*` (grub) from the one hive FBX.
- `Data/Creatures.luau` needs `needle_drone` and `silk_grub` rows (same model and maps) once the hive is uploaded, then `tools/creature_studio.luau`.
- The bandit uses `_colorglow` and `_glowmask` for the ember. Hive mobs do not glow.
- Rebuild: `python3 art/mobs/pbr.py swallowed_bandit` then `glow.py swallowed_bandit`; `python3 art/mobs/pbr.py hive` then `python3 art/mobs/hive_split.py`; clips with `python3 art/mobs/clips_<kind>.py`. A rebuild that only repaints leaves the UVs as they are.
