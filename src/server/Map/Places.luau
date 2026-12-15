--!strict
-- the set pieces: landmarks, the town's terraces and water's edge, the elven wood and the falls
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Land = require(ReplicatedStorage.Shared.Data.Land)
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Village = require(ReplicatedStorage.Shared.Data.Village)
local Kit = require(script.Parent.Kit)

local STONE = Color3.fromRGB(186, 180, 168)
local WOOD = Color3.fromRGB(122, 86, 58)
local PLANK = Color3.fromRGB(148, 108, 72)

local Places = {}

local world: Folder

local function group(name: string, always: boolean?): Model
	local m = Instance.new("Model")
	m.Name = name
	if always then
		m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	end
	m.Parent = world
	return m
end

local function box(at: CFrame, size: Vector3, colour: Color3, material: Enum.Material, parent: Instance): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.CFrame, p.Size, p.Color, p.Material = at, size, colour, material
	p.Parent = parent
	return p
end

local function unseen(at: CFrame, size: Vector3, parent: Instance)
	local p = box(at, size, WOOD, Enum.Material.Wood, parent)
	p.Name = "Collider"
	p.Transparency, p.CastShadow, p.CanTouch = 1, false, false
end

local function ground(x: number, z: number): number
	return Map.height(x, z)
end

local function random(seed: number): () -> number
	return function()
		seed = (seed * 16807) % 2147483647
		return seed / 2147483647
	end
end

local function place(name: string, origin: CFrame, parent: Instance, scale: Vector3?): { [string]: MeshPart }
	local made = Kit.place(name, origin, parent, scale)
	Kit.collide(name, origin, parent, scale)
	return made
end

local function facing(x: number, y: number, z: number, toX: number, toZ: number): CFrame
	return CFrame.lookAt(Vector3.new(x, y, z), Vector3.new(toX, y, toZ))
end

local function landmarks()
	for _, mark in Map.landmarks do
		local m = group(mark.id, true)
		local origin = facing(mark.x, ground(mark.x, mark.z), mark.z, mark.fx, mark.fz)
		for _, asset in mark.assets do
			place(asset, origin, m, mark.scale and Vector3.one * mark.scale)
		end
	end
end

-- the elven wood --------------------------------------------------------------------

local KINDS = { "Elder1", "Elder2", "Elder3", "Elder4", "Elder5", "Elder6", "Faebloom" }

local function around(deck: Village.Deck, angle: number, radius: number, y: number?): Vector3
	return Vector3.new(deck.x + math.cos(angle) * radius, y or deck.y, deck.z + math.sin(angle) * radius)
end

local function gap(a: number, b: number): number
	return math.abs((a - b + math.pi) % (math.pi * 2) - math.pi)
end

local function ropeBridge(a: Village.Deck, b: Village.Deck, parent: Instance)
	local flat = Vector3.new(b.x - a.x, 0, b.z - a.z).Unit
	local from = Vector3.new(a.x, a.y, a.z) + flat * (Village.DECK_OUTER - 1)
	local to = Vector3.new(b.x, b.y, b.z) - flat * (Village.DECK_OUTER - 1)
	local length = (to - from).Magnitude
	local count = math.max(1, math.ceil(length / 10))
	local sag = math.min(5, length / 16)
	local function at(t: number): Vector3
		return from:Lerp(to, t) - Vector3.new(0, sag * 4 * t * (1 - t), 0)
	end
	for i = 1, count do
		local p, q = at((i - 1) / count), at(i / count)
		local long = (q - p).Magnitude
		local frame = CFrame.lookAt((p + q) / 2, q) * CFrame.Angles(0, math.pi / 2, 0)
		Kit.place("Span", frame, parent, Vector3.new(long / 10, 1, 1))
		unseen(frame * CFrame.new(0, -0.4, 0), Vector3.new(long + 0.4, 0.8, 8.6), parent)
		for _, side in { -4.3, 4.3 } do
			unseen(frame * CFrame.new(0, 1.7, side), Vector3.new(long, 3.4, 0.4), parent)
		end
	end
end

-- planks winding round a tree; returns the angle of the first step
local function spiral(plan: Village.Plan, stair: Village.Stair, parent: Instance): number
	local deck = plan.decks[stair.deck]
	local tree = plan.giants[deck.tree]
	local radius, turn = Village.STAIR_RADIUS, 3.4 / Village.STAIR_RADIUS
	local from = stair.from
	local grounded = from == tree.y
	local count = math.ceil((deck.y - from) / 1.05)
	if grounded then
		local start = around(deck, stair.arrive - count * turn, radius)
		from = ground(start.X, start.Z)
		count = math.max(1, math.ceil((deck.y - from) / 1.05))
	end
	for i = 1, count do
		local angle = stair.arrive - (count - i) * turn
		local y = from + (deck.y - from) * i / count
		local p = around(deck, angle, radius, y - 0.4)
		local frame = CFrame.lookAt(p, Vector3.new(deck.x, p.Y, deck.z))
		box(frame, Vector3.new(3.7, 0.8, 10), PLANK, Enum.Material.WoodPlanks, parent)
		if i % 5 == 0 then
			box(frame * CFrame.new(0, 2.6, 4.6), Vector3.new(0.5, 4.4, 0.5), WOOD, Enum.Material.Wood, parent)
			local inner = Vector3.new(deck.x, y - 22, deck.z)
			local outer = p - Vector3.new(0, 0.6, 0)
			local brace = box(
				CFrame.lookAt((inner + outer) / 2, outer),
				Vector3.new(1.2, 1.2, (outer - inner).Magnitude),
				WOOD,
				Enum.Material.Wood,
				parent
			)
			brace.CanCollide = false
		end
	end
	return stair.arrive - count * turn
