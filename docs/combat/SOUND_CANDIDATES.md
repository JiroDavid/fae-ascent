# Combat sound candidates

Library sounds to replace the self-made ones, collected 2026-12-29. Nothing in the game uses them yet: Jiro picks first.

## How they were chosen

- Every id is from the account ProSoundEffects (user 7462895450, verified, "Courtesy of Pro Sound Effects") on the Creator Store, with no price on it.
- Every id was loaded in the lab place in Edit mode with an `AudioPlayer`: `IsReady` was true, and length and level were measured. Nothing was left in the place.
- They were judged by description, length and loudness. **Nobody has listened to them yet.**
- Loading in Studio is no proof for the published game. Test the chosen ids there once.
- Cut is the part of the file the board plays. Level is the loudest 20 ms in dB, the board evens the levels out.

## What plays today

- Only the bank `combat` is uploaded (`SoundIds.banks`). `swings`, `races`, `enemies`, `movement` and `ui` are 0, so no race has its own sound yet and all nine share the same swing, hit and cast.
- Swings, ultimates and casts fall back to three old stand-ins: whoosh 7118966167 (`Sword_Slash_Sound_Effect_1_1`, RoninMek), impact 128314503038887 (`Sword Impact Hit 3`, namikunki12), chime 8454586330 (`120mm_echo`, VanguardCobalt). These are uploads of single users, their origin is unknown. Replace them whatever is chosen below.

## The board

`lab/client/SoundBoard.client.luau` with `lab/client/SoundBoardData.luau`. Now is the current sound, 1 to 3 are single library sounds, Mix is the suggested combination. A choice can be named as "Cindren hit Mix" or "Umbral cast 2". It is not in the lab project yet and has not run in Play. To switch it on:

1. `lab/default.project.json`, in `Client` next to `LabPanel`:

   ```json
   "SoundBoard": { "$path": "client/SoundBoard.client.luau" },
   "SoundBoardData": { "$path": "client/SoundBoardData.luau" },
   ```

2. For the key `;` (free today), a row in `src/shared/Data/Controls.luau` after Test panel, and the binding in `SoundBoard.client.luau` below the InputAction. `tests/controls.spec.luau` wants both in the same commit, until then the Sounds button opens it.

   ```lua
   { name = "Sound board", keys = { "Semicolon" }, pad = {}, when = "always", only = "lab", files = { "lab/client/SoundBoard.client.luau" } },
   ```

   ```lua
   Theme.make("InputBinding", { KeyCode = Enum.KeyCode.Semicolon }, action)
   ```

## Cindren (fire, heavy blade)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Swing | 1 | 9114463208 | Flame Licks 7 | 1.73 s | 0.20-0.90 | -16 dB | torch waving past, thick fire that moves with the blade |
| Swing | 2 | 9114446852 | Fire Whoosh 15 | 0.83 s | 0.04-0.74 | -18 dB | kerosene burst with air hiss, short enough for a combo |
| Swing | 3 | 9114463410 | Flame Licks 10 | 1.93 s | 0.52-1.22 | -16 dB | a second torch pass for variety |
| Swing | Mix | 9114463208 + 9120742729 | | | | | fire that follows a thick heavy whoosh |
| Hit | 1 | 9125616715 | Kerosene Explosion Whooshing Poofs Crackling | 1.21 s | 0.05-0.75 | -16 dB | scorching poof with crackle, burns on contact |
| Hit | 2 | 9114444052 | Fire Whoosh 5 | 1.29 s | 0.20-0.90 | -18 dB | short punchy fire blast |
| Hit | 3 | 9117987278 | Pyro Fire Ball Burst 12 | 1.16 s | 0.28-0.98 | -10 dB | quick spurt of flame with gas hiss |
| Hit | Mix | 9114444052 + 9113573987 + 9119746598 | | | | | fire blast, body and a little steel |
| Heavy hit | 1 | 9125615451 | Kerosene Explosion Whooshing Poofs Crackling | 1.04 s | 0.06-1.04 | -18 dB | kerosene explosion, the fire half of a heavy blow |
| Heavy hit | 2 | 9120009199 | Thruster Blast 2 | 2.27 s | 0.16-1.56 | -10 dB | fiery blast with air pressure and rumble |
| Heavy hit | 3 | 9116907550 | Metal Whomps Deep Pounding Impacts 3 | 0.74 s | 0.02-0.74 | -14 dB | deep pounding metal, the weight of a greatsword |
| Heavy hit | Mix | 9125615451 + 9116907550 + 9114361757 | | | | | fire whoosh, deep metal and a low boom |
| Skill cast | 1 | 9114442751 | Fire Whoosh 2 | 1.15 s | 0.22-1.15 | -8 dB | punchy ignition, the blade catches light |
| Skill cast | 2 | 9114446277 | Fire Whoosh 6 | 1.50 s | 0.18-1.50 | -13 dB | flamethrower start, a longer ignition |
| Skill cast | 3 | 9125579343 | Giant Steam Chuff Air Burst Through The Tube | 2.33 s | 0.04-1.84 | -27 dB | muffled chuff with a flame burst in it |
| Skill cast | Mix | 9114442751 + 9113042060 | | | | | ignition with a push of air under it |
| Ultimate | 1 | 9114554567 | Gas Fire Explosion 3 | 4.03 s | 0.00-4.03 | -8 dB | huge roaring gas explosion with crackle |
| Ultimate | 2 | 9114554766 | Gas Fire Explosion 4 | 4.24 s | 0.00-4.24 | -6 dB | second take of the same explosion |
| Ultimate | 3 | 9114428748 | Fireball Burning Whoosh By 2 | 5.44 s | 0.36-4.86 | -8 dB | crunchy fireball flying past, for the fall of the sun |
| Ultimate | Mix | 9114554567 + 9116892199 + 9125484700 | | | | | roaring explosion, steel hull and a deep boom |

