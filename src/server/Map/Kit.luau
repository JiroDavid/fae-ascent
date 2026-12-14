--!strict
-- places the Blender kit; templates live in ServerStorage.FaeKit, imported from art/out/kit.fbx
local ServerStorage = game:GetService("ServerStorage")

local Data = require(script.Parent.KitData)

local GLOW = Color3.fromRGB(196, 112, 58)

-- what you bump into, in the asset's own studs: size, centre, and whether it shows.
-- Shown ones sit just inside the walls so the camera stops at them too.
type Collider = { Vector3 | boolean }
local function house(eave: number): { Collider }
	local ground = 10.2
	local list: { Collider } = {
		{ Vector3.new(16.6, ground, 14.6), Vector3.new(0, ground / 2, 0), true },
		-- the two porch steps, walkable
		{ Vector3.new(5.6, 0.7, 2), Vector3.new(4, 0.35, -8.8), false },
		{ Vector3.new(6.4, 0.35, 1.2), Vector3.new(4, 0.17, -10.1), false },
		-- barrel by the door
		{ Vector3.new(1.8, 2.4, 1.8), Vector3.new(7.6, 1.2, -8.7), false },
	}
	if eave > ground then
		local size = Vector3.new(17.2, eave - ground, 15.9)
		table.insert(list, { size, Vector3.new(0, (eave + ground) / 2, 0), true })
	end
	return list
end

local COLLIDERS: { [string]: { Collider } } = {
	HouseA = house(18.6),
	HouseB = house(10.2),
	HouseC = house(27),
	Stall = { { Vector3.new(9.4, 3.3, 4.4), Vector3.new(0, 1.65, 0), false } },
	Barrel = { { Vector3.new(2.2, 3, 2.2), Vector3.new(0, 1.5, 0), false } },
	Lamp = { { Vector3.new(0.9, 11, 0.9), Vector3.new(0, 5.5, 0), false } },
	Bench = { { Vector3.new(6.2, 1.7, 1.7), Vector3.new(0, 0.85, 0), false } },
}

local templates: { [string]: MeshPart } = {}
local folder = ServerStorage:FindFirstChild("FaeKit")
if folder then
	for _, d in folder:GetDescendants() do
		if d:IsA("MeshPart") then
			templates[d.Name] = d
		end
	end
end

local Kit = {}

function Kit.has(name: string): boolean
	return templates[name .. "_Body"] ~= nil
end

-- origin is the ground point; the parts never collide unless the caller turns it on
function Kit.place(name: string, origin: CFrame, parent: Instance, scale: Vector3?): { [string]: MeshPart }
	local by = scale or Vector3.one
	local placed = {}
	for _, suffix in { "Body", "Roof", "Glow" } do
		local key = name .. "_" .. suffix
		local template = templates[key]
		if template then
			local p = template:Clone()
			p.Size = template.Size * by
			p.CFrame = origin * CFrame.new((Data :: { [string]: Vector3 })[key] * by)
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			if suffix == "Glow" then
				for _, child in p:GetChildren() do
					if child:IsA("SurfaceAppearance") then
						child:Destroy()
					end
				end
				p.TextureID, p.Material, p.Color, p.CastShadow = "", Enum.Material.Neon, GLOW, false
				p:SetAttribute("NightColor", GLOW)
				p:AddTag("NightLight")
			end
			p.Parent = parent
			placed[suffix] = p
		end
	end
	return placed
end

function Kit.collide(name: string, origin: CFrame, parent: Instance, scale: Vector3?)
	local by = scale or Vector3.one
	for _, c in COLLIDERS[name] or {} do
		local p = Instance.new("Part")
		p.Name = "Collider"
		p.Anchored = true
		p.Size = (c[1] :: Vector3) * by
		p.CFrame = origin * CFrame.new((c[2] :: Vector3) * by)
		p.Transparency = if c[3] then 0 else 1
		p.Color, p.Material = Color3.fromRGB(214, 200, 176), Enum.Material.SmoothPlastic
		p.CastShadow, p.CanTouch = false, false
		p.Parent = parent
	end
end

function Kit.solid(p: MeshPart, fidelity: Enum.CollisionFidelity)
	p.CollisionFidelity = fidelity
	p.CanCollide, p.CanQuery = true, true
end

return Kit