end

local function elvenWood()
	local plan = Map.village()
	local rand = random(29)
	local crowns, trunks = group("Elderwood", true), group("ElderTrunks")
	local village = group("Sylvareth")

	for i, tree in plan.giants do
		local name = KINDS[tree.kind]
		local origin = CFrame.new(tree.x, tree.y - 3, tree.z) * CFrame.Angles(0, tree.turn, 0)
		local made = Kit.place(name, origin, crowns, Vector3.one * tree.scale)
		-- only the village's own crowns throw shade, or the whole forest floor goes black
		local near = (tree.x - Village.x) ^ 2 + (tree.z - Village.z) ^ 2 < Village.r ^ 2
		for suffix, part in made do
			if suffix:match("^Leaf") then
				part.CastShadow = near
			end
		end
		Kit.collide(name, origin, trunks, Vector3.one * tree.scale)
		if i % 20 == 0 then
			task.wait()
		end
	end

	local woods = group("Woods", true)
	for i, tree in plan.woods do
		local name = "Wood" .. tree.kind
		local origin = CFrame.new(tree.x, tree.y - 2, tree.z) * CFrame.Angles(0, tree.turn, 0)
		for _, part in Kit.place(name, origin, woods, Vector3.one * tree.scale) do
			part.CastShadow = false
		end
		Kit.collide(name, origin, trunks, Vector3.one * tree.scale)
		if i % 100 == 0 then
			task.wait()
		end
	end
	for i, tree in plan.shrubs do
		local origin = CFrame.new(tree.x, tree.y - 1, tree.z) * CFrame.Angles(0, tree.turn, 0)
		for _, part in Kit.place("Shrub" .. tree.kind, origin, woods, Vector3.one * tree.scale) do
			part.CastShadow = false
		end
		if i % 150 == 0 then
			task.wait()
		end
	end

	local linked: { { number } } = {}
	for i = 1, #plan.decks do
		linked[i] = {}
	end
	for _, link in plan.links do
		local a, b = plan.decks[link.a], plan.decks[link.b]
		ropeBridge(a, b, village)
		table.insert(linked[link.a], math.atan2(b.z - a.z, b.x - a.x))
		table.insert(linked[link.b], math.atan2(a.z - b.z, a.x - b.x))
	end
	for _, stair in plan.stairs do
		local start = spiral(plan, stair, village)
		table.insert(linked[stair.deck], stair.arrive)
		for j, other in plan.decks do
			if other.tree == plan.decks[stair.deck].tree and other.y == stair.from then
				table.insert(linked[j], start)
			end
		end
		task.wait()
	end

	for i, deck in plan.decks do
		place("Deck", CFrame.new(deck.x, deck.y, deck.z) * CFrame.Angles(0, i, 0), village)
		for k = 0, 26 do
			local angle = k / 27 * math.pi * 2
			local open = false
			for _, taken in linked[i] do
				open = open or gap(angle, taken) < 0.2
			end
			if not open then
				local p = around(deck, angle, Village.DECK_OUTER - 0.8)
				local out = around(deck, angle, Village.DECK_OUTER + 6)
				place("Rail", CFrame.lookAt(p, out), village)
			end
		end
		-- a treehouse on the quietest side
		local best, room = 0, -1
		for k = 0, 15 do
			local angle = k / 16 * math.pi * 2
			local nearest = math.pi
			for _, taken in linked[i] do
				nearest = math.min(nearest, gap(angle, taken))
			end
			if nearest > room then
				best, room = angle, nearest
			end
		end
		if room > 0.55 and (i % 4 ~= 0 or deck.level == 2) then
			local p, out = around(deck, best, 28), around(deck, best, 60)
			-- the door looks along the walkway, not out into the air
			local turn = CFrame.lookAt(p, out) * CFrame.Angles(0, math.pi / 2, 0)
			place(({ "HutA", "HutB", "HutC" })[i % 3 + 1], turn, village)
		end
		for k = 1, 2 do
			local p = around(deck, best + math.pi + k * 0.7, Village.DECK_OUTER - 4)
			local made = place("Lantern", CFrame.new(p) * CFrame.Angles(0, best + k, 0), village)
			if k == 1 and made.Glow then
				local light = Instance.new("PointLight")
				light.Color, light.Range, light.Brightness = made.Glow.Color, 28, 1.2
				light.Parent = made.Glow
				light:AddTag("NightLight")
			end
		end
		if i % 10 == 0 then
			task.wait()
		end
	end

	-- lamps beside the road, flowers underfoot and hoops to fly through
	for r, road in Map.roads do
		if Map.widths[r] >= 9 then
			for i = 1, #road - 1 do
				local a, b = Vector2.new(road[i][1], road[i][2]), Vector2.new(road[i + 1][1], road[i + 1][2])
				local unit, length = (b - a).Unit, (b - a).Magnitude
				local side = Vector2.new(-unit.Y, unit.X) * (Map.widths[r] / 2 + 5)
				for d = 20, length, 56 do
					local p = a + unit * d + side * (if d % 112 < 56 then 1 else -1)
					if (p - Vector2.new(Village.x, Village.z)).Magnitude < Village.r then
						local made = place("Lantern", CFrame.new(p.X, ground(p.X, p.Y), p.Y), village)
						if made.Glow and d % 112 < 56 then
							local light = Instance.new("PointLight")
							light.Color, light.Range, light.Brightness = made.Glow.Color, 26, 1
							light.Parent = made.Glow
							light:AddTag("NightLight")
						end
					end
				end
			end
		end
	end
	for i = 1, 260 do
		local angle, far = rand() * math.pi * 2, math.sqrt(rand()) * Village.r
		local x, z = Village.x + math.cos(angle) * far, Village.z + math.sin(angle) * far
		if Map.roadDistance(x, z) > 14 and ground(x, z) > Map.GROUND + 1 then
			local name = if i % 3 == 0 then "Shrub2" else "Blooms"
			Kit.place(
				name,
				CFrame.new(x, ground(x, z) - 0.6, z) * CFrame.Angles(0, angle * 5, 0),
				village,
				Vector3.one * (0.8 + rand() * 1.2)
			)
		end
	end
	local datum = ground(Village.x, Village.z)
	for i, spot in { { -90, 820 }, { -250, 640 }, { -200, 400 }, { 40, 260 }, { 230, 480 }, { 120, 740 } } do
		local nextX, nextZ = if i % 2 == 0 then -250 else 120, spot[2] - 160
		place("Ring", facing(spot[1], datum + 96 + i * 13, spot[2], nextX, nextZ), village)
	end
