# The Dust Heir: timing and integration

Boss 15 of CREATURES.md. Model: `art/mobs/dust_heir.py`. Motion: `art/mobs/clips_dust_heir.py`. Not yet in Mobs.luau or Bosses, never seen in Studio.

A duellist: very still, a tilt of the head, then gone. The speed comes from the stillness before and the held pose after. Do not speed his clips up.

## Attacks

Times in seconds from the start of the clip. Warn is the release mark: nothing can hurt before it. Recovery is the time from the last strike to the end of the clip, the players' window. Reach is the needle tip from his body in studs at the strike. Arc is the angle the needle passes through (0 is straight ahead). Parry, block, dodge and jump are the intended answers, a proposal for the data entry and not yet enforced by any code.

| Attack (clip) | Tell | Length | Warn | Strikes | Reach | Arc | Recovery | Parry | Block | Dodge | Jump |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Needle Pair (`attack_needle`) | arms cross, glint at 0.30 | 2.20 | 0.62 | 0.70, 1.12 | 10.5, 9.8 | narrow, ahead | 1.08 | both | yes | yes | no |
| Needle Pair, held (`attack_needle_late`) | same, but he waits | 2.60 | 1.12 | 1.20, 1.50 | 10.5, 9.8 | narrow, ahead | 1.10 | both | yes | yes | no |
| Blink (`attack_blink`) | wing eyes flash at 0.27, chime; gone 0.75 | 2.50 | 0.75 | 1.43 | 10.6 | -48 to 119 | 1.07 | yes, after turning | yes, facing him | yes | no |
| Wing Cut (`attack_wingcut`) | one wing lifts | 2.35 | 0.77 | 0.87 | 8.9 | full circle, shin height | 1.48 | no | no | tight | yes |
| Feint (`attack_feint`) | starts as Wing Cut, the wing drops, head tips | 2.40 | 1.22 | 1.30 | 9.8 | narrow, ahead | 1.10 | yes | yes | yes | no |
| Pounce (`attack_pounce`) | crouch, orange flash at 0.37 | 2.90 | 0.87 | 1.50 | 10.1 | ahead | 1.40 | no | no | roll late | no |
| Dust Veil (`attack_veil`) | folds wings, shakes, hiss at 0.42 | 2.80 | 0.90 | 0.98 | 7.1 (dust ring can be wider) | ring | 1.82 | no | no | get out | no |
| Challenge (`attack_challenge`) | points at one player, 0.30 to 1.10 | 4.60 | 1.12 | 1.20, 1.57, 2.23, 2.58, 3.32 | 8.7 to 10.4 | third blow turns right round | 1.28 | each one | yes | hard | no |

The gaps in Challenge are 0.37, 0.66, 0.35 and 0.74 on purpose.

## Travel (the server moves the body, the clips stay on the spot)

Exact values are also in the clip data (`art/mobs/work/dust_heir_clips.json`).

| Clip | From to, studs |
|---|---|
| attack_needle | 0.62 to 0.70: 1.6; 1.03 to 1.12: 1.1 |
| attack_needle_late | 1.12 to 1.20: 1.6; 1.42 to 1.50: 1.1 |
| attack_blink | 0.75 to 0.78: 14 (a teleport behind the marked player, facing their back); 1.35 to 1.43: 1.2 |
| attack_pounce | 0.87 to 1.45: 12 (only to the target) |
| attack_challenge | five steps before the strikes: 1.8, 1.2, 1.3, 0.9, 2.0 |
| attack_feint | 1.22 to 1.30: 2.6 |

## The rest

| Clip | Seconds | Note |
|---|---|---|
| idle | 4.0 | loop: weight shift, breath opens the wings, head searches, one deep tilt, a needle flick |
| walk, walk_back | 1.2 | 4.5 and 3.5 studs/s |
| walk_left, walk_right | 0.9 | 4 studs/s; MobClip only asks for these for duel kinds |
| run | 0.6 | 24 studs/s |
| up | 1.9 | notices: the head first |
| hit_light_front, back, left, right | 0.35 | jolt on frame 5, wings burst open, one counter swing |
| stagger | 0.8 | |
| kneel | 4.5 | posture broken, fall1 at 0.33, held and breathing |
| rise | 1.0 | |
| pinned | 1.0 | finisher victim, loop |
| roar2 | 3.4 | 45%: tears the wings off, tear1 at 1.72, hide the wing parts from there |
| idle2, walk2 | 2.2, 0.72 | phase 2, low on foot, walk2 is 9 studs/s |
| guard, walk_back_guard | 2.6, 1.1 | last 15%: upright, arms out, backing towards the Matron at 3.5 studs/s |
| death, death_full | 1.1, 5.0 | |

## Needed before it plays

1. A `Mobs.luau` row (`stand` 5.45, scale 1.0), a boss entry, and a `MobClipIndex` line for `dust_heir` and `dust_heir_2`.
2. `idle2`, `walk2` and `walk_back_guard` are not names `MobClip.names` asks for. The phase and last-15% code must request them.
3. Wing parts hidden from `tear1` and for all of phase 2.
4. The blink is a server teleport at `vanish1`; hide him until `appear1` if the jump shows.
5. Wing eyes: SurfaceAppearance with `dust_heir_glowmask.png` and `dust_heir_colorglow.png`, EmissiveStrength 0 at rest, raised from `flash1` to the vanish.
6. Phase 2 has no chain attacks of its own. Chain the existing ones with shorter pauses, leave out Wing Cut and Dust Veil (both use the wings), or make new clips.
