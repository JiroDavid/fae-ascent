--!strict
-- Turns the Forge kit houses from timber town to dwarven smith city: stone walls, copper and bronze roofs, taller
-- stone chimneys with copper collars, ridge caps with horn or sword finials, riveted copper domes, carved door
-- panels and wall furnaces. Only looks change; doors, colliders and layout stay where the street builder put them.
-- Run after the doors are final: ForgeStoneStyle.run(workspace.ForgeVibe)
local ForgeStoneStyle = {}

local UP = Vector3.yAxis

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local STONE = Enum.Material.Slate
local ROCK = Enum.Material.Basalt
local METAL = Enum.Material.Metal
local SHEET = Enum.Material.CorrodedMetal

local WALL_LIGHT = rgb(116, 116, 126)
local WALLS = { WALL_LIGHT, rgb(90, 86, 94), rgb(128, 120, 118) }
local WALL_DARK = rgb(92, 88, 96)
local RIB_WARM = rgb(128, 122, 124)
local GROUND_STONE = rgb(118, 114, 118)
local BASALT = rgb(70, 66, 72)
local ASHLAR = rgb(134, 130, 134)
local ASHLAR_DARK = rgb(94, 90, 96)
local COPPER = rgb(176, 74, 34)
local COPPER_DEEP = rgb(140, 58, 32)
local BRONZE = rgb(132, 86, 44)
local TILE = rgb(148, 64, 46)
local GOLD = rgb(232, 182, 84)
local FURNACE = rgb(240, 90, 30)
local CLOTH = rgb(150, 98, 46)

local SMITH: { [string]: boolean } = { FSmithy = true, FForgeHall = true, FWarehouse = true }
local DOMED: { [string]: number } =
	{ FShop = 0.55, FWarehouse = 0.6, FForgeHall = 0.35, FTerrace = 0.18, FHouseD = 0.22, FHouseA = 0.15 }
local NO_EXTEND: { [string]: boolean } = { FChimney = true, FFoundry = true, FAqueduct = true, FBoiler = true }

-- roof colour family from the street builder's roof kinds: swords orange, neutral red, unclaimed brown, magic teal
local function roofKind(c: Color3): string
	local r, g, b = c.R * 255, c.G * 255, c.B * 255
	if b > r then
		return "magic"
	elseif r >= 170 then
		return "swords"
	elseif g >= 72 and r < 120 then
		return "unclaimed"
	end
	return "neutral"
end

local function seeded(model: Model): Random
	local p = model:GetPivot().Position
	return Random.new(math.floor(p.X * 7.31 + p.Z * 3.17 + p.Y) % 100000)
end

local function part(
	parent: Instance,
	name: string,
	size: Vector3,
	cf: CFrame,
	mat: Enum.Material,
	colour: Color3,
	solid: boolean,
	shape: Enum.PartType?
): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.CanCollide = solid
	p.CanQuery = solid
	p.Material = mat
	p.Color = colour
	if shape then
		p.Shape = shape
	end
	p.Size = size
	p.CFrame = cf
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if not solid and size.Magnitude < 3 then
		p.CastShadow = false
	end
	p.Parent = parent
	return p
end

local function colliders(model: Model): { BasePart }
	local list = {}
	for _, c in model:GetChildren() do
		if c:IsA("BasePart") and c.Name == "Collider" then
			table.insert(list, c)
		end
	end
	return list
end

local function cast(from: Vector3, dir: Vector3, list: { BasePart }): RaycastResult?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = list
	return workspace:Raycast(from, dir, params)
end

-- the highest top edge of the pitched roof colliders: { centre, along, length }
local function ridge(list: { BasePart }): (Vector3?, Vector3?, number)
	local best, bestDir, bestLen = nil :: Vector3?, nil :: Vector3?, 0
	for _, c in list do
		local tilt = math.acos(math.clamp(math.abs(c.CFrame.UpVector.Y), 0, 1))
		if tilt < 0.25 or tilt > 1.3 or c.Size.Y > 1.2 then
			continue
		end
		local s = c.Size
		local edges = {
			{ Vector3.new(s.X / 2, s.Y / 2, 0), c.CFrame.LookVector, s.Z },
			{ Vector3.new(-s.X / 2, s.Y / 2, 0), c.CFrame.LookVector, s.Z },
			{ Vector3.new(0, s.Y / 2, s.Z / 2), c.CFrame.RightVector, s.X },
			{ Vector3.new(0, s.Y / 2, -s.Z / 2), c.CFrame.RightVector, s.X },
		}
		for _, e in edges do
			local w = c.CFrame:PointToWorldSpace(e[1])
			if
				math.abs((e[2] :: Vector3).Y) < 0.2
				and (
					not best
					or w.Y > (best :: Vector3).Y + 0.3
					or (math.abs(w.Y - (best :: Vector3).Y) <= 0.3 and e[3] > bestLen)
				)
			then
				best, bestDir, bestLen = w, e[2], e[3]
			end
		end
	end
	return best, bestDir, bestLen
