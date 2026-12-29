--!strict
-- what a body holds in an act of Rules/Act: the models of art/acttools and art/items, or plain parts until the server
-- has loaded those (ItemAssets)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ActToolMeshes = require(Shared.Data.ActToolMeshes)
local ItemModel = require(Shared.ItemModel)

local ActProps = {}

-- on: the hand that works, the free one, or the ground in front of him (from the root). Left out it is the free hand of
-- an act of the arm and the working one of the others
type On = "tool" | "free" | "ground"
type Piece = {
	size: Vector3,
	at: CFrame,
	colour: Color3,
	material: Enum.Material?,
	shape: Enum.PartType?,
	on: On?,
}
type Tool = { mesh: string, on: On?, turn: CFrame?, glows: boolean? }
type Item = { id: string, scale: number, at: CFrame }
export type Built = { folder: Folder, alive: { { weld: Weld, at: CFrame } } }

local WOOD, IRON = Color3.fromRGB(110, 78, 52), Color3.fromRGB(112, 116, 124)
local HEMP, HOT = Color3.fromRGB(176, 160, 126), Color3.fromRGB(255, 128, 48)
-- a cylinder lies along its x, what a hand holds points along -z
local ALONG = CFrame.Angles(0, math.pi / 2, 0)
local ROUND = Enum.PartType.Cylinder
local METAL = Enum.Material.Metal
local function piece(x, y, z, at: CFrame, colour: Color3, material: Enum.Material?, on: any): Piece
	return { size = Vector3.new(x, y, z), at = at, colour = colour, material = material, on = on }
end
local function rod(length: number, wide: number, at: CFrame, colour: Color3, on: any): Piece
	return { size = Vector3.new(length, wide, wide), at = at * ALONG, colour = colour, shape = ROUND, on = on }
end
-- the hoop of the net hangs off the end of its haft. The hand that scoops has its palm up, so what is under the net is
-- on the upper side of the hand
local HOOP = -3.92
local OVER = CFrame.Angles(0, 0, math.pi)
local IN_NET = OVER * CFrame.new(0, -0.4, HOOP) * CFrame.Angles(0, 0.7, 0)
-- across both palms, as the clip fish holds them from its mark done on
local IN_HANDS =
	CFrame.fromMatrix(Vector3.new(0.48, -0.36, -0.38), Vector3.new(-0.76, -0.12, 0.64), Vector3.new(0.09, -0.99, -0.08))
local PROPS: { [string]: { Piece } } = {
	cup = {
		rod(0.8, 0.56, CFrame.new(0, 0, -0.4), WOOD),
		rod(0.1, 0.62, CFrame.new(0, 0, -0.7), IRON),
	},
	bread = { piece(0.38, 0.34, 0.62, CFrame.new(0, 0, -0.4), Color3.fromRGB(196, 146, 86)) },
	pickaxe = {
		rod(3.4, 0.24, CFrame.new(0, 0, -1.2), WOOD),
		piece(0.24, 2, 0.32, CFrame.new(0, 0, -2.7), IRON, METAL),
	},
	hammer = {
		rod(1.7, 0.2, CFrame.new(0, 0, -0.5), WOOD),
		piece(0.4, 0.8, 0.4, CFrame.new(0, 0, -1.25), IRON, METAL),
		-- the piece he works on, hot at the end
		piece(0.16, 0.16, 0.9, CFrame.new(0, 0, -0.55), IRON, METAL, "free"),
		piece(0.2, 0.18, 0.5, CFrame.new(0, 0, -1.2), HOT, Enum.Material.Neon, "free"),
		piece(0.9, 1.4, 0.9, CFrame.new(0.11, -2.3, -2.4), WOOD, Enum.Material.Wood, "ground"),
		piece(0.55, 0.4, 0.55, CFrame.new(0.11, -1.4, -2.4), IRON, METAL, "ground"),
		piece(1.5, 0.35, 0.65, CFrame.new(0.11, -1.03, -2.4), IRON, METAL, "ground"),
	},
	net = {
		rod(3.6, 0.17, CFrame.new(0, 0, -1.3), WOOD),
		piece(0.12, 0.12, 1.5, CFrame.new(0.7, 0, HOOP), WOOD),
		piece(0.12, 0.12, 1.5, CFrame.new(-0.7, 0, HOOP), WOOD),
		piece(1.5, 0.12, 0.12, CFrame.new(0, 0, HOOP + 0.75), WOOD),
		piece(1.5, 0.12, 0.12, CFrame.new(0, 0, HOOP - 0.75), WOOD),
		{
			size = Vector3.new(1.3, 0.55, 1.3),
			at = CFrame.new(0, 0.3, HOOP),
			colour = HEMP,
			material = Enum.Material.Fabric,
		},
	},
	carrot = { piece(0.28, 0.28, 0.95, CFrame.new(0, 0, -0.4), Color3.fromRGB(226, 126, 44)) },
	copper_ore = {
		piece(0.65, 0.55, 0.65, CFrame.new(0, 0, -0.45), Color3.fromRGB(184, 115, 51), Enum.Material.Slate),
	},
	river_fish = { piece(1.1, 0.42, 0.28, IN_HANDS, Color3.fromRGB(120, 160, 176)) },
	netted_fish = { piece(1.1, 0.42, 0.28, IN_NET, Color3.fromRGB(120, 160, 176)) },
}
PROPS.bowl, PROPS.goblet = PROPS.cup, PROPS.cup

