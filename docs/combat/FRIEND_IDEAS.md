# Ideas from the friend's kit (luimi, 2026-12-22)

Ideas only. We write our own code, poses and effects. Source: `FaeAscent_luimi_20261222_1`, read as text, never run.
How it looks and feels in play is therefore not judged here, only what the code does.

Target per race: weapon combo + 4 skills + ultimate. Cooldown, mana and stamina only. **No ultimate meter.**

## What this package is
- Mostly not combat: flight, gathering, crafting, slimes, 96 weapon models, menus, a 160-node skill board.
- It ships **no animation clips**. Every move is a code pose. `Attacks.luau`, `StatusService.luau`, `SkillForms.luau` and
  `SkillFx.luau` are not in the zip, so notes on those come from the copies already in our `src/`.
- New for combat since the 2026-12-19 kit: `MoveCast` (others see your swings), server stamina, weapon sheathing, monster
  levels, slime leaps, falling slam, rate limits on `UseMove`, `Block` and `CollectOrb`. The `Charge` attack is gone.

## The main lesson
His 90 skills have good names and effects but almost no animation of their own. Except for three Cindren skills
(Ember Cleave, Flarebrand, Cinderfall), each skill is one to five **combo swings replayed at 1.2x** with one of 13 shared
effect shapes on top (`Attacks.fill`, `parts`). Battle Hymn is the first lute swing. Bubble Shell is staff swing 3.
So skills look like the combo, and races share shapes. Ours: every skill gets its own clip, silhouette and effect.

## Ideas per race
Numbers are his, as starting points only. "Ours" is a proposal for the pose and feel, not something in the kit.

| Race | Take these 4 | Ultimate | Ours: how it should feel |
|---|---|---|---|
| Cindren, greatsword | Ember Cleave (wide burning sweep); Furnace Road (eruptions run ahead, foes take 20% more damage for 6 s); Phoenix Breath (heal that burns others); Cinderfall (leaping slam) | Falling Sun: meteor, burning crater, self damage buff | Heavy. Long wind-up, blade drags sparks, big hit stop, slow recovery |
| Umbral, daggers | Blackglass Rush (dash through, wound opens late); Knife Fan (bleeds stack to 3); Smoke Veil (allies safer, foes weaker inside); Mirror of Night (2 clones) | Thousand Shadows: dark sky, needles, clones | Snappy. 2 to 3 frame strikes, low stance, vanish and reappear |
| Zephyrin, rapier | Skylark Thrust (long lunge); Hundred Petals (thrust flurry); Gathering Gale (pulls foes into a knot); Cyclone (tornado that rolls forward) | Heaven's Edge: storm that drags foes into its eye | Elegant. Fencing lines, one held pose at the end, light feet |
| Felyn, claws | Pounce (gap closer); Open Wounds (4 rakes, 2 bleeds); Hunter's Mark (marked foes take more from everyone); Spirit Companion | Wild Hunt: spirit pack runs down a lane | Feral. On all fours, twisting body, uneven rhythm |
| Undra, staff | Healing Rain (field); Bubble Shell (team shield); Undertow (pull and slow); Tidal Wave (push) | Moonlit Deluge: stun, team heal and shield | Flowing. Staff never stops, circles lead into the cast |
| Noxling, scythe | Widow's Crescent (poison stacks to 3); Gravepull (hands drag foes in); Withering Hex (weaken, slow, expose); Soul Sip (drain) | Black Eclipse: falling moon, blight stays | Slow menace, then a sudden reap. Scythe weight leads the body |
| Melodin, lute | Battle Hymn (team damage); Allegro (team speed); Lullaby (sleep); Arrow of Song (long note shot) | Grand Finale: note rain plus team buffs | Dance on a beat. Strum is the hit frame. Pink, cream and gold |
| Terran, sword and shield | Shield Bash (rush and stun); Mountain's Oath (team shield); Earthquake (ground keeps shaking); Raise the Ramparts (stone walls) | Fall of the Mountain: stun, quake, big shield | Grounded. Feet plant first, hips drive, dust on every step |
| Forgekin, hammer | Anvil Drop (leap); Spark Turret; Magnet Core (pull); Iron Plating (shield) | Worldsplitter: giant hammer, then turrets | Weighty with gadgets. Hammer bounces on impact, one-hand lever pulls |

Notes on the picks:
- Ramparts are only an effect and a push in his kit. Real walls that block for a few seconds would be more fun, but
  must never trap players.
- Lullaby is a plain 2.5 s stun in his kit. Sleep that breaks on damage would be a real difference.
- Magnet Core, Gravepull, Undertow, Hungry Shadow and Gathering Gale are the same pull with different colours. Give each its
  own twist (for example: magnet then slam, hands that root, a wave that pulls then throws) or keep fewer.
- Pets for Felyn overlap the planned Beastlord master class. Jiro decides.
- Skip: Patch Kit, Good Soil, Twirl, Feast, Bone Debt. They are filler heals and swings.

## Mechanics worth building ourselves
1. **One hit clock per move.** Swing, damage, waves and field ticks come from one list of times that server and client both
   read (`Combat.hitTimes`). Our clips should have markers checked against the same table.
2. **Input buffer.** A skill pressed mid-swing waits for the cancel point instead of being lost. Every move has a cancel
   point (`open`) earlier than its end.