end

-- copper edging along the low edge of the two main roof slopes, as on the inn reference
local function eaves(parent: Instance, list: { BasePart }, ridgeY: number, k: number, colour: Color3): number
	local made = 0
	for _, c in list do
		local tilt = math.acos(math.clamp(math.abs(c.CFrame.UpVector.Y), 0, 1))
		if tilt < 0.25 or tilt > 1.3 or c.Size.Y > 1.2 or made >= 2 then
			continue
		end
		local s = c.Size
		local edges = {
			{ Vector3.new(s.X / 2, s.Y / 2, 0), c.CFrame.LookVector, s.Z },
			{ Vector3.new(-s.X / 2, s.Y / 2, 0), c.CFrame.LookVector, s.Z },
			{ Vector3.new(0, s.Y / 2, s.Z / 2), c.CFrame.RightVector, s.X },
			{ Vector3.new(0, s.Y / 2, -s.Z / 2), c.CFrame.RightVector, s.X },
		}
		local hi, lo = nil :: any, nil :: any
		for _, e in edges do
			if math.abs((e[2] :: Vector3).Y) < 0.2 then
				local w = c.CFrame:PointToWorldSpace(e[1])
				if not hi or w.Y > hi[1].Y then
					hi = { w, e[2], e[3] }
				end
				if not lo or w.Y < lo[1].Y then
					lo = { w, e[2], e[3] }
				end
			end
		end
		if hi and lo and math.abs(hi[1].Y - ridgeY) < 0.6 and hi[1].Y - lo[1].Y > 2 and lo[3] > 4 then
			local at = lo[1] + UP * 0.1
			part(
				parent,
				"Eave",
				Vector3.new(0.55 * k, 0.5 * k, lo[3] + 0.3),
				CFrame.lookAt(at, at + lo[2]),
				METAL,
				colour,
				false
			)
			made += 1
		end
	end
	return made
end

local function finial(parent: Instance, top: Vector3, along: Vector3, k: number, kind: number)
	local base = CFrame.lookAt(top, top + along)
	if kind == 1 then
		-- beast head with two swept horns, as on the copper forge reference
		local head = part(
			parent,
			"Finial",
			Vector3.new(1.3, 1.5, 1.8) * k,
			base * CFrame.new(0, 0.75 * k, 0),
			METAL,
			BRONZE,
			false
		)
		for _, side in { -1, 1 } do
			part(
				parent,
				"Horn",
				Vector3.new(0.38, 2.3, 0.38) * k,
				head.CFrame * CFrame.new(side * 0.85 * k, 0.9 * k, 0.2 * k) * CFrame.Angles(0.25, 0, side * -0.75),
				METAL,
				GOLD,
				false
			)
		end
	elseif kind == 2 then
		-- an upright sword: the city's sword motif on the skyline
		part(
			parent,
			"Blade",
			Vector3.new(0.5, 3.6, 0.16) * k,
			base * CFrame.new(0, 2.3 * k, 0),
			METAL,
			rgb(150, 150, 158),
			false
		)
		part(parent, "Guard", Vector3.new(1.9, 0.28, 0.3) * k, base * CFrame.new(0, 0.6 * k, 0), METAL, GOLD, false)
		part(
			parent,
			"Pommel",
			Vector3.new(0.5, 0.5, 0.5) * k,
			base * CFrame.new(0, 0.05 * k, 0),
			METAL,
			GOLD,
			false,
			Enum.PartType.Ball
		)
	else
		part(
			parent,
			"Finial",
			Vector3.new(0.5, 1.8, 0.5) * k,
			base * CFrame.new(0, 0.9 * k, 0),
			METAL,
			COPPER_DEEP,
			false,
			nil
		)
		part(
			parent,
			"FinialCap",
			Vector3.new(0.9, 0.9, 0.9) * k,
			base * CFrame.new(0, 2 * k, 0),
			METAL,
			GOLD,
			false,
			Enum.PartType.Ball
		)
	end
