# Creatures: style bible and roster

17 bosses and 12 mobs for Jiro to rate and pick from. Story order comes later. Nothing is built yet. Names are working names.
The Thorn Golem stays and is not counted. Skullmanjack is left alone. Rigs and clips follow [ENEMIES.md](ENEMIES.md).
Silhouettes to scale: `art/out/review/creatures/silhouettes.png`.

## 1. Style bible

**Shape language**
- One big shape, one signature feature, then quiet. If you cannot say the creature in one sentence, cut.
- Every part has a job: it attacks, it protects, it shows the faction, or it shows what happened to them. No other parts.
- Fae and knights: long tapers, clear waist, broad shoulder or broad hem, never both. Beasts: one heavy mass, one thin one. Spirits: a gap where a body should be. Infected: the old shape stays readable, the growth takes one side only.
- Asymmetry marks the attacking side.
- Serious, not cute, not gory. No big eyes, no grins, no skull piles.

**Surface**
- **Smooth planes with hard edges, weighted normals and a baked normal map.** Smooth shade, split edges above the piece's angle (35 to 40 degrees on armour, wood and stone, 55 to 70 on organic mass), weight the normals by face area and angle. No subdivision in the game mesh.
- Why this replaced "flat shading everywhere": both were built on the pilot's head and shoulder and compared close up and at 60 studs, day and night (`art/out/review/creatures/antler_king_shading.png`). Flat facets of 0.6 studs looked like crumpled foil and a toy: antler tines, muzzle and eye lost their shape and the planes made a patchwork. Flat shading on the same triangles as the smooth version still showed patchy triangles and pointed glints close up, and the fur read as noise. Smooth with a normal map read as fur, horn and bone.
- The shape still comes from planned planes and edges, not from the map. No edge under 0.15, no long slivers.
- One segment chamfer (0.06 to 0.1 studs) on armour, stone, blade and wood edges. It catches the light.
- No noise displacement. Plates, ridges and bark come from hand written profiles.
- Nothing floats or is pasted on (except where a spirit floats on purpose). A strap, socket or root explains every join.

**Modelling in Blender Python**
- Default: loft cross sections of 6, 8 or 10 points along a path. Clean and predictable.
- Organic masses only (shoulders, growth): skin or metaballs, voxel remesh, one smoothing pass, then QuadriFlow or decimate. Reject lumpy results.
- Curves with taper for horns, roots, straps. Cloth is 3 to 6 broad strips, 0.08 thick, with cut ends.
- Fur is 5 to 9 large clumps inside the same mesh, never hair cards or dust.

**Joints** (rigid parts, moved by script)
- Overlap neighbours by 20 percent of limb width. Limb ends are rounded and sit inside a sleeve.
- Cover with armour lames, skirts, collars, ruffs, wraps or shell lips.
- Cloth that swings gets its own chain (`Cloak1` to `Cloak3`, `Scarf1` to `Scarf4`).
- Test every joint at 90 degrees. No hole may show.

**Kitbashing**
- Creatures are assembled from one shared kit (section 1b) plus their own body and signature.
- The kit is ours, built once to this bible. Do not mix in outside meshes with another style.

**PBR textures**
- Four maps per set: colour, normal (OpenGL tangent space), roughness, metalness. 1024 px, the Roblox maximum.
- Applied with SurfaceAppearance. It cannot be set by script in play, so put it on the template meshes in Studio; clones keep it.
- **Bosses:** own sets. One for a duellist or mid boss, two for Sootwing, three for Hullback.
- **Mobs:** one or two sets per family, never one per kind. The upload rate limit in ENEMIES.md still counts. This replaces its "no SurfaceAppearance on enemies" line.
- Colour: flat local colour, ambient occlusion, a light top to bottom gradient. Less painted edge light than before, roughness does that now. No baked highlights.
- Normal: the rounded form of the high poly, plus locks of fur, grain, stitching, scales, hammer marks and runes. It never fakes a shape the outline needs.
- At most 4 main surface kinds per creature.
- No photo textures. Every surface comes from the recipes below, so all creatures match.

| Surface | Roughness | Metal |
|---|---|---|
| Iron | 0.45 | 1 |
| Gold trim | 0.35 | 1 |
| Cloth | 0.90 | 0 |
| Leather | 0.65 | 0 |
| Skin | 0.60 | 0 |
| Fur, feather | 0.85 | 0 |
| Horn, bone, tooth | 0.50 | 0 |
| Chitin, shell | 0.40 | 0 |
| Stone, plate slab | 0.85 | 0 |
| Wood, root | 0.75 | 0 |
| Flesh, growth | 0.55 | 0 |

**Wetness mask** (flesh, slime, sea creatures)
- Paint a mask by position: folds, undersides, mouth, waterline. Never the whole body.
- Roughness goes from the surface value down to 0.15 to 0.25 inside the mask; colour darkens about 10 percent.
- Used on: Red Cradle, Redroot Boar, Swallowed Bandit, Vaelith's arm, Hullback underside, Shell Scuttler, Greywade legs, Drowned Toll, Pilgrim hem (and the slime, if it stays).

**Glow:** an emissive mask only on ember seams, the furnace and lanterns. Small, no spill. Check it at night.

**Code note:** SurfaceAppearance overrides `TextureID` and part colour. Recolour with its `Color` tint; a part that must change surface is swapped for another template.

**Colour**
- 60 percent dark or mid body, 30 percent second colour, 10 percent accent. The accent sits on the signature and weapon.

| Place | Body | Second | Accent | Source |
|---|---|---|---|---|
| Aster and harbour | stone 220,210,191 | navy 44,74,134 | gold 185,138,62 | city set |
| Forge | iron 58,54,52 | orange 222,138,69 | ember 255,112,36, small | city set, Cindren glow |
| Elderwood | timber 82,58,40 | moss 94,127,114 | gold 185,138,62 | city set |
| Moonmere | navy 44,74,134 | teal 42,125,133 | pale 236,228,212 | city set |
| Redroot | wine 140,47,58 | bone 236,228,212 | raw red 178,52,48 | one red family, no purple, no neon |
| Tower | iron 58,54,52 | dark stone 195,183,161 | teal 52,151,159 | city set |

**Size** (player 5 studs): mobs 3 to 7, duellists 6 to 9.5, great beasts 8 to 17, party boss over 20.

**Triangles** (Roblox limit is 20,000 per MeshPart)

