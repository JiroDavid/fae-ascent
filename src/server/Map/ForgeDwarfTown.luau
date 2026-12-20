--!strict
-- Replaces the Forge kit houses with DwarfKit archetypes on the same footprints and doors, and rebuilds the gate.
-- The kit geometry of each house is dropped (ServerStorage.HomelandOld.ForgeStoneTownV1 holds the old town);
-- seats, NPC spots, counters, interior props, lamps, fires and smoke holders are kept and moved to fit.
-- Run after the doors are final: ForgeDwarfTown.run(workspace.ForgeVibe)
local DwarfKit = require(script.Parent.DwarfKit)

local ForgeDwarfTown = {}

local BY_NAME: { [string]: string } = {
	FSmithy = "forgehouse",
	FForgeHall = "forgehouse",
	FShop = "beasthall",
	FHouseC = "longhall",
	FWarehouse = "longhall",
	FTerrace = "tenement",
	FHouseD = "tenement",
	FHouseA = "bastion",
	FHouseB = "bastion",
	FBellTower = "tower",
	FTower = "tower",
	FChimney = "chimney",
	FFoundry = "foundry",
	FHall = "guildhall",
	FBoiler = "boilerhouse",
}

-- landmarks without a Door attribute that are entered through the middle of their front
local ENTER: { [string]: boolean } = { FFoundry = true, FHall = true }

local BY_BLOCK: { [string]: { [string]: string } } = {
	FFoundryWorks = { FWarehouse = "foundry", FForgeHall = "foundry" },
	FTradeHall = { FWarehouse = "guildhall" },
	FGuildHall = { FShop = "guildhall" },
	FMinersGuild = { FForgeHall = "guildhall" },
	FMarketHall = { FShop = "market", FHouseD = "longhall" },
	FGarrison = { FWarehouse = "garrison" },
	FWorkshopRow = { FTerrace = "bastion" },
}

local DROP: { [string]: boolean } = { Collider = true, StoneDress = true, FloraRow = true, Dwarf = true }

export type Report = {
	converted: number,
	parts: number,
	kinds: { [string]: number },
	props: number,
	seats: number,
	lights: number,
}

local function terrainY(x: number, z: number, from: number): number?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	local hit = workspace:Raycast(Vector3.new(x, from + 40, z), Vector3.new(0, -120, 0), params)
	return hit and hit.Position.Y
end

-- footprint frame of a kit house: origin at the footprint centre on the floor, +Z along its Out vector
local function measure(model: Model): (CFrame?, any)
	local saved = model:GetAttribute("DwarfCF")
	if typeof(saved) == "CFrame" then
		return saved,
			{
				w = model:GetAttribute("DwarfW"),
				d = model:GetAttribute("DwarfD"),
				doorX = model:GetAttribute("DwarfDoorX"),
				gy = model:GetAttribute("DwarfGy"),
				tall = model:GetAttribute("DwarfTall"),
			}
	end
	local out = model:GetAttribute("Out")
	local door = model:GetAttribute("Door")
	local f: Vector3
	if typeof(out) == "Vector3" and out.Magnitude > 0.1 then
		f = Vector3.new(out.X, 0, out.Z).Unit
	else
		local lv = model:GetPivot().LookVector
		f = Vector3.new(lv.X, 0, lv.Z).Unit
	end
	local rot = CFrame.lookAt(Vector3.zero, -f)
	local mn, mx = Vector3.one * 1e9, -Vector3.one * 1e9
	local any = false
	for _, d in model:GetChildren() do
		if d:IsA("MeshPart") then
			any = true
			local cf, half = d.CFrame, d.Size / 2
			for _, sx in { -1, 1 } do
				for _, sy in { -1, 1 } do
					for _, sz in { -1, 1 } do
						local l = rot:PointToObjectSpace(cf:PointToWorldSpace(half * Vector3.new(sx, sy, sz)))
						mn, mx = mn:Min(l), mx:Max(l)
					end
				end
			end
		end
	end
	if not any then
		return nil, nil
	end
	local baseAttr = model:GetAttribute("Base")
	local base: number = if typeof(baseAttr) == "number" then baseAttr else mn.Y
	local xl, xr = mn.X + 0.8, mx.X - 0.8
	local back = mn.Z + 0.6
	local front = mx.Z - 0.6
	local doorX: number? = nil
	if typeof(door) == "Vector3" then
		local dl = rot:PointToObjectSpace(door)
		front = dl.Z
		doorX = dl.X
		base = door.Y - 0.12
	end
	if not doorX and ENTER[model.Name] then
		doorX = (xl + xr) / 2
	end
	local cx, cz = (xl + xr) / 2, (back + front) / 2
	local w, d = xr - xl, front - back
	local centre = rot:PointToWorldSpace(Vector3.new(cx, 0, cz))
	local cf = CFrame.new(centre.X, base, centre.Z) * rot.Rotation
	local low = base
	for _, u in { -0.5, 0, 0.5 } do
		for _, v in { -0.5, 0, 0.5 } do
			local p = cf:PointToWorldSpace(Vector3.new(u * w, 0, v * d))
			local y = terrainY(p.X, p.Z, base)
			if y and y < low then
				low = y
			end
		end
	end
	local spec = {
		w = w,
		d = d,
		doorX = if doorX then doorX - cx else nil,
		gy = math.clamp(low - base - 1, -30, -1),
		tall = mx.Y - base,
	}
	model:SetAttribute("DwarfCF", cf)
	model:SetAttribute("DwarfW", spec.w)
	model:SetAttribute("DwarfD", spec.d)
	model:SetAttribute("DwarfDoorX", spec.doorX)
	model:SetAttribute("DwarfGy", spec.gy)
	model:SetAttribute("DwarfTall", spec.tall)
	return cf, spec
