--!strict
-- puts the weapon kit (Weapons.luau) where the old generic swords stood: the Royal Barracks in Aster, the Forge's
-- monument, racks, anvils and shrines, and the Elderwood shrines. Replaced pieces are moved to
-- ServerStorage.HomelandOld.<Name>V, never deleted. Every new prop is its own Model (weapons inside their rack),
-- so they can be moved or deleted one by one. Safe to run again: each site clears only what it built itself.
local ServerStorage = game:GetService("ServerStorage")

local Weapons = require(script.Parent.Weapons) :: any

local Dress = {}

local function backup(name: string): Folder
	local hold = ServerStorage:FindFirstChild("HomelandOld") or Instance.new("Folder")
	hold.Name = "HomelandOld"
	hold.Parent = ServerStorage
	local f = hold:FindFirstChild(name) :: Folder?
	if not f then
		local nf = Instance.new("Folder")
		nf.Name = name
		nf.Parent = hold
		f = nf
	end
	return f :: Folder
end

local function stash(part: Instance, into: Folder)
	part:SetAttribute("WasIn", part.Parent and part.Parent:GetFullName() or "")
	part.Parent = into
end

local function hash(v: Vector3): number
	return math.floor(math.abs(v.X * 73.1 + v.Y * 19.7 + v.Z * 37.3) * 10) % 2147483
end

local solid = RaycastParams.new()
solid.FilterType = Enum.RaycastFilterType.Exclude
solid.RespectCanCollide = true

local function floorAt(p: Vector3, from: number, skip: { Instance }): number
	solid.FilterDescendantsInstances = skip
	local hit = workspace:Raycast(Vector3.new(p.X, from, p.Z), Vector3.new(0, -40, 0), solid)
	return if hit then hit.Position.Y else p.Y
end

local function wallAt(p: Vector3, dir: Vector3, skip: { Instance }): Vector3?
	solid.FilterDescendantsInstances = skip
	local hit = workspace:Raycast(p, dir * 30, solid)
	return if hit then hit.Position else nil
end

