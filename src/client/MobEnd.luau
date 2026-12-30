--!strict
-- how the big ones end, and what is left of two small ones. The Thorn Golem's heart goes out while cracks of light run
-- through him, then he falls apart into his own stones. The Bramble Witch stiffens into dead briar that the wind takes
-- leaf by leaf, her hat and her steel stay a while. A slime bursts into drops, the pot of a spitter breaks.
-- Everything runs on the server's clock from the moment of death and out of the pose the body has then, so it fits every
-- finisher and whoever comes late. The pieces are anchored pictures: nobody bumps into them, no ray stops at them.
-- MobView asks draw(...) for every dead body, true means that it is drawn here, and calls step once a frame
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Arenas = require(Shared.Data.Arenas)
local NewMobs = require(Shared.Data.NewMobs)
local BossEnd = require(Shared.Rules.BossEnd)
local CameraRules = require(Shared.Rules.CameraRules)
local MobClip = require(Shared.Rules.MobClip)
local Tumble = require(Shared.Rules.Tumble)
local BossFall = require(script.Parent:WaitForChild("BossFall"))
local BossFx = require(script.Parent:WaitForChild("BossFx"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))
local MobBeats = require(script.Parent:WaitForChild("MobBeats"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Ragdoll6 = require(script.Parent:WaitForChild("Ragdoll6"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))

type Faller = {
	part: BasePart,
	size: Vector3,
	fall: Tumble.Fall,
	-- seconds after the end began until it lets go, and how wide it is on the ground
	wait: number,
	radius: number,
	-- a root shrinks where it lies, a drop spreads
	wither: Vector3?,
	landed: boolean,
	lying: boolean,
	-- what stays fast on it, as the tip on the hat
	riders: { { part: BasePart, at: CFrame } },
}
type Leaf = { part: BasePart?, size: Vector3, at: Vector3, from: number, colour: Color3, phase: number }
type Going = { part: BasePart, clear: number, from: number }
type End = {
	folder: Folder,
	spare: Spare?,
	-- on the server's clock: when it began, when the pieces go and when nothing is left
	start: number,
	leaves: number,
	til: number,
	-- they sink into the ground, or only fade
	sinks: boolean,
	fallers: { Faller },
	going: { Going },
	flying: { Leaf },
	wind: Vector3,
	dust: number,
}
-- one thin ray of light between two stones: `turn` says which way round the joint it breaks out
type Seam = { part: BasePart, joint: number, from: number, wide: number, turn: number, lead: boolean }
type Before = { seams: { Seam }, wooden: { [string]: boolean }, order: { [string]: number }? }

local MobEnd = {}
local ends: { End } = {}
local before: { [number]: Before } = {}
-- bodies that are drawn here, until the server has surely taken them away
local taken: { [number]: number } = {}
-- the pieces they will fall into, laid out under the ground while he still stands. The engine needs a quarter of a second
-- to draw a part that has just got a new parent, and for so long there was nobody
type Spare = { folder: Folder, parts: { [string]: BasePart } }
local spares: { [number]: Spare } = {}
local DEEP = Vector3.new(0, -60, 0)

local ZERO, ONE = Vector3.zero, Vector3.one
-- seconds after the death. The twelfth stroke of his clock (death_full) goes through him, with it he breaks
local GOLEM = { cracks = 0.35, takes = 1.36, lies = 4.2, sinks = 1.5, free = 7 }
-- she reaches for the last sword when she stands still, a moment later the wind comes
local WITCH = { stiffens = 0.55, takes = 1.75, wind = 0.4, blows = 0.95, lies = 4.4, sinks = 1.1, free = 6 }
-- pieces that move, leaves and small bits: everywhere, and on phones or low graphics
local BUDGET = { pieces = { 30, 13 }, leaves = { 30, 12 }, swords = { 6, 2 }, bits = { 8, 4 }, thorns = { 8, 3 } }
local LEAF_LIFE = 1.7
-- a player keeps this much room, and what is this far away is not worth pieces
local ROOM, SEEN = 2.6, 170
-- under full colour: neon this wide would only be white
local CRACK = Color3.fromRGB(214, 112, 46)
local BRIAR = { Color3.fromRGB(92, 70, 54), Color3.fromRGB(78, 62, 50), Color3.fromRGB(104, 80, 58) }
local PETAL = Color3.fromRGB(98, 46, 50)
local LEAVES = {
	Color3.fromRGB(124, 88, 54),
	Color3.fromRGB(146, 104, 60),
	Color3.fromRGB(94, 66, 72),
	Color3.fromRGB(112, 52, 50),
}
local CLAY = Color3.fromRGB(112, 98, 84)
-- the joints that light shows through, by the part below them
local SEAMS = {
	"LeftUpperArm",
	"RightUpperArm",
	"Head",
	"UpperTorso",
	"LeftUpperLeg",
	"RightUpperLeg",
	"LeftLowerArm",
	"RightLowerArm",
	"ArchLeft",
	"ArchRight",
	"LeftHand",
	"RightHand",
	"LeftLowerLeg",
	"RightLowerLeg",
}
-- what she leaves behind; swords beyond the budget go with the leaves
local KEPT = { Hat = true, HatTip = true, Handle = true }

local player = Players.LocalPlayer

local function calm(): boolean
	return player:GetAttribute("Effects") == false or GuiService.ReducedMotionEnabled
end

local function low(): number
	local slider = GraphicsMode.robloxLevel()
	local weak = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		or GraphicsMode.level == "Low"
		or (slider >= 1 and slider <= 3)
	return if weak then 2 else 1
end

local function numbers(v: Vector3): { number }
	return { v.X, v.Y, v.Z }
end

local function eased(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

---------------------------------------------------------------- falling

type Loose = { part: BasePart, at: CFrame, size: Vector3, wither: Vector3?, wait: number? }

local function turnOf(cf: CFrame): { number }
	local axis, angle = cf:ToAxisAngle()
	local s = math.sin(angle / 2)
	return { axis.X * s, axis.Y * s, axis.Z * s, math.cos(angle / 2) }
end

local function groundAt(x: number, y: number, z: number, params: RaycastParams): (number, Vector3)
	local hit = workspace:Raycast(Vector3.new(x, y + 6, z), Vector3.new(0, -40, 0), params)
	return if hit then hit.Position.Y else y, if hit then hit.Normal else Vector3.yAxis
end

local function radiusOf(size: Vector3): number
	local thin = math.min(size.X, size.Y, size.Z)
	-- half of the two broad sides, which is what it covers when it lies
	return (size.X + size.Y + size.Z - thin) / 4
end

-- works out where everything goes. centre is where the loot lies: that circle and the players stay free
local function throw(
	list: { Loose },
	centre: Vector3,
	free: number,
	rng: Random,
	plain: boolean,
	far: number
): { Faller }
	local params = Fx.groundOnly()
	local keep: { Tumble.Disc } = { { x = centre.X, z = centre.Z, r = free } }
	for _, one in Players:GetPlayers() do
		local at = one.Character and one.Character:GetPivot().Position
		if at and (at - centre).Magnitude < free + 16 then
			table.insert(keep, { x = at.X, z = at.Z, r = ROOM })
		end
	end
	local discs: { Tumble.Disc } = {}
	for i, loose in list do
		local p = loose.at.Position
		local out = (p - centre) * Vector3.new(1, 0, 1)
		if out.Magnitude < 1 then
			local angle = rng:NextNumber(0, 2 * math.pi)
			out = Vector3.new(math.cos(angle), 0, math.sin(angle))
		end
		local by = out.Unit * rng:NextNumber(0.3, 1) * far
		discs[i] = { x = p.X + by.X, z = p.Z + by.Z, r = radiusOf(loose.size) * 0.8 }
	end
	Tumble.spread(discs, keep)
	local out: { Faller } = {}
	local start: number = (groundAt(centre.X, centre.Y, centre.Z, params))
	for i, loose in list do
		local p, disc, wide = loose.at.Position, discs[i], radiusOf(loose.size)
		local eye = Vector3.new(centre.X, start + 3, centre.Z)
		local way = Vector3.new(disc.x, start + 3, disc.z) - eye
		local wall = workspace:Raycast(eye, way, params)
		if wall then
			-- it stops at a wall instead of going through it
			local back = eye + way.Unit * math.max(wall.Distance - wide, 0)
			disc.x, disc.z = back.X, back.Z
		end
		local floor, up = groundAt(disc.x, start, disc.z, params)
		local heavy = wide > 2.2
		local faller: Faller = {
			part = loose.part,
			size = loose.size,
			fall = Tumble.new({
				at = numbers(p),
				turn = turnOf(loose.at),
				half = numbers(loose.size / 2),
				x = disc.x,
				z = disc.z,
				from = start,
				to = floor,
				up = numbers(if up.Y > 0.7 then up else Vector3.yAxis),
				turns = if plain or heavy then 0 else 1,
				keeps = if plain then 0 elseif heavy then 0.24 else 0.4,
				lift = if plain then 0 else rng:NextNumber(1, if heavy then 4 else 9),
			}),
			wait = loose.wait or 0,
			radius = wide,
			wither = loose.wither,
			landed = false,
			lying = false,
			riders = {},
		}
		table.insert(out, faller)
	end
	return out
end

local function begin(start: number, lies: number, goes: number, sinks: boolean): End
	local folder = Instance.new("Folder")
	folder.Name = "MobEnd"
	folder.Parent = workspace
	local one: End = {
		folder = folder,
		start = start,
		leaves = start + lies,
		til = start + lies + goes,
		sinks = sinks,
		fallers = {},
		going = {},
		flying = {},
		wind = Vector3.zAxis,
		dust = 0,
	}
	table.insert(ends, one)
	return one
end

local function prepare(id: number, body: MobBody.Body)
	if spares[id] then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "MobSpare"
	local parts: { [string]: BasePart } = {}
	for name, piece in body.pieces do
		local part = piece.part:Clone()
		part.LocalTransparencyModifier = 0
		part.CFrame = piece.part.CFrame + DEEP
		part.Parent = folder
		parts[name] = part
	end
	folder.Parent = workspace
	spares[id] = { folder = folder, parts = parts }
end

-- the pieces of a body where they are now. They belong to it no longer
local function take(
	id: number,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose,
	folder: Folder
): { [string]: Loose }
	local parts: { BasePart }, places: { CFrame } = {}, {}
	MobBody.place(body, foot, pose, ZERO, parts, places)
	local at: { [BasePart]: CFrame } = {}
	for i, part in parts do
		at[part] = places[i]
	end
	local out: { [string]: Loose } = {}
	local spare = spares[id]
	spares[id] = nil
	for name, piece in body.pieces do
		local cf = at[piece.part]
		local ready = spare and spare.parts[name]
		if cf and ready then
			ready.CFrame = cf
			out[name] = { part = ready, at = cf, size = ready.Size }
			piece.part.Parent = nil
		elseif cf then
			-- CameraClear may have made it see-through
			piece.part.LocalTransparencyModifier = 0
			piece.part.CFrame = cf
			piece.part.Parent = folder
			out[name] = { part = piece.part, at = cf, size = piece.part.Size }
		end
	end
	MobBody.glow(body, 0, 1)
	table.clear(body.pieces)
	return out
end

---------------------------------------------------------------- the place answers

-- the lamps of its arena sink with it and come back slowly
local function hush(kind: string)
	local arena = Arenas.list[NewMobs.replaces[kind] or kind]
	local all = workspace:FindFirstChild("BossArenas")
	local place = arena and all and all:FindFirstChild(arena.area)
	for _, d in if place then place:GetDescendants() else {} do
		local goal: { [string]: any }? = nil
		local was: { [string]: any } = {}
		if d:IsA("PointLight") then
			was.Brightness = d:GetAttribute("Whole") or d.Brightness
			d:SetAttribute("Whole", was.Brightness)
			goal = { Brightness = was.Brightness * 0.12 }
		elseif d:IsA("BasePart") and d.Name == "Glow" then
			was.Transparency, goal = 0, { Transparency = 0.6 }
		end
		if goal then
			TweenService:Create(d, TweenInfo.new(1.1, Enum.EasingStyle.Sine), goal):Play()
			task.delay(4.6, function()
				TweenService:Create(d, TweenInfo.new(3, Enum.EasingStyle.Sine), was):Play()
			end)
		end
	end
end

---------------------------------------------------------------- the golem

local function median(v: Vector3): number
	return v.X + v.Y + v.Z - math.max(v.X, v.Y, v.Z) - math.min(v.X, v.Y, v.Z)
end

local function cracks(id: number, body: MobBody.Body, folder: Instance): Before
	local seams: { Seam } = {}
	local most = if low() == 2 then 6 else #SEAMS
	for i, name in SEAMS do
		for index, joint in body.joints do
			if i > most or joint.to ~= name then
				continue
			end
			local over, under = body.pieces[joint.from], body.pieces[name]
			if not over or not under then
				continue
			end
			local rng, rays = Random.new(id * 31 + i), if low() == 2 then 3 else 5
			for ray = 1, rays do
				local part = Fx.neon(ONE * 0.05, CFrame.new(under.part.Position), CRACK)
				part.Transparency = 1
				part.Parent = folder
				table.insert(seams, {
					part = part,
					joint = index,
					-- from the heart outwards
					from = GOLEM.cracks + 0.65 * i / #SEAMS + rng:NextNumber(0, 0.12),
					wide = math.min(median(over.size), median(under.size)) * rng:NextNumber(0.5, 0.72),
					turn = (ray + rng:NextNumber(-0.3, 0.3)) * math.pi * 2 / rays,
					lead = ray == 1,
				})
			end
		end
	end
	local made: Before = { seams = seams, wooden = {}, order = nil }
	before[id] = made
	return made
end

local function breaking(
	id: number,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose,
	jerk: Vector3,
	t: number,
	parts: { BasePart },
	places: { CFrame }
)
	local first = #parts + 1
	MobBody.place(body, foot, pose, jerk, parts, places)
	-- no light in the eyes any more
	MobBody.glow(body, math.min(body.lit, 1 - eased(t / 0.6)), 1)
	if calm() then
		return
	end
	local mine = before[id] or cracks(id, body, body.folder)
	prepare(id, body)
	-- he gapes at the joints, more and more until he breaks
	local x = eased((t - GOLEM.cracks) / (GOLEM.takes - GOLEM.cracks))
	local chest = body.pieces.UpperTorso
	local middle = foot.Position + Vector3.new(0, body.stand, 0)
	for i = first, #parts do
		if chest and parts[i] == chest.part then
			middle = places[i].Position
		end
	end
	local at: { [BasePart]: CFrame } = {}
	for i = first, #parts do
		local off = places[i].Position - middle
		if off.Magnitude > 0.5 then
			local shake = math.sin(t * 61 + i * 2.4) * 0.07 * x
			places[i] += off.Unit * (0.3 * x) + Vector3.new(shake, 0, -shake)
		end
		at[parts[i]] = places[i]
	end
	for _, seam in mine.seams do
		local joint = body.joints[seam.joint]
		local over, under = body.pieces[joint.from], body.pieces[joint.to]
		local a, b = over and at[over.part], under and at[under.part]
		if not a or not b then
			continue
		end
		local grown = eased((t - seam.from) / 0.16)
		local spot = (if over.turn then a * over.turn:Inverse() else a) * joint.c0.Position
		local line = b.Position - a.Position
		if line.Magnitude > 0.1 then
			local long = seam.wide * grown + 0.05
			seam.part.Size = Vector3.new(0.07, long, 0.07 + 0.05 * grown)
			-- it flickers a little and never burns full
			seam.part.Transparency = 1 - grown * (0.82 + 0.14 * math.sin(t * 23 + seam.joint))
			table.insert(parts, seam.part)
			table.insert(
				places,
				CFrame.lookAlong(spot, line) * CFrame.Angles(0, 0, seam.turn) * CFrame.new(0, long / 2, 0)
			)
		end
	end
end

local function collapse(
	id: number,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose,
	loot: Vector3,
	start: number,
	paired: boolean,
	late: boolean
)
	local plain = calm()
	local one =
		begin(start + GOLEM.takes, if plain then 2.6 else GOLEM.lies, if plain then 0.6 else GOLEM.sinks, not plain)
	one.spare = spares[id]
	local pieces = take(id, body, foot, pose, one.folder)
	local names: { string } = {}
	for name in pieces do
		table.insert(names, name)
	end
	table.sort(names, function(a, b)
		local x, y = pieces[a].size, pieces[b].size
		local p, q = x.X * x.Y * x.Z, y.X * y.Y * y.Z
		return if p == q then a < b else p > q
	end)
	local rng = Random.new(id)
	local list: { Loose } = {}
	for i, name in names do
		local loose = pieces[name]
		if i > BUDGET.pieces[low()] then
			-- too many for this machine: the small ones are lost in the dust
			table.insert(one.going, { part = loose.part, clear = 0, from = 0 })
			continue
		end
		local briar = string.sub(name, 1, 5) == "Briar" or name == "Pods"
		loose.wither = if briar then Vector3.new(0.4, 0.72, 0.4) else nil
		-- the arms let go first, what he stood on last
		local leg = string.find(name, "Leg") or string.find(name, "Foot") or name == "LowerTorso"
		loose.wait = if plain then 0 elseif leg then 0.22 elseif i == 1 then 0.12 else rng:NextNumber(0, 0.14)
		table.insert(list, loose)
	end
	one.fallers = throw(list, loot, GOLEM.free, rng, plain, 3)
	local mine = before[id]
	before[id] = nil
	if late or plain then
		return
	end
	for i, seam in if mine then mine.seams else {} do
		seam.part.Parent = one.folder
		if seam.lead and i <= 30 then
			Fx.sparks(seam.part.Position, CRACK, 3, 13)
		end
		Fx.fade(seam.part, 0.28, { Size = Vector3.new(0.03, seam.wide * 1.7, 0.03) })
	end
	if paired then
		-- the finisher has stopped his clock, so its last stroke is heard here
		Sfx.play("toll", { at = foot.Position, pitch = MobClip.toll(1) })
	end
	Sfx.play("stagger", { at = foot.Position })
	hush(body.kind)
	local char = player.Character
	local near = if char then 1 - (char:GetPivot().Position - loot).Magnitude / 60 else 0
	if near > 0 then
		ShoulderCamera.trauma(0.4 * math.sqrt(near))
	end
end

---------------------------------------------------------------- the witch

local function briar(part: BasePart, name: string, i: number)
	if part:IsA("MeshPart") then
		part.TextureID = ""
		local look = part:FindFirstChildOfClass("SurfaceAppearance")
		if look then
			look:Destroy()
		end
	end
	local skirt = string.sub(name, 1, 5) == "Skirt"
	part.Color = if skirt then PETAL else BRIAR[i % #BRIAR + 1]
	part.Material = Enum.Material.Wood
end

local function steel(name: string): boolean
	return KEPT[name] == true or string.sub(name, 1, 5) == "Sword"
end

-- from her feet to her head she turns into dead wood. She is still moving, slower and slower
local function stiffening(
	id: number,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose,
	jerk: Vector3,
	t: number,
	parts: { BasePart },
	places: { CFrame }
)
	local first = #parts + 1
	MobBody.place(body, foot, pose, jerk, parts, places)
	MobBody.glow(body, math.min(body.lit, 1 - eased(t / 0.6)), 1)
	local mine: Before = before[id] or { seams = {}, wooden = {}, order = nil }
	before[id] = mine
	if t < WITCH.stiffens then
		return
	end
	prepare(id, body)
	local order = mine.order
	if not order then
		local height: { [BasePart]: number } = {}
		local least, most = math.huge, -math.huge
		for i = first, #parts do
			local y = places[i].Position.Y
			height[parts[i]] = y
			least, most = math.min(least, y), math.max(most, y)
		end
		local made: { [string]: number } = {}
		for name, piece in body.pieces do
			made[name] = ((height[piece.part] or least) - least) / math.max(most - least, 0.1)
		end
		order = made
		mine.order = made
	end
	local x = (t - WITCH.stiffens) / (WITCH.takes - WITCH.stiffens - 0.1)
	for name, share in order :: { [string]: number } do
		local piece = body.pieces[name]
		if piece and share <= x and not mine.wooden[name] and not steel(name) then
			mine.wooden[name] = true
			briar(piece.part, name, #name + math.floor(share * 17))
		end
	end
end

local function scatter(
	id: number,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose,
	loot: Vector3,
	start: number,
	late: boolean
)
	local weak = low()
	local one = begin(start + WITCH.takes, WITCH.lies, WITCH.sinks, true)
	one.spare = spares[id]
	local pieces = take(id, body, foot, pose, one.folder)
	before[id] = nil
	local rng = Random.new(id)
	-- away from whoever she looks at
	one.wind = CFrame.Angles(0, rng:NextNumber(-0.6, 0.6), 0)
		:VectorToWorldSpace(-foot.LookVector * Vector3.new(1, 0, 1)).Unit
	local names: { string } = {}
	local least: number, most: number = math.huge, -math.huge
	for name, loose in pieces do
		table.insert(names, name)
		local along = loose.at.Position:Dot(one.wind)
		least, most = math.min(least, along), math.max(most, along)
	end
	table.sort(names)
	local function when(at: Vector3): number
		return WITCH.wind + WITCH.blows * (at:Dot(one.wind) - least) / math.max(most - least, 0.1)
	end
	local list: { Loose } = {}
	local wood: { Loose } = {}
	local swords = 0
	for i, name in names do
		local loose = pieces[name]
		local from = when(loose.at.Position)
		local sword = string.sub(name, 1, 5) == "Sword"
		swords += if sword then 1 else 0
		if name == "HatTip" and pieces.Hat then
			continue
		elseif KEPT[name] or (sword and swords <= BUDGET.swords[weak]) then
			loose.wait = from * 0.7
			table.insert(list, loose)
			continue
		end
		if not sword then
			briar(loose.part, name, i)
		end
		table.insert(one.going, { part = loose.part, clear = 0, from = from })
		table.insert(wood, loose)
	end
	one.fallers = throw(list, loot, WITCH.free, rng, false, 1.5)
	local hat, tip = pieces.Hat, pieces.HatTip
	for _, faller in one.fallers do
		if hat and tip and faller.part == hat.part then
			table.insert(faller.riders, { part = tip.part, at = hat.at:ToObjectSpace(tip.at) })
		end
	end
	if late then
		return
	end
	-- thorns break out of her where she has turned to wood
	for i = 1, math.min(BUDGET.thorns[weak], #wood) do
		local loose = wood[rng:NextInteger(1, #wood)]
		local way = (loose.at.Position - foot.Position) * Vector3.new(1, 0.3, 1)
		way = if way.Magnitude > 0.2 then way.Unit else Vector3.xAxis
		local at = CFrame.lookAlong(loose.at.Position, way) * CFrame.Angles(-math.pi / 2, 0, 0)
		local tall = rng:NextNumber(0.9, 1.5)
		local thorn = Fx.mesh("fx2_thorn", at, 0.1, BRIAR[i % #BRIAR + 1], Enum.Material.Wood)
		if thorn then
			local cf, size = Fx.fit("fx2_thorn", at, tall)
			TweenService:Create(thorn, TweenInfo.new(0.22, Enum.EasingStyle.Back), { CFrame = cf, Size = size }):Play()
			thorn.Parent = one.folder
			table.insert(one.going, { part = thorn, clear = 0, from = when(loose.at.Position) })
		end
	end
	for i = 1, BUDGET.leaves[weak] do
		local loose = wood[(i * 7) % #wood + 1]
		local half = loose.size / 2
		local off = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)) * half
		table.insert(one.flying, {
			part = nil,
			size = ONE * rng:NextNumber(0.9, 1.6),
			at = loose.at * off,
			from = when(loose.at.Position) + rng:NextNumber(0, 0.3),
			colour = LEAVES[rng:NextInteger(1, #LEAVES)],
			phase = rng:NextNumber(0, 6),
		})
	end
	Sfx.play("stagger", { at = foot.Position, volume = 0.6 })
	hush(body.kind)
end

---------------------------------------------------------------- the new bosses

-- how each of them breaks up is a row of Rules/BossEnd. The body stays the one that fell, so every pose fits
type Bit = { part: BasePart, size: Vector3, clear: number, share: number, out: Vector3, emitters: { ParticleEmitter } }
type Crumble = { bits: { [BasePart]: Bit }, on: boolean, thumped: boolean, over: boolean }
local crumbles: { [number]: Crumble } = {}
-- of what a style throws off, on phones and low graphics
local WEAK = 0.4

local function flecks(part: BasePart, layer: BossEnd.Layer, share: number, big: number): ParticleEmitter?
	local picture = BossFx.texture(layer.picture)
	if not picture then
		return nil
	end
	local n = layer.n * share
	if n < 0.5 then
		return nil
	end
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Enabled = picture, false
	e.Shape, e.ShapeStyle = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeStyle.Volume
	if layer.grid then
		e.FlipbookLayout = if layer.grid == 4
			then Enum.ParticleFlipbookLayout.Grid4x4
			else Enum.ParticleFlipbookLayout.Grid2x2
		if layer.film then
			e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		else
			e.FlipbookMode, e.FlipbookStartRandom = Enum.ParticleFlipbookMode.Loop, true
			e.FlipbookFramerate = NumberRange.new(0)
		end
	end
	local colours = layer.colours
	local c = colours[(#part.Name + math.floor(n * 7)) % #colours + 1]
	local colour = Color3.fromRGB(c[1], c[2], c[3])
	e.Color = ColorSequence.new(colour, colour:Lerp(Color3.new(), 0.25))
	local light = layer.light or 0
	e.LightEmission, e.LightInfluence = light, 1 - light
	local size = layer.size * big
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, size * 0.6, size * 0.2),
		NumberSequenceKeypoint.new(0.3, size, size * 0.3),
		NumberSequenceKeypoint.new(1, size * (if layer.film then 1.5 else 0.5)),
	})
	local clear = layer.clear or 0
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.08, clear),
		NumberSequenceKeypoint.new(0.65, clear),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(layer.life * 0.6, layer.life)
	e.Speed, e.SpreadAngle = NumberRange.new(layer.speed * 0.2, layer.speed), Vector2.new(180, 180)
	e.Acceleration, e.Drag = Vector3.new(0, layer.rise, 0), layer.drag
	e.Rotation = if layer.spin == 0 then NumberRange.new(0) else NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-layer.spin, layer.spin)
	e.Rate = n / 0.6
	e.Parent = part
	return e
end

-- the order of the pieces and what each throws off, worked out once from the pose it lies in
local function loosen(
	body: MobBody.Body,
	parts: { BasePart },
	places: { CFrame },
	first: number,
	plain: boolean
): Crumble
	local style = BossEnd.style(body.kind)
	local out: Crumble = { bits = {}, on = true, thumped = true, over = false }
	local own: { [BasePart]: any } = {}
	for _, piece in body.pieces do
		if piece.faded < 1 then
			own[piece.part] = piece
		end
	end
	local middle, count = ZERO, 0
	local least, most = math.huge, -math.huge
	for i = first, #parts do
		if own[parts[i]] then
			middle += places[i].Position
			count += 1
			least, most = math.min(least, places[i].Y), math.max(most, places[i].Y)
		end
	end
	middle /= math.max(count, 1)
	local far, whole = 0.1, 0.1
	for i = first, #parts do
		if own[parts[i]] then
			local s = parts[i].Size
			far = math.max(far, (places[i].Position - middle).Magnitude)
			whole += (s.X * s.Y * s.Z) ^ 0.5
		end
	end
	local big = math.clamp(far / 6, 0.8, 1.7)
	for i = first, #parts do
		local part = parts[i]
		local piece = own[part]
		if not piece then
			continue
		end
		local s, off = part.Size, places[i].Position - middle
		local height = (places[i].Y - least) / math.max(most - least, 0.1)
		local bit: Bit = {
			part = part,
			size = s,
			clear = piece.faded,
			share = if style.order == "up"
				then height
				elseif style.order == "down" then 1 - height
				else 1 - off.Magnitude / far,
			out = if off.Magnitude > 0.1 then off.Unit * style.out else ZERO,
			emitters = {},
		}
		out.bits[part] = bit
		if plain then
			-- all of it together and slowly, for whoever wants no effects
			bit.share, bit.out = 0.5, ZERO
			continue
		end
		local share = (s.X * s.Y * s.Z) ^ 0.5 / whole * (if low() == 2 then WEAK else 1)
		for _, layer in style.layers do
			local e = flecks(part, layer, share, big)
			if e then
				table.insert(bit.emitters, e)
			end
		end
		local tint = Color3.fromRGB(style.tint[1], style.tint[2], style.tint[3])
		local look = part:FindFirstChildOfClass("SurfaceAppearance")
		local info = TweenInfo.new(0.7, Enum.EasingStyle.Sine)
		if look then
			pcall(function()
				TweenService:Create(look, info, { Color = tint } :: any):Play()
			end)
		elseif not (part:IsA("MeshPart") and part.TextureID ~= "") then
			TweenService:Create(part, info, { Color = part.Color:Lerp(tint, 0.6) }):Play()
		end
	end
	return out
end

-- draws a dead boss from its last blow until nothing of it is left. t: seconds since then on the clock of its clip
function MobEnd.boss(
	id: number,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose,
	jerk: Vector3,
	t: number,
	paired: boolean,
	parts: { BasePart },
	places: { CFrame }
)
	local first = #parts + 1
	MobBody.place(body, foot, pose, jerk, parts, places)
	local plan = BossEnd.row(body.kind)
	local x = t - BossEnd.begins(body.kind, paired)
	local mine = crumbles[id]
	if not mine then
		mine = { bits = {}, on = false, thumped = paired or t > plan.down, over = false }
		crumbles[id] = mine
	end
	local now = mine :: Crumble
	if not now.thumped and t >= plan.down then
		now.thumped = true
		-- it comes down with all its weight. Its own marks and sounds are BossFx's and BossVoice's
		local size = math.max(body.stand, 3)
		if not calm() then
			for i = 1, if low() == 2 then 3 else 6 do
				local way = CFrame.Angles(0, i * 1.05, 0).LookVector
				MobBeats.puff(foot.Position + way * size * 0.55, math.min(size * 0.8, 5), 4)
			end
		end
		local char = player.Character
		local near = if char then 1 - (char:GetPivot().Position - foot.Position).Magnitude / 60 else 0
		if near > 0 then
			ShoulderCamera.trauma(math.clamp(0.3 + size * 0.035, 0.35, 0.6) * math.sqrt(near))
		end
	end
	if x < 0 or now.over then
		if now.over then
			MobBody.fade(body, 1)
		end
		return
	end
	if x >= BossEnd.BREAKS then
		now.over = true
		for _, bit in now.bits do
			for _, e in bit.emitters do
				e.Enabled = false
			end
		end
		MobBody.fade(body, 1)
		BossFall.over()
		return
	end
	if not now.on then
		-- posed without the jerk of the last blow it lies as it will stay
		now = loosen(body, parts, places, first, calm())
		crumbles[id] = now
		if not calm() then
			hush(body.kind)
		end
	end
	local style = BossEnd.style(body.kind)
	for i = first, #parts do
		local bit = now.bits[parts[i]]
		if not bit then
			continue
		end
		local gone = BossEnd.gone(bit.share, x)
		for _, e in bit.emitters do
			e.Enabled = gone > 0 and gone < 1
		end
		if gone > 0 then
			local part = bit.part
			-- it holds its shape until what comes off it hides the edge, then it goes quickly
			part.Transparency = bit.clear + (1 - bit.clear) * math.clamp((gone - 0.25) / 0.6, 0, 1)
			part.Size = bit.size * (1 - 0.14 * gone)
			part.CastShadow = gone < 0.5
			places[i] += (bit.out - Vector3.new(0, style.down, 0)) * gone * gone
		end
	end
end

-- something it takes off and lets fall, as Aurel his crown: a copy that comes to lie on the ground
function MobEnd.shed(part: BasePart, stays: number)
	local copy = part:Clone()
	copy.Transparency, copy.LocalTransparencyModifier = 0, 0
	local one = begin(workspace:GetServerTimeNow(), stays, 1, false)
	copy.Parent = one.folder
	one.fallers =
		throw({ { part = copy, at = part.CFrame, size = part.Size } }, part.Position, 0, Random.new(7), false, 1)
end

---------------------------------------------------------------- what MobView calls

-- draws a dead body if its end is made here. at: where it died and its loot lies; t: seconds since then; paired: a
-- finisher holds it
function MobEnd.draw(
	id: number,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose,
	jerk: Vector3,
	at: Vector3,
	t: number,
	paired: boolean,
	parts: { BasePart },
	places: { CFrame }
): boolean
	local golem = body.kind == "thorn_golem"
	if not body.jointed or not (golem or body.kind == "bramble_witch") then
		return false
	elseif taken[id] then
		if next(body.pieces) then
			-- streamed out and in again, or its meshes came late: its pieces already lie there
			MobBody.fade(body, 1)
			table.clear(body.pieces)
		end
		return true
	elseif not golem and calm() then
		-- she lies down as she always did and fades
		return false
	end
	local start = workspace:GetServerTimeNow() - t
	if t < (if golem then GOLEM.takes else WITCH.takes) then
		if golem then
			breaking(id, body, foot, pose, jerk, t, parts, places)
		else
			stiffening(id, body, foot, pose, jerk, t, parts, places)
		end
		return true
	end
	taken[id] = os.clock() + 12
	local late = t > (if golem then GOLEM.takes else WITCH.takes) + 0.4
	if (at - workspace.CurrentCamera.CFrame.Position).Magnitude > SEEN then
		MobBody.fade(body, 1)
		table.clear(body.pieces)
	elseif golem then
		collapse(id, body, foot, pose, at, start, paired, late)
	else
		scatter(id, body, foot, pose, at, start, late)
	end
	return true
end

-- a model that is gone before its end began takes the cracks with it, they hang in its body
function MobEnd.forget(id: number)
	before[id] = nil
	crumbles[id] = nil
	Ragdoll6.forget(id)
	if spares[id] then
		spares[id].folder:Destroy()
		spares[id] = nil
	end
end

-- the small ones, when their body begins to fade
function MobEnd.small(id: number, body: MobBody.Body, foot: Vector3)
	local slime = body.kind == "slime"
	if calm() or not (slime or body.kind == "spitter") then
		return
	elseif (foot - workspace.CurrentCamera.CFrame.Position).Magnitude > SEEN / 2 then
		return
	end
	local pot = body.pieces.Body
	local middle = if pot then pot.part.Position else foot + Vector3.new(0, body.stand, 0)
	local rng = Random.new(id)
	local one = begin(workspace:GetServerTimeNow(), if slime then 1.3 else 2.2, 0.45, not slime)
	local list: { Loose } = {}
	for i = 1, BUDGET.bits[low()] do
		local angle = i * 2.4
		local off = Vector3.new(math.cos(angle), rng:NextNumber(-0.3, 0.6), math.sin(angle)) * rng:NextNumber(0.5, 0.9)
		local at = CFrame.new(middle + off) * CFrame.Angles(0, -angle, 0)
		local part: BasePart
		if slime then
			local across = rng:NextNumber(0.35, 0.75)
			-- a little flat already, so it comes to lie on the side it spreads on
			part = Fx.neon(Vector3.new(1, 0.92, 1) * across, at, MobBody.colour("slime"), Enum.PartType.Ball)
			part.Material, part.Transparency = Enum.Material.SmoothPlastic, 0.2
			-- a ball stays round whatever its size says, this one has to go flat
			local round = Instance.new("SpecialMesh")
			round.MeshType = Enum.MeshType.Sphere;
			(part :: Part).Shape = Enum.PartType.Block
			round.Parent = part
		else
			local size = Vector3.new(0.22, rng:NextNumber(0.7, 1.2), rng:NextNumber(0.7, 1.3))
			part = Instance.new("WedgePart")
			part.Size, part.Material = size, Enum.Material.Slate
			part.Color = CLAY:Lerp(Color3.new(), rng:NextNumber(0, 0.25))
			part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
			part.CFrame = at
		end
		part.Parent = one.folder
		table.insert(list, {
			part = part,
			at = at,
			size = part.Size,
			wither = if slime then Vector3.new(1.8, 0.22, 1.8) else nil,
		})
	end
	one.fallers = throw(list, middle, 1.2, rng, false, 2)
	if not slime then
		Sfx.play("deflect", { at = middle, volume = 0.5 })
		if pot then
			-- it is in pieces now, only what grew in it fades
			pot.faded = 1
			pot.part.Transparency = 1
		end
	end
end

---------------------------------------------------------------- every frame

local function dusted(one: End, faller: Faller, since: number)
	if faller.radius < 1.6 or one.dust >= 7 or since > faller.fall.lands + 0.3 or calm() then
		return
	end
	one.dust += 1
	local s = faller.fall.spec
	local at = faller.part.Position
	MobBeats.puff(Vector3.new(at.X, s.to, at.Z), math.min(faller.radius * 1.5, 6), if low() == 2 then 5 else 9)
	if one.dust % 2 == 1 then
		Sfx.play(
			"slam",
			{ at = at, volume = math.min(0.25 + faller.radius * 0.12, 0.8), pitch = 1.25 - faller.radius * 0.1 }
		)
	end
end

local function move(one: End, now: number, dt: number, parts: { BasePart }, places: { CFrame })
	local t = now - one.start
	local goes = math.clamp((now - one.leaves) / (one.til - one.leaves), 0, 1)
	local eye = workspace.CurrentCamera.CFrame.Position
	local char = player.Character
	local me = char and char:GetPivot().Position
	for _, faller in one.fallers do
		local since = t - faller.wait
		local fall, part = faller.fall, faller.part
		if since >= fall.lands and not faller.landed then
			faller.landed = true
			dusted(one, faller, since)
		end
		local withers = faller.wither
		if not faller.lying or goes > 0 or (withers and since < fall.time + 1.4) then
			local x, y, z, q = Tumble.at(fall, math.max(since, 0))
			if withers and since > fall.lands then
				local small = ONE:Lerp(withers, eased((since - fall.lands) / 1.2))
				part.Size = faller.size * small
				-- it stays on the ground while it gets thinner
				y -= Tumble.support(q, fall.spec.half) - Tumble.support(q, numbers(part.Size / 2))
			end
			if goes > 0 then
				if one.sinks then
					y -= goes * goes * (Tumble.support(q, numbers(part.Size / 2)) * 2.4 + 0.3)
				else
					part.Transparency = math.max(part.Transparency, goes)
				end
			end
			table.insert(parts, part)
			local cf = CFrame.new(x, y, z, q[1], q[2], q[3], q[4])
			table.insert(places, cf)
			for _, rider in faller.riders do
				table.insert(parts, rider.part)
				table.insert(places, cf * rider.at)
			end
			faller.lying = since > fall.time + 0.1
		end
		-- a great stone between him and the camera must not hide him
		local size = faller.radius * 1.1
		local hides = faller.radius > 1.2
			and me ~= nil
			and CameraRules.between(numbers(eye), numbers(me), numbers(part.Position), size, size) < 0.4
		local clear, goal = part.LocalTransparencyModifier, if hides then 0.78 else 0
		if clear ~= goal then
			part.LocalTransparencyModifier = if goal > clear
				then math.min(goal, clear + dt / 0.1)
				else math.max(goal, clear - dt / 0.3)
			for _, rider in faller.riders do
				rider.part.LocalTransparencyModifier = part.LocalTransparencyModifier
			end
		end
	end
	for i = #one.going, 1, -1 do
		local going = one.going[i]
		local x = math.clamp((t - going.from) / 0.34, 0, 1)
		if x > 0 then
			going.part.Transparency = going.clear + (1 - going.clear) * x
		end
		if x >= 1 then
			going.part:Destroy()
			table.remove(one.going, i)
		end
	end
	for i = #one.flying, 1, -1 do
		local leaf = one.flying[i]
		local x = t - leaf.from
		if x < 0 then
			continue
		elseif x > LEAF_LIFE then
			if leaf.part then
				leaf.part:Destroy()
			end
			table.remove(one.flying, i)
			continue
		end
		local part = leaf.part
		if not part then
			local size = leaf.size
			local made: BasePart = Fx.mesh(
				"fx2_leaf",
				CFrame.new(leaf.at),
				size,
				leaf.colour,
				Enum.Material.SmoothPlastic
			) or Fx.neon(Vector3.new(0.4, 0.06, 1) * size, CFrame.new(leaf.at), leaf.colour)
			made.Material = Enum.Material.SmoothPlastic
			made.Parent = one.folder
			leaf.part, leaf.size = made, made.Size
			part = made
		end
		local side = one.wind:Cross(Vector3.yAxis)
		local off = one.wind * (4 * x + 4.2 * x * x)
			+ side * (math.sin(x * 2.6 + leaf.phase) - math.sin(leaf.phase)) * 1.5
			+ Vector3.new(0, 1.5 * x + (math.sin(x * 4.2 + leaf.phase) - math.sin(leaf.phase)) * 0.6, 0);
		(part :: BasePart).Size = leaf.size * math.min(1, x / 0.12 + 0.05, (LEAF_LIFE - x) / 0.45 + 0.02)
		table.insert(parts, part :: BasePart)
		table.insert(
			places,
			CFrame.new(leaf.at + off)
				* CFrame.Angles(x * 5 + leaf.phase, leaf.phase * 2 + x * 2.2, math.sin(x * 6) * 0.8)
		)
	end
end

function MobEnd.step(now: number, dt: number)
	local parts: { BasePart }, places: { CFrame } = {}, {}
	for i = #ends, 1, -1 do
		local one = ends[i]
		if now > one.til then
			one.folder:Destroy()
			if one.spare then
				one.spare.folder:Destroy()
			end
			table.remove(ends, i)
		else
			move(one, now, dt, parts, places)
		end
	end
	if #parts > 0 then
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
	end
	for id, til in taken do
		if os.clock() > til then
			taken[id] = nil
		end
	end
end

return MobEnd