end

local function dome(parent: Instance, at: Vector3, d: number, colour: Color3)
	local cf = CFrame.new(at)
	-- a stone drum standing on the ridge carries the copper dome clear of the roof slopes
	local drumH = d * 0.42
	part(
		parent,
		"DomeDrum",
		Vector3.new(drumH, d * 0.94, d * 0.94),
		cf * CFrame.new(0, drumH / 2, 0) * CFrame.Angles(0, 0, math.pi / 2),
		STONE,
		WALL_DARK,
		true,
		Enum.PartType.Cylinder
	)
	part(
		parent,
		"DomeRing",
		Vector3.new(0.5, d * 1.02, d * 1.02),
		cf * CFrame.new(0, drumH, 0) * CFrame.Angles(0, 0, math.pi / 2),
		METAL,
		BRONZE,
		false,
		Enum.PartType.Cylinder
	)
	part(parent, "Dome", Vector3.one * d * 0.9, cf * CFrame.new(0, drumH, 0), SHEET, colour, true, Enum.PartType.Ball)
	part(
		parent,
		"DomeBand",
		Vector3.new(0.35, d * 0.92, d * 0.92),
		cf * CFrame.new(0, drumH, 0),
		METAL,
		BRONZE,
		false,
		Enum.PartType.Cylinder
	)
	part(
		parent,
		"DomeBand",
		Vector3.new(0.35, d * 0.92, d * 0.92),
		cf * CFrame.new(0, drumH, 0) * CFrame.Angles(0, math.pi / 2, 0),
		METAL,
		BRONZE,
		false,
		Enum.PartType.Cylinder
	)
	part(
		parent,
		"DomeFinial",
		Vector3.new(0.5, 1.6, 0.5) * (d / 8),
		cf * CFrame.new(0, drumH + d * 0.5, 0),
		METAL,
		GOLD,
		false
	)
end

-- a taller stack with a copper collar and a gold band; the smoke rises from the new top
local function chimney(parent: Instance, holder: BasePart, list: { BasePart }, extend: boolean, k: number): boolean
	local hp = holder.Position
	for _, c in list do
		local lp = c.CFrame:PointToObjectSpace(hp)
		local s = c.Size
		local topY = c.Position.Y + s.Y / 2
		if
			math.abs(lp.X) < s.X / 2 + 0.4
			and math.abs(lp.Z) < s.Z / 2 + 0.4
			and topY > hp.Y - 7
			and topY < hp.Y + 1.5
			and s.X < 8
			and s.Z < 8
		then
			local rot = c.CFrame.Rotation
			local foot = Vector3.new(c.Position.X, topY, c.Position.Z)
			local e = if extend then 4.5 * k else 0
			if e > 0 then
				part(
					parent,
					"Stack",
					Vector3.new(s.X * 0.96, e, s.Z * 0.96),
					CFrame.new(foot + UP * (e / 2)) * rot,
					STONE,
					BASALT,
					true
				)
				part(
					parent,
					"StackBand",
					Vector3.new(s.X + 0.24, 0.35 * k, s.Z + 0.24),
					CFrame.new(foot + UP * (e * 0.45)) * rot,
					METAL,
					GOLD,
					false
				)
			end
			part(
				parent,
				"StackCollar",
				Vector3.new(s.X + 0.7, 0.75 * k, s.Z + 0.7),
				CFrame.new(foot + UP * (e + 0.2)) * rot,
				METAL,
				COPPER,
				false
			)
			holder.CFrame = holder.CFrame + UP * e
			return true
		end
	end
	return false
end

local function doorFrame(model: Model): (Vector3?, Vector3?)
	local door, out = model:GetAttribute("Door"), model:GetAttribute("Out")
	if typeof(door) == "Vector3" and typeof(out) == "Vector3" and out.Magnitude > 0.5 then
		return door, Vector3.new(out.X, 0, out.Z).Unit
	end
	return nil, nil
end

-- distance back from a point in front of the wall to the collider face, or nil where there is an opening
local function depth(p: Vector3, out: Vector3, list: { BasePart }): number?
	local hit = cast(p + out * 5, -out * 9, list)
	return if hit then (hit.Position - (p + out * 5)).Magnitude else nil
