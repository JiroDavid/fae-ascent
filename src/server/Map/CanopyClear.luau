--!strict
-- Studio-only: trees are placed by trunk clearance, so a wide crown can still swallow a neighbour's roof.
-- This moves each tree whose leaves push into a roof away from that house (never the house), onto dry
-- ground off the streets, clear of doors, walls, stairs and other trunks; it shrinks the tree if no spot
-- works and, as a last resort, moves it into the backup folder.
local CanopyClear = {}

local CORNERS = {
	Vector3.new(1, 1, 1),
	Vector3.new(1, 1, -1),
	Vector3.new(1, -1, 1),
	Vector3.new(1, -1, -1),
	Vector3.new(-1, 1, 1),
	Vector3.new(-1, 1, -1),
	Vector3.new(-1, -1, 1),
	Vector3.new(-1, -1, -1),
}
local SOLID = { Trees = true, Walls = true, Stairs = true, Bridges = true, Houses = true, Canals = true, Landmarks = true }

local function box(parts: { BasePart }, shrink: number): (Vector3, Vector3)
	local mn, mx = Vector3.one * 1e9, Vector3.one * -1e9
	for _, p in parts do
		local half = p.Size * shrink / 2
		for _, c in CORNERS do
			local w = p.CFrame * (half * c)
			mn, mx = mn:Min(w), mx:Max(w)
		end
	end
	return mn, mx
end

type House = { rmn: Vector3?, rmx: Vector3?, fmn: Vector3, fmx: Vector3, door: any, out: any }

