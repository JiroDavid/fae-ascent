# SlashFx: the shared slash and impact effects (2026-12-31)

`src/client/SlashFx.luau`. Not seen in Studio: every number is a starting point to be filmed.

All calls scale with `weight`, take the race's colour (`plain = true`: pale, unlit, for wood and iron), stay within
0.3 s, pool their beams and follow the Graphics level (Medium: fewer hairs, lines and rocks; Low: core, body and rim of
rings only, no torn edge, no impact frame, no afterimage).

```lua
local SlashFx = require(script.Parent.Parent:WaitForChild("SlashFx"))   -- from KitFx/<type>.luau
local Imbue = require(game:GetService("ReplicatedStorage").Shared.Rules.Imbue)
```

In a KitFx function `c` is the context (`FxContext`). Shared kits (dual blades, spear, light greatsword) take the race
from the caster, not from the kit:

```lua
local player = game:GetService("Players"):GetPlayerFromCharacter(c.char)
local race = player and player:GetAttribute("Race") :: string?
local look = { race = race, weight = SlashFx.weightOf(c.char, race) }
```

Abilities are always elemental: leave `plain` out. For a plain attack effect use `plain = Imbue.plain(c.char:GetAttribute("Make"))`.

## One example per call

| Call | Example |
|---|---|
| `weight(weapon, race)` | `SlashFx.weight("spear", "undra")` gives 1.05 (claws 0.7, greatsword and hammer 1.55) |
| `weightOf(char, race)` | `SlashFx.weightOf(c.char, "cindren")`, reads the player's WeaponType |
| `colours(race, plain)` | `local col = SlashFx.colours("zephyrin")` gives core, body, deep, rim, glow, elemental. Every `look` also takes `colours = col` |
| `hue(race)` | `SlashFx.hue("noxling")` |
| `level()` | `if SlashFx.level() ~= "Low" then ... end` |
| `slash(cf, s)` | arc no blade draws: `SlashFx.slash(c.cf, { radius = 7, from = 100, to = -100, race = race, weight = 1.3 })`. 0 degrees is ahead, positive right, flat in cf's XZ plane; tilt with `c.cf * CFrame.Angles(0, 0, math.rad(35))` |
| `path(places, out, width, o)` | through real tip places, oldest first, `out[i]` from hand to tip: `SlashFx.path({ p1, p2, p3 }, { d1, d2, d3 }, 2.2, look)` |
| `thrust(cf, length, o)` | from the hand on, along -Z: `SlashFx.thrust(c.hand(), 9, look)` (spear, rapier, closed umbrella) |
| `ring(cf, radius, o)` | across -Z of cf: `SlashFx.ring(CFrame.lookAlong(c.floor, Vector3.yAxis), 8, look)` |
| `speedLines(at, way, o)` | `SlashFx.speedLines(c.tip(), c.cf.LookVector, look)` |
| `impact(at, cut, strength, far, o)` | `SlashFx.impact(at, c.cf.RightVector, "heavy", not c.mine, look)`; "light", "heavy" (1 impact frame), "finisher" (2). Ordinary hits already get it from `ContactFx.play` |
| `frame(frames)` | `if c.mine then SlashFx.frame(2) end`, at most twice a second |
| `flash(model, o)` | `SlashFx.flash(victim, look)`; already called by `ContactFx.play` |
| `crack(at, size, o)` | `SlashFx.crack(c.floor, 7, look)`; false with no floor within 7 studs. `stay = 1.2` keeps it longer for a slam, the default is 0.3 |
| `after(char, o)` | `SlashFx.after(c.char, { race = race, copies = 3, apart = 0.05 })` on a dash, dodge or spin |

`look` also takes `time` (capped at `SlashFx.MOST` = 0.3) and `wait` (seconds before it starts).

## What happens without any call

- Blade ribbon (`BladeTrail`): rim, torn trailing edge and two loose hairs round the race's lanes for your own blade,
  width by weight, stands about 0.25 s (0.28 s for cindren and forgekin). Others' blades keep two lanes.
- Every hit (`ContactFx.play`): burst, cut line, victim flash, sparks; heavy adds cross flash, ring, speed lines,
  impact frame; a near straight thrust adds a ring; weight 1.3 and up cracks the ground on heavy hits.
- `Fx.slash` (and so `Fx.arc`, `wave`, `halo`) has a thin dark rim.

## Textures

`art/fx/night31/` (list in `UPLOAD.txt`). `SlashFx.TEX.torn` and `.line` use our brush until the ids are put in.

## Check

`lune run art/out/work/night31/slashfx/smoke` runs every call and the blade ribbon on fake instances. It shows that
nothing errors and that beams are reused, not how anything looks.