| | Whole creature | Head | Torso | Limb segment | Weapon |
|---|---|---|---|---|---|
| Mob | 3k to 6k | 900 | 1.2k | 300 | 500 |
| Duellist | 10k to 15k | 2.5k | 3k | 800 | 1.5k |
| Great beast | 14k to 24k | 4k | 5k | 1.2k | - |
| Party boss | 30k to 40k | 4k | 8k | 2k | - |

**Reading at 60 studs** (1080p: a player is about 64 px tall)
- Signature at least 2 studs across. Nothing under 0.3 studs matters as geometry.
- Weapon and attacking limb contrast with the body in value, not only in hue.
- Gaps between arm, body and weapon in the ready pose.
- Gate before texture: render solid black at that size. Gate after: render in grey.

**Answers** (same cue, same answer, on every creature)

| Answer | Warning | Mark on the ground | Meaning |
|---|---|---|---|
| Parry | white glint, ring of steel | a thin line, hardly any fill | block on the beat. Assumes every race gets a parry; today only sword and shield has one |
| Dodge | orange flash, low drum | a filled area with a soft edge | cannot be blocked, roll or step |
| Jump | rumble | no fill: a low bright band runs out to the edge | jump or be hit |
| Out | the body shows the area, deep tone | a filled area with a double edge | leave the marked ground |

### 1b. Shared kit

Built once (`art/mobs/parts_kit.py`, planned), each piece a function with length, curve and thickness settings.

| Piece | Used on |
|---|---|
| Curved horn | Kaelen, Odran, Sootwing, Redroot Boar (hook tusk), Antler King (tines) |
| Tusk, tooth | Boars, Slagback jaw, Sootwing jaw |
| Claw, talon | Sootwing, Greywade, Ridge Wolf, Drowned Toll fingertips |
| Stone plate slab (3 sizes) | Slagback, Slag Newt, Cold Sentry skirt, Toll cuffs |
| Armour lame and rivet strip | Odran, Kaelen, Hesta, Vaelith, Cold Sentry, Road Cutter |
| Pauldron, greave, gauntlet (race variants) | the five duellists, road bandits |
| Strap and buckle | duellists, bandits, Sootwing anvil harness, Hullback harness wreckage |
| Torn cloth strip | Vaelith cloak, Nyra tails, Kaelen scarf, Toll rags, Pilgrim robe, Hullback sail |
| Cord and rope | Toll, Cradle sac, Pilgrim hat, Hullback rigging, Nyra ribbons |
| Twisted root | Vaelith arm, Red Cradle, Redroot Boar, Swallowed Bandit |
| Wet growth fold and sac | the same four |
| Rib and vertebra | Red Cradle, Slagback underside, Antler King chest |
| Fur or feather clump | Antler King, Wolf, Boar ridge, Greywade, Sootwing neck |
| Shell segment | Hullback, Shell Scuttler |
| Plank and iron band | Odran door, Hullback wreck, Cold Sentry barrel |

**Rules so it does not become a mess**
- At most 6 kinds of kit piece plus its own body and signature on one creature.
- Change the arrangement, size and curve between creatures. Scale 0.5 to 2 times, stretch no more than 1.5.
- Every piece sits in a socket, collar, strap or growth root. No piece is just stuck on.
- Signatures (bell, door, antlers, ship, chimneys, great claw) are unique models.
- The silhouette test decides. A piece that does not help the outline or an attack is removed.

**Texture sets**

| Set | Creatures |
|---|---|
| Wild A (fur, hide) | Bristle Boar, Ridge Wolf, Redroot Boar body |
| Wild B (red growth, wet) | Redroot Boar growth, reused on the Swallowed Bandit arm |
| Road | Road Cutter, Road Bowman, Swallowed Bandit body |
| Forge | Slag Newt, Cold Sentry |
| Moonmere | Drowned Pilgrim, Shell Scuttler |
| Bosses | 15 sets in all, kit pieces rebaked into each boss's own atlas |

Mob sets give shared kit pieces fixed places in the atlas. About 20 sets (80 maps) in total: upload wave by wave.

## 2. Bosses

Drops: the first kill gives the boss's Essence (a smith puts one visible change on your race weapon, upgrades never fail). The named piece drops 1 in 6, certain by the 10th kill. Numbers are starting values.
The vault note "Design World and Progression 2026-12-30" has other drop odds, whichever Jiro approves there wins.
"H rig" is the R15 joint set plus grips. "Q rig" is the quadruped set in ENEMIES.md. More players add health, not damage.

| # | Boss | Place | Kind | Height | Fight | Difficulty |
|---|---|---|---|---|---|---|
| 1 | Vaelith | Elderwood | duellist | 7.5 | solo or party | 7 |
| 2 | Hesta Koll | Forge | duellist | 6 | solo or party | 3 |
| 3 | Odran Doorward | Tower Gate | knight | 9.5 | solo or party | 5 |
| 4 | Nyra | Moonmere | duellist | 6.5 | solo best | 6 |
| 5 | Kaelen Ashbrand | Tower stair | duellist | 8.5 | solo best | 9 |
| 6 | The Antler King | Elderwood | great beast | 17 | solo or party | 5 |
| 7 | Old Greywade | Moonmere | great beast | 15 | solo or party | 5 |
| 8 | Sootwing | Forge | great beast | 15 | party best | 6 |
| 9 | Slagback | Forge | great beast | 8 | solo or party | 3 |
| 10 | The Drowned Toll | Moonmere | spirit | 11 | solo or party | 4 |
| 11 | The Red Cradle | Redroot | infected | 13 | party best | 6 |
| 12 | Hullback | Aster harbour | party boss | 23 | party of 4 or more | 8 |
| 13 | Aurel, the Tide Steward | Moonmere | silent knight | 10 | solo best | 9 |
| 14 | The Silk Matron | Hushcomb Isle | hive queen | 20 | party raid | 6 |
| 15 | The Dust Heir | Hushcomb Isle | hive ruler | 12 | party raid | 9 |
| 16 | The Assayer | Forge | rule hall | 16 | solo or party | 5 |
| 17 | Sefa Longsight | Elderwood | ranged hunter | 7.5 | solo or party | 4 |

Jiro, 2026-12-30: 2 to 3 tries for most, practised MMO players may beat early ones at once, harder with progress. So difficulty 3 is 1 to 2 tries, 5 about 2, 7 (Vaelith) about 2 to 3, 9 about 5 and up.

