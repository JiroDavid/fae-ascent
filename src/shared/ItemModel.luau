--!strict
-- turns a look into parts, for the player's hand on the server and for pictures in the bag.
-- everything that is not a weapon is one mesh out of art/items: ItemModel.prop
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemMeshes = require(script.Parent.Data.ItemMeshes)
local Items = require(script.Parent.Data.Items)
local Looks = require(script.Parent.Data.Looks)
local Relics = require(script.Parent.Data.Relics)
local WeaponMeshes = require(script.Parent.Data.WeaponMeshes)
local HeldWeapons = require(script.Parent.Data.HeldWeapons)
local WeaponStandIns = require(script.Parent.Data.WeaponStandIns)

local GRIP = CFrame.new(0, -0.05, 0)
-- the importer turns every model half way round
local IMPORT_TURN = CFrame.Angles(0, math.pi, 0)
local GLOWS = { water = true, ember = true }
-- which shape an umbrella or a fan has when nothing moves it
local RESTS: { [string]: string } = { umbrella = "closed", fan = "open" }
-- the weapons with a flat blade: how thick (a little more than the mesh, to show on both faces) and how wide the line
-- down a relic's is
local BLADES: { [string]: { number } } = {
	blade = { 0.23, 0.14 },
	greatsword = { 0.38, 0.24 },
	rapier = { 0.17, 0.07 },
	dual_blades = { 0.23, 0.14 },
	katana = { 0.23, 0.14 },
	light_greatsword = { 0.38, 0.24 },
	sword_shield = { 0.25, 0.14 },
}

-- full: a mesh made at full size, which WeaponTypes.scale must leave alone
export type Built = { part: BasePart, offset: CFrame, left: boolean, full: boolean? }

-- the first tier is plain steel (owner, 2027-01-02: no wooden weapons any more). It is still called "wood" in the saves
-- and the numbers, and borrows the iron models until it has simple ones of its own
local function modelTier(tier: string): string
	return if tier == "wood" then "iron" else tier
end

local ItemModel = {}

function ItemModel.look(id: string): Looks.Look?
	local item = Items[id]
	return item and item.weaponType and Looks.weapons[item.weaponType]
end

-- the model of a material, a meal, a drink or a story item, nil until the server has put it there (ItemAssets).
-- it looks to -z and is about 2.2 studs long
function ItemModel.prop(id: string): MeshPart?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local folder = meshes and meshes:FindFirstChild("Items")
	local item = Items[id]
	local drawn = item and item.look or id
	local source = folder and ItemMeshes.size[drawn] and folder:FindFirstChild(drawn)
	return if source and source:IsA("MeshPart") then source:Clone() else nil
end

local function finish(paint: string): Enum.Material
	if GLOWS[paint] then
		return Enum.Material.Neon
	elseif paint == "grip" then
		return Enum.Material.Fabric
	elseif Looks.PAINT.any[paint] then
		return Enum.Material.SmoothPlastic
	end
	return Enum.Material.Wood
end

-- the handmade wooden models, or nil until every mesh of the weapon has been imported
local function carved(weaponType: string, both: boolean?, lefty: boolean?): { Built }?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local folder = meshes and meshes:FindFirstChild("WoodenWeapons")
	local entries = WeaponMeshes[WeaponStandIns.meshes[weaponType] or weaponType]
	if not folder or not entries then
		return nil
	end
	local out: { Built } = {}
	for _, entry in entries do
		local source = folder:FindFirstChild(entry.mesh)
		if not source or not source:IsA("MeshPart") then
			return nil
		end
		for _, left in if both then { false, true } else { lefty == true or entry.left == true } do
			local part = source:Clone()
			part.Anchored = false
			part.Size = Vector3.new(entry.size[1], entry.size[2], entry.size[3])
			part.Material = Enum.Material.SmoothPlastic
			if GLOWS[entry.paint] then
				local paint = Looks.PAINT.any[entry.paint]
				part.TextureID = ""
				part.Color = Color3.fromRGB(paint[1], paint[2], paint[3])
				part.Material = Enum.Material.Neon
			end
			local offset = GRIP * CFrame.new(entry.at[1], entry.at[2], entry.at[3]) * IMPORT_TURN
			table.insert(out, { part = part, offset = offset, left = left })
		end
	end
	return out
end

-- the models of a boss's set stand in Data/SetWeapons, once it is written
local function setData(): any
	local found = script.Parent.Data:FindFirstChild("SetWeapons")
	return found and require(found) :: any
end

local function folderOf(own: string?): Instance?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	-- a set's weapons are finished templates with their SurfaceAppearance (tools/weapon_studio.luau): a game script
	-- cannot put maps on a mesh
	return meshes and meshes:FindFirstChild(if own then "SetWeapons" else "HeldWeapons")