end

local function relief(parent: Instance, door: Vector3, out: Vector3, list: { BasePart }, k: number, rng: Random)
	local right = out:Cross(UP)
	local lintel
	for h = 4, 16, 0.5 do
		if depth(door + UP * h, out, list) then
			lintel = h
			break
		end
	end
	if not lintel then
		return
	end
	local y = lintel + 1.1 * k
	local d = depth(door + UP * y, out, list)
	local dl, dr = depth(door + UP * y + right * 1.9 * k, out, list), depth(door + UP * y - right * 1.9 * k, out, list)
	if not d or not dl or not dr or math.abs(dl - d) > 0.3 or math.abs(dr - d) > 0.3 then
		return
	end
	local face = door + UP * y + out * (5 - d)
	local cf = CFrame.lookAt(face + out * 0.18, face + out * 2)
	part(parent, "Relief", Vector3.new(3.6 * k, 1.5 * k, 0.32), cf, STONE, BASALT, false)
	part(
		parent,
		"ReliefFrame",
		Vector3.new(3.9 * k, 0.22 * k, 0.4),
		cf * CFrame.new(0, -0.8 * k, 0),
		METAL,
		BRONZE,
		false
	)
	if rng:NextNumber() < 0.5 then
		part(
			parent,
			"ReliefBlade",
			Vector3.new(2.7 * k, 0.26 * k, 0.12),
			cf * CFrame.new(0.3 * k, 0, -0.2),
			METAL,
			GOLD,
			false
		)
		part(
			parent,
			"ReliefGuard",
			Vector3.new(0.2 * k, 0.95 * k, 0.14),
			cf * CFrame.new(-1.0 * k, 0, -0.21),
			METAL,
			GOLD,
			false
		)
	else
		part(
			parent,
			"ReliefAnvil",
			Vector3.new(1.8 * k, 0.4 * k, 0.12),
			cf * CFrame.new(0, 0.2 * k, -0.2),
			METAL,
			GOLD,
			false
		)
		part(
			parent,
			"ReliefAnvilFoot",
			Vector3.new(0.8 * k, 0.55 * k, 0.12),
			cf * CFrame.new(0, -0.25 * k, -0.2),
			METAL,
			GOLD,
			false
		)
	end
end