## Umbral (shadow, twin daggers)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Swing | 1 | 9119750035 | Sword Swishes 2 | 0.52 s | 0.00-0.52 | -22 dB | metal foil swipe, very airy and fast |
| Swing | 2 | 9126013811 | Swish Med High End Sharp Swords Fast Punches | 0.66 s | 0.10-0.66 | -14 dB | sharp sword swish, high end |
| Swing | 3 | 9125991236 | Spirit Whooshes Low End Airy Growls Fast Bys | 1.24 s | 0.52-1.22 | -26 dB | low airy growl passing, a ghost behind the blade |
| Swing | Mix | 9126013811 + 9125991236 | | | | | sharp swish with a ghost behind it |
| Hit | 1 | 9116197520 | Knife Stab 1 | 0.55 s | 0.00-0.55 | -13 dB | short wet stab |
| Hit | 2 | 9116912010 | Metal Zing By Bright Scrape Ringy Pass By 2 | 0.61 s | 0.04-0.61 | -21 dB | bright blade ring passing by |
| Hit | 3 | 9116197790 | Knife Stab 3 | 0.71 s | 0.00-0.70 | -19 dB | a second stab with more body |
| Hit | Mix | 9116197520 + 9116912010 | | | | | stab and blade ring |
| Heavy hit | 1 | 9119746592 | Sword Hit 2 | 1.19 s | 0.06-1.19 | -5 dB | slice with a metal shing |
| Heavy hit | 2 | 9119882039 | Synth Whomps 38 | 0.94 s | 0.02-0.94 | -16 dB | low synth thud, the shadow behind the cut |
| Heavy hit | Mix | 9119746592 + 9119882039 | | | | | slice over a low shadow thud |
| Skill cast | 1 | 9113069138 | Air Fingers Short Swooshing Bursts Sucking 3 | 2.13 s | 0.22-2.02 | -17 dB | air sucked in, stepping into shadow |
| Skill cast | 2 | 9120736182 | Whoosh Suction 1 | 3.73 s | 0.54-2.34 | -15 dB | reversed suction with a rumble |
| Skill cast | 3 | 9116428382 | Magic Vocal Hiss Sharp Aggressive Bursts 2 | 1.03 s | 0.02-1.03 | -15 dB | thin aggressive magic hiss |
| Skill cast | Mix | 9113069138 + 9116428382 | | | | | air sucked in, then a hiss |
| Ultimate | 1 | 9117293487 | Phasey Rip 9 | 2.20 s | 0.38-2.20 | -16 dB | searing rips, space torn open |
| Ultimate | 2 | 9113959958 | Crackle Thunder 1 | 6.84 s | 3.00-6.84 | -15 dB | reversed thunder, suction that builds to a crack |
| Ultimate | 3 | 9119467693 | Spirit Pass Bys Fast Overlapping Whooshes 1 | 2.09 s | 0.28-2.09 | -19 dB | overlapping spirit rushes for a thousand shadows |
| Ultimate | Mix | 9117293487 + 9119467693 + 9125484700 | | | | | torn space, spirits and a deep boom |

