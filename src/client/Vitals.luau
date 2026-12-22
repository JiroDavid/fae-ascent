--!strict
-- lets combat spend from the stamina bar that Movement.client keeps
local Vitals = {
	-- set by Movement.client: takes the amount before the skill tree's discount, false when there is not enough
	spend = nil :: ((number) -> boolean)?,
}

return Vitals
