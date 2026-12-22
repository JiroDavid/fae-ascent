--!nocheck
-- Applies the Forge performance pass in Edit through execute_luau (docs/PERF.md, "Forge optimisation results").
-- Same rules as src/server/Map/PerfPassForge.luau, which ForgeVibeBuild.build runs after a rebuild. Idempotent:
-- every changed part records its old value (Perf_CastShadow, Perf_CanTouch, Perf_CollisionFidelity) and
-- PerfPassForge.revert(what) puts them back. Works in chunks of 1000 parts with task.wait() between.
-- Levers can be applied one at a time:
--   PerfPassForge.run({ hidden = true, small = 1, occluded = true })   -- lever 1, shadow casters
--   PerfPassForge.run({ box = true, touch = true })                      -- lever 2, collision and touch flags
local Map = game:GetService("ServerScriptService").Server.Map
local PerfPassForge = require(Map.PerfPassForge)
return PerfPassForge.run()
