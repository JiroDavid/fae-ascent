--!strict
-- the effects of the forgekin kit. Data/Kits/forgekin.luau names them (fx = "swing") and Casts.luau calls them, for your own
-- moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
-- STUB: plain shapes that every race shares, replace them
local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local SkillForms = require(Client:WaitForChild("SkillForms"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local forgekin = {}

function forgekin.swing(c: Context)
	Fx.arc(
		c.cf * CFrame.new(0, 0.3, -1),
		math.min(c.move.range, 12) * 0.55,
		if c.count % 2 == 0 then -30 else 30,
		c.colour,
		1.6,
		nil,
		0.22
	)
end

function forgekin.cast(c: Context)
	SkillForms.play(c.cf, c.move, 1 + c.reach, c.index, c.count)
end

return forgekin