### 1. Vaelith, the Fallen Warden
- **Story:** Elderwood's best sword drove a blade into the red heart, and it grew up the blade into the arm.
- **Silhouette:** a tall thin elf, cloak trailing to one side, one swollen root arm and a long slim sword on the other.
- **Signature:** the root arm, bandaged in phase 1.
- **Build:** 7.5 studs. Legs 3.8, torso 2.2, head 1.1. Shoulders 1.9, waist 0.8. Root arm 1.0 to 1.5 thick, fist reaching the knee. Sword 5.5, blade 0.3 wide. H rig, `Cloak1-3`. Parts: half mask, long ears, hair tail, leaf pauldron, fitted cuirass, split tabard, greaves, torn cloak (3 strips), bandage wraps as a separate mesh, root arm in 3 segments.
- **Colours:** moss 94,127,114; gold 185,138,62; wine 140,47,58.
- **Weapon:** one long elven sword. **Moves:** walks, faces you, side steps, then very fast.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Three Leaves | two quick cuts, sword stays high | late third cut | parry all, wait for the third |
| Draw Cut | sheathes, one foot forward | line across the court | parry or roll through |
| Falling Branch | leap, both hands overhead | slam | roll late, long opening |
| Eye Thrust | hilt drawn to the eye, orange flash | long stab | step sideways |
| Still Guard | stands in guard | throws back a light hit | wait, or heavy hit |
| Root Lines | sword into the ground | three cracks run out | stand between them |

- **Phase 2 (55%):** the bandage tears, the arm drags Vaelith up. Cuts gain a whip from below (dodge), a stretched sweep over half the court (jump) and an open hand grab (dodge).
- **Drop:** Essence of the Warden (root vein blade, a late third hit on your combo). Piece: Warden's Half Mask (perfect block window +0.03 s).

### 2. Hesta Koll, the Last Bellows
- **Story:** a Forgekin smith who will not let her furnace go out, though the mine under it closed years ago.
- **Silhouette:** short and square, two flared chimneys rising from her back, a hammer as long as she is tall.
- **Signature:** the furnace pack. Its glow and smoke time her attacks.
- **Build:** 6 studs, 7.5 to chimney tips. Legs 1.6, torso 3, head 1.6. Shoulders 3.4, waist 2.3. Fists 1.1. Hammer 5.5, head 2.6 x 1.6 x 1.6. H rig. Parts: goggles, two braids, leather apron split front and back, plate shoulders, big gauntlets, boot blocks, riveted furnace with grate door and two chimneys.
- **Colours:** iron 58,54,52; timber 122,90,60; orange 222,138,69.
- **Weapon:** long war hammer. **Moves:** short heavy steps, spins on the hammer's weight, a bellows burst for a sudden dash.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Anvil Drop | hammer straight up, held | overhead | roll late |
| Two Beats | glint, taps twice | two side swings | parry both |
| Bellows Rush | pack roars, chimneys glow | shoulder charge | dodge sideways |
| Ring the Floor | hammer head dragged, sparks | shock ring | jump |
| Coal Toss | opens grate, scoops | arc of coals | step between |
| Vent | bends over, pack shakes | heat burst around her | out, then hit the open grate |

- **Phase 2 (50%):** the hammer head glows, two hits leave a small fire patch. She overheats after three attacks in a row: a long opening.
- **Drop:** Bellows Essence (charged heavy attack fills faster). Piece: Koll's Apron (less fire damage).

### 3. Odran Doorward
- **Story:** the gate fell while he held it, so he pulled the door off its hinges and still guards whatever is behind him.
- **Silhouette:** a horned knight half hidden behind an arched door taller than any player.
- **Signature:** the door shield with its iron hinge straps.
- **Build:** 9.5 studs with horns. Legs 3.8, torso 3.2, helm 2. Shoulders 3.6. Door 4 x 8 x 0.6. Sword 4, broad. H rig, `ShieldGrip`, door splits into `DoorTop` and `DoorBottom`. Parts: great helm with two horns, riveted lames, round pauldrons, faulds, heavy greaves, planked door with hinges and ring handle.
- **Colours:** dark stone 195,183,161; timber dark 82,58,40; gold 185,138,62.
- **Weapon:** door and short broadsword. **Moves:** slow advance, always turns the door to you, short sudden shoves.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Knock | door drawn back | shove | roll to his sword side |
| Slam Shut | door raised overhead | flat slam | out |
| Over the Top | sword rests on the door edge, glint | downward stab | parry |
| Gatecrash | plants feet, drum | long charge | dodge, he hits walls and is open |
| Ring Sweep | takes the ring handle | spins the door full circle | jump |
| Three Bolts | pommel strikes the door thrice | three thrusts, uneven | parry on the sword, not the knock |

- **Phase 2 (45%):** the door breaks in two. He fights with the lower half as a small shield, twice as fast.
- **Drop:** Doorward Essence (block takes more, your weapon gains a hand guard). Piece: Horned Helm of the Gate.

### 4. Nyra, the Ninth Knife
- **Story:** a player killer for hire who wears one black ribbon for each name, and keeps a blank one for you.
- **Silhouette:** a low hooded crouch, two long cloth tails streaming behind, curved knives held backwards.
- **Signature:** the two tails. They point where she is about to go.
- **Build:** 6.5 studs, 4.8 crouched. Long legs 3.2, narrow torso, pointed hood, tails 5.5 each in 3 joints. Knives 2.2, curved. H rig, `LeftGrip`, `TailL1-3`, `TailR1-3`. Parts: hood, mask, chest harness, wrapped forearms, split coat, soft boots, two knives.
- **Colours:** charcoal 58,54,52; navy 44,74,134; pale 236,228,212.
- **Weapon:** paired reverse knives. **Moves:** circles low, hops to posts and rails, never stands still.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Ninefold | knives cross, glint | five quick cuts | parry the rhythm |
| Heel Hook | drops lower | sweeping kick | jump |
| From Above | springs to a post, tails hang | dive | roll late |
| Thread Throw | arm back, orange flash | thrown knife, then pull back | dodge twice |
| Feint | starts Ninefold, tails flick the other way | cut from behind | watch the tails, parry |
| Lights Out | snuffs a lantern | dash from dark | listen for the step, parry |

