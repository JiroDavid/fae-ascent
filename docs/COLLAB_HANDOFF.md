# Fae Ascent Online: collaborator handoff

Paste this file into your Claude (or save it as the project's `CLAUDE.md`) so it has the full picture. Written 2026-12-15. Where something is a proposal and not a decision, it says so.

## 1. Who does what

- **Jiro** owns the world: the City of Aster, every building, the island, harbour, ground dressing, NPC homes. All of it is modelled in Blender, uploaded to Roblox and placed in Studio.
- **You** own the player-facing systems: the **skill tree**, **skills** (the moves themselves), **character and skill animation**, **sound effects**, and the **UI** for all of it.
- Jiro's priority order is map first, then animation and character models, then quests and testing, then UI. You are starting the animation and skills lane early, so agree the interface points in section 7 before building.

## 2. The game in one page

An anime MMORPG on Roblox in the style of Sword Art Online and ALfheim Online: fairy races with wings, a giant tower, swords and magic. Working title **Fae Ascent Online**. Phone and PC first, gamepad supported. Content target is "Mild", so stylised combat with no blood, ages 9 and up.

**Overarching theme (Jiro, 2026-12-15): swords x magic. Swords and magic are what triumph in this world.** Skills, effects, UI and sounds should all carry it: blades and runes, glowing mana, crossed-sword and star heraldry. No characters, names or art from existing anime or games.

- **Core loop:** fight or gather, collect drops, quests from NPCs, craft and upgrade at NPCs, clear the floor boss, open the next floor.
- **Structure:** 15 floors in a tower. Floor 1 is "Verdant Sanctuary", a safe walled city (the City of Aster) plus fields and a dungeon. Floors 2 to 15 are content on top of the same systems.
- **Progression:** level 1 to 150 (about 10 levels per floor). Attributes Strength, Vitality, Agility, Spirit. Weapon mastery per weapon. Life skills 1 to 50.
- **Death:** return to the floor camp, no item loss.
- **Combat:** server decides hits, damage and drops. Enemies telegraph attacks. Stamina limits movement. No gliding or wall running in combat areas.
- **Economy:** gold coins (quests mostly) and gems (premium). Gems buy cosmetics and gear locked to level and floor; paid gear is never best in slot.

Full design lives in the vault notes (ask Jiro to share them): `Anime Fighter - Design.md`, `Anime Fighter - Races and Classes.md`, `Design Overhaul.md`. The key tables are below.

### Races (each gets its own passive, skill tree and 2 to 3 signature skills with own animations)

| Race | Role | Weapon (full power) | Shared weapon |
|---|---|---|---|
| Cindren (red, salamander) | main damage | greatsword | katana, scimitar |
| Umbral (black, spriggan) | assassin, illusion | twin daggers | blades |
| Zephyrin (green, sylph) | swift duelist | rapier | bow |
| Felyn (yellow, cait sith) | hunter, tamer | claws | bow |
| Undra (blue, undine) | healer | tide staff | grimoire |
| Noxling (purple, imp) | dark mage | scythe | grimoire |
| Melodin (pink, pooka) | music support | lute | grimoire |
| Terran (brown, gnome) | tank | sword and shield | spear |
| Forgekin (silver, leprechaun) | smith, gadgets | war hammer | spear |

Races are rolled with spins (10 free, then 150 Robux for 5). Base stats Str/Vit/Agi/Spi sum to about 40 for every race (rares get 41 or 42).
**Weapon groups:** physical (Cindren, Umbral, Zephyrin, Felyn, Terran, Forgekin) and magic (Undra, Noxling, Melodin). A race can use any weapon in its group; on another race's signature weapon it deals 25% less and loses that weapon's special skill. The other group's weapons cannot be equipped.

### Master classes (proposed, level 50, two mastered weapons, a quest line ending in a solo trial)
Aether Knight, Dawnwall, Veilreaver, Tidesage, Stormlancer, Beastlord, Runewright, Cataclyst, Hexsinger. A master class gives its own weapon style to every race that qualifies. Race lists are in the Races note. This is the natural top of the skill tree.

### Combat feel decided so far
LMB 3-hit combo, then Q, E, R, with C reserved for a later skill. Current skills: Crescent Wave (Q, ranged), Void Step (E, dash strike), Starfall (R, big slam). Weapons define style and have their own mastery and skills. Balance rule: every race can clear every solo floor, no raid requires a specific race, rare races have at most about 10% faster boss kills in their role.

## 3. What exists in code today

Repo: `E:\Roblox Games\anime-fighter` (WSL path `/mnt/e/Roblox Games/anime-fighter`), git branch `core-loop`. Rojo maps `src/shared` to `ReplicatedStorage.Shared`, `src/server` to `ServerScriptService.Server`, `src/client` to `StarterPlayerScripts.Client`. Strict Luau (`--!strict`). About 8,300 lines.

| Area | Files | Notes |
|---|---|---|
| Move data (server rules) | `src/shared/Data/Moves.luau` | per move: `multiplier`, `cooldown`, `range`, `duration`, `hit` (seconds into the animation), optional `mana`. Moves: slash1, slash2, slash3, crescent, voidStep, starfall |
| Move rules | `src/shared/Rules/Combat.luau` | pure functions: `damage`, `canUse`, `begin`, `hits` (hit volume per move), `regen`, `nearest`, `inReach`, `credit` |
| Server combat | `src/server/Services/CombatService.luau` | listens on the `UseMove` remote, validates id and mana and cooldown, waits `hit` seconds, tests targets in the player's local frame, fires `HitFx` to all clients, calls `MobService.hit` |
| Client combat | `src/client/Combat.client.luau` (654 lines) | input via `InputAction` objects (click/J, Q, E, R, V camera lock), animation, effects, camera, cooldown bars, audio |
| Poses | `src/shared/Data/Poses.luau` | **animation is currently code-posed**: keyframes of joint angles in degrees per move; the client blends them over the Animator by writing joint `Transform` each frame |
| Movement | `src/client/Movement.client.luau` | sprint, double jump, glide, dash (F), wall run, stamina. Stamina and combat-zone limits were client-side in the prototype: move to server before publishing |
| Progression | `src/shared/Rules/Progression.luau` | profile and account types, `xpToNext = 60 * level^1.5`, `stats(level)` gives `maxHealth = 100 + 10*(level-1)` and `power = 10 + 2*(level-1)` |
| Data and saving | `src/server/Services/PlayerDataService.luau`, `vendor/` | per-account slots (2 free), spins, gems, codes; ProfileStore-style session locking |
| Mobs, NPCs, quests | `MobService`, `NpcService`, `Quests.client`, `Data/Mobs`, `Npcs`, `Quests`, `Recipes`, `Items` | data-table driven |
| UI | `src/client/Hud.client.luau`, `Menu.client.luau`, `Theme.luau` | HUD with HP / MP / stamina bars, minimap, quest box, cooldown buttons. `Theme.luau` is the shared look: pale glass panels (244,244,240), dark ink (46,48,54), amber accent (245,160,32), health green, mana blue, stamina gold, danger red. GothamBold. `Theme.fit` scales for small screens |
| Remotes | `src/shared/Net.luau` | `Net.event(name)` creates or waits for a RemoteEvent under `ReplicatedStorage.Remotes` |
| Tests | `tests/*.spec.luau`, `tests/run.luau` | Lune runner for pure-logic modules (`combat.spec`, `progression.spec`, and so on) |

Studio place: placeId 76221032336433, universeId 10787599625, Team Create. Place name "Fae Ascent Online".

### What is rough and probably yours to replace
- Skill animations are code poses, not uploaded clips (see section 6 for why this must change before publishing).
- Effects and animations may only show on the attacker's own screen (noted on the 2026-12-14 prototype; verify, then replicate properly).
- Audio in `Combat.client.luau` and `Movement.client.luau` uses `AudioPlayer` plus an `AudioDeviceOutput` created on the camera, with some Creator Store sound ids. Check licensing and replace with a proper event-to-sound map.
- There is no skill tree, no per-race skills, no weapon mastery and no class system yet. Only the shared 3-hit combo and three skills exist.
- Hit detection is a server-side box test in the attacker's frame after a fixed delay (`hit` seconds), not driven by animation markers. Keep it server-authoritative.

## 4. Tooling and workflow

Everything runs from WSL2 on Windows with **Claude Code** plus MCP servers. The repo's `start.bat apps` opens Rojo, Studio and Blender together (skips what is already open).

| Tool | Role | How |
|---|---|---|
| **Rojo 7.7.1** | code sync from files into Studio | `tools\rojo-7.7.1\rojo.exe serve` from the repo, then Connect in the Rojo plugin inside Studio. Run the Windows rojo, the Linux one misses file changes on the `E:` drive. Listens on 34872 |
| **Roblox Studio MCP** (built in) | drive Studio: run Luau, insert assets, playtest, screenshots, save, Open Cloud | every call needs a `studio_id`; call `list_roblox_studios` first. `execute_luau` needs `datamodel_type` of `Edit`, `Server` or `Client`. Use `get_best_practices` and `list_roblox_skills` before writing engine code: Roblox moves faster than model training data |
| **Blender MCP** (`uvx mcp-for-blender`) | drive a live Blender on `localhost:9876` | in Blender: Preferences, Add-ons, enable "MCP for Blender", then press **Connect** in the N-panel each time Blender starts. Headless builds (`blender -b --python`) are used for the heavy map work |
| **Open Cloud** | upload assets | `POST /assets/v1/assets` through the Studio MCP `open_cloud_invoke`. Only approved folders (`art\out`, `art\emblems`) can be uploaded |
| **Obsidian vault** | Jiro's cross-project notes | `E:\Claude Master`, read-only for you unless Jiro shares it |

### Jiro's standing rules (follow these)
1. **Design in Blender first, then upload to Roblox.** Quality over quantity: no copy-pasted assets, everything handcrafted.
2. **Hitboxes must match the model closely**, except where a player could get trapped.
3. **One shared look** for the city: stone and paint from one place (`art/city_palette.py`). UI and effects should feel like the same world.
4. **Keep explanations plain and non-technical** when talking to Jiro. He finds technical detail too much.
5. **Don't playtest with friends yet.** Jiro decides when.
6. **No em dashes** in copy or comments, use a plain dash. **No code comments** unless the why is non-obvious. **No trailing summaries** after a task.
7. **Git: never add Claude or Anthropic authorship** to commits or PRs (no `Co-Authored-By`, no "Generated with" lines).
8. Do not force-kill Studio or Blender. Commit or push only when asked.
9. Data in tables, not code: a new floor, mob, skill or quest should mostly be new rows (`src/shared/Data/*`).
10. Server is the authority: validate every remote (type, range, cooldown, mana), rate limit, never trust the client for damage.

### Working with Claude Code well on this project
- Start each session by having your Claude read this file and `src/shared/Data/Moves.luau`, `Combat.luau`, `Combat.client.luau` and `Poses.luau`.
- Use the Roblox skills the Studio MCP ships (`list_roblox_skills`, then `get_roblox_skill`): `rbx-generate-animation`, `rbx-import-asset`, `rbx-unit-test`, `rbx-debug`, `rbx-perf-profiling`, `rbx-docs-search`.
- Playtest screenshots only work in Play mode with a Scriptable camera bound at `Camera.Value + 5`, and large meshes need about a minute to stream in.
- Keep logic in pure modules under `src/shared/Rules` with a spec in `tests/`, so the Lune runner can check it without Studio.

## 5. Skill tree: what to focus on (proposal, confirm with Jiro)

1. **Data first.** Define a `SkillDef` type in `src/shared/Data/Skills.luau`: id, race or class or weapon requirement, tier, cost in skill points, prerequisites, `moveId` (links to `Moves.luau`), unlock level, icon. A tree is rows plus edges, so a new race is mostly new rows.
2. **Rules module** `src/shared/Rules/SkillTree.luau`: `canUnlock`, `unlock`, `respec`, points earned per level, pure and unit-tested.
3. **Server service** `SkillService`: owns unlocked skills in the profile (bump the profile `version` and write a migration), validates unlock requests, and limits `UseMove` to skills the player actually owns and has equipped (today any known move id works).
4. **Profile fields:** unlocked skill ids, skill points, equipped hotbar (Q, E, R, C and future slots), weapon mastery xp per weapon id.
5. **Per race and weapon content:** each race gets a passive plus 2 to 3 signature skills with their own animation, plus the shared weapon combos. Start with one race end to end (suggest Cindren, the greatsword main-damage race, or Zephyrin, the rapier duelist) before multiplying.
6. **Move rules to extend:** `Moves.luau` needs `weapon`, `element`, `statusEffect`, `hitShape` (box, cone, line, projectile), `cancelWindow`, `animationId`, `sfxId` fields. Keep `hit` and `duration` as the server's timing.
7. **Master classes** unlock at level 50 and extend the tree with their own branch.
8. **Balance check per race** at each test gate (kill times per race).

## 6. Animation scripting: research and recommendations

The key facts, from Roblox's docs, the DevForum and the roblox-skills guidance Jiro's Claude loads:

- **Registered ids from code are Studio-only.** `KeyframeSequenceProvider:RegisterKeyframeSequence` and the `AnimationClipProvider` equivalents return temporary ids that work in a Studio playtest but do nothing in a published game. Today's code-posed animation (`Poses.luau` blended onto the Animator's `Transform`) does work live, but anything built as a `KeyframeSequence` at runtime does not. For production, **upload clips** and play their `rbxassetid://`.
- **Authoring paths:** (a) Animation Editor in Studio with IK posing (best for expressive attacks and skills), (b) Blender with the rig exported from Studio, imported through the Animation Clip Editor (FBX or glTF, several clips per file), (c) AI generation in Studio: `/generate_animation` in Assistant or the Studio MCP `generate_animation` tool (R15 only, about 20 to 30 seconds per action, complex sport moves are weak; prompt tips: name who moves and how they feel, "then" for sequences, name the end pose, say "in place" or "loop"), (d) Animation Capture from video (beta, R15). A human must publish clips to Roblox; ask Jiro before any upload that creates an asset on his account.
- **Use a motion sheet before building a skill animation.** A row of key poses plus a beat table (time in seconds and beat name, with the HIT beats named). The beat table carries the timing, the pose strip carries the look. Write a 5-line spec first: motion, contacts, pivot, key poses, timing.
- **Attack feel rules** (tuned on a sword demo, values are starting points): hips and chest turn about 0.065 s before the arm; the blade lags the arm then whips past it; the elbow opens mid-swing; the free arm counterweights; the front foot lunges on the big hit; the follow-through is the longest on-screen part; the recovery returns to exactly the start pose; at 0.11 s per cut keep the body swing small or it reads as shaking.
- **Timing:** the hit lands in the first quarter to third of the move. `AnimationTrack:Play()` fades in over 0.1 s by default, so start attacks with `fadeTime` 0 to 0.03 s so the press shows at once, and keep the default fade for idle and walk. A hit reaction should start just before the hit stop with a fade of about 0.05 to 0.07 s. Give reactions variants by where and how hard the hit lands.
- **Priorities:** Core < Idle < Movement < Action < Action2 < Action3 < Action4. Key every joint at weight 1, identity where nothing moves, and use `Action` or higher, or default idle and fall tracks flail the arms.
- **Joints:** new R15 rigs use `AnimationConstraint`, not `Motor6D`. Write `Transform`, not `C0` (read-only alias). For procedural layering write in `RunService.PreSimulation`, save the base transform and write `base * delta`, restore the base afterwards, or it compounds every frame. `PreSimulation` fires once per physics step, so per-frame counters belong in `PreRender`.
- **Animation events and hit detection.** `AnimationTrack:GetMarkerReachedSignal(name)` fires for each `KeyframeMarker` with that name. Community guidance ([DevForum: best way of handling animations in a combat game](https://devforum.roblox.com/t/best-way-of-handling-animations-in-a-combat-game/3143989), [animation markers and the server](https://devforum.roblox.com/t/help-with-animation-markers/3165325)): markers are client-side and may not reach the server reliably, replicated animations lag the owner's, and `:Once()` or early disconnects stop later markers. Recommended here: the **server keeps its own timing** (as `CombatService` does today with `Moves.hit`), and markers are for client effects, sounds and a cancel window. Validate any client-reported hit on the server by distance and cooldown. Reload and re-check markers on every new track, do not reuse tracks.
- **Official docs reference:** [KeyframeMarker](https://create.roblox.com/docs/reference/engine/classes/KeyframeMarker).
- **Blending many clips by state:** the Animation Graph (full release 2026-07-15) with parameters, clips still need uploaded ids. Use it for weapon-dependent locomotion and combo states.
- **Ids and versions:** animation ids follow new uploads only until 2027-03-31, then an id without `&version=<n>` keeps the version current on that date, so pin versions.
- **Verify before showing Jiro:** freeze and capture frames at each beat time from a side camera, assert `IsPlaying` and `Length > 0`, check that every moving limb swings through a range, play the motion twice in one session and compare (a sampler that returns its own key tables corrupts them on replay). Then let a person watch it in Play: numbers prove contact, only a person judges weight and timing.
- **Not available yet:** root motion (mid 2027), shared animations across creators (early 2027).

## 7. Sound effects: research and recommendations

Source: [Roblox audio assets docs](https://create.roblox.com/docs/building-and-visuals/audio/audio-assets) and the [audio overview](https://create.roblox.com/docs/audio).

- **Use the Audio API, not `Sound`.** `AudioPlayer` (the file), `AudioEmitter` (a 3D speaker on a part or character), `AudioListener`, `AudioDeviceOutput`, joined with `Wire` instances, plus `AudioFader` and the effect objects for buses and ducking. Roblox calls `Sound`, `SoundGroup` and `SoundEffect` discouraged. Trap: clicking an asset in the Toolbox inserts a `Sound`, not an `AudioPlayer`, so copy the asset id instead.
- **Spatial sound:** for world sounds (impacts, footsteps, spell hits) wire `AudioPlayer` to an `AudioEmitter` parented to the source part. For UI and non-spatial sounds wire to an `AudioDeviceOutput`. Spawned one-shots should be destroyed (the current code uses `Debris`).
- **Free sources:** the Creator Store (Toolbox) has over 100,000 free sound effects and music tracks from audio partners. Copy the asset id. Check licensing and prefer sounds from the official Roblox audio partners.
- **Uploading your own:** mp3, ogg, wav or flac, under 20 MB and 7 minutes, single track, you must have the legal rights. Uploads are auto-classified as a sound effect or a song and go through moderation first (visible only to you until approved). Asset privacy means other people's imported ids may not play in your game, so **own or upload the audio under the account or group that owns the game**.
- **Make an event-to-sound map**, one row per cue with a stable id and a description in words: skill windup, skill hit, hit on flesh versus armour versus magic, dodge, level up, UI click, menu open, quest complete, footsteps by material. Build one `Audio` module with `Audio.play(cueId, positionOrPart)` so sound is data, not scattered ids. Set a mix (UI, SFX, music, ambience buses) and duck music during big skills.
- **Sword x magic palette for sound:** metallic blade rings and scrapes layered with a soft rune or crystal shimmer on magic hits; heavier low thud for greatsword and hammer; airy whoosh for rapier and wind; each race's signature skill gets a distinct identifiable layer.
- **Feel:** pair every hit with hit stop (a 0.05 to 0.15 s freeze on the track), camera shake and a matching sound. Trigger sounds from animation markers on the client, but keep gameplay timing on the server.

## 8. UI to build

Match `Theme.luau` (pale glass, amber accent) and the sword x magic motif (crossed sword and star emblem, rune borders, mana glow). Each should work on phone first, then tablet and desktop, and use `Theme.fit`.

- Skill tree screen: branches per race and class, node states (locked, available, unlocked), tooltips with cost and requirements, respec.
- Hotbar and skill slots (Q, E, R, C and mobile buttons), cooldown rings, mana cost display.
- Weapon mastery panel, race and class screens, spin screen (published odds, Roblox rules for paid random items).
- Damage numbers, enemy health bars, boss bar, status effect icons.
- Reserved screen zones for the phone thumbstick, jump button and the top bar must be respected.

## 9. How to work with Jiro's map and avoid conflicts

- The **map lives in the Studio place** (large meshes inserted into `Workspace`: `AsterIsle`, `AsterFoundation`, `AsterPlaza`, `AsterCastle`, and so on), not in git. Do not delete or move these. `src/server/Map/*Data.luau` files are generated by Blender builds: never hand-edit them.
- The place is **Team Create**. Anyone saving a stale copy can overwrite scene work: sync with Rojo, do not edit scripts that Rojo owns in Studio (edit the files), and tell Jiro before you save the place.
- **Hand-off interface points to agree with Jiro:**
  1. `Moves.luau` schema (you own it) and the `UseMove` remote contract.
  2. Interiors (buildings) have separate named pieces for later code: `<Bldg>_Seat_<n>` (sittable), `<Bldg>_Counter_<n>`, `<Bldg>_Bed_<n>`, `<Bldg>_NPC_<n>` (invisible 0.5 stud markers for NPC spawns). Systems for sitting and buying drinks come later, after the map.
  3. Models and rigs from Blender use Blender (x, y, z) mapped to Roblox (-x, z, y), 1 Blender unit is 1 stud. Characters and mobs that need rigs come from Blender, static props can come from Roblox Cube.
  4. Character models and rigs are a later phase. Today the player is the player's own avatar on a blocky body with game outfits. Check with Jiro before building anything that assumes a specific rig.
- Branch: work on a branch off `core-loop` and merge when Jiro agrees. Commit only when asked, with no attribution trailers.

## 10. First steps for you

1. Read `Moves.luau`, `Combat.luau`, `CombatService.luau`, `Combat.client.luau`, `Poses.luau`, `Progression.luau`, `PlayerDataService.luau` and `Theme.luau`.
2. Run the Lune tests (`lune run tests/run.luau`) to confirm the baseline.
3. Open Studio, connect Rojo, playtest the current combo and three skills so you know the feel to match.
4. Propose to Jiro: the `SkillDef` schema, one race end to end (suggest one), the animation pipeline you will use (Animation Editor or Blender or generation) and whether you want hit detection to stay as boxes or move to cones and projectiles.
5. Build the data and rules first (pure, tested), then the server service, then the UI, then animation and sound passes on top.