## Zephyrin (wind, rapier)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Swing | 1 | 9117999877 | Racquetball Racquet Swishes High Pitch 7 | 0.43 s | 0.06-0.43 | -21 dB | high whistling racquet swing, close to a rapier |
| Swing | 2 | 9114164475 | Dowel Swishes Thin Singles Many Versions 1 | 0.32 s | 0.00-0.32 | -11 dB | very short thin swish for quick thrusts |
| Swing | 3 | 9116904242 | Metal Tube Swishes Single And Multiple 8 | 0.30 s | 0.00-0.30 | -20 dB | thin metal tube swish |
| Swing | Mix | 9117999877 + 9114164475 | | | | | whistle and thin cut |
| Hit | 1 | 9113611449 | Buggy Whip Light Crack Swish Many Versions 6 | 0.60 s | 0.02-0.60 | -20 dB | light swish and dry crack |
| Hit | 2 | 9113612888 | Buggy Whip Quick Swish Crack 11 | 0.44 s | 0.00-0.44 | -30 dB | quicker crack, but recorded very quietly |
| Hit | 3 | 9119746598 | Sword Hit 1 | 1.10 s | 0.00-0.70 | -7 dB | clean slice with a light shing |
| Hit | Mix | 9113611449 + 9119746598 | | | | | dry snap over a clean slice |
| Heavy hit | 1 | 9126212438 | Whip Cracks Recorded In Reverberant Hallway  | 1.15 s | 0.08-1.15 | -16 dB | sharp whip snap with a ringing tail |
| Heavy hit | 2 | 9113162983 | Arrow In And Hit 4 | 0.75 s | 0.52-0.75 | -22 dB | whooshing arrow and a hard close hit |
| Heavy hit | Mix | 9126212438 + 9119746598 + 9113042060 | | | | | whip snap, blade and a short push of air |
| Skill cast | 1 | 9125647922 | Magic Zoom Up Sharp Tubular Whoosh Fast Hiss | 1.21 s | 0.06-1.21 | -14 dB | fast whoosh zooming up |
| Skill cast | 2 | 9113166206 | Arrow Out Whooshing Pass By 1 | 2.57 s | 0.88-2.57 | -26 dB | bow release with a hissing pass |
| Skill cast | 3 | 9126229280 | Whoosh By Fast Airy Swooshing Whipping Thuds | 1.45 s | 0.08-1.45 | -6 dB | fast airy swoosh with a whip thud |
| Skill cast | Mix | 9125647922 + 9126229280 | | | | | rising zoom and swoosh |
| Ultimate | 1 | 9120769331 | Wind Whoosh Sonic Boom Low End Impact 1 | 5.83 s | 0.22-4.72 | -2 dB | wind whoosh into a sonic boom with low end |
| Ultimate | 2 | 9119382815 | Sonic Boom 5 | 4.71 s | 0.30-4.71 | -6 dB | single big sonic boom |
| Ultimate | 3 | 9125577695 | Giant Air Blast Low Bursts Pound Many Versio | 1.92 s | 0.18-1.92 | -12 dB | giant air blast, short and heavy |
| Ultimate | Mix | 9120769331 + 9125577695 | | | | | sonic boom and an air blast |

## Felyn (beast, claws)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Swing | 1 | 9119742292 | Swoosh Pack High End Multiple Variations 20 | 0.33 s | 0.00-0.33 | -28 dB | light high swoosh for quick claws |
| Swing | 2 | 9118001124 | Racquetball Racquet Swishes High Pitch 17 | 0.42 s | 0.08-0.42 | -19 dB | short whistling swipe |
| Swing | 3 | 9125715103 | Ninja Robe Swish Cloth Flaps Various Version | 0.66 s | 0.16-0.66 | -8 dB | cloth and air, a body leaping |
| Swing | Mix | 9118001124 + 9125715103 | | | | | swipe and cloth |
| Hit | 1 | 9113827415 | Cloth Rip Linen 7 | 0.49 s | 0.02-0.49 | -18 dB | short zippy tear, claws through cloth |
| Hit | 2 | 9125724621 | Paper Tear Fast Harsh Rip Rustling Movement  | 1.03 s | 0.06-0.76 | -11 dB | fast harsh rip |
| Hit | 3 | 9125467223 | Creature Bite Pterodactyl Crunch Flying Bug  | 0.71 s | 0.02-0.71 | -8 dB | crunch with a wet snap |
| Hit | Mix | 9113827415 + 9113573987 | | | | | tear with a body behind it |
| Heavy hit | 1 | 9113716572 | Canvas Rip Big Thick Canvas Tears 2 | 0.98 s | 0.06-0.98 | -7 dB | big thick canvas tear, a deep rake |
| Heavy hit | 2 | 9119559518 | Squishy Bone Cracks 5 | 0.79 s | 0.48-0.79 | -26 dB | wet rough cracks under the rip |
| Heavy hit | 3 | 9116197517 | Knife Stab 2 | 0.66 s | 0.00-0.66 | -20 dB | fleshy stab as a second layer |
| Heavy hit | Mix | 9113716572 + 9116197517 + 9114361757 | | | | | deep tear, flesh and a low push |
| Skill cast | 1 | 9120042809 | Tiger Hiss 4 | 1.41 s | 0.04-1.41 | -23 dB | intense close tiger hiss |
| Skill cast | 2 | 9120038999 | Tiger Growls 6 | 1.38 s | 0.12-1.38 | -4 dB | short tiger snarl |
| Skill cast | 3 | 9125470399 | Creature Growls Lion Deep Guttural Rumbling  | 1.05 s | 0.00-1.05 | -18 dB | low throaty growl for Hunter's Mark |
| Skill cast | Mix | 9120038999 | | | | | the snarl is enough on its own |
| Ultimate | 1 | 9116302323 | Lion Roar Short Blast Attack Angry Sharp 2 | 1.31 s | 0.00-1.31 | -14 dB | short angry punchy lion roar |
| Ultimate | 2 | 9125629454 | Lion Roar Short Attack Lunge Jumping Fightin | 3.60 s | 0.36-3.60 | -10 dB | lion attack lunge |
| Ultimate | 3 | 9120049293 | Tiger Roars 6 | 3.22 s | 0.30-3.22 | -5 dB | vicious tiger roars for the Wild Hunt |
| Ultimate | Mix | 9125629454 + 9113716572 + 9125484700 | | | | | lion lunge, tear and boom |