- **Phase 2 (50%):** she cuts the lanterns. Fight in moonlight, her blank ribbon glows pale before each dash.
- **Drop:** Ninth Knife Essence (one more cut at the end of a perfect dodge). Piece: Black Ribbon Hood (quieter approach).

### 5. Kaelen Ashbrand
- **Story:** the Cindren who climbed highest, came back alone and will let nobody past who cannot beat him.
- **Silhouette:** a lean figure with a huge straight blade across both shoulders, horns up and a scarf streaming.
- **Signature:** the yoke stance with the greatsword.
- **Build:** 8.5 studs. Legs 3.8, torso 2.3, head 1.2 with horns 1.5. Waist 1.1. Blade 9 x 1.0 x 0.25, long grip. Scarf 5. H rig, `Scarf1-4`. Parts: swept hair, two curved horns, layered lamellar on one shoulder, bare other arm, split war skirt, shin guards, scarf, sword with nicked edge.
- **Colours:** iron 58,54,52; wine 140,47,58; ember 255,112,36 on the blade edge.
- **Weapon:** greatsword. **Moves:** walks with the blade on his shoulders, then covers ground in one step.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Shrug | shoulders dip, glint | blade rolls off into a cut | parry |
| Long Arc | blade trails behind | wide sweep | jump |
| Held Ember | blade overhead, he waits | drop at a random beat | roll on the swing, not the raise |
| Pommel | short jab, drum | stun | step back |
| Ash Line | scrapes blade on stone | line of fire | dodge sideways |
| Four Winters | kneels, hand on flat | four cuts, last delayed | four parries break his posture |

- **Phase 2 (60%):** one hand, faster, mixes all six into chains. **Phase 3 (25%):** blade burns, every cut leaves ash that lingers.
- **Drop:** Ashbrand Essence (weapon trail and a finisher of its own). Piece: Kaelen's Scarf, proof you beat him.

### 6. The Antler King
- **Story:** the oldest stag in Elderwood comes at dusk for those who hunt nothing.
- **Silhouette:** a huge old stag, humped and heavy at the neck, head carried low, one antler broken short and the other vast. A ragged mane to the knees.
- **Signature:** the antlers, and what knights left in them: a sword and torn banners.
- **Build:** 9 studs at the shoulder, about 17 to the antler tips, 12 long. Deep chest, hump at the withers, thin legs with big joints, split hooves, hanging moss. Q rig, `AntlerLeft` (big, barked) and `AntlerRight` (broken) on the Head.
- **Colours:** slate brown 78,66,58; grey muzzle 160,156,150; moss 82,90,70 to 140,144,122; bone 204,196,178; banner 84,30,30. The head is an old elk skull: bare weathered bone on the muzzle and round one eye, nostril slits, a line of teeth, eyes black in deep sockets with one faint pale point.
- **Weapon:** antlers and hooves. **Moves:** slow high steps, huge bounds, turns by rearing.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Crown Sweep | head low to one side | antlers swing across | jump |
| Rear | stands up, forelegs curl | double stomp | out, or parry the hooves |
| Charge | paws twice | runs through | dodge sideways |
| Back Kick | ears flat, looks behind | hind legs | roll aside |
| Root Call | antlers touch ground | roots rise in two rings | step into the gap |
| Leap | crouches | lands on you, shock ring | roll, then jump |

- **Phase 2 (50%):** one antler breaks off and stands as cover. Charges now turn once.
- **Drop:** Crown Essence (your charge attack reaches further). Piece: Antler Circlet, hidden boss only.

### 7. Old Greywade
- **Story:** the fisher heron of Moonmere grew so old that boats are now about its size of catch.
- **Silhouette:** a very tall bird on two thin legs with an S neck and a spear beak.
- **Signature:** the neck and beak. The S coils before every stab.
- **Build:** 15 studs. Legs 7.5, body 6 long tilted, neck 6 in 5 joints, beak 5. Folded wings as two broad feather slabs that open. Crest plume 3. Custom rig: hips, knees, ankles, `Neck1-5`, `WingL`, `WingR`, `Jaw`.
- **Colours:** navy 44,74,134; pale 236,228,212; teal 42,125,133.
- **Weapon:** beak, feet, wings. **Moves:** stalks through shallows, freezes, hops with half open wings.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Spear | neck coils, glint | stab | parry, the beak sticks: opening |
| Triple Fish | taps water | three stabs | roll, roll, parry |
| Wing Clap | wings open wide | gust pushes back | get behind a leg |
| Stilt Kick | lifts one foot | raking kick | dodge |
| Wade Sweep | beak in water | arc of spray | jump |
| Sky Drop | hops high, shadow | beak first | out |

- **Phase 2 (50%):** stands on one leg in rising water. Hit the standing leg until it kneels.
- **Drop:** Greywade Essence (thrust attacks gain reach). Piece: Heron Plume Cloak (walk faster in water).

### 8. Sootwing
- **Story:** it nests in the old Forge chimney and steals anvils because they ring.
- **Silhouette:** a long necked wyvern walking on its wing knuckles, one great sail raised above its back.
- **Signature:** the raised wings.
- **Build:** 15 studs at wing tip, 7 at head, 22 long, span 26. Wing membranes are thick flat panels between 3 finger bones, each panel one part. Custom rig: Q legs behind, `WingShoulder`, `WingElbow`, `WingTip` each side, `Neck1-3`, `Tail1-4`.
- **Colours:** iron 58,54,52; dark stone 195,183,161; orange 222,138,69 inside the wings.
- **Weapon:** bite, wing claws, tail blade, soot breath. **Moves:** lopes on wings and legs, short glides drawn as leaps. No true flight (the server does not support it).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Snap | neck drawn back, glint | bite | parry |
| Wing Slam | one wing up | flattens one side | roll to the other |
| Tail Blade | tail lifts, looks back | sweep behind | jump |
| Soot Breath | chest swells, drum | cone, blocks sight | out, get behind |
| Glide Rake | hops to a ledge | swoop across | dodge sideways |
| Anvil Drop | carries an anvil up | drops it | out, the anvil stays as cover |

- **Phase 2 (50%):** soot catches fire. Membranes can be torn: a torn wing ends the glides.
- **Drop:** Sootwing Essence (air attacks hang longer). Piece: Soot Membrane Mantle (one short glide).

