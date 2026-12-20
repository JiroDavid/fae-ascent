--!strict
-- Moonmere open pavilions from art/moon_pavilions.py (asset 112815283031823): the Shadow Dojo (18 x 11), the
-- Undra water pavilion (13 x 9) and the bell pavilion (8 x 8). dress(m, floorCF, name) lays the Blender frame, roof
-- and (for the bell pavilion) bell over the block pavilion in m: block posts, slab roofs and the bell stay as invisible
-- colliders, block beams, ridges and the striker go. floorCF is the old floor slab's CFrame. Returns pieces placed (0 if
-- the asset will not load; nothing is changed then).
local InsertService = game:GetService("InsertService")

local MoonPavilionKit = {}
MoonPavilionKit.ASSET = 112815283031823

local CENTRES: { [string]: Vector3 } = {
	PavDojo_Frame = Vector3.new(0, 7.3731, 0),
	PavDojo_Black = Vector3.new(0, 7.7225, 0),
	PavDojo_Roof = Vector3.new(0, 11.8818, 0),
	PavWater_Frame = Vector3.new(0, 6.5744, 0),
	PavWater_Black = Vector3.new(0, 6.9225, 0),
	PavWater_Roof = Vector3.new(0, 10.6863, 0),
	PavBell_Frame = Vector3.new(-0.2578, 6.2243, 0),
	PavBell_Black = Vector3.new(0, 6.5725, 0),
	PavBell_Roof = Vector3.new(0, 10.0906, 0),
	PavBell_Bell = Vector3.new(0, 5.2625, 0),
	PavBell_Rope = Vector3.new(-2.9, 6.39, 0),
}
local LOOK: { [string]: { any } } = {
	Frame = { Enum.Material.Wood, "4E3836" },
	Black = { Enum.Material.Slate, "2E283A" },
	Roof = { Enum.Material.Slate, "" },
	Bell = { Enum.Material.Metal, "606862" },
	Rope = { Enum.Material.Fabric, "282640" },
}
local HIDE = { Post = true, Roof = true, Bell = true }
local DROP = { Beam = true, Ridge = true, Striker = true }

local kit: { [string]: MeshPart }? = nil
local function load(): { [string]: MeshPart }
	if kit then
		return kit
	end
	local found = {}
	local ok, model = pcall(function()
		return InsertService:LoadAsset(MoonPavilionKit.ASSET)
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

function MoonPavilionKit.dress(m: Instance, floorCF: CFrame, name: string): number
	local pieces = load()
	if not pieces[name .. "_Roof"] then
		return 0
	end
	local roofColour = Color3.fromHex("585484")
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if d.Name == "Roof" then
				roofColour = d.Color
			end
			if HIDE[d.Name] then
				d.Transparency = 1
				d.CastShadow = false
				d.Name = "PavCollider" .. d.Name
			elseif DROP[d.Name] then
				d:Destroy()
			end
		end
	end
	local n = 0
	for kind, look in LOOK do
		local src = pieces[name .. "_" .. kind]
		if src then
			local p = src:Clone()
			p.Name = "Pav" .. kind
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[1]
			p.Color = if kind == "Roof" then roofColour else Color3.fromHex(look[2])
			p.CFrame = floorCF * CFrame.new(CENTRES[name .. "_" .. kind])
			p.Parent = m
			n += 1
		end
	end
	return n
end

return MoonPavilionKit
