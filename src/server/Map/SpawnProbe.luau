--!strict
-- the built world as Rules/SpawnCheck asks for it
local Services = script.Parent.Parent.Services
local ground = require(Services.Ground)
local SpawnCheck = require(game:GetService("ReplicatedStorage").Shared.Rules.SpawnCheck)

local UP = Vector3.yAxis
local SKY, DEEP = 700, 900
-- people and what is made for a fight are no part of the world
local BODIES = { "Mobs", "Dummies", "Npcs", "MobSpots", "Routes" }

local SpawnProbe = {}

function SpawnProbe.world(): SpawnCheck.World
	local solid, wet = RaycastParams.new(), RaycastParams.new()
	local out: { Instance } = {}
	for _, name in BODIES do
		local found = workspace:FindFirstChild(name)
		if found then
			table.insert(out, found)
		end
	end
	for _, player in game:GetService("Players"):GetPlayers() do
		if player.Character then
			table.insert(out, player.Character)
		end
	end
	for _, params in { solid, wet } do
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = out
		params.RespectCanCollide = true
	end
	solid.IgnoreWater = true

	return {
		ground = function(x, z)
			local y, found = ground(x, z)
			if not found then
				return nil, 0, false
			end
			local hit = workspace:Raycast(Vector3.new(x, y + 0.5, z), UP * -1, solid)
			if not hit then
				return y, 1, true
			end
			-- Aster's foundation holds the city wall as well, and MobService would stand on top of it
			return y, hit.Normal.Y, string.find(hit.Instance.Name, "Wall", 1, true) == nil
		end,
		top = function(x, z)
			local hit = workspace:Raycast(Vector3.new(x, SKY, z), UP * -DEEP, solid)
			return hit and hit.Position.Y
		end,
		water = function(x, z)
			-- against the bottom and not against ground(), which stops at the surface as MobService does
			local hit = workspace:Raycast(Vector3.new(x, SKY, z), UP * -DEEP, wet)
			if not hit or hit.Material ~= Enum.Material.Water then
				return nil
			end
			local bottom = workspace:Raycast(hit.Position, UP * -DEEP, solid)
			return if bottom then hit.Position.Y - bottom.Position.Y else math.huge
		end,
		solid = function(x, y, z, radius, height)
			-- up through the body, then across it from both sides: a cast does not see what it starts in
			local slab = Vector3.new(radius * 1.4, 0.2, radius * 1.4)
			if workspace:Blockcast(CFrame.new(x, y + 1.2, z), slab, UP * math.max(height - 1.3, 0.5), solid) then
				return true
			end
			local middle = Vector3.new(x, y + math.max(height / 2, 1.5), z)
			for i = 0, 7 do
				local angle = i * math.pi / 4
				local side = Vector3.new(math.cos(angle), 0, math.sin(angle)) * (radius + 0.5)
				if workspace:Raycast(middle + side, side * -2, solid) then
					return true
				end
			end
			return false
		end,
	}
end

return SpawnProbe