### 9. Slagback
- **Story:** it sleeps in the slag heaps and miners mistook it for one until it yawned.
- **Silhouette:** long and low, a row of stone plates along the back, underbite jaw, knob on the tail.
- **Signature:** the back plates, which glow before the big attack.
- **Build:** 8 studs at the plates, 26 long, belly 1 off the floor. Head 6 long, 5 flat plates 1.8 to 4 high, 4 short bent legs, tail club 2.6. Q rig, `Tail1-4`, `Plate1-5`.
- **Colours:** iron 58,54,52; dark stone 195,183,161; ember 255,112,36 in the seams.
- **Weapon:** jaws, tail club. **Moves:** waddles, then a fast belly slide.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Chomp | jaw drops, glint | bite | parry |
| Club | tail curls to one side | swing | jump |
| Roll Over | leans | rolls sideways | out |
| Slide | paddles claws, drum | belly charge | dodge sideways |
| Slag Spit | throat bulges | three lobs | keep moving |
| Plate Flare | plates glow, seams light | heat burst | out, then hit while cooling |

- **Phase 2 (45%):** two plates crack off and show soft orange back: weak point from behind.
- **Drop:** Slag Essence (heavy hits break posture more). Piece: Slagplate Pauldrons.

### 10. The Drowned Toll
- **Story:** the shrine bell went under with its keeper, and it still rings the hour for the drowned.
- **Silhouette:** a floating cracked bell with rags below and two great hands hanging apart from it.
- **Signature:** the detached hands.
- **Build:** 11 studs, floats 1.5 off the floor. Bell 6 wide, 5 tall, loop on top. 5 rag strips. Hands 3.5 long, 4 fingers and thumb, each finger one joint, stone cuffs. Custom rig: `Bell`, `Clapper`, `HandL`, `HandR`, fingers, `Rag1-5`. No legs.
- **Colours:** teal 42,125,133; navy 44,74,134; gold 185,138,62.
- **Weapon:** hands and the toll. **Moves:** drifts; hands move on their own paths.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Clap | hands open wide | clap on you | roll forward or back |
| Flick | one finger bends back, glint | flick | parry |
| Palm | hand rises, shadow | slam | out |
| Toll | bell swings back | sound ring | jump on the sound |
| Drag | hand flat on the ground, drum | scrapes across | jump |
| Under the Bell | bell lifts high | drops on you | dodge, then hit the clapper |

- **Phase 2 (50%):** the crack opens, rings come in twos and threes with a clear rhythm.
- **Drop:** Toll Essence (skills echo once, weaker). Piece: Keeper's Cuffs (more mana from parries).

### 11. The Red Cradle
- **Story:** the red built itself a nursery out of the timber of the camp it swallowed.
- **Silhouette:** a back of braided roots bowed over on two thick root legs, wooden ribs curtained round one hanging seed pod.
- **Signature:** the hanging pod. It is the weak point and the thing to watch.
- **Build:** 13 studs, 12 wide (`art/mobs/red_cradle.py`, posed frames `red_cradle_stage.py`). Rig: `Spine1-5`, `Rib1-6` Left and Right, `Leg*Upper/Lower/Foot`, `RootLeft/Right`, `Cord1-2`, `Sac` (the pod's back), `SacLeft/Right` (the leaves that open), `Core` (the seed, pulses by size), `SacRootLeft/Right` (what it crawls on).
- **Moderation rule (owner side):** roots, bark, husks, petals and wood only. No lips or slits, no glossy tubes with rounded ends, nothing that reads as an organ or a body part.
- **Colours:** cold brown grey bark first, dark brown wine second, hot red only deep inside (the seed and the inner faces of the pod).
- **Weapon:** legs, ribs, sac. **Moves:** lurches on two legs, swings the sac like a pendulum.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Root Stab | one leg lifts, glint | stab | parry |
| Rib Trap | ribs flare open | arch drops and closes | roll out before it lands |
| Pendulum | rocks back | sac swings through | jump |
| Spill | sac beats fast, drum | pool under it | out |
| Red Lines | both legs dig in | roots run to players | break line by moving across |
| Brood | sac splits | two small growths crawl out | kill them before they return |

- **Phase 2 (50%):** the cord snaps. The sac is a second target that crawls while the frame attacks blindly.
- **Drop:** Cradle Essence (hits slowly heal you). Piece: Redroot Gauntlet (immune to red ground slow).

### 12. Hullback
- **Story:** a harbour crab wears the ship that tried to anchor on it.
- **Silhouette:** a house sized crab carrying a tilted wreck with a broken mast, one claw far bigger than the other.
- **Signature:** the ship and the great claw.
- **Build:** 23 studs to the mast, shell 17 wide, 36 wide with legs. Claw 8 across. 6 legs of 3 segments, small claw, eye stalks, hull in 3 parts, mast, torn sail. Custom rig: `Body`, `Hull1-3`, `Mast`, `ClawL` and `ClawR` with shoulder, elbow, jaw, six legs.
- **Colours:** iron blue 44,74,134; timber 122,90,60; stone 220,210,191.
- **Weapon:** claws, legs, its cargo. **Moves:** sidles, fast only sideways. Turns slowly.
- **Party:** 4 to 8. Jobs: break legs, climb the fallen claw to the hull, fire the old harbour ballista.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Crush | great claw raised, jaws open | slam | out |
| Pincer | claw held level, glint | snap | parry pushes it back, or roll |
| Leg Spears | leg lifts high | stab | move off the shadow |
| Broadside | plants feet, hull creaks | cannons fire a row | stand in the gaps |
| Sidle Rush | all legs crouch, drum | charge sideways | run under between legs |
| Mast Fall | rears | mast slams down | dodge, then run up it |

- **Phase 2 (60%):** two broken legs tip it, the hull can be boarded. **Phase 3 (25%):** the wreck is thrown off, the crab is lighter and fast.
- **Drop:** Hullback Essence (wider weapon sweep). Piece: Shellguard (guard charges). Wreck cargo chest for the whole party.

### 13. Aurel, the Tide Steward
Moonmere, the sunken audience hall | solo (party allowed) | Difficulty 9
- **Story:** the Undra queen walked into the sea and left her seat; her steward has not let anyone sit in it since.
- **Silhouette:** a very tall narrow knight with a fan of coral spikes and a needle sword point down, beside an empty high backed seat.
- **Signature:** the empty seat. He never turns his back to it and no attack of his ever touches it.
- **Build:** 10 studs with coral. Legs 4.4, torso 3, head 1.1, shoulders 2.8. Mantle a straight slab to the floor on one side. Estoc 6, very thin, wide crossguard. H rig, `Mantle1-3`. Parts: bare calm face, coral crown, ridged pearl plate, round pauldrons, split tabard, mantle, seat (scenery).
- **Colours:** pale 236,228,212; navy 44,74,134; teal 42,125,133. Kit: lame, pauldron, greave, cloth.
- **Weapon:** estoc only. No spells, no summons. **Moves:** stands still longer than anyone, then one clean step. Silent.
- **Staging:** he sits on the step below the seat. He stands, holds the sword upright in salute for 3 s. Wait it out and the duel is honest: he lets you get up after a knockdown. Strike during the salute and he does not.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Measure | point lifts to your eye, glint | one thrust | parry |
| Three Tides | hands low | thrust, cut, thrust, even beat | parry all three |
| Ebb | draws back a full step | long lunge | step aside |
| Undertow | blade trails on the floor | rising cut | parry late |
| Breakwater | stands in guard, point out | counters your swing | do not swing first |
| High Water | both hands overhead, long hold, orange flash | full cut | roll on the drop |

- **Phase 2 (50%):** he lays crown and mantle on the seat and takes the sword in one hand. Same six moves, linked, shorter pauses. A feint joins Measure.
- **Ending:** he sets the sword across the arms of the seat, sits on the step again and closes his eyes.
- **Drop:** Steward Essence (perfect blocks in a row raise damage). Piece: Coral Circlet.
- **Differs from the source:** an Undra in pale pearl plate with coral, not dark armour with a plume; a thin estoc, not a greatsword; a flooded hall; he never throws the weapon away and is never raised or recruited. Kept: silence, the empty throne, pure skill, fairness.
- **Overlap:** Kaelen is the weaker version of this (a skilled man who bars the way, with nothing he is guarding). Proposed swap: Aurel takes the hardest duel, Kaelen goes to reserve. Odran stays, his fight is about the door.

### 14. The Silk Matron
Hushcomb Isle, a small island reached by boat | party of 4 or more | Difficulty 6
- **Story:** a silk moth queen washed ashore and turned an orchard island into one nest.
- **Silhouette:** a huge egg swollen body on the ground, a small upright front, two giant feather feelers.
- **Signature:** the feelers. They point at whoever she is about to strike.
- **Build:** 20 studs to feeler tips, 28 long. Abdomen in 4 parts, egg clusters, 6 legs, 2 small useless wings, smooth faceless head. She never walks. Custom rig: `Body1-4`, `Neck`, `Head`, `Feeler1-2`, legs, `Sac`.
- **Colours:** bone 236,228,212; timber 122,90,60; gold 185,138,62. Kit: fur clump, shell segment, wet fold. Two texture sets.
- **Weapon:** legs, bulk, dust. **Moves:** rooted, turns her front only.
- **The raid:** 1) beach, waves of Silk Grubs and Needle Drones; 2) burn three brood pillars to open the hollow, drones guard them; 3) the Matron; 4) she falls, everything goes quiet, the last cocoon splits and boss 15 steps out.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Foreleg Stab | leg lifts, glint | stab | parry |
| Roll | abdomen swells to one side | crushes that side | out |
| Silk Line | head draws back, orange flash | thread pulls one player | dodge, or others cut the thread |
| Dust Fall | wings shiver, hiss | cloud lands in rings | stand between rings |
| Egg Burst | sac pulses | grubs hatch | kill them before they pupate |
| Shriek | feelers go straight up | ground wave | jump |