## Undra (water, tide staff)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Swing | 1 | 9118859153 | Seahorse Splash Fast 302 | 1.48 s | 0.10-0.80 | -9 dB | fast swish pushing through water |
| Swing | 2 | 9118859144 | Seahorse Splash Fast 5 | 2.41 s | 0.10-0.80 | -12 dB | longer swish through water, for the wide staff turns |
| Swing | 3 | 9114454508 | Fish Movement Midrange Fuzzy Burst Bubbles 3 | 1.94 s | 0.04-0.74 | -20 dB | small underwater burst with bubbles |
| Swing | Mix | 9118859153 + 9120742710 | | | | | water carried by a whoosh |
| Hit | 1 | 9125702803 | Mud Puddle Splash Shallow Water Impacts Hits | 0.78 s | 0.00-0.70 | -30 dB | short splash hit |
| Hit | 2 | 9117945931 | Puddle Splashes On Cement Water Impacts 11 | 1.18 s | 0.04-0.74 | -20 dB | puddle slap on stone |
| Hit | 3 | 9125702439 | Mud Puddle Splash Shallow Water Impacts Hits | 0.88 s | 0.01-0.71 | -24 dB | a second splash hit |
| Hit | Mix | 9117945931 + 9113573987 | | | | | splash with a body behind it |
| Heavy hit | 1 | 9120586893 | Water Splash Dirt Cu Splattering Impacts 5 | 2.12 s | 0.62-2.02 | -19 dB | close splattering splash |
| Heavy hit | 2 | 9117823374 | Pool Jumps Splashes Water Impact Swimming 4 | 2.27 s | 0.10-1.50 | -21 dB | body into a pool, broad and heavy |
| Heavy hit | 3 | 9119477732 | Splash Deep Thunking Impact 3 | 4.52 s | 0.38-1.78 | -14 dB | deep thunk under a big splash |
| Heavy hit | Mix | 9117823374 + 9113042060 + 9120586893 | | | | | broad splash with weight |
| Skill cast | 1 | 9120310564 | Underwater Bubbles Deep Short Bursts 2 | 1.50 s | 0.06-1.50 | -10 dB | short deep bubbles, right for Bubble Shell |
| Skill cast | 2 | 9116409574 | Magic Swirling Tone 1 | 3.18 s | 0.04-1.84 | -20 dB | high spinning chime, for the healing moves |
| Skill cast | 3 | 9114498900 | Fluid Surge 2 | 3.73 s | 0.78-2.58 | -12 dB | rushing liquid with a faint choir |
| Skill cast | Mix | 9120310564 + 9116409574 | | | | | bubbles with a spinning chime |
| Ultimate | 1 | 9120611452 | Wave Crashes Single Large Impacts 6 | 5.48 s | 0.12-4.62 | -18 dB | single huge wave crash |
| Ultimate | 2 | 9120618797 | Wave Spraying 3 | 4.50 s | 0.72-4.50 | -17 dB | wave crashing and spraying |
| Ultimate | 3 | 9120589380 | Water Splash Jumping In Pool Huge Spray 1 | 5.91 s | 0.04-4.54 | -10 dB | huge spray with a thunk |
| Ultimate | Mix | 9120589380 + 9120611452 + 9125403635 | | | | | two waves and a low thump |