end

-- the parts of these rows, or nil unless every one of their templates is in the place
local function assemble(entries: { HeldWeapons.Mesh }?, both: boolean?, lefty: boolean?, own: string?): { Built }?
	local folder = folderOf(own)
	if not folder or not entries or #entries == 0 then
		return nil
	end
	local sources: { MeshPart } = {}
	local paired = false
	for i, entry in entries do
		local source = folder:FindFirstChild(entry.mesh)
		if not source or not source:IsA("MeshPart") then
			return nil
		end
		if own and not source:FindFirstChildWhichIsA("SurfaceAppearance") then
			return nil
		end
		sources[i] = source
		paired = paired or entry.left == true
	end
	local out: { Built } = {}
	for i, entry in entries do
		-- a pair with a mesh of its own for the left hand is not doubled
		for _, left in if both and not paired then { false, true } else { lefty == true or entry.left == true } do
			local part = sources[i]:Clone()
			part.Anchored = false
			part.Size = Vector3.new(entry.size[1], entry.size[2], entry.size[3])
			if entry.glow then
				part.TextureID = ""
				part.Color = Color3.fromRGB(HeldWeapons.GLOW[1], HeldWeapons.GLOW[2], HeldWeapons.GLOW[3])
				part.Material = Enum.Material.Neon
			else
				part.Color = Color3.new(1, 1, 1)
				part.Material = Enum.Material.SmoothPlastic
				if entry.texture then
					part.TextureID = entry.texture
				end
			end
			if entry.form then
				-- client/Body6 shows one shape at a time; a picture shows the one it rests in
				part:SetAttribute("Form", entry.form)
				part.Transparency = if entry.form == RESTS[entry.mesh:match("^HW_(%a+)") or ""] then 0 else 1
			end
			table.insert(out, {
				part = part,
				offset = GRIP * CFrame.new(entry.at[1], entry.at[2], entry.at[3]),
				left = left,
				full = entry.full,
			})
		end
	end
	return out
end

-- the Blender weapons with their baked maps, or nil until every mesh is in the place. The newest mesh first, then the
-- old one, then that of the weapon it stands in for
local function held(weaponType: string, tier: string, both: boolean?, lefty: boolean?, own: string?): { Built }?
	local data = if own then setData() else HeldWeapons :: any
	if not data then
		return nil
	end
	local key = own or modelTier(tier)
	local stand = WeaponStandIns.meshes[weaponType] or weaponType
	local function from(set: any): { Built }?
		return set and assemble(set[key], both, lefty, own)
	end
	local made = from(data.night[weaponType]) or from(data.types[weaponType])
	-- none of a set's old models fits a pair, those stay with fae
	if not made and stand ~= weaponType and not (own and both) then
		made = from(data.types[stand])
	end
	return made
end

local function plainly(id: string, tierOverride: string?): { Built }
	local item, look = Items[id], ItemModel.look(id)
	local out: { Built } = {}
	if not item or not look then
		return out
	end
	local tier = tierOverride or item.tier or "any"
	if item.weaponType then
		-- its own model if it has one, else the one of its tier
		if item.set and not tierOverride then
			local own = held(item.weaponType, tier, look.both, look.lefty, item.set)
			if own then
				return own
			end
		end
		local made = held(item.weaponType, tier, look.both, look.lefty)
		if made then
			return made
		end
	end
	local made = if tier == "wood" and item.weaponType then carved(item.weaponType, look.both, look.lefty) else nil
	if made then
		return made
	end
	-- the training blade has a real model in Jiro's place
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local katana = meshes and meshes:FindFirstChild("Katana")
	if item.weaponType == "blade" and katana and katana:IsA("MeshPart") then
		local part = katana:Clone()
		part.Size = katana.Size * (4.8 / katana.Size.X)
		local offset = GRIP * CFrame.new(0, 0, -1.7) * CFrame.Angles(0, math.rad(-90), 0)
		table.insert(out, { part = part, offset = offset, left = false })
		return out
	end
	for _, hand in if look.both then { false, true } else { false } do
		for _, piece in look.pieces do
			local part = Instance.new("Part")
			part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			local size, at, turn = piece.size, piece.at, piece.turn or { 0, 0, 0 }
			if piece.shape == "Cylinder" then
				part.Shape = Enum.PartType.Cylinder
			elseif piece.shape == "Ball" then
				-- a ball part is always round, a sphere mesh can be flattened
				local mesh = Instance.new("SpecialMesh")
				mesh.MeshType = Enum.MeshType.Sphere
				mesh.Parent = part
			end
			part.Size = Vector3.new(size[1], size[2], size[3])
			local paint = (Looks.PAINT[tier] or Looks.PAINT.any)[piece.paint] or Looks.PAINT.any[piece.paint]
			if not paint then
				paint = Looks.PAINT.wood[piece.paint] or { 160, 160, 160 }
			end
			part.Color = Color3.fromRGB(paint[1], paint[2], paint[3])
			part.Material = finish(piece.paint)
			local offset = GRIP
				* CFrame.new(at[1], at[2], at[3])
				* CFrame.Angles(math.rad(turn[1]), math.rad(turn[2]), math.rad(turn[3]))
			table.insert(out, { part = part, offset = offset, left = hand or look.lefty == true or piece.left == true })
		end
	end
	return out
