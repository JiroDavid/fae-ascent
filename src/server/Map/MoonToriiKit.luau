--!strict
-- Moonmere torii from art/moon_torii.py (asset 114993496426378): three sizes, each split into Lacquer, Black and Stone
-- MeshParts. place(cf, span, height, parent) picks the size whose proportions are closest and stretches it to the
-- requested pillar spacing and lintel height; cf sits on the ground between the pillars. The stone feet reach 2.2
-- studs under the ground so gates on slopes never float. Returns the number of pieces placed (0 if the asset is
-- missing, so callers keep their block fallback).
local InsertService = game:GetService("InsertService")

local MoonToriiKit = {}
MoonToriiKit.ASSET = 114993496426378

-- s: half the foot spacing of the old block gates, top: lintel (shimaki) height the old block gates used, centres per piece (studs)
local SIZES: { [string]: { s: number, top: number, centres: { [string]: Vector3 } } } = {
	ToriiL = { s = 7.5, top = 14.0, centres = { Lacquer = Vector3.new(0, 8.2372, 0), Black = Vector3.new(0, 8.9005, 0), Stone = Vector3.new(0, -0.6875, 0) } },
	ToriiS = { s = 6.8, top = 10.5, centres = { Lacquer = Vector3.new(0, 6.413, 0), Black = Vector3.new(0, 7.0236, 0), Stone = Vector3.new(0, -0.6875, 0) } },
	ToriiK = { s = 6.5, top = 12.0, centres = { Lacquer = Vector3.new(0, 7.1304, 0), Black = Vector3.new(0, 7.7235, 0), Stone = Vector3.new(0, -0.6875, 0) } },
}

-- Moonmere lacquer and dark lacquer (the old gate colours), and the violet stone of the Moonmere roofs
local LOOK: { [string]: { any } } = {
	Lacquer = { Enum.Material.Wood, "683458" },
	Black = { Enum.Material.Wood, "2E283A" },
	Stone = { Enum.Material.Slate, "585484" },
}

local kit: { [string]: MeshPart }? = nil
local function load(): { [string]: MeshPart }
	if kit then
		return kit
	end
	local found = {}
	local ok, model = pcall(function()
		return InsertService:LoadAsset(MoonToriiKit.ASSET)
	end)
	if ok and model then
		for _, d in model:GetDescendants() do
			if d:IsA("MeshPart") then
				found[d.Name] = d
			end
		end
	end
	kit = found
	return found
end

function MoonToriiKit.pick(span: number, height: number): string
	local best, score = "ToriiS", math.huge
	for name, z in SIZES do
		local e = math.abs(math.log((height / span) / (z.top / (z.s * 2))))
		if e < score then
			best, score = name, e
		end
	end
	return best
end

function MoonToriiKit.place(cf: CFrame, span: number, height: number, parent: Instance): number
	local pieces = load()
	local name = MoonToriiKit.pick(span, height)
	local z = SIZES[name]
	local sx, sy = span / (z.s * 2), height / z.top
	local n = 0
	for kind, look in LOOK do
		local src = pieces[name .. "_" .. kind]
		if src then
			local p = src:Clone()
			p.Name = "Torii" .. kind
			p.Anchored = true
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[1]
			p.Color = Color3.fromHex(look[2])
			-- a mesh hull would close the gateway, so the meshes never collide; invisible pillars below do
			p.CanCollide = false
			p.CanQuery = false
			-- stone keeps its height so the buried depth stays the same whatever the gate height
			local ky = if kind == "Stone" then 1 else sy
			p.Size = Vector3.new(src.Size.X * sx, src.Size.Y * ky, src.Size.Z * sx)
			local c = z.centres[kind]
			p.CFrame = cf * CFrame.new(c.X * sx, c.Y * ky, c.Z * sx)
			p.Parent = parent
			n += 1
		end
	end
	if n > 0 then
		for _, side in { -1, 1 } do
			local c = Instance.new("Part")
			c.Name = "ToriiCollider"
			c.Shape = Enum.PartType.Cylinder
			c.Size = Vector3.new(height, span * 0.075 + 0.3, span * 0.075 + 0.3)
			c.CFrame = cf * CFrame.new(side * span / 2 * 0.985, height / 2, 0) * CFrame.Angles(0, 0, math.pi / 2)
			c.Anchored = true
			c.Transparency = 1
			c.CanTouch = false
			c.CastShadow = false
			c.Parent = parent
		end
	end
	return n
end

return MoonToriiKit
