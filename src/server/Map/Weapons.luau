--!strict
-- the weapon kit (art/weapon_kit.py, one upload): swords, polearms, axes, staves, shields and the display pieces
-- they hang on. Every part takes its colour from the faction palette, so one kit dresses Aster and each homeland.
-- Weapons are built blade or head along +Y with the guard at the origin; display pieces stand on Y 0 facing -Z
-- and carry slots where weapons mount (Weapons.mount).
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local KitData = require(script.Parent.WeaponKitData) :: any
-- kit v2 (art/weapon_kit_v2.py): ten hero pieces named W2*, each drawn in its own faction palette
local KitDataV2 = require(script.Parent.WeaponKitV2Data) :: any
local retry = require(script.Parent.Parent.Services.Retry)

local Weapons = {}
Weapons.KIT = 124560683857213
Weapons.KIT_V2 = 97546069991298

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- kept equal to the preview palettes in art/weapon_kit.py
local PALETTES: { [string]: { [string]: Color3 } } = {
	aster = {
		Steel = rgb(196, 202, 208), Edge = rgb(238, 242, 244), Fuller = rgb(120, 130, 142), Metal = rgb(192, 146, 70),
		Trim = rgb(236, 228, 212), Grip = rgb(140, 47, 58), Wrap = rgb(70, 52, 40), Wood = rgb(87, 72, 58),
		Cloth = rgb(140, 47, 58), Gem = rgb(52, 151, 159), Glow = rgb(90, 222, 226), Stone = rgb(214, 204, 186), Moss = rgb(157, 178, 123),
	},
	forge = {
		Steel = rgb(96, 92, 96), Edge = rgb(206, 200, 194), Fuller = rgb(58, 54, 56), Metal = rgb(84, 78, 76),
		Trim = rgb(232, 182, 84), Grip = rgb(44, 36, 34), Wrap = rgb(150, 36, 28), Wood = rgb(88, 60, 46),
		Cloth = rgb(150, 36, 28), Gem = rgb(190, 52, 34), Glow = rgb(214, 92, 36), Stone = rgb(86, 78, 80), Moss = rgb(64, 52, 48),
	},
	elder = {
		Steel = rgb(238, 230, 206), Edge = rgb(252, 248, 236), Fuller = rgb(214, 172, 84), Metal = rgb(222, 176, 80),
		Trim = rgb(250, 236, 196), Grip = rgb(74, 104, 58), Wrap = rgb(214, 172, 84), Wood = rgb(116, 88, 60),
		Cloth = rgb(92, 142, 64), Gem = rgb(126, 200, 170), Glow = rgb(255, 214, 120), Stone = rgb(138, 136, 118), Moss = rgb(88, 124, 56),
	},
	moon = {
		Steel = rgb(200, 210, 228), Edge = rgb(236, 242, 252), Fuller = rgb(96, 92, 196), Metal = rgb(172, 180, 204),
		Trim = rgb(130, 118, 220), Grip = rgb(36, 40, 78), Wrap = rgb(172, 180, 204), Wood = rgb(62, 58, 74),
		Cloth = rgb(58, 104, 196), Gem = rgb(150, 136, 236), Glow = rgb(150, 206, 255), Stone = rgb(110, 116, 140), Moss = rgb(54, 112, 104),
	},
}
Weapons.PALETTES = PALETTES

-- kit v2 palettes, kept equal to art/weapon_kit_v2.py: steel is a cool grey in every faction so blades read as metal
local PALETTES_V2: { [string]: { [string]: Color3 } } = {
	aster = {
		Steel = rgb(176, 184, 194), Edge = rgb(226, 232, 238), Fuller = rgb(124, 134, 148), Metal = rgb(192, 146, 70),
		Trim = rgb(236, 228, 212), Grip = rgb(140, 47, 58), Wrap = rgb(70, 52, 40), Wood = rgb(87, 72, 58),
		Cloth = rgb(140, 47, 58), Gem = rgb(52, 151, 159), Glow = rgb(90, 222, 226),
	},
	forge = {
		Steel = rgb(128, 130, 138), Edge = rgb(214, 216, 220), Fuller = rgb(70, 70, 76), Metal = rgb(84, 78, 76),
		Trim = rgb(232, 182, 84), Grip = rgb(44, 36, 34), Wrap = rgb(150, 36, 28), Wood = rgb(88, 60, 46),
		Cloth = rgb(150, 36, 28), Gem = rgb(190, 52, 34), Glow = rgb(214, 92, 36),
	},
	elder = {
		Steel = rgb(188, 198, 200), Edge = rgb(236, 242, 240), Fuller = rgb(150, 162, 160), Metal = rgb(222, 176, 80),
		Trim = rgb(250, 236, 196), Grip = rgb(74, 104, 58), Wrap = rgb(214, 172, 84), Wood = rgb(116, 88, 60),
		Cloth = rgb(92, 142, 64), Gem = rgb(126, 200, 170), Glow = rgb(255, 214, 120),
	},
	moon = {
		Steel = rgb(184, 194, 214), Edge = rgb(232, 238, 250), Fuller = rgb(96, 92, 196), Metal = rgb(172, 180, 204),
		Trim = rgb(130, 118, 220), Grip = rgb(36, 40, 78), Wrap = rgb(172, 180, 204), Wood = rgb(62, 58, 74),
		Cloth = rgb(58, 104, 196), Gem = rgb(150, 136, 236), Glow = rgb(150, 206, 255),
	},
}
Weapons.PALETTES_V2 = PALETTES_V2