3. **Combo order by body side.** Each swing starts where the last one ended (`ComboTimings.ORDER`). Good rule for our clips.
4. **Falling slam.** The blow waits in the air until the body reaches the ground, however long the fall.
5. **Fair lag allowance.** Requests may come 0.1 s early, but the next cooldown counts from when the move was due, so the
   allowance never adds up (`Combat.begin`).
6. **Statuses with caps.** Damage, haste, armour, speed, weaken, expose, slow, plus shields. Small set, easy to read.
7. **Perfect block.** 0.3 s window, front only, 0.8 s rest between tries so mashing fails. Good for Terran.
8. **Accepted moves only.** Others see a move only after the server accepts it, and only within 260 studs (`MoveCast`).
9. **Stamina.** One server pool; dash costs more in combat areas (40 against 25). His skills and swings cost no stamina.
   Ours should: heavy moves and dashes use stamina, magic uses mana.
10. **Balance yardstick.** A test scores every loadout per race (`Balance.luau`). Useful as an alarm, not as proof. Rare
    races still get no edge, which goes against our notes.
11. **Enemy tells.** Slimes squash before they leap and a red disc marks the landing spot.
12. **Numbers and orbs.** Fast hits merge into one counting number, 40 live at most, crits bigger. Setting: all, crits, off.

## Effect ideas
- Mesh pieces instead of particle clouds: crescent, claw rake, cracks, tornado, wave, thorns, gears, notes, rune circle. The
  kit has 24. Make our own; do not reuse his files.
- Ground mark that shows the true hit area, then fades.
- Falling body for meteors: dark rock with glowing cracks, cracks cool after landing. Better than a ball of light.
- After-images on dashes, a flicker before a shield ends, heavier weapons freeze longer on hit.
- Keep glow tight and off-white cores small (Jiro's rule). Colour from the race, shape from the skill.

## Traps: bugs in his code
1. **Weak buffs extend strong ones.** `Status.merge` keeps the strongest amount and the latest end time. Falling Sun's 25%
   damage can be held for ever by recasting Blazing Blade's 15%. Track each source by itself.
2. **A pull cancels a stun.** `MobService.shove` overwrites the old entry, so a later pull with no stun sets stun to 0.
3. **Bosses can be stunned and dragged.** `shove` has no boss check, and nothing reduces repeated stuns. Groups could lock a
   boss. Use a stagger bar or falling stun time, and boss immunity to pulls.
4. **Your own fields freeze your swing.** Every direct hit by you triggers hit stop on your current move, including rain,
   tornado and turret ticks (`Combat.client`, `HitFx` handler). Tie hit stop to the swing that landed.
5. **Hit stop drifts from the server.** The client pauses, the server clock does not, so later hits of a multi-hit move land
   before they are seen.
6. **Lunges can drain stamina.** The server skips its speed check while `Attacking` is set, but only the client sets it, and
   that never reaches the server.
7. **Fast ticks can starve a burn.** Each hit restarts a burn whose first tick is 1 s away; fire ground also ticks every 1 s.
8. **Dash has no dodge window.** The damage path never looks at the dash. Decide our own invincible frames, timed by server.
9. **Skill choice on D-pad up** still clashes with Talk, and block still sits on right mouse.

## Traps: exploits
1. **Position is trusted.** Hits, heals and fields start from the client-moved root. The speed check reads velocity, so a
   teleport is not caught. Skill dashes move the client by CFrame with no server check of the distance.
2. **No line of sight.** Hits and bolts go through walls and floors. Add a ray from chest to target.
3. **Combo order is not checked.** Any swing of the held weapon is accepted, so a cheat can send only finishers and keep the
   finisher bonus. Air slams are accepted on the ground. Keep the combo step and air state on the server.
4. **Free race pick and free respec** still work in live servers. Fine for a lab, not for release.
5. **Pick-ups reach 90 studs** (`Orbs.REACH`). Generous; fine only because the orbs are personal.

## Traps: performance
1. `HitFx:FireAllClients` on every hit, burn tick and heal. Send to players nearby and batch per frame.
2. Every hit, field tick and summon strike scans every mob and dummy. Use `workspace:GetPartBoundsInRadius` or a grid.
3. Summons are moved with `PivotTo` on the server every frame, and clones copy the whole character. Send the target and let
   clients move them.
4. A `Highlight` per summon, per stun, per curse and per damage flash. Few show at once. Keep them for one marked target.
5. Effects create and tween new neon parts per cast: one vortex wave is 36 parts plus particles. Pool them, and scale down
   for other players and phones.
6. Other players are posed by code every frame within 140 studs. Uploaded clips on the Animator replicate by themselves and
   cost us less code.

## Do not take
- The ultimate meter. It is in the server loop, HUD, tooltips, skill board and balance test. Ours is a skill with a long
  cooldown and a high mana cost. His ultimate damage was tuned for the meter, so set ours fresh.
- The 160-node board: the same template for all nine races, the whole board fits in the points you earn, so no real build choice.
- Skills starting at 65% power and ultimates at 55%. New skills should feel good on day one.
- Locking every race skill to the signature weapon. Our notes allow other weapons in the group.
- His meshes, poses and sounds. Some sound ids are Creator Store picks nobody has checked for us.