end

local function rgb(c: { number }): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end

local function trinket(size: Vector3, colour: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.Size, part.Color, part.Material = size, colour, material
	return part
end

-- what makes a relic of a weapon: its own metal, two wraps round the grip and a charm at the end of it
local function relic(out: { Built }, weaponType: string, look: Looks.Look, kind: string)
	local own = Relics[kind]
	for _, piece in out do
		local part = piece.part
		if part.Material == Enum.Material.Neon then
			part.Color = if own.glow then rgb(own.glow) else rgb(own.charm)
		else
			if part:IsA("MeshPart") then
				part.TextureID = ""
				local skin = part:FindFirstChildWhichIsA("SurfaceAppearance")
				if skin then
					skin:Destroy()
				end
			end
			part.Color = rgb(own.blade)
			part.Material = (Enum.Material :: any)[own.material]
		end
	end
	-- a flat blade takes a second colour down its middle, on both faces
	local edge = if out[1] and out[1].full then HeldWeapons.edges[weaponType] else look.edge
	local wide = BLADES[weaponType]
	if edge and wide then
		local from, long = edge[1] + 0.2, (edge[2] - edge[1]) * 0.78
		for _, hand in if look.both then { false, true } else { false } do
			local line = trinket(Vector3.new(wide[1], wide[2], long), rgb(own.inlay), Enum.Material.Metal)
			table.insert(out, { part = line, offset = GRIP * CFrame.new(0, 0, -(from + long / 2)), left = hand })
		end
	end
	local width, length, middle = 0.3, 1.2, 0
	for _, entry in WeaponMeshes[WeaponStandIns.meshes[weaponType] or weaponType] or {} do
		if entry.paint == "grip" then
			width, length, middle = math.max(entry.size[1], entry.size[2]), entry.size[3], entry.at[3]
		end
	end
	width = math.min(width, 0.42) + 0.05
	local spread = math.min(length * 0.35, 0.42)
	for _, hand in if look.both then { false, true } else { look.lefty == true } do
		local function add(part: Part, offset: CFrame)
			table.insert(out, { part = part, offset = GRIP * offset, left = hand })
		end
		for _, z in { middle - spread, middle + spread } do
			local wrap = trinket(Vector3.new(0.14, width, width), rgb(own.grip), Enum.Material.Fabric)
			wrap.Shape = Enum.PartType.Cylinder
			add(wrap, CFrame.new(0, 0, z) * CFrame.Angles(0, math.rad(90), 0))
		end
		local foot = middle + math.min(length / 2, 1.1)
		add(trinket(Vector3.new(0.04, 0.42, 0.04), rgb(own.grip), Enum.Material.Fabric), CFrame.new(0, -0.3, foot))
		add(trinket(Vector3.new(0.14, 0.24, 0.14), rgb(own.charm), Enum.Material.Marble), CFrame.new(0, -0.6, foot))
	end
end

-- the katana's scabbard as meshes, offsets as if the katana were in the hand. Empty until they are uploaded
function ItemModel.sheath(id: string, tierOverride: string?): { Built }
	local item = Items[id]
	if not item or item.weaponType ~= "katana" then
		return {}
	end
	if item.set and not tierOverride then
		local data = setData()
		local own = data and assemble(data.sheaths[item.set], false, false, item.set)
		if own then
			return own
		end
	end
	return assemble(HeldWeapons.sheaths[modelTier(tierOverride or item.tier or "wood")], false, false) or {}
end

-- where the trail runs along a weapon that was built as these pieces
function ItemModel.edge(id: string, pieces: { Built }): { number }?
	local item, look = Items[id], ItemModel.look(id)
	local full = pieces[1] and pieces[1].full
	return (full and item and HeldWeapons.edges[item.weaponType or ""]) or (look and look.edge)
end

-- offsets are from the hand that holds the piece; tier overrides the item's own (for previews and relics).
-- worn: the relic (Data/Relics) this weapon carries
function ItemModel.build(id: string, tierOverride: string?, worn: string?): { Built }
	local out = plainly(id, tierOverride)
	local item, look = Items[id], ItemModel.look(id)
	if worn and Relics[worn] and item and item.weaponType and look then
		relic(out, item.weaponType, look, worn)
	end
	return out
end

return ItemModel