type Look = { mat: Enum.Material, refl: number? }
local LOOK: { [string]: Look } = {
	Steel = { mat = Enum.Material.Metal },
	Edge = { mat = Enum.Material.SmoothPlastic, refl = 0.08 },
	Fuller = { mat = Enum.Material.Metal },
	Metal = { mat = Enum.Material.Metal },
	Trim = { mat = Enum.Material.Metal },
	Grip = { mat = Enum.Material.Fabric },
	Wrap = { mat = Enum.Material.Fabric },
	Wood = { mat = Enum.Material.Wood },
	Cloth = { mat = Enum.Material.Fabric },
	Gem = { mat = Enum.Material.SmoothPlastic, refl = 0.15 },
	Glow = { mat = Enum.Material.Neon },
	Stone = { mat = Enum.Material.Slate },
	Moss = { mat = Enum.Material.SmoothPlastic },
}

-- blades mount point down in racks and stones; axes, hammers, polearms and staves stand head up
local BLADE = {
	WLongsword = true, WArming = true, WClaymore = true, WKatana = true, WRapier = true, WScimitar = true, WFalchion = true,
	WDagger = true, WFang = true, WRuneBlade = true, WEmberBlade = true, WLeafBlade = true, WMoonBlade = true,
	WHeroSword = true, WPractice = true,
	W2AsterLongsword = true, W2ForgeGreatsword = true, W2ElderLeafBlade = true, W2MoonKatana = true, W2TrainingSword = true,
	W2MoonDagger = true, W2AsterArming = true, W2Falchion = true, W2Scimitar = true, W2EmberBlade = true,
	W2MoonBlade = true, W2RuneBlade = true, W2HeroSword = true, W2ElderDagger = true, W2Rapier = true,
}
Weapons.BLADE = BLADE

local kits: { [number]: { [string]: MeshPart } } = {}
-- the ones on their way: a whole town asks at once and waits for the same load
local loading: { [number]: boolean } = {}

local function collect(root: Instance, into: { [string]: MeshPart })
	for _, d in root:GetDescendants() do
		if d:IsA("MeshPart") then
			into[d.Name] = d
		end
	end
end

function Weapons.isV2(name: string): boolean
	return KitDataV2[name] ~= nil
end

function Weapons.isShield(name: string): boolean
	return name:sub(1, 7) == "WShield" or name == "W2KnightShield" or name == "W2RoundShield"
end

-- the MeshParts of a kit by name; v2 uses the templates in ServerStorage.WeaponKitV2 when they are there
function Weapons.loadKit(v2: boolean?): { [string]: MeshPart }
	local id = if v2 then Weapons.KIT_V2 else Weapons.KIT
	local waited = loading[id]
	while loading[id] do
		task.wait()
	end
	local cached = kits[id]
	if cached then
		return cached
	end
	assert(not waited, "the weapon kit did not load")
	local found: { [string]: MeshPart } = {}
	local held = if v2 then ServerStorage:FindFirstChild("WeaponKitV2") else nil
	if held and held:GetAttribute("AssetId") == id then
		collect(held, found)
	else
		loading[id] = true
		local model = retry("the weapon kit", function()
			return InsertService:LoadAsset(id)
		end)
		loading[id] = nil
		collect(assert(model, "the weapon kit did not load"), found)
	end
	kits[id] = found
	return found
end

function Weapons.data(name: string): any
	local d = KitData[name] or KitDataV2[name]
	assert(d, "no weapon kit piece " .. name)
	return d
end

