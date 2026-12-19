--!strict
-- Studio-only: street props are placed at a square's or street's design height, and where the real
-- ground falls away under them they hang in the air. This lowers named standing props onto the
-- ground under their footprint; crystals and rocks are sunk a little so they read as grown in.
local PropSettle = {}

local SINK = { "Crystal", "Rock", "Basalt" }

local function sinks(name: string): boolean
	for _, s in SINK do
		if name:find(s) then
			return true
		end
	end
	return false
end

-- gap from the model's base to the ground: the centre for posts and stalls, the nearest corner for rocks
local function gap(m: Model, nearest: boolean): number?
	local cf, sz = m:GetBoundingBox()
	local base = cf.Position.Y - sz.Y / 2
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { m }
	params.RespectCanCollide = true
	local hx, hz = sz.X * 0.35, sz.Z * 0.35
	local offsets = if nearest
		then { Vector3.zero, Vector3.new(hx, 0, hz), Vector3.new(-hx, 0, hz), Vector3.new(hx, 0, -hz), Vector3.new(-hx, 0, -hz) }
		else { Vector3.zero }
	local best: number? = nil
	for _, o in offsets do
		local w = (cf * CFrame.new(o)).Position
		local hit = workspace:Raycast(Vector3.new(w.X, base + 0.3, w.Z), Vector3.new(0, -80, 0), params)
		if hit and hit.Material ~= Enum.Material.Water then
			local g = base - hit.Position.Y
			if best == nil or g < best then
				best = g
			end
		end
	end
	return best
end

-- names: the prop names to settle; maxDrop guards against dropping a prop off a ledge it really stands on
-- lift: props whose base ended up under a re-levelled surface (no ground found below) are raised onto it
function PropSettle.run(root: Instance, names: { [string]: boolean }, maxDrop: number?, lift: boolean?): { [string]: number }
	local limit = maxDrop or 40
	local out = { checked = 0, settled = 0, worst = 0, lifted = 0 }
	local n = 0
	for _, m in root:GetDescendants() do
		if m:IsA("Model") and names[m.Name] and not (m.Parent :: Instance):IsA("Model") then
			n += 1
			if n % 200 == 0 then
				task.wait()
			end
			out.checked += 1
			local sink = sinks(m.Name)
			local g = gap(m, sink)
			if g == nil and lift and not sink then
				local cf, sz = m:GetBoundingBox()
				local base = cf.Position.Y - sz.Y / 2
				local params = RaycastParams.new()
				params.FilterType = Enum.RaycastFilterType.Include
				params.FilterDescendantsInstances = { workspace.Terrain }
				local hit = workspace:Raycast(Vector3.new(cf.X, base + 7, cf.Z), Vector3.new(0, -7.2, 0), params)
				if hit then
					local up = hit.Position.Y - base + 0.05
					m:PivotTo(m:GetPivot() + Vector3.new(0, up, 0))
					out.lifted += 1
				end
				continue
			end
			if g and g > 0.6 and g <= limit then
				local _, sz = m:GetBoundingBox()
				local drop = g + (if sink then sz.Y * 0.18 else 0.05)
				m:PivotTo(m:GetPivot() - Vector3.new(0, drop, 0))
				local base = m:GetAttribute("Base")
				if typeof(base) == "number" then
					m:SetAttribute("Base", base - drop)
				end
				out.settled += 1
				out.worst = math.max(out.worst, g)
			end
		end
	end
	return out
end

PropSettle.FORGE = {
	FCrystalA = true,
	FCrystalB = true,
	FBrazier = true,
	FBrazierLow = true,
	FSLamp = true,
	FStall = true,
	Barrel = true,
	FCoal = true,
	Crate = true,
	FSScree = true,
	FBannerM = true,
	FBannerS = true,
	FGrind = true,
	FBoiler = true,
	FIngots = true,
	FTrough = true,
	FBench = true,
	FCart = true,
}

PropSettle.MOON = {
	MLamp = true,
	MCrystalA = true,
	MCrystalB = true,
	BushA = true,
	BushB = true,
	FlowersW = true,
	FlowersP = true,
}

PropSettle.ELDER = {
	EMossRockA = true,
	EMossRockB = true,
	EMossRockC = true,
	EStump = true,
	EFern = true,
	EGrass = true,
	ESMoss = true,
	ESMossB = true,
	EGlowShroom = true,
	ESGlowCaps = true,
	EPCrate = true,
}

return PropSettle