## Noxling (night, scythe)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Swing | 1 | 9119227601 | Slow Whoosh Beefy Airy Pass By 2 | 0.92 s | 0.00-0.70 | -23 dB | slow beefy pass, the weight of a scythe |
| Swing | 2 | 9116909912 | Metal Zing By Bright Scrape Ringy Pass By 1 | 0.73 s | 0.04-0.73 | -19 dB | bright ringy blade scraping by |
| Swing | 3 | 9125990638 | Spirit Whooshes Low End Airy Growls Fast Bys | 1.91 s | 0.70-1.40 | -23 dB | low airy growl in the swing |
| Swing | Mix | 9119227601 + 9116909912 | | | | | slow weight with a ringing edge |
| Hit | 1 | 9113450910 | Blade On Blade Metal Shing Zuzzy Scrape 12 | 0.74 s | 0.13-0.74 | -20 dB | gritty blade scrape |
| Hit | 2 | 9113542386 | Bone Cracks 9 | 0.90 s | 0.08-0.78 | -14 dB | dry bone cracks |
| Hit | 3 | 9119746751 | Sword Hit 4 | 1.29 s | 0.00-0.70 | -7 dB | slice with a shing |
| Hit | Mix | 9119746751 + 9113542386 | | | | | slice into bone |
| Heavy hit | 1 | 9113948074 | Cosmic Impacts 10 | 2.65 s | 0.26-1.66 | -12 dB | reverberant cosmic thud |
| Heavy hit | 2 | 9117323053 | Piano Strings Attack 2 | 1.53 s | 0.04-1.44 | -12 dB | low piano strings struck with a mallet, uneasy |
| Heavy hit | 3 | 9113538757 | Bone Cracks 4 | 1.13 s | 0.12-1.13 | -18 dB | longer dry bone cracks as a layer |
| Heavy hit | Mix | 9113948074 + 9117323053 | | | | | cosmic thud with uneasy low strings |
| Skill cast | 1 | 9125990792 | Spirit Whooshes Low End Airy Growls Fast Bys | 2.49 s | 0.22-2.02 | -19 dB | spirit growls circling |
| Skill cast | 2 | 9120575442 | Waterphone Burst 7 | 3.41 s | 0.08-1.88 | -9 dB | waterphone with a ghostly choir |
| Skill cast | 3 | 9119076916 | Shing Ringy 5 | 2.10 s | 0.08-1.88 | -14 dB | large ringing blade drawn |
| Skill cast | Mix | 9125990792 + 9119076916 | | | | | spirits around a drawn blade |
| Ultimate | 1 | 9114352428 | Evil Church Bell Twisted Bent Average 1 | 8.24 s | 0.68-5.18 | -21 dB | twisted slowed church bell, made for Black Eclipse |
| Ultimate | 2 | 9117876706 | Power Explosions Big Heavy Searing Boom 2 | 4.86 s | 0.08-4.58 | -9 dB | heavy searing cinematic boom |
| Ultimate | 3 | 9113804421 | Church Bell Soft Clanking Hits 1 | 6.35 s | 0.00-4.50 | -19 dB | church bell with a long decay |
| Ultimate | Mix | 9114352428 + 9117876706 | | | | | twisted bell over a searing boom |

## Melodin (music, lute)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Swing | 1 | 9125646918 | Magic Whooshes Pass Bys Metallic Shimmering  | 1.82 s | 0.96-1.66 | -34 dB | shimmering magic pass |
| Swing | 2 | 9120742710 | Whoosh Thick Quick Multiple Variations 3 | 0.48 s | 0.00-0.48 | -17 dB | quick thick whoosh with a dreamy flash |
| Swing | Mix | 9120742710 + 9125646918 | | | | | whoosh with shimmer |
| Hit | 1 | 9126161628 | Violin String Pluck Single Notes Some Muted  | 0.84 s | 0.02-0.72 | -21 dB | plucked violin string, short |
| Hit | 2 | 9120433452 | Violin String Pluck Single Notes 9 | 1.59 s | 0.00-0.70 | -24 dB | plucked violin string, another note |
| Hit | 3 | 9126163252 | Violin String Pluck Single Notes Some Muted  | 1.19 s | 0.00-0.70 | -17 dB | muted popping pluck |
| Hit | Mix | 9120433452 + 9113573987 | | | | | plucked note with a body behind it |
| Heavy hit | 1 | 9117323019 | Piano Strings Attack 1 | 2.63 s | 0.00-1.40 | -14 dB | struck piano strings, a stab with weight |
| Heavy hit | 2 | 9125514674 | Drum Tom Tom Single Hits Bent Drum Head Stri | 3.46 s | 0.00-1.40 | -6 dB | single tom drum hit |
| Heavy hit | 3 | 9113966034 | Crash Cymbal Metal Hit Various Hits 1 | 4.39 s | 1.68-3.08 | -18 dB | crash cymbal for the last beat |
| Heavy hit | Mix | 9125514674 + 9117323019 | | | | | drum and struck strings |
| Skill cast | 1 | 9125644321 | Magic Twirling Small High Pitch Spinning Chi | 2.28 s | 0.12-1.92 | -19 dB | small spinning chime |
| Skill cast | 2 | 9120288772 | Tuning Fork 4 | 2.79 s | 0.08-1.88 | -13 dB | clean tuning fork at A |
| Skill cast | 3 | 9119447936 | Sparkle Bell Tree Wind Chimes 1 | 5.28 s | 0.30-2.10 | -27 dB | bell tree shimmer |
| Skill cast | Mix | 9120288772 + 9125644321 | | | | | clean A with a spinning chime |
| Ultimate | 1 | 9117325570 | Piano String Strum 2 | 4.28 s | 0.18-4.28 | -11 dB | arpeggio over piano strings |
| Ultimate | 2 | 9120365917 | Vaudeville Drum Stings 1 | 4.22 s | 0.06-4.22 | -9 dB | snare roll into a crash, a real finale |
| Ultimate | 3 | 9125635430 | Magical Exit Sparkling Pass Bys Clinking Chi | 3.50 s | 0.20-3.50 | -10 dB | sparkling chimes whooshing away |
| Ultimate | Mix | 9120365917 + 9117325570 + 9125484700 | | | | | roll and crash, arpeggio, boom |

