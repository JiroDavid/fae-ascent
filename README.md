<p align="center">
  <img src="assets/banner.svg" alt="Fae Ascent: an anime action MMORPG on Roblox" width="100%">
</p>

<p align="center">
  <img alt="Roblox" src="https://img.shields.io/badge/Roblox-Studio-E2231A?logo=roblox&logoColor=white">
  <img alt="Luau" src="https://img.shields.io/badge/Luau-strict-00A2FF">
  <img alt="Rojo" src="https://img.shields.io/badge/Rojo-7.7.1-C4322C">
  <img alt="Lune" src="https://img.shields.io/badge/Lune-tests-5B5BD6">
  <img alt="Selene" src="https://img.shields.io/badge/Selene-lint-4B5563">
  <img alt="StyLua" src="https://img.shields.io/badge/StyLua-format-4B5563">
  <img alt="Blender" src="https://img.shields.io/badge/Blender-5.3-E87D0D?logo=blender&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white">
  <img alt="Status" src="https://img.shields.io/badge/status-in%20development-e8833a">
</p>

# Fae Ascent

An anime action MMORPG for Roblox. You climb a tower of floors, fight with swords and magic, and pick a race with its own homeland, weapons and skill tree. Floor 1 is the walled City of Aster. The game is in active development and is not published yet.

## What is in it
- **Combat.** A three hit sword combo, charged attacks, air attacks, dash and race skills with mana costs and cooldowns. Damage and rules are decided on the server.
- **Movement.** Sprint, double jump, glide, dash and wall run, paid for with stamina.
- **Races and skill trees.** Each race has its own homeland, palette and skill tree, with weapon kits and skill effects.
- **A handmade world.** The City of Aster and the homelands (Forge, Moonmere, Elderwood) are built from Blender-made meshes, with a day and night cycle, weather and lit interiors.
- **Living towns.** Interactable NPCs, quests, gathering, crafting, a blacksmith and a fog of war map.

## Project layout

| Path | What it is |
|---|---|
| `src/client` | Client scripts: input, camera, effects, UI, day cycle and lighting |
| `src/server` | Server scripts: combat, quests, saving and the map builders |
| `src/shared` | Data tables and pure rule modules shared by both sides |
| `tests/` | Unit tests for the rule modules, run with Lune |
| `art/` | Blender scripts that build the meshes (generated output is not tracked) |
| `vendor/` | Third party Luau modules |

Game data lives in tables under `src/shared/Data`, so a new floor, mob, skill or quest is mostly new rows.

## Running it

The project is synced into Studio with [Rojo](https://rojo.space). The tool versions are pinned in `rokit.toml`.

```bash
rokit install
rojo serve
```

Open the place in Roblox Studio, press Connect in the Rojo plugin, and the code in `src` appears in the game.

Run the tests:

```bash
lune run tests/run
```

## Status

Floor 1 and the homelands are built and being polished. The game is not published. The Roblox place file and the generated art output are kept out of the repo.
