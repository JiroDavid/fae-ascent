--!strict
-- Studio-only: later terrain passes (ground cover, paint, dressing) can heap soil back over stair
-- flights, because FillBlock rounds to the 4 stud grid. This clears any terrain left above each
-- stair ramp's tread so the steps stay visible and walkable.
local StairClear = {}

local function tread(ramp: BasePart): (boolean, number, number)
	local cf, s = ramp.CFrame, ramp.Size
	local useZ = math.abs(cf.LookVector.Y) > math.abs(cf.RightVector.Y)
	return useZ, (if useZ then s.Z else s.X) / 2, (if useZ then s.X else s.Z) / 2
end

function StairClear.ramp(ramp: BasePart): number
	local terrain = workspace.Terrain
	local cf, s = ramp.CFrame, ramp.Size
	local useZ, hl, hw = tread(ramp)
	hl += 0.5
	hw += 1.5
	local reach = math.max(hl, hw) + 6
	local region = Region3.new(cf.Position - Vector3.new(reach, reach, reach), cf.Position + Vector3.new(reach, reach + 10, reach))
		:ExpandToGrid(4)
	local mats, occ = terrain:ReadVoxels(region, 4)
	local low = region.CFrame.Position - region.Size / 2
	local cleared = 0
	for x = 1, mats.Size.X do
		for y = 1, mats.Size.Y do
			for z = 1, mats.Size.Z do
				local m = mats[x][y][z]
				if m ~= Enum.Material.Air and m ~= Enum.Material.Water then
					local at = low + Vector3.new((x - 0.5) * 4, (y - 0.5) * 4, (z - 0.5) * 4)
					local lp = cf:PointToObjectSpace(at)
					local along = if useZ then lp.Z else lp.X
					local across = if useZ then lp.X else lp.Z
					if math.abs(along) <= hl and math.abs(across) <= hw then
						local surface = cf * Vector3.new(lp.X, s.Y / 2, lp.Z)
						if at.Y - surface.Y > -0.5 then
							mats[x][y][z] = Enum.Material.Air
							occ[x][y][z] = 0
							cleared += 1
						end
					end
				end
			end
		end
	end
	if cleared > 0 then
		terrain:WriteVoxels(region, 4, mats, occ)
	end
	return cleared
end

-- clears every Ramp collider under the given folders; returns how many ramps needed it
function StairClear.run(folders: { Instance }): number
	local fixed = 0
	for _, folder in folders do
		for _, ramp in folder:GetChildren() do
			if ramp:IsA("BasePart") and ramp.Name == "Ramp" then
				local s = ramp.Size
				local useZ = tread(ramp)
				workspace.Terrain:FillBlock(
					ramp.CFrame * CFrame.new(0, s.Y / 2 + 6 - 0.6, 0),
					if useZ then Vector3.new(s.X + 2, 12, s.Z + 1) else Vector3.new(s.X + 1, 12, s.Z + 2),
					Enum.Material.Air
				)
				if StairClear.ramp(ramp) > 0 then
					fixed += 1
				end
			end
		end
	end
	return fixed
end

return StairClear