-- the meshes of art/acttools, drawn in the frame of what holds them
local TOOLS: { [string]: { Tool } } = {
	cup = { { mesh = "mug" } },
	bowl = { { mesh = "tea_bowl" } },
	goblet = { { mesh = "wine_cup" } },
	bread = { { mesh = "bread", turn = OVER } },
	pickaxe = { { mesh = "pickaxe" } },
	net = { { mesh = "net", turn = OVER } },
	hammer = {
		{ mesh = "hammer" },
		{ mesh = "tongs", on = "free" },
		{ mesh = "hot", on = "free", glows = true },
		{ mesh = "anvil", on = "ground" },
	},
}
-- the models of the bag, smaller
local ITEMS: { [string]: Item } = {
	-- by its green, the tip down
	carrot = { id = "carrot", scale = 0.5, at = CFrame.new(0, -0.6, -0.3) * CFrame.Angles(0, 0, math.rad(32)) },
	copper_ore = { id = "copper_ore", scale = 0.42, at = CFrame.new(0, 0.2, -0.5) },
	river_fish = { id = "river_fish", scale = 0.6, at = IN_HANDS },
	netted_fish = { id = "river_fish", scale = 0.55, at = IN_NET },
}
local KICKS = { river_fish = true, netted_fish = true }

-- the same thing in the other hand
local function mirror(cf: CFrame): CFrame
	local x, y, z, a, b, c, d, e, f, g, h, i = cf:GetComponents()
	return CFrame.new(-x, y, z, a, -b, -c, -d, e, f, -g, h, i)
end
ActProps.mirror = mirror

type Loose = { part: BasePart, at: CFrame, on: On? }

local function tools(name: string): { Loose }?
	local set = TOOLS[name]
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local folder = meshes and meshes:FindFirstChild("ActTools")
	if not set or not folder then
		return nil
	end
	local out: { Loose } = {}
	for _, tool in set do
		local source, at = folder:FindFirstChild(tool.mesh), ActToolMeshes.at[tool.mesh]
		if not source or not source:IsA("MeshPart") or not at then
			return nil
		end
		local part = source:Clone()
		if tool.glows then
			part.TextureID, part.Color, part.Material = "", HOT, Enum.Material.Neon
		end
		local place = CFrame.new(at[1], at[2], at[3])
		table.insert(out, { part = part, at = if tool.turn then tool.turn * place else place, on = tool.on })
	end
	return out
end

local function item(name: string): { Loose }?
	local one = ITEMS[name]
	local part = one and ItemModel.prop(one.id)
	if not part then
		return nil
	end
	part.Size *= one.scale
	return { { part = part, at = one.at } }
end

local function plain(name: string): { Loose }
	local out: { Loose } = {}
	for _, one in PROPS[name] do
		local part = Instance.new("Part")
		part.Size, part.Color = one.size, one.colour
		part.Material = one.material or Enum.Material.SmoothPlastic
		part.Shape = one.shape or Enum.PartType.Block
		table.insert(out, { part = part, at = one.at, on = one.on })
	end
	return out
end

local near = RaycastParams.new()
near.FilterType = Enum.RaycastFilterType.Exclude
near.RespectCanCollide = true

-- armed: the weapon stays in the hand that works, so the free one holds the thing. lefty: his free hand is the right one
function ActProps.build(char: Model, names: { string }, armed: boolean, lefty: boolean): Built
	local hands: { [string]: Instance? } = {
		free = char:FindFirstChild(if lefty then "RightHand" else "LeftHand"),
		tool = char:FindFirstChild(if lefty then "LeftHand" else "RightHand"),
		ground = char:FindFirstChild("HumanoidRootPart"),
	}
	-- the anvil does not stand in a counter or a wall
	local root = hands.ground
	if root and root:IsA("BasePart") then
		near.FilterDescendantsInstances = { char }
		if workspace:Raycast(root.Position - Vector3.new(0, 1, 0), root.CFrame.LookVector * 3.2, near) then
			hands.ground = nil
		end
	end
	local folder = Instance.new("Folder")
	folder.Name = "ActProp"
	local built: Built = { folder = folder, alive = {} }
	for _, name in names do
		for _, one in tools(name) or item(name) or plain(name) do
			local part = one.part
			local hand = hands[one.on or (if armed then "free" else "tool")]
			if not (hand and hand:IsA("BasePart")) then
				part:Destroy()
				continue
			end
			local at = if lefty then mirror(one.at) else one.at
			part.CanCollide, part.CanQuery, part.CanTouch, part.Massless = false, false, false, true
			part.CastShadow, part.Anchored = true, false
			part.CFrame = hand.CFrame * at
			local weld = Instance.new("Weld")
			weld.Part0, weld.Part1, weld.C0 = hand, part, at
			weld.Parent = part
			part.Parent = folder
			if KICKS[name] then
				table.insert(built.alive, { weld = weld, at = at })
			end
		end
	end
	folder.Parent = char
	return built
end

-- a fish out of the water: quick beats, a rest, and again
function ActProps.move(built: Built, t: number)
	local much = 0.35 + 0.65 * math.max(math.sin(t * 5), 0)
	for _, one in built.alive do
		one.weld.C0 = one.at
			* CFrame.Angles(
				0.1 * math.sin(t * 19) * much,
				0.24 * math.sin(t * 31) * much,
				0.12 * math.sin(t * 23 + 1) * much
			)
	end
end

return ActProps