function CanopyClear.run(root: Instance, backup: Instance?): { [string]: number }
	local terrain = workspace.Terrain
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { terrain }
	local stats = { overlaps = 0, moved = 0, scaled = 0, removed = 0 }
	local houses: { House } = {}
	for _, fn in { "Houses", "Landmarks", "Stalls", "Shopfronts" } do
		local f = root:FindFirstChild(fn)
		if not f then
			continue
		end
		for _, h in (f :: Instance):GetChildren() do
			if not h:IsA("Model") then
				continue
			end
			local roof, col = {}, {}
			for _, d in h:GetDescendants() do
				if d:IsA("BasePart") then
					if d.Name == "Slate" then
						table.insert(roof, d)
					elseif d.CanCollide then
						table.insert(col, d)
					end
				end
			end
			if #col > 0 then
				local fmn, fmx = box(col, 1)
				local e: House = { fmn = fmn, fmx = fmx, door = h:GetAttribute("Door"), out = h:GetAttribute("Out") }
				if #roof > 0 then
					e.rmn, e.rmx = box(roof, 0.9)
				end
				table.insert(houses, e)
			end
		end
	end

	local function roofDepth(t: Model): (number, House?)
		local leaves = {}
		for _, d in t:GetDescendants() do
			if d:IsA("BasePart") and d.Name:match("^Leaves") then
				table.insert(leaves, d)
			end
		end
		if #leaves == 0 then
			return 0, nil
		end
		local mn, mx = box(leaves, 0.8)
		local worst, who = 0, nil
		for _, e in houses do
			local a, b = e.rmn, e.rmx
			if a and b and mx.X > a.X and mn.X < b.X and mx.Z > a.Z and mn.Z < b.Z and mx.Y > a.Y and mn.Y < b.Y then
				local d = math.min(mx.X - a.X, b.X - mn.X, mx.Z - a.Z, b.Z - mn.Z, mx.Y - a.Y, b.Y - mn.Y)
				if d > worst then
					worst, who = d, e
				end
			end
		end
		return worst, who
	end

	local function blocked(p: Vector3): boolean
		for _, e in houses do
			if p.X > e.fmn.X - 4 and p.X < e.fmx.X + 4 and p.Z > e.fmn.Z - 4 and p.Z < e.fmx.Z + 4 and p.Y < e.fmx.Y then
				return true
			end
			if typeof(e.door) == "Vector3" and typeof(e.out) == "Vector3" then
				local rel = p - e.door
				local f = rel:Dot(e.out)
				local s = rel - e.out * f
				if f > -1 and f < 10 and Vector3.new(s.X, 0, s.Z).Magnitude < 6 then
					return true
				end
			end
		end
		return false
	end

	local near = OverlapParams.new()
	near.FilterType = Enum.RaycastFilterType.Exclude
	local function trunkHits(t: Model): boolean
		local col = t:FindFirstChild("Collider", true)
		if not col or not col:IsA("BasePart") then
			return false
		end
		near.FilterDescendantsInstances = { t, terrain }
		for _, h in workspace:GetPartsInPart(col, near) do
			if h.CanCollide then
				local m = h:FindFirstAncestorOfClass("Model")
				local folder = if m and m.Parent then m.Parent.Name else ""
				if SOLID[folder] or h.Name == "Ramp" then
					return true
				end
			end
		end
		return false
	end

	-- the same doorway box the street builders check: a wide root or low branch must not reach into it
	local doorBox = OverlapParams.new()
	doorBox.FilterType = Enum.RaycastFilterType.Include
	local function inDoorway(t: Model): boolean
		doorBox.FilterDescendantsInstances = { t }
		local at = t:GetPivot().Position
		for _, e in houses do
			if typeof(e.door) == "Vector3" and typeof(e.out) == "Vector3" and (e.door - at).Magnitude < 80 then
				local turn = CFrame.lookAt(e.door, e.door + e.out)
				local centre = turn * Vector3.new(0, 3.9, -3.9)
				if #workspace:GetPartBoundsInBox(CFrame.new(centre) * turn.Rotation, Vector3.new(5.6, 6.6, 7.0), doorBox) > 0 then
					return true
				end
			end
		end
		return false
	end

	local trees = root:FindFirstChild("Trees")
	if not trees then
		return stats
	end
	local n = 0
	for _, t in (trees :: Instance):GetChildren() do
		if not t:IsA("Model") then
			continue
		end
		n += 1
		if n % 100 == 0 then
			task.wait()
		end
		local depth, who = roofDepth(t)
		if depth <= 2 or not who then
			continue
		end
		stats.overlaps += 1
		local pv = t:GetPivot()
		local g0 = workspace:Raycast(pv.Position + Vector3.new(0, 60, 0), Vector3.new(0, -140, 0), rays)
		local gy0 = if g0 then g0.Position.Y else pv.Y
		local hc = ((who.rmn :: Vector3) + (who.rmx :: Vector3)) / 2
		local away = Vector3.new(pv.X - hc.X, 0, pv.Z - hc.Z)
		away = if away.Magnitude < 0.1 then Vector3.xAxis else away.Unit
		local scale0 = t:GetScale()
		local done = false
		for _, k in { 1, 0.85, 0.72 } do
			t:ScaleTo(scale0 * k)
			for dist = 0, 30, 3 do
				for _, ang in { 0, 0.6, -0.6, 1.2, -1.2 } do
					if dist == 0 and ang ~= 0 then
						continue
					end
					local p = pv.Position + (CFrame.Angles(0, ang, 0) * away) * dist
					local gy = gy0
					if dist > 0 then
						local hit = workspace:Raycast(Vector3.new(p.X, p.Y + 60, p.Z), Vector3.new(0, -140, 0), rays)
						if not hit or hit.Material == Enum.Material.Water or hit.Material == Enum.Material.Cobblestone or hit.Normal.Y < 0.7 or blocked(hit.Position) then
							continue
						end
						gy = hit.Position.Y
					end
					t:PivotTo(pv.Rotation + Vector3.new(p.X, pv.Y + (gy - gy0), p.Z))
					if roofDepth(t) <= 1.5 and (dist == 0 or not (trunkHits(t) or inDoorway(t))) then
						done = true
						if dist > 0 then
							stats.moved += 1
						end
						if k < 1 then
							stats.scaled += 1
						end
						break
					end
				end
				if done then
					break
				end
			end
			if done then
				break
			end
			t:PivotTo(pv)
		end
		if not done then
			t:ScaleTo(scale0)
			t:PivotTo(pv)
			if backup then
				t:SetAttribute("QAReason", "canopy pushed into a house roof and no clear spot nearby")
				t.Parent = backup
				stats.removed += 1
			end
		end
	end
	return stats
end

return CanopyClear