- **Phase 2 (55%):** the silk anchors tear, she drags her front forward. **Phase 3 (20%):** she shields the last cocoon; you choose to hit her or it (hitting it weakens the Heir).
- **Drop:** Matron Essence (skills linger a moment). Piece: Silk Mantle.

### 15. The Dust Heir
Hushcomb Isle, appears when the Matron falls | same party | Difficulty 9
- **Story:** the last egg of the nest, born knowing only that its mother is dead.
- **Silhouette:** a slim upright figure with two broad wings spread low, great comb feelers, needle forearms.
- **Signature:** eye marked wings. The eyes flash before it moves.
- **Build:** 12 studs to feeler tips, 14 wide. Legs 5, waist 0.7, smooth bone mask with no mouth, wings 2 panels each side, forearms 4.8 needles. H rig, `WingL1-2`, `WingR1-2`, `Feeler1-2`.
- **Colours:** bone 236,228,212; timber dark 82,58,40; gold 185,138,62. Kit: claw, fur clump, shell segment.
- **Weapon:** needle arms and wings. **Moves:** far faster than anything else: gaps in a blink, hops over heads. Every wind up is still 0.45 s or more.
- **The idea:** it hunts the strongest. Gold dust settles on whoever did the most to the Matron. Others pull it off by breaking a wing eye.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Needle Pair | arms cross, glint | two stabs | parry both |
| Blink | wing eyes flash, chime | appears behind the marked one | turn and parry |
| Wing Cut | one wing lifts | spinning slice | jump |
| Pounce | crouch, orange flash | leap on the marked one | roll late |
| Dust Veil | folds wings, shakes | blinding ring | out |
| Challenge | points at a player | five strikes on that one only | parry, friends strike its back |

- **Phase 2 (45%):** wings tear off and it fights on foot, faster and in longer chains. **Last 15%:** it stops by the Matron between attacks, a free opening.
- **Drop:** Heir Essence (a dash after a perfect dodge). Piece: Moth Eye Cloak.
- **Differs from the source:** a pale silk moth, not a black ant; no mouth, no jaws, no tail, no speech, no copying of powers, no healing by eating; an orchard islet, not a modern raid. Kept: born at the end of a nest, far faster than you, picks out the strongest, arrives after the queen.