end

local function kindFor(model: Model, spec: any): string?
	local block = model:GetAttribute("Block")
	if typeof(block) == "string" then
		local map = BY_BLOCK[(block:gsub("_%d+$", ""))]
		if map and map[model.Name] then
			return map[model.Name]
		end
	end
	if model.Name == "FHouseD" and spec.tall < 40 then
		return "bastion"
	end
	return BY_NAME[model.Name]
end

local function seedOf(cf: CFrame): number
	local p = cf.Position
	return math.floor(math.abs(p.X * 7.31 + p.Z * 3.17 + p.Y * 1.3)) % 100000 + 1
end

local function boundsOf(inst: Instance): (CFrame, Vector3)
	if inst:IsA("Model") then
		return inst:GetBoundingBox()
	elseif inst:IsA("BasePart") then
		return inst.CFrame, inst.Size
	end
	return CFrame.identity, Vector3.zero
end

-- keeps what belongs to the town's life inside the new room, moves lights, fires and smoke to the new fixtures
local function settleKept(model: Model, cf: CFrame, spec: any, c: DwarfKit.Ctx, report: Report, again: boolean?)
	local room = c.room or { 0, 0, spec.w - 6, spec.d - 6, 13 }
	local rx, rz, rw, rd, rh = room[1], room[2], room[3], room[4], room[5]
	local doorX = spec.doorX
	local function inFoot(l: Vector3): boolean
		return math.abs(l.X) < spec.w / 2 + 0.5 and math.abs(l.Z) < spec.d / 2 + 0.5
	end
	local function inRoom(l: Vector3, half: Vector3): boolean
		return math.abs(l.X - rx) < rw / 2 - half.X - 0.3 and math.abs(l.Z - rz) < rd / 2 - half.Z - 0.3
	end
	local function inLane(l: Vector3): boolean
		return doorX ~= nil and math.abs(l.X - doorX) < 5 and l.Z > rz + rd / 2 - 8
	end
	local kept: { BasePart } = {}
	local props = model:FindFirstChild("Props")
	if props then
		for _, p in props:GetChildren() do
			local bcf, size = boundsOf(p)
			local l = cf:PointToObjectSpace(bcf.Position)
			local bottom = l.Y - size.Y / 2
			local half = Vector3.new(math.max(size.X, size.Z) / 2, 0, math.max(size.X, size.Z) / 2)
			local keep = true
			if inFoot(l) then
				-- furniture stays along the walls so every room keeps a clear 14 x 14 floor in the middle
				local nearWall = math.abs(l.X - rx) > rw / 2 - half.X - 1.6
					or math.abs(l.Z - rz) > rd / 2 - half.Z - 1.6
				local fits = math.max(size.X, size.Z) <= 4 or math.min(rw, rd) >= 24
				keep = bottom < 1.5 and bottom > -1.5 and inRoom(l, half) and not inLane(l) and nearWall and fits
			elseif math.abs(l.X - rx) < rw / 2 + 2 + half.X and math.abs(l.Z - rz) < rd / 2 + 2 + half.Z then
				keep = false
			end
			if keep then
				for _, d in p:GetDescendants() do
					if d:IsA("BasePart") then
						table.insert(kept, d)
					end
				end
				if p:IsA("BasePart") then
					table.insert(kept, p)
				end
			else
				p:Destroy()
				report.props += 1
			end
		end
	end
	local lamps, fires, smokes = {}, {}, {}
	for _, ch in model:GetChildren() do
		if ch:IsA("Seat") then
			local l = cf:PointToObjectSpace(ch.Position)
			local near = false
			if not inFoot(l) or (l.Y < 4 and inRoom(l, Vector3.zero) and not inLane(l)) then
				for _, k in kept do
					if (k.Position - ch.Position).Magnitude < 4 then
						near = true
						break
					end
				end
			end
			if not near then
				ch:Destroy()
				report.seats += 1
			end
		elseif ch.Name == "NpcSpot" or ch.Name == "Counter" then
			local part = ch :: BasePart
			local l = cf:PointToObjectSpace(part.Position)
			if inFoot(l) then
				local x = math.clamp(l.X, rx - rw / 2 + 2, rx + rw / 2 - 2)
				local z = math.clamp(l.Z, rz - rd / 2 + 2, rz + rd / 2 - 2)
				if inLane(Vector3.new(x, 0, z)) then
					x = rx + (if x >= (doorX or 0) then 1 else -1) * math.min(rw / 2 - 2, 6)
					z = rz - rd / 4
				end
				local y = if ch.Name == "NpcSpot" then 3 else math.clamp(l.Y, 0.5, 4)
				part.CFrame = cf * CFrame.new(x, y, z) * (cf.Rotation:Inverse() * part.CFrame.Rotation)
			end
		elseif ch.Name == "Lamp" and ch:IsA("BasePart") then
			table.insert(lamps, ch)
		elseif ch.Name == "Fire" and ch:IsA("BasePart") then
			table.insert(fires, ch)
		elseif ch.Name == "Chimney" and ch:IsA("BasePart") then
			table.insert(smokes, ch)
		end
	end
	local lampSpots: { Vector3 } = {}
	if c.room then
		table.insert(lampSpots, Vector3.new(rx, rh - 2, rz))
	end
	if c.lantern then
		table.insert(lampSpots, (c.lantern :: Vector3) + Vector3.new(0, 0, 0.8))
	end
	-- on a rebuild every fixture was already matched to a spot once, so extras share the last spot
	local function spot(list: { Vector3 }, i: number): Vector3?
		return list[i] or (if again then list[#list] else nil)
	end
	for i, lamp in lamps do
		local at = spot(lampSpots, i)
		if at then
			lamp.CFrame = cf * CFrame.new(at)
			report.lights += 1
		else
			lamp:Destroy()
		end
	end
	for i, fire in fires do
		local at = spot(c.fires, i)
		if at then
			fire.CFrame = cf * CFrame.new(at)
		else
			fire:Destroy()
		end
	end
	for i, s in smokes do
		local at = spot(c.stacks, i)
		if at then
			s.CFrame = cf * CFrame.new(at)
		else
			s:Destroy()
		end
	end
end

function ForgeDwarfTown.convert(model: Model, report: Report, again: boolean?): boolean
	local cf, spec = measure(model)
	if not cf then
		return false
	end
	local kind = kindFor(model, spec)
	if not kind then
		return false
	end
	for _, ch in model:GetChildren() do
		if ch:IsA("MeshPart") or DROP[ch.Name] then
			ch:Destroy()
		end
	end
	model:SetAttribute("StoneStyle", nil)
	local roofKind = model:GetAttribute("RoofKind")
	local roof = if roofKind == "swords"
		then 5
		elseif roofKind == "magic" then 2
		elseif roofKind == "unclaimed" then 3
		elseif roofKind == "neutral" then 4
		else nil
	if roof and seedOf(cf) % 3 == 0 then
		roof = 1
	end
	local folder, c = DwarfKit.build(kind, cf, {
		w = spec.w,
		d = spec.d,
		doorX = spec.doorX,
		gy = spec.gy,
		tall = spec.tall,
		seed = seedOf(cf),
	}, roof)
	if spec.doorX then
		-- a full-width ramp where the street sits lower than the floor, so no doorstep is higher than a stud
		local low = 0
		for _, out in { 2, 4, 6 } do
			local p = cf:PointToWorldSpace(Vector3.new(spec.doorX, 0, spec.d / 2 + out))
			local y = terrainY(p.X, p.Z, cf.Y)
			if y then
				low = math.min(low, y - cf.Y)
			end
		end
		if low < -0.6 then
			local drop = -low
			local len = math.clamp(drop * 2.5, 3, 10)
			local pos = Vector3.new(spec.doorX, -drop / 2, spec.d / 2 + len / 2)
			local ramp = Instance.new("WedgePart")
			ramp.Name = "Ramp"
			ramp.Anchored = true
			ramp.CanTouch = false
			ramp.Material = Enum.Material.Slate
			ramp.Color = DwarfKit.C.basaltMid
			ramp.Size = Vector3.new(14, drop, len)
			ramp.CFrame = cf * CFrame.lookAt(pos, pos + Vector3.zAxis)
			ramp.Parent = folder
			c.n += 1
		end
	end
	settleKept(model, cf, spec, c, report, again)
	local deck = c.deck
	model:SetAttribute("DwarfDeck", if deck then Vector3.new(deck[1], deck[2], deck[3]) else nil)
	local room = c.room
	if room and spec.doorX then
		model:SetAttribute("DwarfRoom", cf * CFrame.new(room[1], room[5] / 2, room[2]))
		model:SetAttribute("DwarfRoomSize", Vector3.new(room[3], room[5], room[4]))
	end
	folder.Parent = model
	model:SetAttribute("Dwarf", kind)
	report.converted += 1
	report.parts += c.n
	report.kinds[kind] = (report.kinds[kind] or 0) + 1
	return true
end

local GATE_STONE = Color3.fromRGB(96, 88, 82)
local GATE_DARK = Color3.fromRGB(58, 54, 54)

-- the gatehouse, rebuilt from parts round the kept sigil, swords and plaque meshes
function ForgeDwarfTown.gate(root: Instance): number
	local marks = root:FindFirstChild("Landmarks")
	local g = marks and marks:FindFirstChild("FGate")
	if not (g and g:IsA("Model")) then
		return 0
	end
	local keep = { Rune = true, Gold = true, Steel = true, Cloth = true, Timber = true }
	for _, ch in g:GetChildren() do
		if (ch:IsA("MeshPart") and not keep[ch.Name]) or DROP[ch.Name] then
			ch:Destroy()
		end
	end
	g:SetAttribute("StoneStyle", nil)
	local pv = g:GetPivot()
	-- the gate faces -Z in its own frame; DwarfKit builders face +Z, so turn the frame round
	local cf = pv * CFrame.Angles(0, math.pi, 0)
	local folder = Instance.new("Folder")
	folder.Name = "Dwarf"
	local n = 0
	local function part(
		name: string,
		pos: Vector3,
		size: Vector3,
		colour: Color3,
		mat: Enum.Material,
		solid: boolean,
		class: string?,
		rot: CFrame?
	): BasePart
		local p = Instance.new(class or "Part") :: BasePart
		p.Name = name
		p.Anchored = true
		p.CanTouch = false
		p.CanCollide = solid
		p.CanQuery = solid
		p.Material = mat
		p.Color = colour
		p.Size = size
		p.CFrame = cf * CFrame.new(pos) * (rot or CFrame.identity)
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		if not solid and size.Magnitude < 6 then
			p.CastShadow = false
		end
		p.Parent = folder
		n += 1
		return p
	end
	local C = DwarfKit.C
	local slate, rock, metal, neon = Enum.Material.Slate, Enum.Material.Basalt, Enum.Material.Metal, Enum.Material.Neon
	local z0, depth = 1, 19
	local zf = z0 + depth / 2
	local towerTop = 60
	for _, sx in { -1, 1 } do
		local tx = sx * 29.5
		part(
			"Tower",
			Vector3.new(tx, (towerTop - 7) / 2, z0),
			Vector3.new(19, towerTop + 7, depth),
			GATE_STONE,
			slate,
			true
		)
		for _, f in { 1, -1 } do
			part(
				"Batter",
				Vector3.new(tx, 1.5, z0 + f * (depth / 2 + 1.5)),
				Vector3.new(19, 17, 3),
				GATE_DARK,
				slate,
				true,
				"WedgePart",
				CFrame.Angles(0, if f > 0 then math.pi else 0, 0)
			)
		end
		part(
			"Batter",
			Vector3.new(tx + sx * 11, 1.5, z0),
			Vector3.new(depth, 17, 3),
			GATE_DARK,
			slate,
			true,
			"WedgePart",
			CFrame.Angles(0, if sx > 0 then -math.pi / 2 else math.pi / 2, 0)
		)
		for _, f in { 1, -1 } do
			for y = 13, towerTop - 4, 4.2 do
				part(
					"Course",
					Vector3.new(tx, y, z0 + f * (depth / 2 + 0.05)),
					Vector3.new(19, 0.35, 0.12),
					C.basalt,
					rock,
					false
				)
			end
		end
		part("Corbel", Vector3.new(tx, towerTop + 0.9, z0), Vector3.new(21.6, 1.8, depth + 2.6), C.basalt, rock, true)
		part(
			"Parapet",
			Vector3.new(tx, towerTop + 3.3, z0 + depth / 2 + 0.6),
			Vector3.new(21.6, 3, 1.4),
			GATE_STONE,
			slate,
			true
		)
		part(
			"Parapet",
			Vector3.new(tx, towerTop + 3.3, z0 - depth / 2 - 0.6),
			Vector3.new(21.6, 3, 1.4),
			GATE_STONE,
			slate,
			true
		)
		part(
			"Parapet",
			Vector3.new(tx + sx * 10.1, towerTop + 3.3, z0),
			Vector3.new(1.4, 3, depth + 1.2),
			GATE_STONE,
			slate,
			true
		)
		for _, f in { 1, -1 } do
			for i = -2, 2 do
				part(
					"Merlon",
					Vector3.new(tx + i * 4.2, towerTop + 6, z0 + f * (depth / 2 + 0.6)),
					Vector3.new(2.2, 2.6, 1.4),
					GATE_STONE,
					slate,
					false
				)
			end
		end
		part(
			"Roof",
			Vector3.new(tx, towerTop + 2.2, z0),
			Vector3.new(19, 0.8, depth),
			C.iron,
			Enum.Material.DiamondPlate,
			true
		)
		part("Brazier", Vector3.new(tx, towerTop + 3.5, z0), Vector3.new(4, 2, 4), C.bronze, metal, false)
		local coals =
			part("BrazierGlow", Vector3.new(tx, towerTop + 4.3, z0), Vector3.new(3.2, 3.2, 3.2), C.ember, neon, false);
		(coals :: Part).Shape = Enum.PartType.Ball
		-- both faces: the town sees the inner one every day
		for _, f in { 1, -1 } do
			local fz = z0 + f * depth / 2
			for _, y in { 22, 38 } do
				part("Slit", Vector3.new(tx, y, fz + f * 0.1), Vector3.new(0.9, 4.5, 0.2), C.basalt, rock, false)
			end
			part("Panel", Vector3.new(tx, 48, fz + f * 0.3), Vector3.new(6, 7.5, 0.6), C.basalt, rock, false)
			part("Sword", Vector3.new(tx, 47.4, fz + f * 0.7), Vector3.new(0.45, 5.4, 0.15), C.gold, metal, false)
			part("SwordGuard", Vector3.new(tx, 49.4, fz + f * 0.75), Vector3.new(2, 0.45, 0.2), C.gold, metal, false)
			part(
				"Rune",
				Vector3.new(tx, 50.6, fz + f * 0.75),
				Vector3.new(0.9, 0.9, 0.15),
				C.glow,
				neon,
				false,
				nil,
				CFrame.Angles(0, 0, math.rad(45))
			)
		end
		for _, hz in { 1, -1 } do
			local a = Vector3.new(tx + sx * 10, towerTop + 7.5, z0 + hz * (depth / 2 + 0.6))
			local b = a + Vector3.new(sx * 2, 2, 0)
			local horn = part("Horn", (a + b) / 2, Vector3.new((b - a).Magnitude, 1.1, 1.1), C.hornBone, slate, false)
			horn.CFrame = CFrame.lookAt(cf:PointToWorldSpace((a + b) / 2), cf:PointToWorldSpace(b))
				* CFrame.Angles(0, math.pi / 2, 0);
			(horn :: Part).Shape = Enum.PartType.Cylinder
		end
	end
	for _, sx in { -1, 1 } do
		part("Jamb", Vector3.new(sx * 18, 15, z0), Vector3.new(4, 30, depth + 2), C.stoneLight, slate, true)
		part("Jamb", Vector3.new(sx * 18, 1.5, z0), Vector3.new(5, 3, depth + 3), C.basalt, rock, true)
		part(
			"Bracket",
			Vector3.new(sx * 14.5, 28, zf - 1),
			Vector3.new(3, 4, 3),
			C.stoneLight,
			slate,
			false,
			"WedgePart",
			CFrame.Angles(0, sx * math.pi / 2, 0) * CFrame.Angles(math.pi, 0, 0)
		)
		part("Lantern", Vector3.new(sx * 18.4, 14.4, zf + 1.6), Vector3.new(1.2, 1.8, 1.2), C.glow, neon, false)
		part("Lantern", Vector3.new(sx * 18.4, 15.6, zf + 1.6), Vector3.new(1.7, 0.6, 1.7), C.bronze, metal, false)
	end
	part("Lintel", Vector3.new(0, 31.5, z0), Vector3.new(40, 3, depth + 3), C.stoneLight, slate, true)
	for _, sg in { -1, 1 } do
		part(
			"Sword",
			Vector3.new(0, 49.6, zf + 0.25),
			Vector3.new(0.8, 20, 0.3),
			C.gold,
			metal,
			false,
			nil,
			CFrame.Angles(0, 0, sg * math.rad(40))
		)
		part(
			"SwordGuard",
			Vector3.new(sg * 5.6, 43, zf + 0.35),
			Vector3.new(3, 0.6, 0.3),
			C.gold,
			metal,
			false,
			nil,
			CFrame.Angles(0, 0, -sg * math.rad(50))
		)
	end
	part("Wall", Vector3.new(0, 44, z0), Vector3.new(40, 22, depth), GATE_STONE, slate, true)
	part("LintelBand", Vector3.new(0, 34, zf + 1.4), Vector3.new(36, 1, 0.6), C.bronze, metal, false)
	local zb = z0 - depth / 2
	part("LintelBand", Vector3.new(0, 34, zb - 1.4), Vector3.new(36, 1, 0.6), C.bronze, metal, false)
	part("Panel", Vector3.new(0, 44, zb - 0.3), Vector3.new(13, 13, 0.6), C.basalt, rock, false)
	part("Panel", Vector3.new(0, 44, zb - 0.55), Vector3.new(11.4, 11.4, 0.2), C.stoneLight, slate, false)
	part("Sword", Vector3.new(0, 42.6, zb - 0.8), Vector3.new(0.9, 13, 0.3), C.gold, metal, false)
	part("SwordGuard", Vector3.new(0, 47.4, zb - 0.9), Vector3.new(5.6, 0.9, 0.4), C.gold, metal, false)
	part(
		"Rune",
		Vector3.new(0, 49.8, zb - 0.9),
		Vector3.new(1.9, 1.9, 0.3),
		C.glow,
		neon,
		false,
		nil,
		CFrame.Angles(0, 0, math.rad(45))
	)
	for _, sx in { -1, 1 } do
		part("Lantern", Vector3.new(sx * 18.4, 14.4, zb - 2.6), Vector3.new(1.2, 1.8, 1.2), C.glow, neon, false)
		part("Lantern", Vector3.new(sx * 18.4, 15.6, zb - 2.6), Vector3.new(1.7, 0.6, 1.7), C.bronze, metal, false)
	end
	for i = -4, 4 do
		local x = i * 4
		part(
			"Chevron",
			Vector3.new(x - 1, 36.5, zf + 0.4),
			Vector3.new(0.6, 3, 0.4),
			C.basalt,
			rock,
			false,
			nil,
			CFrame.Angles(0, 0, math.rad(35))
		)
		part(
			"Chevron",
			Vector3.new(x + 1, 36.5, zf + 0.4),
			Vector3.new(0.6, 3, 0.4),
			C.basalt,
			rock,
			false,
			nil,
			CFrame.Angles(0, 0, math.rad(-35))
		)
	end
	part("Corbel", Vector3.new(0, 55.6, z0), Vector3.new(40, 1.2, depth + 2), C.basalt, rock, true)
	part("Walk", Vector3.new(0, 56.6, z0), Vector3.new(40, 0.8, depth), C.iron, Enum.Material.DiamondPlate, true)
	for _, f in { 1, -1 } do
		part(
			"Parapet",
			Vector3.new(0, 58.2, z0 + f * (depth / 2 + 0.3)),
			Vector3.new(40, 2.4, 1.4),
			GATE_STONE,
			slate,
			true
		)
		for i = -3, 3 do
			part(
				"Merlon",
				Vector3.new(i * 5.2, 60.6, z0 + f * (depth / 2 + 0.3)),
				Vector3.new(2.6, 2.4, 1.4),
				GATE_STONE,
				slate,
				false
			)
		end
	end
	for i = -6, 6 do
		part("Grille", Vector3.new(i * 2.3, 29.2, zf - 3), Vector3.new(0.55, 2.6, 0.55), C.iron, metal, false)
	end
	part("Grille", Vector3.new(0, 28, zf - 3), Vector3.new(30, 0.55, 0.55), C.iron, metal, false)
	for _, ch in g:GetChildren() do
		if ch:IsA("BasePart") and (ch.Name == "Lamp" or ch.Name == "Fire") then
			local l = cf:PointToObjectSpace(ch.Position)
			if l.Y > 50 then
				ch.CFrame = cf * CFrame.new(math.sign(l.X) * 29.5, towerTop + (if ch.Name == "Fire" then 5 else 9), z0)
			else
				ch.CFrame = cf * CFrame.new(math.sign(l.X) * 18.4, 14.4, zf + 1.6)
			end
		end
	end
	folder.Parent = g
	g:SetAttribute("Dwarf", "gate")
	return n
end

function ForgeDwarfTown.run(root: Instance): Report
	local report: Report = { converted = 0, parts = 0, kinds = {}, props = 0, seats = 0, lights = 0 }
	local houses = root:FindFirstChild("Houses")
	if not houses then
		return report
	end
	local i = 0
	for _, m in houses:GetChildren() do
		if m:IsA("Model") and not m:GetAttribute("Dwarf") then
			ForgeDwarfTown.convert(m, report)
			i += 1
			if i % 4 == 0 then
				task.wait()
			end
		end
	end
	local marks = root:FindFirstChild("Landmarks")
	if marks then
		for _, m in marks:GetChildren() do
			if m:IsA("Model") and m.Name ~= "FGate" and BY_NAME[m.Name] and not m:GetAttribute("Dwarf") then
				ForgeDwarfTown.convert(m, report)
				task.wait()
			end
		end
	end
	report.parts += ForgeDwarfTown.gate(root)
	report.parts += ForgeDwarfTown.bridges(root)
	return report
end

-- plank footbridges between tenements whose side walls stand a few studs apart at the same height:
-- a deck from the first tier floor of one to the other, iron rails and a dark doorway in each wall
function ForgeDwarfTown.bridges(root: Instance): number
	local old = root:FindFirstChild("RoofBridges")
	if old then
		old:Destroy()
	end
	local houses = root:FindFirstChild("Houses")
	if not houses then
		return 0
	end
	local list = {}
	for _, m in houses:GetChildren() do
		local cf, deck = m:GetAttribute("DwarfCF"), m:GetAttribute("DwarfDeck")
		if typeof(cf) == "CFrame" and typeof(deck) == "Vector3" then
			table.insert(list, { cf = cf, deck = deck, d = m:GetAttribute("DwarfD") :: number })
		end
	end
	local folder = Instance.new("Folder")
	folder.Name = "RoofBridges"
	local C = DwarfKit.C
	local n = 0
	local function part(name: string, cf: CFrame, size: Vector3, colour: Color3, mat: Enum.Material, solid: boolean)
		local p = Instance.new("Part")
		p.Name = name
		p.Anchored = true
		p.CanTouch = false
		p.CanCollide = solid
		p.CanQuery = solid
		p.CastShadow = size.Magnitude > 6
		p.Material = mat
		p.Color = colour
		p.Size = size
		p.CFrame = cf
		p.Parent = folder
		n += 1
	end
	for i = 1, #list do
		for j = i + 1, #list do
			local a, b = list[i], list[j]
			if a.cf.LookVector:Dot(b.cf.LookVector) < 0.95 then
				continue
			end
			local lb = a.cf:PointToObjectSpace(b.cf.Position)
			if math.abs(lb.Z) > 4 or math.abs(lb.Y) > 2.5 then
				continue
			end
			local side = if lb.X > 0 then 1 else -1
			local wa = if side > 0 then a.deck.Z else a.deck.Y
			local wb = lb.X + (if side > 0 then b.deck.Y else b.deck.Z)
			local gap = (wb - wa) * side
			if gap < 1 or gap > 9 then
				continue
			end
			local z = math.min(0, lb.Z) - math.min(a.d, b.d) * 0.15
			local pa = a.cf:PointToWorldSpace(Vector3.new(wa - side * 1.5, a.deck.X + 0.25, z))
			local pb = a.cf:PointToWorldSpace(Vector3.new(wb + side * 1.5, lb.Y + b.deck.X + 0.25, z))
			local mid = (pa + pb) / 2
			local deckCf = CFrame.lookAt(mid, pb) * CFrame.Angles(0, math.pi / 2, 0)
			part("Plank", deckCf, Vector3.new((pb - pa).Magnitude, 0.5, 3.6), C.bronze, Enum.Material.WoodPlanks, true)
			for _, f in { -1.6, 1.6 } do
				part(
					"Rail",
					deckCf * CFrame.new(0, 2.2, f),
					Vector3.new((pb - pa).Magnitude, 0.3, 0.3),
					C.iron,
					Enum.Material.Metal,
					false
				)
			end
			for _, w in { { wa, a.deck.X, 0 }, { wb, lb.Y + b.deck.X, 1 } } do
				local face = w[1] + (if w[3] == 0 then side else -side) * 0.12
				local at = a.cf:PointToWorldSpace(Vector3.new(face, w[2] + 3.4, z))
				part(
					"BridgeDoor",
					CFrame.lookAt(at, at + a.cf.RightVector),
					Vector3.new(3, 6, 0.25),
					C.basalt,
					Enum.Material.Basalt,
					false
				)
			end
		end
	end
	folder.Parent = root
	return n
end

-- rebuilds every converted building from its saved footprint with the current DwarfKit, keeping its kept props
function ForgeDwarfTown.rebuild(root: Instance, only: { [string]: boolean }?): Report
	local report: Report = { converted = 0, parts = 0, kinds = {}, props = 0, seats = 0, lights = 0 }
	local i = 0
	for _, f in { "Houses", "Landmarks" } do
		local folder = root:FindFirstChild(f)
		if not folder then
			continue
		end
		for _, m in folder:GetChildren() do
			local kind = m:GetAttribute("Dwarf")
			if m:IsA("Model") and typeof(kind) == "string" and kind ~= "gate" and (not only or only[kind]) then
				ForgeDwarfTown.convert(m, report, true)
				i += 1
				if i % 4 == 0 then
					task.wait()
				end
			end
		end
	end
	report.parts += ForgeDwarfTown.bridges(root)
	return report
end

return ForgeDwarfTown