-- a stone furnace boss against a solid stretch of wall beside the door, glowing mouth and copper flue up the wall
local function furnace(
	parent: Instance,
	model: Model,
	door: Vector3,
	out: Vector3,
	list: { BasePart },
	k: number,
	rng: Random
): boolean
	local right = out:Cross(UP)
	local w, h, dp = 3.2 * k, 4.4 * k, 1.7 * k
	local sides = if rng:NextNumber() < 0.5 then { 1, -1 } else { -1, 1 }
	for _, side in sides do
		local base = door + right * side * (4.6 + w / 2)
		local d0
		local ok = true
		for _, y in { 0.8, h * 0.5, h, h + 2.5 * k } do
			for _, lat in { -w / 2 + 0.2, 0, w / 2 - 0.2 } do
				local d = depth(base + UP * y + right * lat, out, list)
				if not d or (d0 and math.abs(d - d0) > 0.35) then
					ok = false
					break
				end
				d0 = d0 or d
			end
			if not ok then
				break
			end
		end
		if not ok or not d0 then
			continue
		end
		local face = base + out * (5 - d0)
		-- the street slopes away from many doorsteps, so the furnace grows down to the lowest ground under it
		local rays = RaycastParams.new()
		rays.FilterType = Enum.RaycastFilterType.Exclude
		rays.FilterDescendantsInstances = { model }
		rays.RespectCanCollide = true
		local low, high = math.huge, -math.huge
		for _, lat in { -w * 0.45, w * 0.45 } do
			for _, o in { 0.2, dp - 0.2 } do
				local p = face + right * lat + out * o
				local hit = workspace:Raycast(Vector3.new(p.X, door.Y + 3, p.Z), Vector3.new(0, -8, 0), rays)
				if not hit then
					low = -math.huge
					break
				end
				low, high = math.min(low, hit.Position.Y), math.max(high, hit.Position.Y)
			end
		end
		if low == -math.huge or high - low > 2.5 then
			continue
		end
		local top = door.Y + h - 0.4
		local bottom = low - 0.25
		local hh = top - bottom
		local mid = (top + bottom) / 2 - face.Y
		local mouthY = door.Y + h * 0.38 - (top + bottom) / 2
		local cf = CFrame.lookAt(face + out * (dp / 2) + UP * mid, face + out * 10 + UP * mid)
		local params = OverlapParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { model, workspace.Terrain }
		local clash = false
		for _, p in workspace:GetPartBoundsInBox(cf, Vector3.new(w, hh, dp) - Vector3.new(0.3, 0.3, 0.3), params) do
			if p.CanCollide or p.Transparency < 1 then
				clash = true
				break
			end
		end
		if clash then
			continue
		end
		part(parent, "Furnace", Vector3.new(w, hh, dp), cf, ROCK, BASALT, true)
		part(
			parent,
			"FurnaceBand",
			Vector3.new(w + 0.3, 0.45 * k, dp + 0.3),
			cf * CFrame.new(0, hh / 2 - 0.5 * k, 0),
			METAL,
			COPPER,
			false
		)
		part(
			parent,
			"FurnacePlinth",
			Vector3.new(w + 0.3, 0.5 * k, dp + 0.3),
			cf * CFrame.new(0, -hh / 2 + 0.25 * k, 0),
			METAL,
			BRONZE,
			false
		)
		part(
			parent,
			"FurnaceMouth",
			Vector3.new(w * 0.46, h * 0.32, 0.2),
			cf * CFrame.new(0, mouthY, -dp / 2 - 0.02),
			Enum.Material.Neon,
			FURNACE,
			false
		)
		local flue = 7 * k
		part(
			parent,
			"Flue",
			Vector3.new(flue, 0.75 * k, 0.75 * k),
			cf * CFrame.new(w * 0.28, hh / 2 + flue / 2, dp * 0.1) * CFrame.Angles(0, 0, math.pi / 2),
			METAL,
			COPPER,
			false,
			Enum.PartType.Cylinder
		)
		return true
	end
	return false
end

local function remap(model: Model, light: boolean, tone: number): string?
	local kind
	for _, d in model:GetChildren() do
		if not d:IsA("MeshPart") then
			continue
		end
		local n = d.Name
		-- plain engine materials: the FA_ variants carry a brown colour map that turns every grey stone to timber brown
		if n == "Plaster" then
			-- coursed masonry texture: a flat infill between the old frame lines would still read as plaster
			d.Material, d.MaterialVariant, d.Color = Enum.Material.Brick, "", WALLS[tone]
		elseif n == "Timber" then
			-- pale dressed stone over darker brick: a dark frame on a flat panel is what reads as half-timber
			local w = WALLS[tone]
			d.Material, d.MaterialVariant, d.Color =
				Enum.Material.Slate,
				"",
				if SMITH[model.Name]
					then RIB_WARM
					else Color3.new(math.min(w.R * 1.18, 0.62), math.min(w.G * 1.18, 0.6), math.min(w.B * 1.18, 0.6))
		elseif n == "Stone" then
			d.Material, d.MaterialVariant, d.Color = Enum.Material.Slate, "", GROUND_STONE
		elseif n == "StoneDark" then
			d.Material, d.MaterialVariant, d.Color = Enum.Material.Basalt, "", BASALT
		elseif n == "Ashlar" then
			d.Material, d.MaterialVariant, d.Color = Enum.Material.Slate, "", if light then ASHLAR else WALL_DARK
		elseif n == "AshlarDark" then
			d.Material, d.MaterialVariant, d.Color = Enum.Material.Slate, "", ASHLAR_DARK
		elseif n == "ClothBlue" then
			d.Color = CLOTH
		elseif n == "Slate" then
			kind = (model:GetAttribute("RoofKind") :: string?) or roofKind(d.Color)
			model:SetAttribute("RoofKind", kind)
			-- the corroded metal texture reads as riveted sheet plates, as on the reference roofs
			if kind == "swords" then
				d.Material, d.MaterialVariant, d.Color = SHEET, "", COPPER
			elseif kind == "unclaimed" then
				d.Material, d.MaterialVariant, d.Color = SHEET, "", BRONZE
			elseif kind == "magic" then
				d.Material, d.MaterialVariant, d.Color = SHEET, "", COPPER_DEEP
			elseif kind == "neutral" then
				d.Material, d.MaterialVariant, d.Color = Enum.Material.Slate, "FA_slate", TILE
			end
		end
	end
	return kind
