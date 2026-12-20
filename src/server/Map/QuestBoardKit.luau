--!strict
-- Landing quest boards from art/quest_boards.py (asset 81069227637688): one MeshPart per surface kind, each with a real
-- material and the homeland's tint. place(style, parent, cf) puts a board with its base centre on the ground at cf,
-- notices facing cf.LookVector. Timber and stone collide; paper, seals, cords and lanterns do not.
local InsertService = game:GetService("InsertService")

local QuestBoardKit = {}
QuestBoardKit.ASSET = 81069227637688

-- piece centres in the board's own frame (studs), from the exported FBX
local CENTRES: { [string]: Vector3 } = {
	QBForge_Glow = Vector3.new(-5.6, 7.65, -1.2),
	QBForge_Iron = Vector3.new(-0.48, 5.68, -0.58),
	QBForge_Paper = Vector3.new(0.2234, 5.3498, -0.2944),
	QBForge_Roof = Vector3.new(0, 10.05, -0.0534),
	QBForge_Seal = Vector3.new(0.2, 4.7214, -0.27),
	QBForge_Stone = Vector3.new(-0.0312, 0.5796, 0),
	QBForge_Timber = Vector3.new(0, 5.9, 0),
	QBMoon_Cord = Vector3.new(0, 5.3786, -0.815),
	QBMoon_Glow = Vector3.new(0, 8.05, -1.4),
	QBMoon_Paper = Vector3.new(-0.085, 5.5135, -0.2),
	QBMoon_Roof = Vector3.new(0, 9.8615, -0.0465),
	QBMoon_Stone = Vector3.new(0, 0.7, 0),
	QBMoon_Timber = Vector3.new(0, 4.7901, -0.6925),
}

-- Forge: ember timber, basalt, corroded iron, the Forge roof red, parchment, ember wax. Moonmere: dark cedar, violet
-- tiles, cool paper, blue-violet cords, warm lantern paper (the old board's colours).
local LOOK: { [string]: { [string]: { any } } } = {
	QBForge = {
		Timber = { Enum.Material.Wood, "785642", true },
		Stone = { Enum.Material.Basalt, "4A4442", true },
		Iron = { Enum.Material.CorrodedMetal, "3A3634", false },
		Roof = { Enum.Material.Slate, "983E30", true },
		Paper = { Enum.Material.Cardboard, "D6BE96", false },
		Seal = { Enum.Material.SmoothPlastic, "B5452A", false },
		Glow = { Enum.Material.Neon, "FFB060", false },
	},
	QBMoon = {
		Timber = { Enum.Material.Wood, "5E4640", true },
		Stone = { Enum.Material.Slate, "6E6A78", true },
		Roof = { Enum.Material.Slate, "585484", true },
		Cord = { Enum.Material.Fabric, "282640", false },
		Paper = { Enum.Material.Cardboard, "D6C8AA", false },
		Glow = { Enum.Material.Neon, "ECB67A", false },
	},
}

local kit: { [string]: MeshPart }? = nil
local function load(): { [string]: MeshPart }
	if kit then
		return kit
	end
	local found = {}
	local model = InsertService:LoadAsset(QuestBoardKit.ASSET)
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			found[d.Name] = d
		end
	end
	kit = found
	return found
end

function QuestBoardKit.place(style: string, parent: Instance, cf: CFrame): number
	local pieces = load()
	local n = 0
	for kind, look in LOOK[style] do
		local name = style .. "_" .. kind
		local src = pieces[name]
		if src then
			local p = src:Clone()
			p.Name = name
			p.Anchored = true
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[1]
			p.Color = Color3.fromHex(look[2])
			p.CanCollide = look[3]
			p.CanQuery = look[3]
			p.CastShadow = kind ~= "Glow"
			p.CFrame = cf * CFrame.new(CENTRES[name])
			p.Parent = parent
			n += 1
		end
	end
	return n
end

return QuestBoardKit