### 16. The Assayer
Forge, the weighing hall under the mine | solo or party | Difficulty 5
- **Story:** the Forgekin built a judge to weigh their gold honestly, then stopped liking its answers.
- **Silhouette:** a seated stone giant holding a great balance with two hanging pans over its head.
- **Signature:** the scales, and six stone Witnesses round the walls.
- **Build:** 16 studs, beam 19 wide. Plinth seat, torso, hood with a round hole for a face, 2 arms, beam, chains, 2 pans. Six Witnesses 8 tall, one mesh with six held objects. Custom rig: `Torso`, `Head`, arms, `Beam`, `PanL`, `PanR`, Witness `Head` and `Arm`.
- **Colours:** dark stone 195,183,161; iron 58,54,52; gold 185,138,62. Kit: plate slab, plank and band.
- **Weapon:** the beam, pans and Witnesses. **Moves:** stays seated, then stands in phase 2.
- **The rules,** carved over the door and each shown harmlessly once: **Bell** rings, lower your weapon. **Lamps** go out, stand still. **Scale** tips, go to the high pan's side. Break one and that Witness turns and strikes for about 40 percent of your health. Never instant death.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Pan Drop | a pan rises, shadow | slams | out |
| Beam Sweep | beam turns level | sweeps the floor | jump |
| Counterweight | gold glint on a pan | swings it at you | parry |
| Coin Rain | pan tilts, rattle | showers a half of the hall | out |
| Verdict | bell | punishes attackers | hold your blade |
| Blind Court | lamps out | punishes movement | stand still |

- **Phase 2 (50%):** it stands, two rules can come one after the other, and one Witness cracks. Knock a cracked Witness into a pan to tip the scale and drop the Assayer to its knees.
- **Drop:** Assayer Essence (your fourth skill hits harder after waiting). Piece: Honest Weight charm.
- **Differs from the source:** no temple god, no smile, no worship or praise, no massacre. The rules are fair, shown first and can be turned on the judge. Kept: stone watchers, rules you must read, dread.

### 17. Sefa Longsight
Elderwood high ridge | solo or party | Difficulty 4
- **Story:** the Felyn who taught half of Elderwood to hunt now hunts anyone who crosses her ridge.
- **Silhouette:** a crouched cat eared hunter with a fan of long spears on her back and one cocked to throw.
- **Signature:** the spear rack. It empties as the fight goes on.
- **Build:** 7.5 studs with spears. Legs 3.2, torso 2.2, ears, tail 3, five javelins 6 long. H rig, `Tail1-3`, `Spear1-5`.
- **Colours:** timber 122,90,60; moss 94,127,114; bone 236,228,212. Kit: strap, cloth, claw.
- **Weapon:** javelins and claws. **Moves:** keeps distance, vaults on a planted spear. The only ranged boss.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Long Throw | arm back, glint | one javelin | parry it back |
| Pinning Pair | two spears raised | both sides of you | step forward |
| Sky Spear | throws straight up | lands where you were | out |
| Vault Kick | plants a spear | swings in | roll |
| Claws | drops the spear | two swipes | parry |
| Snare Line | drags a spear butt | trip line | jump |

- **Phase 2 (45%):** out of spears, she pulls them from the ground and fights close. Every spear you broke is one she lacks.
- **Drop:** Longsight Essence (your ranged skill flies farther). Piece: Hunter's Ear Hood.
- **Differs from the source:** this takes only the feeling of a proud, disciplined foe with a leader of its own. No ice, no elf of that people, no army.

## 3. Mobs

3 attacks each. A family shares a body and atlas where it can.

### Boar Woods and ridge

**M1. Bristle Boar** (Elderwood). Rooting in the woods until you get close.
- Silhouette: high shoulder wedge, low head. Signature: tusks. 4 studs, 6 long, shoulders 2.6 wide, legs thin. Q rig. Parts: body, head, jaw, 4 legs, bristle ridge, tail.
- Colours: 122,90,60; 82,58,40; 236,228,212. Weapon: tusks. Moves: trots, scrapes, charges. Difficulty 2, solo. Drop: tusk (weapon grip craft).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Gore | head dips | upward hook | parry |
| Charge | scrapes twice | straight run | dodge sideways |
| Hip Check | turns side on | shove | step back |

**M2. Redroot Boar** (Redroot). The same boar, one side burst open.
- Silhouette: boar with a humped growth, two feelers curling up, one hooked tusk. 6 studs to feeler tips. Same rig plus `Feeler1-2`.
- Colours: 82,58,40; 140,47,58; 236,228,212. Moves: jerks, then charges. Difficulty 4, packs of 2. Drop: red bristle (resist slow).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Hook | hooked side turns to you | wide hook | parry |
| Red Charge | feelers stiffen | charge leaving a slow trail | dodge, stay off the trail |
| Lash | feelers rear back | whip behind | jump |

**M3. Ridge Wolf** (Forge foothills). Hunts in threes.
- Silhouette: long low runner, head below the shoulders, heavy tail. 4 studs, 6.5 long. Q rig, `Tail2`.
- Colours: 195,183,161; 58,54,52; 236,228,212. Moves: circles, one attacks at a time. Difficulty 3. Drop: pelt (cloak craft).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Bite | crouch | snap | parry |
| Lunge | sinks low, growl | throat leap | roll |
| Heel Nip | slips behind | low bite | jump |

### Road bandits (fae of any race)

**M4. Road Cutter** (roads out of Aster).
- Silhouette: hooded fighter, short mantle, broad falchion held out. 6 studs. H rig. Parts: hood, mantle, jerkin, belt pouches, boots, falchion.
- Colours: 122,90,60; 140,47,58; 195,183,161. Moves: circles and guards. Difficulty 3, party of bandits. Drop: iron bar.

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| String | two cuts, third held | three cuts | parry, wait on third |
| Lunge | blade back | long stab | dodge |
| Pommel Shove | steps in | stun | step back |

**M5. Road Bowman** (roads).
- Silhouette: kneeling archer behind a tall bow. 6 studs, bow 5. H rig, `LeftGrip`, string as 2 parts.
- Colours: 94,127,114; 82,58,40; 236,228,212. Moves: keeps range, relocates. Difficulty 3. Drop: bowstring (charm craft).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Aimed Shot | full draw, glint | arrow | parry or roll |
| High Volley | aims up | rain on a spot | out |
| Bow Swipe | you get close | swing and hop back | parry, then chase |

**M6. Swallowed Bandit** (Redroot camp). A Cutter the red kept.
- Silhouette: hunched, one giant arm dragging its fist. 6 studs, arm 1.5 thick. Cutter body, new arm.
- Colours: 122,90,60; 140,47,58; 178,52,48. Moves: slow, ignores light hits. Difficulty 5. Drop: red sinew (heavy attack craft).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Drag Swing | fist scrapes | uppercut | dodge |
| Slow Cleaver | blade up, held | delayed chop | parry late |
| Burst | arm swells | slam around | out |

### Forge

