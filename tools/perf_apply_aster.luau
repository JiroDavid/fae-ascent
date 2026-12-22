--!nocheck
-- Aster optimisation pass (docs/PERF.md, "Aster optimisation results"). Paste into execute_luau (datamodel Edit).
-- Works in chunks of 1000 parts with task.wait between them; idempotent (parts that carry a Perf_<Property>
-- attribute are skipped) and reversible. The rules live in src/server/Map/AsterPerfPass.luau so a rebuild
-- (AsterRebuild.run) re-applies them.
--   LEVERS: which levers to apply; set MODE = "revert" to undo the same levers from the attributes.
local LEVERS = { shadow = true, fidelity = true, dedupe = true }
local MODE = "apply"

local Pass = require(game:GetService("ServerScriptService").Server.Map.AsterPerfPass)
local result = if MODE == "revert" then Pass.revert(LEVERS) else Pass.apply(LEVERS)
return game:GetService("HttpService"):JSONEncode(result)