## Terran (stone, sword and shield)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Swing | 1 | 9120742729 | Whoosh Thick Quick Multiple Variations 1 | 0.63 s | 0.02-0.63 | -15 dB | thick quick whoosh |
| Swing | 2 | 9120629501 | Web Whoosh Fast Heavy Swooshes 1 | 0.85 s | 0.00-0.70 | -16 dB | heavy fast swoosh |
| Swing | 3 | 9114162620 | Dowel Swishes Thick Single And Multiple 3 | 1.01 s | 0.04-0.74 | -25 dB | thick dowel swish, blunt |
| Swing | Mix | 9120742729 + 9114162620 | | | | | thick blunt whoosh |
| Hit | 1 | 9118617342 | Rock Impact Large Hit Scrape 1 | 0.86 s | 0.02-0.72 | -1 dB | one large rock hit with scrape |
| Hit | 2 | 9118598279 | Rock Hit Dirt Impact 14 | 0.38 s | 0.00-0.38 | -12 dB | very short deep thunk with crumbs |
| Hit | 3 | 9119039998 | Shale Break 4 | 0.33 s | 0.00-0.33 | -12 dB | big sharp rocks slamming together |
| Hit | Mix | 9118598279 + 9119039998 | | | | | earth thunk and cracking stone |
| Heavy hit | 1 | 9118612665 | Rock Impact 7 | 2.14 s | 0.08-1.48 | -6 dB | huge crunchy rock with debris |
| Heavy hit | 2 | 9125869505 | Rock Drops Smashes Impacts Hits Some Rocking | 1.58 s | 0.00-1.40 | -14 dB | cinder block smashed apart |
| Heavy hit | 3 | 9119072660 | Shield Clang As Hit Metal Sword Hubcap 1 | 0.74 s | 0.00-0.74 | -3 dB | sword on a shield, for Shield Bash |
| Heavy hit | Mix | 9118612665 + 9125403635 | | | | | crunching rock with a deep thump |
| Skill cast | 1 | 9118691819 | Rocks Movement 1 | 1.11 s | 0.00-1.11 | -9 dB | loose rubble starting to move |
| Skill cast | 2 | 9125875771 | Rock Scrape Cinder Block Sliding Around In M | 3.09 s | 0.34-2.14 | -24 dB | heavy block dragged through mud |
| Skill cast | 3 | 9113220677 | Avalanche Rocky Destruction 3 | 3.17 s | 0.12-1.92 | -13 dB | short massive rumble with rocks |
| Skill cast | Mix | 9118691819 + 9113220677 | | | | | rubble starting to move over a rumble |
| Ultimate | 1 | 9114224593 | Earthquake Explosion 4 | 5.62 s | 0.00-4.50 | -17 dB | earthquake with hard rock impacts |
| Ultimate | 2 | 9113216700 | Avalanche Crashing 3 | 2.73 s | 0.12-2.73 | -9 dB | short burst of huge boulders |
| Ultimate | 3 | 9125366799 | Avalanche Crashing 5 | 3.20 s | 0.12-3.20 | -13 dB | second boulder burst |
| Ultimate | Mix | 9114224593 + 9113216700 + 9125484700 | | | | | earthquake, boulders and boom |

