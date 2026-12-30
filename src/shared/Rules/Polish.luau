--!strict
-- one switch for the whole graphics pass, so before and after can be compared in the same session:
-- workspace:SetAttribute("GraphicsLook", "old") shows the game without it, "new" or unset shows it
local Polish = {}

Polish.ATTRIBUTE = "GraphicsLook"

function Polish.on(value: unknown): boolean
	return value ~= "old"
end

return Polish