end

export type Report = {
	styled: number,
	parts: number,
	domes: number,
	furnaces: number,
	chimneys: number,
	reliefs: number,
	ridges: number,
}

function ForgeStoneStyle.style(model: Model, report: Report, landmark: boolean)
	if model:GetAttribute("StoneStyle") then
		return
	end
	local rng = seeded(model)
	local light = rng:NextNumber() < 0.6
	local kind = remap(model, light, rng:NextInteger(1, #WALLS))
	local k = math.clamp((model:GetAttribute("Size") :: number?) or 1, 0.9, 1.7)
	local dress = Instance.new("Folder")
	dress.Name = "StoneDress"
	local list = colliders(model)
	local name = model.Name
	for _, c in model:GetChildren() do
		if c:IsA("BasePart") and c.Name == "Chimney" and c:FindFirstChildOfClass("ParticleEmitter") then
			if chimney(dress, c, list, not NO_EXTEND[name] and not landmark, k) then
				report.chimneys += 1
			end
		end
	end
	if not landmark then
		local top, along, len = ridge(list)
		if top and along and len > 4 then
			local capColour = if kind == "neutral" then COPPER else COPPER_DEEP
			part(
				dress,
				"RidgeCap",
				Vector3.new(0.9 * k, 0.6 * k, len + 0.4),
				CFrame.lookAt(top + UP * 0.15, top + UP * 0.15 + along),
				METAL,
				capColour,
				false
			)
			report.ridges += 1
			eaves(dress, list, top.Y, k, capColour)
			local chance = DOMED[name] or 0
			if chance > 0 and rng:NextNumber() < chance and len > 10 then
				local d = math.clamp(len * 0.34, 6, 12)
				dome(dress, top - UP * 0.4, d, if kind == "swords" then COPPER_DEEP else COPPER)
				report.domes += 1
			else
				finial(dress, top + along * (len / 2 - 0.6 * k), along, k, rng:NextInteger(1, 3))
			end
		end
		local door, out = doorFrame(model)
		if door and out then
			relief(dress, door, out, list, k, rng)
			if dress:FindFirstChild("Relief") then
				report.reliefs += 1
			end
			if (SMITH[name] or rng:NextNumber() < 0.3) and furnace(dress, model, door, out, list, k, rng) then
				report.furnaces += 1
			end
		end
	end
	report.parts += #dress:GetChildren()
	dress.Parent = model
	model:SetAttribute("StoneStyle", 1)
	report.styled += 1
end

-- removes the added pieces so a style pass can run again; materials are reset by the next style pass
function ForgeStoneStyle.strip(root: Instance)
	for _, folder in { root:FindFirstChild("Houses"), root:FindFirstChild("Landmarks") } do
		if folder then
			for _, m in folder:GetChildren() do
				local d = m:FindFirstChild("StoneDress")
				if d then
					for _, p in d:GetChildren() do
						if p.Name == "Stack" then
							for _, c in m:GetChildren() do
								if
									c.Name == "Chimney"
									and c:IsA("BasePart")
									and math.abs(c.Position.X - p.Position.X) < 3
									and math.abs(c.Position.Z - p.Position.Z) < 3
								then
									c.CFrame = c.CFrame - UP * p.Size.Y
								end
							end
						end
					end
					d:Destroy()
				end
				m:SetAttribute("StoneStyle", nil)
			end
		end
	end
end

local SKIP_LANDMARK: { [string]: boolean } = { FMonument = true }

function ForgeStoneStyle.run(root: Instance): Report
	local report: Report = { styled = 0, parts = 0, domes = 0, furnaces = 0, chimneys = 0, reliefs = 0, ridges = 0 }
	local n = 0
	for _, pair in { { "Houses", false }, { "Landmarks", true } } do
		local folder = root:FindFirstChild(pair[1] :: string)
		if folder then
			for _, m in folder:GetChildren() do
				if m:IsA("Model") and not SKIP_LANDMARK[m.Name] then
					ForgeStoneStyle.style(m, report, pair[2] :: boolean)
					n += 1
					if n % 12 == 0 then
						task.wait()
					end
				end
			end
		end
	end
	return report
end

return ForgeStoneStyle
