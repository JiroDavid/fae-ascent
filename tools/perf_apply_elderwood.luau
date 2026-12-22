--!nocheck
-- Applies the Elderwood performance pass in Edit (docs/PERF.md, "Elderwood optimisation results"). Paste through
-- execute_luau (datamodel Edit) after Rojo has synced src/server/Map/PerfPassElderwood.luau. Idempotent, yields every
-- 1000 parts. To revert: require(game.ServerScriptService.Server.Map.PerfPassElderwood).revert()  -- or "shadow" etc.
local Stats = game:GetService("Stats")
local Pass = require(game.ServerScriptService.Server.Map.PerfPassElderwood)

local function mem()
	local t = {}
	for _, tag in { "PhysicsCollision", "PhysicsParts", "BaseParts" } do
		local ok, v = pcall(function()
			return Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag[tag])
		end)
		t[#t + 1] = string.format("%s=%.0f", tag, ok and v or -1)
	end
	return table.concat(t, " ")
end

local before = mem()
local r = Pass.run(Pass.DEFAULT)
return string.format(
	"parts=%d shadow=%d touch=%d box=%d | mem before %s | after %s",
	r.parts,
	r.shadow,
	r.touch,
	r.box,
	before,
	mem()
)