-- ============================================================ Aster: Royal Barracks (AsterHighSet #8)

-- the barracks plan frame (art/highset.py): plan x is world +X, plan y is world -Z
local BX, BZ = 686.1, -204.7
local function plan(x: number, y: number): Vector3
	return Vector3.new(BX + x, 0, BZ - y)
end
local INTO_BACK = Vector3.new(0, 0, 1) -- from the back wall into the hall
local HALL = 223.8 -- the hall floor; wall pieces measure from it, since a ray down could land on a bunk
local OLD_RACKS = { 33, 34, 35, 36, 37, 77, 78 }

type Spec = { piece: string, at: Vector3, face: Vector3, s: number?, wall: boolean?, h: number?, name: string, fill: { string }?, ws: number?, faction: string?, box: Vector3?, floor: number? }

local BARRACKS: { Spec } = {
	-- the armoury end of the hall
	{ piece = "DRackFloor", at = plan(9.5, 18.7), face = INTO_BACK, name = "SwordRack", fill = { "W2AsterLongsword", "W2AsterArming", "W2ForgeGreatsword", "W2ElderLeafBlade", "W2MoonKatana", "W2Scimitar" }, box = Vector3.new(5.44, 4.2, 1.5) },
	{ piece = "DRackPole", at = plan(15.4, 17.3), face = Vector3.new(-1, 0, 1).Unit, name = "PolearmStand", fill = { "W2AsterHalberd", "W2AsterStaff", "W2MoonGlaive", "W2ElderSpear" }, box = Vector3.new(2.4, 4.6, 2.4) },
	{ piece = "DTrophy", at = plan(3.8, 17.6), face = INTO_BACK, name = "TrophyBlade", fill = { "W2RuneBlade" }, box = Vector3.new(2.4, 3.1, 1.4) },
	{ piece = "DScabStand", at = plan(16.2, 11.0), face = Vector3.new(-1, 0, 0), name = "ScabbardStand", fill = { "W2Scabbard", "W2Saya", "W2Scabbard" }, box = Vector3.new(3.6, 3.4, 1.2) },
	{ piece = "DShieldRail", at = plan(12.0, 11.0), face = Vector3.new(-1, 0, 0), wall = true, h = 7.2, name = "ShieldWall", floor = HALL, fill = { "W2RoundShield", "W2KnightShield", "W2RoundShield" } },
	{ piece = "DRackWall", at = plan(14.0, -4.0), face = Vector3.new(0, 0, -1), wall = true, h = 3.2, name = "AxeRack", floor = HALL, fill = { "W2ForgeWarAxe", "W2ForgeWarhammer", "W2AsterMace" } },
	-- the bunk hall: crossed swords over the bunks between the back windows, the order's mural on the west gable
	{ piece = "DPlaque", at = plan(-34.0, 14.0), face = INTO_BACK, wall = true, h = 8.3, floor = HALL, name = "CrossedSwords", fill = { "W2AsterArming", "W2AsterArming", "W2RoundShield" }, ws = 1.45 },
	{ piece = "DPlaque", at = plan(-22.0, 14.0), face = INTO_BACK, wall = true, h = 8.3, floor = HALL, name = "CrossedSwords", fill = { "W2AsterLongsword", "W2AsterLongsword", "W2KnightShield" }, ws = 1.15 },
	{ piece = "DPlaque", at = plan(-10.0, 14.0), face = INTO_BACK, wall = true, h = 8.3, floor = HALL, name = "CrossedSwords", fill = { "W2Falchion", "W2Falchion", "W2KnightShield" }, ws = 1.45 },
	-- high in the west gable over the window, where nothing stands in front of it
	{ piece = "DMural", at = plan(-40.0, 5.0), face = Vector3.new(1, 0, 0), wall = true, h = 15.0, name = "OrderMural", floor = HALL, s = 0.9 },
	-- the training yard
	{ piece = "DRackFloor", at = plan(36.0, 20.3), face = INTO_BACK, name = "PracticeRack", fill = { "W2TrainingSword", "W2TrainingSword", "W2TrainingSword", "W2TrainingSword", "W2TrainingSword", "W2TrainingSword" }, box = Vector3.new(5.44, 4.2, 1.5) },
	{ piece = "DRackPole", at = plan(42.0, 19.6), face = INTO_BACK, name = "PoleStand", fill = { "WPadPole", "WPadPole", "WSpear", "WPadPole" }, box = Vector3.new(2.4, 4.6, 2.4) },
}

local function build(spec: Spec, folder: Instance, skip: { Instance }): Model
	local faction = spec.faction or "aster"
	local s = spec.s or 1
	local cf: CFrame
	if spec.wall then
		-- spec.at is a point inside the room; find the wall behind the piece, its front faces spec.face
		local y = spec.floor or floorAt(spec.at, 236, skip)
		local probe = Vector3.new(spec.at.X, y + (spec.h or 6), spec.at.Z)
		local hit = wallAt(probe, -spec.face, skip) or probe
		cf = CFrame.lookAt(hit, hit + spec.face)
	else
		local y = floorAt(spec.at, 236, skip)
		local at = Vector3.new(spec.at.X, y, spec.at.Z)
		cf = CFrame.lookAt(at, at + spec.face)
	end
	local model = Weapons.place(spec.piece, cf, s, faction, folder, spec.name)
	if spec.fill then
		local ws = (spec.ws or 1) * s
		for i, w in spec.fill do
			-- a shield on a plaque stays plaque-sized while the crossed blades behind it reach past its rim
			local k = if spec.piece == "DPlaque" and Weapons.isShield(w) then 0.95 / (spec.ws or 1) else 1
			Weapons.mount(spec.piece, cf, s, i, w, ws * k, faction, model)
		end
	end
	if spec.box then
		Weapons.collider(model, cf * CFrame.new(0, spec.box.Y / 2 * s, 0), spec.box * s)
	end
	return model
end

function Dress.barracks(): Folder
	local set = workspace:FindFirstChild("AsterHighSet") :: Model
	local props = set:FindFirstChild("Props_Barracks") :: Folder
	local old = backup("AsterBarracksRacksV")
	for _, n in OLD_RACKS do
		local p = props:FindFirstChild("Barracks_Props_Item_" .. n)
		if p then
			stash(p, old)
		end
	end
	local prev = set:FindFirstChild("Props_BarracksWeapons")
	if prev then
		prev:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Props_BarracksWeapons"
	folder.Parent = set
	local skip: { Instance } = { folder, props }
	for _, spec in BARRACKS do
		build(spec, folder, skip)
	end
	return folder
end

-- ============================================================ shared: a kit sword swapped into a piece

-- the old swords were built point down at a base and rise along the piece's up axis; their Steel mesh is the blade
-- from tip to guard. Replaces the named parts with `weapon`, its guard where the old guard was.
local function swapSword(piece: Model, parts: { string }, weapon: string, faction: string, keep: number, into: Folder, label: string)
	if piece:FindFirstChild(label) then
		return
	end
	local steel = piece:FindFirstChild("Steel") :: BasePart?
	if not steel then
		return
	end
	local up = steel.CFrame.UpVector
	local tip = steel.Position - up * steel.Size.Y / 2
	local w = Weapons.data(weapon)
	-- keep: how much of the old blade length the new blade fills (the rest of the old one was in the stone)
	local s = steel.Size.Y * keep / w.hi[2]
	local z = steel.CFrame.LookVector
	local y = -up
	local x = y:Cross(z).Unit
	local cf = CFrame.fromMatrix(tip + up * (w.hi[2] * s), x, y, x:Cross(y).Unit)
	local holder = Instance.new("Folder")
	holder.Name = piece:GetFullName():gsub("%.", "_")
	holder.Parent = into
	for _, n in parts do
		local p = piece:FindFirstChild(n)
		if p then
			stash(p, holder)
		end
	end
	Weapons.place(weapon, cf, s, faction, piece, label)
end

-- ============================================================ the Forge

local FORGE_RACK = { "W2EmberBlade", "W2ForgeGreatsword", "W2Falchion", "WArming", "W2ForgeWarhammer", "W2ForgeWarAxe", "WLongsword", "W2Scimitar", "W2GreatAxe" }

function Dress.forge(root: Instance?)
	local fv = root or workspace:FindFirstChild("ForgeVibe")
	if not fv then
		return
	end
	-- the market monument: a heroic ember-forged greatsword in place of the plain one
	local mon = fv:FindFirstChild("FMonument", true) :: Model?
	if mon and not mon:FindFirstChild("HeroSword") then
		local steel = mon:FindFirstChild("Steel") :: BasePart
		local up = Vector3.yAxis
		local tip = steel.Position - up * steel.Size.Y / 2
		local w = Weapons.data("W2HeroSword")
		local s = steel.Size.Y / w.hi[2]
		local z = steel.CFrame.LookVector
		local y = -up
		local x = y:Cross(z).Unit
		local cf = CFrame.fromMatrix(tip + up * (w.hi[2] * s - s * 0.3), x, y, x:Cross(y).Unit)
		local holder = backup("FMonumentSwordV")
		-- the Rune mesh holds the old sword's gem as well as the plinth's eight rune plates, so the plates are
		-- rebuilt from art/forge_kit.py monument() (radius 7.28, height 2.7) and the mesh goes with the old sword
		local rune = mon:FindFirstChild("Rune") :: BasePart?
		if rune then
			local pv = mon:GetPivot()
			local k = rune.Size.X / (2 * 7.33)
			local plates = Instance.new("Model")
			plates.Name = "RunePlates"
			for i = 0, 7 do
				local a = i / 8 * math.pi * 2
				local out = pv:VectorToWorldSpace(Vector3.new(-math.cos(a), 0, math.sin(a)))
				local at = pv:PointToWorldSpace(Vector3.new(-math.cos(a) * 7.28 * k, 2.7 * k, math.sin(a) * 7.28 * k))
				local p = Instance.new("Part")
				p.Name = "Rune"
				p.Anchored = true
				p.CanCollide = false
				p.CanQuery = false
				p.CanTouch = false
				p.CastShadow = false
				p.Material = rune.Material
				p.Color = rune.Color
				p.Size = Vector3.new(0.5, 1.2, 0.1) * k
				p.CFrame = CFrame.lookAt(at, at + out)
				p.Parent = plates
			end
			plates.Parent = mon
		end
		for _, n in { "Steel", "Gold", "Cloth", "Timber", "Rune" } do
			local p = mon:FindFirstChild(n)
			if p then
				stash(p, holder)
			end
		end
		Weapons.place("W2HeroSword", cf, s, "forge", mon, "HeroSword")
	end
	-- weapon racks: the kit rack with a varied set of forge blades and hammers, one or two slots left empty
	local racksOld = backup("ForgeRacksV")
	local done = 0
	for _, rack in fv:GetDescendants() do
		if rack:IsA("Model") and rack.Name == "FRack" then
			done += 1
			if done % 10 == 0 then
				task.wait()
			end
			local timber = rack:FindFirstChild("Timber") :: BasePart?
			if not timber then
				continue
			end
			local k = timber.Size.X / 4.6
			local r = timber.CFrame - timber.Position
			local origin = timber.Position - timber.CFrame.UpVector * 1.8 * k
			local cf = CFrame.new(origin) * r
			local ds = 4.6 * k / 5.36
			local rng = Random.new(hash(origin))
			local model = Weapons.place("DRackFloor", cf, ds, "forge", rack.Parent :: Instance, "WeaponRack")
			local empty = rng:NextInteger(1, 6)
			for i = 1, 6 do
				if i ~= empty or rng:NextNumber() < 0.3 then
					local wpn = FORGE_RACK[rng:NextInteger(1, #FORGE_RACK)]
					Weapons.mount("DRackFloor", cf, ds, i, wpn, ds, "forge", model)
				end
			end
			local col = rack:FindFirstChild("Collider")
			if col then
				col.Parent = model
			end
			stash(rack, racksOld)
		end
	end
	-- smith's work on most anvils: a glowing blade blank held in tongs, a hand hammer beside it
	for _, anvil in fv:GetDescendants() do
		if anvil:IsA("Model") and anvil.Name == "FAnvil" and not anvil:GetAttribute("ForgeWork") then
			local iron = anvil:FindFirstChild("Iron") :: BasePart?
			local bark = anvil:FindFirstChild("Bark") :: BasePart?
			if not iron or not bark then
				continue
			end
			anvil:SetAttribute("ForgeWork", true)
			done += 1
			if done % 20 == 0 then
				task.wait()
			end
			local rng = Random.new(hash(bark.Position))
			if rng:NextNumber() > 0.62 then
				continue
			end
			local k = bark.Size.X / 1.7
			local top = iron.Position.Y + iron.Size.Y / 2 - 0.135 * k
			local r = iron.CFrame - iron.Position
			local cf = CFrame.new(bark.Position.X, top, bark.Position.Z) * r * CFrame.Angles(0, rng:NextNumber(-0.25, 0.25), 0)
			local m = Weapons.place("DForgeWork", cf, k, "forge", anvil.Parent :: Instance, "ForgeWork")
			m:SetAttribute("Anvil", anvil:GetFullName())
		end
	end
	-- roadside shrines: an ember blade driven into the plinth
	local shrines = backup("ForgeShrineSwordsV")
	for _, sh in fv:GetDescendants() do
		if sh:IsA("Model") and sh.Name == "FSShrine" then
			swapSword(sh, { "Steel", "Gold", "Cloth", "Timber" }, "W2EmberBlade", "forge", 0.92, shrines, "ShrineBlade")
		end
	end
end

-- ============================================================ Elderwood

function Dress.elder(root: Instance?)
	local ev = root or workspace:FindFirstChild("ElderVibe")
	if not ev then
		return
	end
	local shrines = backup("ElderShrineSwordsV")
	for _, sh in ev:GetDescendants() do
		if sh:IsA("Model") and (sh.Name == "ESShrine" or sh.Name == "EShrine") then
			swapSword(sh, { "Steel", "Gold", "Cloth" }, "W2ElderLeafBlade", "elder", 0.92, shrines, "ShrineBlade")
		end
	end
end

-- the plaza sword stone: its old Rune mesh held the blade's glow strip and pommel gems together with the ground
-- rune ring, so the ring is rebuilt from its layout (art/parts/elder_nature.py en_swordstone) as neon blocks and an
-- elven leaf-blade goes into the stone where the plain greatsword was
function Dress.swordStone(root: Instance?)
	local ev = root or workspace:FindFirstChild("ElderVibe")
	local ss = ev and ev:FindFirstChild("ESwordStone", true) :: Model?
	if not ss or ss:FindFirstChild("ElvenBlade") then
		return
	end
	local steel = ss:FindFirstChild("Steel") :: BasePart
	local rune = ss:FindFirstChild("Rune") :: BasePart
	local at = ss:GetPivot()
	local k = steel.Size.Y / 5.76
	local guard = steel.Position.Y + steel.Size.Y / 2 - 0.1 * k
	local ring = Instance.new("Model")
	ring.Name = "RuneRing"
	local function block(size: Vector3, cf: CFrame)
		local p = Instance.new("Part")
		p.Name = "Rune"
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Material = rune.Material
		p.Color = rune.Color
		p.Size = size * k
		p.CFrame = cf
		p.Parent = ring
	end
	-- kit (x, y, z) is Roblox (-x, z, y) in the piece frame
	local function kitCF(x: number, y: number, z: number, rz: number): CFrame
		return at * CFrame.new(-x * k, z * k, y * k) * CFrame.Angles(0, rz, 0)
	end
	local n = 14
	for i = 0, n - 1 do
		local a0, a1 = i / n * math.pi * 2, (i + 0.62) / n * math.pi * 2
		local x0, y0, x1, y1 = math.cos(a0) * 5.1, math.sin(a0) * 5.1, math.cos(a1) * 5.1, math.sin(a1) * 5.1
		local len = math.sqrt((x1 - x0) ^ 2 + (y1 - y0) ^ 2)
		local mid = kitCF((x0 + x1) / 2, (y0 + y1) / 2, 0.06, 0)
		local dir = (at:VectorToWorldSpace(Vector3.new(-(x1 - x0), 0, y1 - y0))).Unit
		block(Vector3.new(0.22, 0.12, len), CFrame.lookAt(mid.Position, mid.Position + dir))
		local a = (i + 0.81) / n * math.pi * 2
		local q = kitCF(math.cos(a) * 5.1, math.sin(a) * 5.1, 0.06, 0)
		local t = at:VectorToWorldSpace(Vector3.new(-math.cos(a), 0, math.sin(a)))
		block(Vector3.new(0.12, 0.12, 0.32), CFrame.lookAt(q.Position, q.Position + t))
	end
	for i = 0, 9 do
		local a = (i + 0.5) / 10 * math.pi * 2
		local g = (i * 0.7) % 1
		local q = kitCF(math.cos(a) * 4.35, math.sin(a) * 4.35, 0.25, 0)
		local b = a + math.pi / 2 + g
		local t = at:VectorToWorldSpace(Vector3.new(-math.cos(b), 0, math.sin(b)))
		block(Vector3.new(0.1, 0.06, 0.4 + g * 0.3), CFrame.lookAt(q.Position, q.Position + t))
	end
	local holder = backup("ElderSwordStoneV")
	for _, nm in { "Steel", "Gold", "ClothRed", "Rune" } do
		local p = ss:FindFirstChild(nm)
		if p then
			stash(p, holder)
		end
	end
	ring.Parent = ss
	local s = 3.0 * k / 2.08
	local y = -Vector3.yAxis
	local z = steel.CFrame.LookVector
	local x = y:Cross(z).Unit
	local cf = CFrame.fromMatrix(Vector3.new(steel.Position.X, guard, steel.Position.Z), x, y, x:Cross(y).Unit)
	Weapons.place("W2ElderLeafBlade", cf, s, "elder", ss, "ElvenBlade")
end

-- ============================================================ Moonmere

local function clear(at: Vector3, size: Vector3, skip: { Instance }): boolean
	local q = OverlapParams.new()
	q.FilterType = Enum.RaycastFilterType.Exclude
	q.FilterDescendantsInstances = skip
	q.RespectCanCollide = true
	for _, p in workspace:GetPartBoundsInBox(CFrame.new(at), size, q) do
		if p ~= workspace.Terrain then
			return false
		end
	end
	return true
end

-- a weapon lying flat on a surface: blade along `along`, flats up, resting on top
local function lay(weapon: string, at: Vector3, along: Vector3, ws: number, faction: string, parent: Instance): Model
	local w = Weapons.data(weapon)
	local y = along.Unit
	local z = Vector3.yAxis
	local x = y:Cross(z).Unit
	local cf = CFrame.fromMatrix(at, x, y, x:Cross(y).Unit) * CFrame.new(0, -(w.lo[2] + w.hi[2]) / 2 * ws, -w.lo[3] * ws)
	return Weapons.place(weapon, cf, ws, faction, parent)
end

function Dress.moon(root: Instance?)
	local mv = root or workspace:FindFirstChild("MoonVibe")
	if not mv then
		return
	end
	-- the moon-blade shrine: a sword stone beside the mountain shrine, its rune face turned to the approach
	local mountain = mv:FindFirstChild("Mountain")
	local sh = mountain and mountain:FindFirstChild("MShrine") :: Model?
	if sh and mountain and not mountain:FindFirstChild("MoonBladeStone") then
		local cf, size = sh:GetBoundingBox()
		local look = sh:GetPivot().LookVector
		look = Vector3.new(look.X, 0, look.Z).Unit
		local right = look:Cross(Vector3.yAxis)
		local ds = 0.8
		for _, side in { 1, -1 } do
			for _, out in { 0.3, 0.1, 0.5 } do
				local p = cf.Position + right * side * (size.X / 2 + 3.2) + look * size.Z * out
				local y = floorAt(p, cf.Position.Y + 20, { sh })
				local at = Vector3.new(p.X, y, p.Z)
				if clear(at + Vector3.new(0, 2.2, 0), Vector3.new(5, 3.6, 5), { sh }) then
					local scf = CFrame.lookAt(at, at + look)
					local m = Weapons.place("DSwordStone", scf, ds, "moon", mountain, "MoonBladeStone")
					Weapons.mount("DSwordStone", scf, ds, 1, "W2MoonBlade", 1.15, "moon", m)
					Weapons.collider(m, scf * CFrame.new(0, 1.3 * ds, 0), Vector3.new(4.8, 2.6, 4.0) * ds)
					break
				end
			end
			if mountain:FindFirstChild("MoonBladeStone") then
				break
			end
		end
	end
	-- a blade-seller's goods on two market stalls
	local stalls = mv:FindFirstChild("Stalls")
	if stalls then
		local list = stalls:GetChildren()
		table.sort(list, function(a, b)
			return (a :: Model):GetPivot().X < (b :: Model):GetPivot().X
		end)
		local sets = { { "W2MoonKatana", "W2MoonBlade", "W2MoonDagger" }, { "WFang", "W2MoonDagger", "W2Saya" } }
		local used = 0
		for _, st in list do
			local plank = st:FindFirstChild("Plank") :: BasePart?
			if not plank or st:FindFirstChild("Blades") then
				continue
			end
			used += 1
			local along = if plank.Size.X >= plank.Size.Z then plank.CFrame.RightVector else plank.CFrame.LookVector
			local top = plank.Position.Y + plank.Size.Y / 2
			local goods = Instance.new("Folder")
			goods.Name = "Blades"
			goods.Parent = st
			for i, w in sets[used] do
				local at = Vector3.new(plank.Position.X, top, plank.Position.Z) + along * (i - 2) * 2.6
				lay(w, at, if i % 2 == 0 then along else -along, 0.75, "moon", goods)
			end
			if used >= #sets then
				break
			end
		end
	end
end

-- ============================================================ Aster: crossed swords on the sword houses

function Dress.asterTheme()
	local theme = workspace:FindFirstChild("AsterTheme")
	if not theme then
		return
	end
	local old = backup("AsterThemeBladesV")
	for _, item in theme:GetChildren() do
		if item:IsA("Model") and item.Name:match("^Blades_") and not item:GetAttribute("WeaponKit") then
			local mesh = item:FindFirstChildWhichIsA("BasePart")
			if not mesh then
				continue
			end
			local c = mesh.Position
			-- the old relief is thin across the wall it hangs on: look for the wall along that axis only
			local axis = if mesh.Size.X < mesh.Size.Z then Vector3.xAxis else Vector3.zAxis
			local best, out = math.huge, axis
			for _, d in { axis, -axis } do
				solid.FilterDescendantsInstances = { theme }
				local hit = workspace:Raycast(c, d * 8, solid)
				if hit and hit.Distance < best then
					best, out = hit.Distance, d
				end
			end
			if best == math.huge then
				continue
			end
			local wall = c + out * best
			local face = -out
			local cf = CFrame.lookAt(wall, wall + Vector3.new(face.X, 0, face.Z).Unit)
			local name = item.Name
			stash(item, old)
			local m = Weapons.place("DPlaque", cf, 1.15, "aster", theme, name)
			Weapons.mount("DPlaque", cf, 1.15, 1, "W2AsterLongsword", 1.0, "aster", m)
			Weapons.mount("DPlaque", cf, 1.15, 2, "W2AsterLongsword", 1.0, "aster", m)
			Weapons.mount("DPlaque", cf, 1.15, 3, "W2KnightShield", 1.05, "aster", m)
		end
	end
end

function Dress.all()
	Dress.barracks()
	Dress.asterTheme()
	Dress.forge()
	Dress.elder()
	Dress.swordStone()
	Dress.moon()
end

return Dress
