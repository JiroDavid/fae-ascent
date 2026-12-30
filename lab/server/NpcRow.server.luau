--!strict
-- lab only: one of each role on the six block body in a row north of the spawn, at what they do, with what they work at.
-- workspace:SetAttribute("LabNpc", true) builds it, false takes it away. See docs/combat/BLOCK_NPC.md
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Tools = require(Shared.Data.NpcTools)
local NpcRigService = require(script.Parent.Server.Services.NpcRigService)

local NpcPlaces = require(script.Parent.Server.Services.NpcPlaces)

local AT = CFrame.new(0, 0, 100)
local GAP, DEEP = 8, 16

-- role, whose look, what he does (nil: what he does on the isles), what he does it at
type Place = { role: string, id: string, activity: string?, at: string? }
local ROWS: { { Place } } = {
	{
		{ role = "quest giver", id = "guide" },
		{ role = "villager", id = "corin" },
		{ role = "shopkeeper", id = "bessa", at = "counter" },
		{ role = "trainer", id = "varro" },
		{ role = "smith", id = "hilda", at = "anvil" },
		{ role = "guard", id = "tf_aster_1" },
		{ role = "sweeper", id = "tf_forge_5" },
		{ role = "porter", id = "tf_forge_1" },
		{ role = "reader", id = "elf_weaver" },
		{ role = "drinker", id = "dorrik" },
		{ role = "sitter", id = "selune", at = "bench" },
		{ role = "assassin trainer", id = "kaida" },
		{ role = "mage trainer", id = "mirelle" },
	},
	{
		{ role = "fisher", id = "tf_moon_2" },
		{ role = "gardener", id = "tf_elder_1" },
		{ role = "weaver", id = "tf_elder_6" },
		{ role = "lute player", id = "tf_elder_3" },
		{ role = "drummer", id = "wenna", activity = "drum" },
		{ role = "dancer", id = "tf_elder_8" },
		{ role = "crier", id = "tf_aster_8" },
		{ role = "merchant without a counter", id = "tf_forge_6", activity = "call" },
		{ role = "lantern lighter", id = "tf_moon_1" },
		{ role = "miner", id = "tf_forge_3", activity = "mine", at = "rock" },
		{ role = "cook", id = "cook" },
	},
}

local function prop(name: string, stand: CFrame, parent: Instance)
	-- the floor of a clip is 3 under the root
	local root = stand * CFrame.new(0, 3, 0)
	-- the name is what Services/NpcPlaces knows it by
	local model = Instance.new("Model")
	model.Name = name
	for _, piece in Tools.props[name] do
		local p = Instance.new("Part")
		p.Name = name
		p.Size = Vector3.new(piece.size[1], piece.size[2], piece.size[3])
		p.CFrame = root * CFrame.new(piece.at[1], piece.at[2], piece.at[3])
		p.Color = Color3.fromRGB(piece.colour[1], piece.colour[2], piece.colour[3])
		p.Anchored, p.Material = true, Enum.Material.SmoothPlastic
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = model
	end
	model.Parent = parent
end

local function folderNamed(name: string): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = workspace
	return f
end
-- they stay, client/NpcMotion watches the first
local folder, props = folderNamed("LabNpcs"), folderNamed("LabNpcProps")

local turn = 0
local function set()
	turn += 1
	local mine = turn
	folder:ClearAllChildren()
	props:ClearAllChildren()
	NpcPlaces.forget()
	if workspace:GetAttribute("LabNpc") ~= true then
		return
	end
	local posts: { { place: Place, post: CFrame } } = {}
	for r, row in ROWS do
		for i, place in row do
			-- they look back at the spawn
			local stand = AT * CFrame.new((i - (#row + 1) / 2) * GAP, 0, (r - 1) * DEEP)
			if place.at then
				prop(place.at, stand, props)
			end
			-- a sitter's post is in front of his seat, so that he faces out of it
			table.insert(
				posts,
				{ place = place, post = stand * CFrame.new(0, 0, if place.at == "bench" then -2 else 0) }
			)
		end
	end
	for _, one in posts do
		NpcRigService.lab(one.place.id, one.post, one.place.activity, one.place.role, folder)
		if mine ~= turn then
			return
		end
	end
	print(`Lab: {#folder:GetChildren()} block people in two rows at z {AT.Z}`)
end

if workspace:GetAttribute("LabNpc") == nil then
	workspace:SetAttribute("LabNpc", false)
end
workspace:GetAttributeChangedSignal("LabNpc"):Connect(set)
set()
