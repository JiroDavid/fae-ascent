# Floor 1 Layout Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Executed natively in the main session (no subagents unless Jiro asks).

**Goal:** Rebuild floor 1 to `art/reference/world/floor1-plan.png`: a large terraced harbour town far south, distinct wild regions, the tower far north.

**Architecture:** `MapLayout.luau` keeps positions and gameplay data; a new pure `Land.luau` owns height and material. `Builder.luau` builds in Edit mode from both. New models are Blender scripts in `art/`.

**Tech Stack:** Luau (Rojo, lune tests, stylua, selene), Blender python, Open Cloud.

**Spec:** `docs/superpowers/specs/2026-12-14-floor1-layout-design.md`

## Global Constraints

- World 8,000 studs square; town about 2,500 x 1,400; gate to gate about 3,900.
- Town levels above sea: harbour 0, homes +30, temple terrace +80, crown hill +140.
- Gameplay ids (areas, halls, NPCs, nodes) do not change.
- Terrain is a shell; streaming stays on; kit meshes under 20,000 triangles.
- No comments unless the why is non-obvious; no em dashes; no AI attribution in commits.

## Review Focus

- A road leaving a town level: the player must be able to walk up it (ramp, not a wall).
- Buildings and NPCs on a level edge: each hall sits on a flat pad.
- Spawn: on land, inside the town, not in water or inside a building.
- A road crossing the gorge or canal: crossable on foot.
- Saved gameplay: every quest target and gathering node is reachable and dry.

## Tasks

1. **Land and water** (`src/shared/Data/Land.luau`, `MapLayout.luau`, `tests/map.spec.luau`, `Builder.paintTerrain`). `Land.height(x, z): number`, `Land.material(x, z): string`, re-exported as `Map.height`, `Map.material`. Tests: level heights at the named spots, water in bay, canal, gorge and lake, street ramps under 1:1 slope, pads flat.
2. **Gameplay moves** (`MapLayout.luau`, `Builder.luau`, `MapImage.luau`, `Waypoints.luau`): areas, halls, NPCs, nodes, spawn, roads, scatter. Tests: every goal reachable by road and dry; spawn inside town.
3. **Walls, stairs, bridges** (`Builder.luau`, `art/kit.py`): irregular wall on the town outline, retaining walls, stairs, canal and gorge bridges.
4. **Landmarks** (`art/landmarks.py`): castle keep, cathedral, guild hall, forge yard, library tower, lighthouse, docks, ships, windmills.
5. **Residences** (`art/residences.py`, `Map.buildings`): eight or more shapes with overhangs and arches, placed along streets at varied angles.
6. **Elderwood** (`art/trees.py`, `Map.scatter`): giant trees 150 to 300 studs, also a few inside the walls.
7. **Wild regions** (`art/wilds.py`, `Builder.luau`): bridge castle, cliff village, waterfalls, ruined sanctum, mesas dressing.
8. **Quests, minimap, playtest.**

Each task: failing test where logic changes, implement, `lune run tests/run`, `stylua --check`, `selene`, rebuild in Studio, screenshot, commit, show Jiro.