**M7. Slag Newt** (Forge heaps). Slagback's young.
- Silhouette: small lizard sitting up, three plates, curled tail. 3 studs. Custom Q rig.
- Colours: 58,54,52; 222,138,69; 195,183,161. Moves: scurries, sits up to spit. Difficulty 1, groups of 4. Drop: warm slag (forge fuel).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Spit | throat glows | lob | step aside |
| Snap | drops to fours | bite | parry |
| Tail Flick | turns around | low sweep | jump |

**M8. Cold Sentry** (closed Forge mine). A Forgekin guard machine nobody switched off.
- Silhouette: barrel on three jointed legs, one hammer arm, one hook arm, stack on top. 7 studs. Custom rig: tripod, arms, `Lid`.
- Colours: 58,54,52; 185,138,62; 222,138,69. Moves: stiff stepping, torso spins freely. Difficulty 4. Drop: cog set (gadget craft).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Stamp | hammer ratchets up | slam | roll |
| Hook Pull | hook arm extends | drags you in | dodge |
| Spin | stack whistles | torso spins | out, hit the lid after |

### Moonmere

**M9. Drowned Pilgrim** (shrine causeway). The Toll's congregation.
- Silhouette: wide flat hat with hanging cords, narrow robe, lantern staff. 6 studs. H rig. No face shown.
- Colours: 44,74,134; 42,125,133; 236,228,212. Moves: slow procession, stops together. Difficulty 3. Drop: wet paper charm (rune craft).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Staff Sweep | staff drawn back | sweep | jump |
| Lantern | lantern raised, glint | bolt | parry |
| Bow | bows deeply | water ring | out |

**M10. Shell Scuttler** (beaches). Hullback's young.
- Silhouette: small crab under a tall spiral shell. 4.5 studs. Custom rig: 4 legs, 2 claws, `Shell`.
- Colours: 220,210,191; 210,112,79; 44,74,134. Moves: sidles, hides in shell. Difficulty 2. Drop: shell plate (shield craft).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Pinch | claw opens | snap | parry |
| Shell Spin | pulls in | rolls at you | dodge |
| Bubble | mouth foams | slow cloud | walk around |

### Hushcomb Isle (the hive)

One shared texture set.

**M11. Silk Grub.** The swarm on the ground.
- Silhouette: a humped segmented grub with raised jaws. 3 studs. Custom rig: `Seg1-4`, `Head`.
- Colours: 236,228,212; 122,90,60; 185,138,62. Moves: inches, rears. Difficulty 1, groups of 6. Drop: raw silk (cloth craft).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Nip | rears up | bite | parry |
| Curl Roll | curls tight | rolls at you | dodge |
| Silk Spit | head back | slows | step aside |

**M12. Needle Drone.** The nest's soldier.
- Silhouette: an upright insect with a shell back, curled tail and one long lance arm. 6.5 studs. H rig, no grips.
- Colours: 82,58,40; 236,228,212; 185,138,62. Moves: marches in pairs, short wing hops. Difficulty 3. Drop: needle (weapon craft).

| Attack | Warning | Strike | Answer |
|---|---|---|---|
| Lance | arm drawn back, glint | thrust | parry |
| Hop Stab | wings buzz | leap in | roll |
| Tail Flick | turns side on | low sweep | jump |

## 4. Build order

Each wave of four is varied in size and kind. Build one, show Jiro, then the next. The order inside a wave is the order to build.

| Wave | Bosses | Mobs alongside | Why |
|---|---|---|---|
| 1 | Aurel, Vaelith, The Drowned Toll, The Antler King | Bristle Boar, Redroot Boar, Road Cutter | best new duel, elf duel, spirit, giant beast |
| 2 | The Silk Matron, The Dust Heir, Hesta Koll, Slagback | Silk Grub, Needle Drone, Slag Newt | the island raid, plus two easy bosses |
| 3 | The Assayer, Odran Doorward, The Red Cradle, Nyra | Swallowed Bandit, Road Bowman, Cold Sentry | rule hall, knight, infected, assassin |
| 4 | Hullback, Old Greywade, Sootwing, Sefa Longsight | Drowned Pilgrim, Shell Scuttler, Ridge Wolf | the big ones and the ranged hunter |
| Reserve | Kaelen Ashbrand (if the swap with Aurel is agreed) | | |

**Free community assets**
- None of the 17 bosses should start from one. No good match is known and mixed styles are what got 3/10.
- CC0 packs exist ([Quaternius monsters](https://quaternius.itch.io/lowpoly-animated-monsters), [KayKit skeletons](https://kaylousberg.itch.io/kaykit-skeletons)) but look cuter and chunkier than this bible.
- With the shared kit and PBR maps there is even less reason to. Possible as a proportion base only, after a licence check: an animal mesh for Ridge Wolf or Bristle Boar; plain weapons for the bandits.
- The Roblox Creator Store was not searched (Studio was off limits). If someone does: strip all scripts, check the licence, rebuild shading, colour and PBR maps to this bible.

**Open for Jiro:** which to keep; whether the Bramble Witch, slime, oni, wendigo and spitter are retired.

## 5. Principles taken (no designs or names copied)
- The warning always means the same answer; harder comes from chaining and timing, not hidden cues ([ARPG readability](https://gamedeveloper.com/blogs/designing-for-difficulty-readability-in-arpgs)).
- Monster Hunter: the move idea comes first and the body is built to do it; creatures belong to their habitat ([interview summary](https://vice.com/en/article/the-developers-of-monster-hunter-explain-what-its-like-to-build-monsters)).
- FromSoftware: dignity and sadness over grossness, seen second hand in interview summaries.
- My own reading of Sekiro, Elden Ring, Bloodborne and Hollow Knight (not from a developer source): duellists read by weapon line and pose, beasts by one extreme proportion, families by a shared mark with one changed outline.
- Solo Leveling, why those fights land (from fan and review summaries plus Jiro's account, thin sources): the throne knight for stakes and pure skill at an empty throne ([summary](https://deltiasgaming.com/?p=188760)); the island arc for a long build, a nest, then a ruler far above the rest ([summary](https://beebom.com/solo-leveling-jeju-island-arc-explained/amp/)); the statue hall for simple rules with heavy cost ([summary](https://fictionhorizon.com/solo-leveling-what-are-the-cartenon-temple-commandments-what-do-they-mean/)). We take staging and fight idea only. No ice elf or demon castle boss was copied; Sefa borrows only the organised, proud foe.