-- one kit piece with its origin at cf, scaled by s, coloured from the faction palette
function Weapons.place(name: string, cf: CFrame, s: number, faction: string, parent: Instance, label: string?): Model
	local v2 = Weapons.isV2(name)
	local parts = Weapons.loadKit(v2)
	local d = Weapons.data(name)
	local pal = if v2
		then PALETTES_V2[d.faction or faction] or PALETTES_V2.aster
		else PALETTES[faction] or PALETTES.aster
	local model = Instance.new("Model")
	model.Name = label or name:sub(2)
	for _, m in d.meshes do
		local mat: string = m[1]
		local source = parts[name .. "__" .. mat]
		assert(source, "missing weapon mesh " .. name .. "__" .. mat)
		local p = source:Clone()
		p:ClearAllChildren()
		p.Name = mat
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.TextureID = ""
		p.Size = Vector3.new(m[5], m[6], m[7]) * s
		p.CFrame = cf * CFrame.new(Vector3.new(m[2], m[3], m[4]) * s)
		local look = LOOK[mat] or LOOK.Metal
		p.Material = look.mat
		p.Reflectance = look.refl or 0
		p.Color = pal[mat] or Color3.new(1, 1, 1)
		p.CastShadow = mat ~= "Glow" and s >= 0.8
		p.Parent = model
	end
	model:SetAttribute("WeaponKit", name)
	model:SetAttribute("Faction", faction)
	model.WorldPivot = cf
	model.Parent = parent
	return model
end

local function v3(t: { number }, i: number): Vector3
	return Vector3.new(t[i], t[i + 1], t[i + 2])
end

-- the world frame a weapon takes in slot i of display piece `display` standing at dcf with scale ds
function Weapons.slotCFrame(display: string, dcf: CFrame, ds: number, i: number, weapon: string, ws: number): CFrame
	local slot = Weapons.data(display).slots[i]
	assert(slot, display .. " has no slot " .. i)
	local kind: string = slot[1]
	local pos = dcf:PointToWorldSpace(v3(slot, 2) * ds)
	local axis = dcf:VectorToWorldSpace(v3(slot, 5)).Unit
	local normal = dcf:VectorToWorldSpace(v3(slot, 8)).Unit
	local depth: number = (slot[11] or 0) * ds
	local w = Weapons.data(weapon)
	local lo, hi = v3(w.lo, 1), v3(w.hi, 1)
	local shield = Weapons.isShield(weapon)
	if shield then
		-- a shield's face is its -Z: turn it out of the wall
		normal = -normal
	end
	local function frame(y: Vector3, z: Vector3): CFrame
		local x = y:Cross(z).Unit
		return CFrame.fromMatrix(pos, x, y, x:Cross(y).Unit)
	end
	if kind == "stand" and BLADE[weapon] then
		-- point down on the rack floor, hilt up against the bar
		local f = frame(-axis, normal)
		return f * CFrame.new(0, -hi.Y * ws, 0)
	elseif kind == "stand" or kind == "pole" or kind == "sheath" or kind == "lean" or kind == "helm" then
		return frame(axis, normal) * CFrame.new(0, -lo.Y * ws, 0)
	elseif kind == "stone" then
		-- the blade goes down into the stone by depth
		local f = frame(axis, normal)
		return f * CFrame.new(0, depth - hi.Y * ws, 0)
	elseif kind == "wall" then
		-- lying across the pegs, flats to the room, the lower edge resting on the pegs
		local f = frame(axis, normal)
		return f * CFrame.new(-lo.X * ws, -(lo.Y + hi.Y) / 2 * ws, 0)
	elseif kind == "cross" or kind == "shield" then
		return frame(axis, normal) * CFrame.new(0, -(lo.Y + hi.Y) / 2 * ws, 0)
	else
		-- trophy, lay, small: lying flat on a surface
		local f = frame(axis, normal)
		return f * CFrame.new(0, -(lo.Y + hi.Y) / 2 * ws, -lo.Z * ws)
	end
end

function Weapons.mount(display: string, dcf: CFrame, ds: number, i: number, weapon: string, ws: number, faction: string, parent: Instance): Model
	return Weapons.place(weapon, Weapons.slotCFrame(display, dcf, ds, i, weapon, ws), ws, faction, parent)
end

-- an invisible box collider for a display piece large enough to bump into
function Weapons.collider(model: Model, cf: CFrame, size: Vector3)
	local c = Instance.new("Part")
	c.Name = "Collider"
	c.Anchored = true
	c.CanCollide = true
	c.CanQuery = true
	c.CanTouch = false
	c.Transparency = 1
	c.CastShadow = false
	c.Size = size
	c.CFrame = cf
	c.Parent = model
end

return Weapons
