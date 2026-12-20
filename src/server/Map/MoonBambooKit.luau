--!strict
-- Moonmere bamboo from art/moon_bamboo.py (asset 128492627015651): three culm variants, each split into Culm, Node
-- (rings and branches) and Leaf (folded leaf sprays). place(parent, foot, top, diameter, variant) stands one culm
-- from foot to top, stretched from the kit's 18-stud, 0.6-wide culm. Returns false if the asset is missing so the
-- caller keeps its block culm.
local InsertService = game:GetService("InsertService")

local MoonBambooKit = {}
MoonBambooKit.ASSET = 128492627015651

local H, D = 18, 0.6
local VARIANTS = { "BambooA", "BambooB", "BambooC" }
-- piece centres in the culm's frame (Roblox axes, studs), from the exported FBX
local CENTRES: { [string]: Vector3 } = {
	BambooA_Culm = Vector3.new(0.0044, 9, 0),
	BambooA_Node = Vector3.new(0.2391, 9.36, 0.2116),
	BambooA_Leaf = Vector3.new(0.1041, 11.4007, 0.0723),
	BambooB_Culm = Vector3.new(0.0049, 9, 0.0219),
	BambooB_Node = Vector3.new(0.0481, 9.36, -0.0826),
	BambooB_Leaf = Vector3.new(0.2028, 11.427, 0.0916),
	BambooC_Culm = Vector3.new(0.0085, 9, 0.002),
	BambooC_Node = Vector3.new(0.0047, 9.36, 0.0299),
	BambooC_Leaf = Vector3.new(-0.0651, 12.2845, 0.0849),
}
-- the grove's old culm green, its darker leaf green for nodes and leaves
local LOOK: { [string]: { any } } = {
	Culm = { Enum.Material.Wood, "5C8060" },
	Node = { Enum.Material.Wood, "426C58" },
	Leaf = { Enum.Material.LeafyGrass, "426C58" },
}

local kit: { [string]: MeshPart }? = nil
local function load(): { [string]: MeshPart }
	if kit then
		return kit
	end
	local found = {}
	local ok, model = pcall(function()
		return InsertService:LoadAsset(MoonBambooKit.ASSET)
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

function MoonBambooKit.place(parent: Instance, foot: Vector3, top: Vector3, diameter: number, variant: number): boolean
	local pieces = load()
	local name = VARIANTS[(variant - 1) % #VARIANTS + 1]
	if not pieces[name .. "_Culm"] then
		return false
	end
	local axis = top - foot
	local h = axis.Magnitude
	local sy, sx = h / H, diameter / D
	-- the culm's up axis along foot->top, turned about it by the variant so neighbours do not repeat
	local up = axis.Unit
	local right = up:Cross(Vector3.zAxis).Magnitude > 0.01 and up:Cross(Vector3.zAxis).Unit or Vector3.xAxis
	local base = CFrame.fromMatrix(foot, right, up) * CFrame.Angles(0, variant * 2.1, 0)
	for kind, look in LOOK do
		local src = pieces[name .. "_" .. kind]
		if src then
			local p = src:Clone()
			p.Name = kind
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[1]
			p.Color = Color3.fromHex(look[2])
			p.CastShadow = true
			-- one sideways scale for every piece so node rings hug the culm and leaves stay on their branches
			local sxz = sx
			p.Size = Vector3.new(src.Size.X * sxz, src.Size.Y * sy, src.Size.Z * sxz)
			local c = CENTRES[name .. "_" .. kind]
			p.CFrame = base * CFrame.new(c.X * sxz, c.Y * sy, c.Z * sxz)
			p.Parent = parent
		end
	end
	return true
end

return MoonBambooKit