end

-- streams that spill off the gorge's rim
local function falls()
	local f = group("Falls", true)
	for _, x in { -1150, -420, 640, 1180 } do
		local river = -420
		local best = math.huge
		for z = -800, -100, 4 do
			local d = Land.gorgeDistance(x, z)
			if d < best then
				best, river = d, z
			end
		end
		local rim = river
		while rim < river + 260 and Land.gorgeDistance(x, rim) < 150 do
			rim += 4
		end
		local top = Vector3.new(x, ground(x, rim + 4) + 1, rim)
		local foot = Vector3.new(x, Map.GROUND - 2, river + 34)
		local anchor = box(CFrame.new(top), Vector3.one, STONE, Enum.Material.Rock, f)
		anchor.Transparency, anchor.CanCollide, anchor.CanQuery = 1, false, false
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent = anchor, anchor
		a.WorldCFrame = CFrame.lookAt(top, top - Vector3.zAxis) * CFrame.Angles(0, math.pi / 2, 0)
		b.WorldCFrame = CFrame.fromMatrix(foot, -Vector3.yAxis, Vector3.zAxis)
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = a, b
		beam.CurveSize0, beam.CurveSize1 = (top - foot).Magnitude * 0.35, (top - foot).Magnitude * 0.3
		beam.Width0, beam.Width1 = 14, 26
		beam.Texture, beam.TextureMode = "rbxassetid://115081210428144", Enum.TextureMode.Wrap
		beam.TextureLength, beam.TextureSpeed = 40, 1.4
		beam.Color = ColorSequence.new(Color3.fromRGB(200, 234, 255))
		beam.Transparency = NumberSequence.new(0.1, 0.35)
		beam.FaceCamera, beam.Segments, beam.LightInfluence = true, 24, 0.7
		beam.Parent = anchor
		local mist = Instance.new("ParticleEmitter")
		mist.Color = ColorSequence.new(Color3.fromRGB(225, 242, 255))
		mist.Size, mist.Transparency = NumberSequence.new(6, 16), NumberSequence.new(0.6, 1)
		mist.Lifetime, mist.Rate, mist.Speed = NumberRange.new(2, 3), 10, NumberRange.new(4, 9)
		mist.SpreadAngle = Vector2.new(60, 60)
		local spot = box(CFrame.new(foot + Vector3.new(0, 4, 0)), Vector3.new(16, 1, 6), STONE, Enum.Material.Rock, f)
		spot.Transparency, spot.CanCollide, spot.CanQuery = 1, false, false
		mist.Parent = spot
	end
end

function Places.build(parent: Folder)
	world = parent
	landmarks()
	elvenWood()
	falls()
end

return Places