## Forgekin (anvil and machines, war hammer)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Swing | 1 | 9120742716 | Whoosh Thick Quick Multiple Variations 2 | 0.54 s | 0.02-0.54 | -9 dB | thick quick whoosh |
| Swing | 2 | 9114631260 | Gong Whoosh 5 | 3.41 s | 1.00-1.70 | -13 dB | metallic wavering whoosh, a big hammer turning |
| Swing | 3 | 9119057924 | Shark Pass By Fat Airy Fast Short 1 | 2.35 s | 0.90-1.60 | -7 dB | deep fat metallic pass |
| Swing | Mix | 9120742716 + 9119057924 | | | | | thick whoosh with metal in it |
| Hit | 1 | 9113447467 | Blacksmith Anvil Hammer Hits 16 | 1.28 s | 0.00-0.70 | -20 dB | real blacksmith anvil, sharp ring |
| Hit | 2 | 9113445305 | Blacksmith Anvil Hammer Hits 1 | 1.43 s | 0.00-0.70 | -16 dB | anvil, longer ring |
| Hit | 3 | 9113447191 | Blacksmith Anvil Hammer Hits 13 | 1.66 s | 0.00-0.70 | -20 dB | anvil, third take |
| Hit | Mix | 9113445305 + 9113573987 | | | | | anvil with a body behind it |
| Heavy hit | 1 | 9125669515 | Metal Impact Metal Crowbar Railroad Hammer H | 1.87 s | 0.00-1.40 | -13 dB | railroad hammer on steel with ring off |
| Heavy hit | 2 | 9116908193 | Metal Whomps Deep Pounding Impacts 11 | 1.01 s | 0.00-1.01 | -8 dB | deep pounding metal |
| Heavy hit | 3 | 9116619818 | Metal Drum 50 Gallon Hitting With Crowbar 8 | 2.35 s | 0.00-1.40 | -16 dB | crowbar on a steel drum, hollow |
| Heavy hit | Mix | 9125669515 + 9116908193 + 9114361757 | | | | | hammer on steel, deep metal, low boom |
| Skill cast | 1 | 9119614700 | Steam Engine Pump 3 | 1.90 s | 0.02-1.82 | -18 dB | steam pump with mechanical clunks |
| Skill cast | 2 | 9118199048 | Robot Arm Thin Metal Clicks 1 | 1.99 s | 0.00-1.80 | -17 dB | thin metal ratchets for the turret |
| Skill cast | 3 | 9118927552 | Servo Motor 29 | 1.73 s | 0.02-1.73 | -25 dB | small servo motors for gadgets |
| Skill cast | Mix | 9119614700 + 9118199048 | | | | | steam pump and ratchet |
| Ultimate | 1 | 9113057586 | Air Burst Short Metallic Explosion Clunks 1 | 3.00 s | 0.00-3.00 | -13 dB | metallic air explosion with a piston clunk |
| Ultimate | 2 | 9125670145 | Metal Impact Railroad Hammer On 5 Ft I- Beam | 4.20 s | 0.18-4.20 | -16 dB | railroad hammer on a steel beam, long ring |
| Ultimate | 3 | 9116892199 | Metal Tank Impact Deep Metallic Boom 2 | 6.35 s | 0.32-4.82 | -14 dB | deep ship hull boom |
| Ultimate | Mix | 9113057586 + 9125670145 + 9125484700 | | | | | air explosion, ringing beam and boom |

## Common (for everyone)

