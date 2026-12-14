--!strict
-- places the Blender kit; templates live in ServerStorage.FaeKit, imported from art/out/kit.fbx
local ServerStorage = game:GetService("ServerStorage")

local Data = require(script.Parent.KitData)

local GLOW = Color3.fromRGB(196, 112, 58)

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

function Kit.solid(p: MeshPart, fidelity: Enum.CollisionFidelity)
	p.CollisionFidelity = fidelity
	p.CanCollide, p.CanQuery = true, true
end

return Kit