| Event | No. | Id | Name | Length | Cut | Level | Why |
|---|---|---|---|---|---|---|---|
| Step, stone | 1 | 9114523345 | Foot Stomp 3 | 0.45 s | 0.00-0.40 | -24 dB | firm foot stomp |
| Step, stone | 2 | 9118250959 | Robot Footsteps On Concrete 27 | 0.84 s | 0.00-0.40 | -14 dB | robot step on concrete, needs to be played quietly |
| Step, grass | 1 | 9113660777 | Cactus Crunches 3 | 0.49 s | 0.00-0.40 | -14 dB | short crunch with a light rustle |
| Step, dirt | 1 | 9118768256 | Sand Impacts 4 | 0.75 s | 0.18-0.58 | -24 dB | sharp hit in loose sand |
| Step, dirt | 2 | 9118686201 | Rocks Dirt Impacts In Ground 23 | 0.46 s | 0.00-0.40 | -34 dB | short thud in earth with grit |
| Step, dirt | 3 | 9118687051 | Rocks Dirt Impacts In Ground 34 | 0.49 s | 0.00-0.40 | -38 dB | second take |
| Step, wood | 1 | 9120833128 | Wood Creaks 5 | 1.10 s | 0.06-0.76 | -36 dB | creaking floorboards, tip toe |
| Step, metal | 1 | 9118244756 | Robot Footsteps Metal 1 | 1.11 s | 0.57-1.11 | -9 dB | robot step on metal, heavy for a player |
| Roll | 1 | 9125714629 | Ninja Robe Swish Cloth Flaps Various Version | 1.72 s | 0.12-1.12 | -17 dB | robe swish and cloth flaps |
| Roll | 2 | 9113823745 | Cloth Movement 15 | 0.92 s | 0.12-0.92 | -35 dB | cloth sliding with light thuds |
| Roll | 3 | 9120880067 | Wood Grab Muted Thuds 15 | 1.15 s | 0.00-1.00 | -27 dB | muted body thuds with cloth scraping |
| Roll | Mix | 9125714629 + 9120880067 | | | | | robe with a soft thud |
| Block | 1 | 9119072674 | Shield Clang As Hit Metal Sword Hubcap 2 | 1.26 s | 0.00-0.60 | -7 dB | sword on a metal shield, made for this |
| Block | 2 | 9116670377 | Metal Impact 11 | 1.04 s | 0.00-0.60 | -18 dB | dull metal plate |
| Block | 3 | 9116673944 | Metal Impact Heavy Clunking Hits Scraping 4 | 0.87 s | 0.00-0.60 | -3 dB | heavy metal clunk |
| Block | Mix | 9119072674 + 9113573987 | | | | | shield clang that stops dead |
| Perfect block | 1 | 9116187467 | Knife Blade 13 | 1.94 s | 0.28-1.94 | -19 dB | blade slide with a wavering ring |
| Perfect block | 2 | 9119076600 | Shing Ringy 2 | 1.77 s | 0.06-1.77 | -9 dB | large ringing blade |
| Perfect block | 3 | 9114058995 | Desk Bell Rings 8 | 3.36 s | 0.02-1.82 | -23 dB | clear desk bell ping, brighter |
| Perfect block | Mix | 9119076600 + 9114058995 | | | | | ringing blade with a clear bell |
| Enemy hurt | 1 | 9120417141 | Video Game Effects 21 | 0.37 s | 0.00-0.37 | -25 dB | very short fight grunt from a game set |
| Enemy hurt | 2 | 9120416464 | Video Game Effects 12 | 0.83 s | 0.00-0.60 | -28 dB | fight vocal, longer |
| Enemy hurt | 3 | 9125652427 | Male Scream Short Yelling Bursts Death Cries | 0.71 s | 0.00-0.60 | -16 dB | short human yell, for the oni kind |
| Enemy hurt | 4 | 9113520613 | Body Hit With Rubber Glove 1 | 0.75 s | 0.22-0.75 | -12 dB | body hit without a voice, fits any enemy |
| Enemy hurt | Mix | 9113520613 + 9120417141 | | | | | body hit with a short grunt |
| Boss roar | 1 | 9120023325 | Thunder With Lion Roar Searing Blast 5 | 2.87 s | 0.30-2.87 | -15 dB | thunder with a lion roar, the biggest one |
| Boss roar | 2 | 9113987603 | Creature Vocal Giant Crab Monster Roars 1 | 6.21 s | 0.60-5.10 | -11 dB | giant monster roars |
| Boss roar | 3 | 9113985604 | Creature Roar Mix Of Animals Gate Creaks 1 | 3.30 s | 0.02-3.30 | -17 dB | animals and gate creaks, suits the Thorn Golem |
| Boss roar | 4 | 9114166996 | Dragon Wailing 2 | 4.30 s | 0.24-4.30 | -17 dB | dragon bellow rising in pitch |
| Boss roar | Mix | 9120023325 + 9125403635 | | | | | roar and thunder with a long low thump |

## Layers used only in mixes

| Id | Name | Length | What |
|---|---|---|---|
| 9114361757 | Explosions 1 | 1.36 s | dull thuddy low explosion, short |
| 9125403635 | Boom Impact Deep Distant Thumping Hits Boomi | 2.95 s | deep distant thump with a long decay |
| 9125484700 | Deep Hits Big Reverberant Booms Rumbling Tai | 4.40 s | deep reverberant hit for ultimates |
| 9113042060 | Acoustic Whomps 6 | 0.77 s | boomy whoosh and thump, very short |
| 9113573987 | Boxing Hits 12 | 0.57 s | glove smack with body |

## What the library does not have

- No plain human footsteps. The steps are a stomp, robots, earth and crunches. The self-made `movement` bank may be the better choice there.
- No lute or strummed guitar. Melodin is built from plucked violin, piano strings, a tuning fork, a drum and bells.
- No sound made for a perfect parry. The nearest are ringing blades and a desk bell.
- Some files are very quiet (Buggy Whip Quick Swish Crack 11, Magic Whooshes Pass Bys Metallic Shimmering). Raised, they may hiss.
- Store titles are cut off, and some files hold more than one take. The board plays the first.

## Other libraries (read 2026-12-29)

| Library | Licence for games | Catch |
|---|---|---|
| [Sonniss GDC bundle](https://gdc.sonniss.com/), 7.47 GB in 2026, older years in the archive | Royalty-free, commercial, no attribution ([licence](https://sonniss.com/gdc-bundle-license/)) | Sounds may not be passed on as sounds, also not when edited, and not used for AI training. Upload private, for this game only |
| [Freesound](https://freesound.org/help/faq/) | Per sound. CC0 is free of conditions, Attribution needs a credit, NonCommercial is out | Uploads by users, so check each one. The API needs a key, and [commercial use of the API is agreed case by case](https://freesound.org/help/tos_api/) |
| Freesound MCP servers ([johnkimdw](https://mcpservers.org/servers/johnkimdw/freesound-mcp-server), [mushan-bit](https://mcpservers.org/en/servers/mushan-bit/freesound-mcp)) | Same as Freesound | Community projects, code not reviewed, need an account and key |

Recommendation: stay with Pro Sound Effects in the store, which needs no upload and no MCP server. Add the Sonniss bundle only for the gaps above. Nothing was installed or downloaded.
