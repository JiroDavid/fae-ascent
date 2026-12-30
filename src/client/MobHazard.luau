--!strict
-- what bosses do to the ground, from the one message the server sends about it (Services/Hazards): patches that burst
-- and may stay, each kind of ground with a look of its own (Rules/Hazard.GROUNDS), waves that run out, and the edge of
-- the arena while a fight is on
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local BossFxData = require(Shared.Data.BossFx)
local WarnShape = require(Shared.Rules.WarnShape)
local Net = require(Shared.Net)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local GroundMark = require(script.Parent:WaitForChild("GroundMark"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local SpellFx = require(script.Parent:WaitForChild("SpellFx"))
local GiantFx = require(script.Parent:WaitForChild("GiantFx"))

type Patch = {
	source: number,
	at: Vector3,
	mark: GroundMark.Mark,
	radius: number,
	from: number,
	burst: number,
	til: number,
	-- what stands there once it has burst
	thorns: { BasePart }?,
	ground: string,
}
type Wave = {
	source: number,
	at: Vector3,
	start: number,
	speed: number,
	reach: number,
	-- whoever stands closer is struck by the blow itself: the ring waits at its edge and runs on from there
	inner: number,
	folder: Folder,
	bars: { BasePart },
}

local MobHazard = {}
local BARK, EDGE = Color3.fromRGB(84, 58, 50), Color3.fromRGB(214, 160, 92)
local DUST = Color3.fromRGB(150, 140, 126)
local SOOT, EMBER = Color3.fromRGB(44, 38, 36), Color3.fromRGB(255, 112, 36)
local SLAG, SILK, GOLD = Color3.fromRGB(222, 104, 48), Color3.fromRGB(236, 228, 212), Color3.fromRGB(185, 138, 62)
local BARS, EDGE_BARS = 36, 64
local holder: Folder
local patches: { Patch } = {}
local waves: { Wave } = {}
local edges: { [Model]: { folder: Folder, bars: { BasePart }, shown: number } } = {}
-- seconds in which the edge goes out, bar after bar, when its boss has died
local QUIET = 1.8

local function onHazard(kind: string, source: number, ...: any)
	if kind == "patch" then
		local places: { Vector3 }, radius: number, from: number, burst: number, stay: number, ground: string = ...
		for _, at in places do
			local mark = GroundMark.new(
				holder,
				{ WarnShape.round(0, 0, radius) },
				{ { kind = "disc", x = 0, z = 0, radius = radius } },
				"out",
				{ WarnShape.round(0, 0, radius - WarnShape.DOUBLE) }
			)
			table.insert(patches, {
				source = source,
				at = at,
				mark = mark,
				radius = radius,
				from = from,
				burst = burst,
				til = burst + math.max(stay, 0.35),
				thorns = nil,
				ground = ground,
			})
		end
	elseif kind == "wave" then
		local at: Vector3, start: number, speed: number, reach: number, shape: any = ...
		local folder = Instance.new("Folder")
		local bars = {}
		for i = 1, BARS do
			bars[i] = GroundMark.sheet(folder, GroundMark.RIM, nil, true)
		end
		folder.Parent = holder
		table.insert(waves, {
			source = source,
			at = at,
			start = start,
			speed = speed,
			reach = reach,
			inner = if shape and shape.kind == "circle" and shape.ahead == 0 then shape.radius else 0,
			folder = folder,
			bars = bars,
		})
		if not GiantFx.splashdown(at, 9) then
			Fx.dust(at, 9, DUST, 0.5, 8)
		end
	elseif kind == "clear" then
		for _, patch in patches do
			if patch.source == source then
				-- marks that never burst go without a burst
				patch.til = 0
			end
		end
		for _, wave in waves do
			if wave.source == source then
				wave.reach = 0
			end
		end
	end
end

-- a flat picture on the ground that stays and goes
local function stamp(at: Vector3, size: number, picture: string, colour: Color3, clear: number, stay: number)
	local part = GroundMark.sheet(holder, colour)
	part.Size = Vector3.new(size, 0.05, size)
	part.CFrame = CFrame.new(at + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, at.X * 1.7 + at.Z, 0)
	local decal = Instance.new("Decal")
	decal.Texture, decal.Color3, decal.Transparency = picture, colour, clear
	decal.Face = Enum.NormalId.Top
	decal.Parent = part
	local info = TweenInfo.new(0.4, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, 0, false, stay)
	TweenService:Create(decal, info, { Transparency = 1 }):Play()
	Debris:AddItem(part, stay + 0.5)
end

local function picture(name: string): string
	return `rbxassetid://{BossFxData.TEXTURES[name]}`
end

-- lumps that lie where the patch burst. They cool from hot to dark and sink
local function lumps(patch: Patch, count: number, size: number, hot: Color3, cold: Color3)
	for i = 1, count do
		local a = i / count * 2 * math.pi + patch.at.X
		local far = patch.radius * (0.25 + 0.5 * ((i * 37) % 10) / 10)
		local at = GroundMark.floor(patch.at + Vector3.new(math.cos(a) * far, 0, math.sin(a) * far))
		local wide = size * (0.75 + 0.15 * (i % 4))
		local stands = CFrame.new(at) * CFrame.Angles(a, a * 2, 0)
		local lump = Fx.mesh("fx2_boulder", stands, Vector3.new(wide, wide * 0.6, wide), hot, Enum.Material.Slate)
		if lump then
			TweenService:Create(lump, TweenInfo.new(0.7), { Color = cold }):Play()
			Fx.fade(lump, 0.5, { CFrame = lump.CFrame - Vector3.new(0, wide * 0.5, 0) }, 0.8)
		end
	end
end

local LOOKS: { [string]: (Patch) -> () } = {
	-- molten stone thrown down: a dark crust with a hot heart that goes out, drops flying off it
	slag = function(patch)
		local at, wide = patch.at, patch.radius * 2
		Fx.scorch(at, wide * 1.15, SOOT, 1.6)
		stamp(at, wide * 0.95, picture("crack_large"), EMBER, 0.05, 0.7)
		Fx.scorch(at + Vector3.new(0, 0.05, 0), wide * 0.7, SLAG, 0.8, 0.25)
		lumps(patch, 5, 0.55, SLAG, SOOT)
		for i = 1, 5 do
			local a = i / 5 * 2 * math.pi
			local way = CFrame.lookAlong(at + Vector3.new(0, 0.4, 0), Vector3.new(math.cos(a), 1.1, math.sin(a)))
			Fx.fling(way, "drop", SLAG, 3, patch.radius * 0.9, 0.5, 18, 0.45)
		end
		Fx.smokeAt(at + Vector3.new(0, 1, 0), SOOT, patch.radius * 1.1, 0.7)
	end,
	-- shovelled out of her furnace: lumps, short flames and embers, no puddle
	coals = function(patch)
		local at = patch.at
		Fx.scorch(at, patch.radius * 2.1, SOOT, 1.4)
		lumps(patch, 8, 0.6, EMBER, SOOT)
		Fx.flames(at, patch.radius * 0.8, 0.45, 3, patch.radius * 1.2)
		Fx.fling(CFrame.lookAlong(at + Vector3.new(0, 0.4, 0), Vector3.yAxis), "ember", EMBER, 10, 5, 0.3, 55, 0.6)
	end,
	-- what the moth shakes off: a pale cloud that settles, with threads strewn through it
	silk = function(patch)
		local at, radius = patch.at, patch.radius
		Fx.dust(at, radius * 1.3, SILK, 0.8, 9)
		Fx.plume(at, radius * 0.45, SILK, 0.7, 5, radius * 1.3)
		for i = 1, 6 do
			local a = i / 6 * 2 * math.pi + at.X
			local far = radius * (0.35 + 0.12 * (i % 4))
			local spot = GroundMark.floor(at + Vector3.new(math.cos(a) * far, 0, math.sin(a) * far))
			stamp(spot, radius * 0.6, picture("silk_strand"), SILK, 0.15, 0.8)
		end
	end,
	-- the seal over one who broke the law of the scales
	gold = function(patch)
		stamp(patch.at, patch.radius * 2, Fx.TEX.ring, GOLD, 0.1, 0.5)
		Fx.fling(
			CFrame.lookAlong(patch.at + Vector3.new(0, 0.3, 0), Vector3.yAxis),
			"chip",
			GOLD,
			8,
			patch.radius * 1.5,
			0.5,
			50,
			0.5
		)
		Fx.dust(patch.at, patch.radius * 1.6, DUST, 0.5, 6)
	end,
	-- arrows stand there already
	arrow = function() end,
}

local function sprout(patch: Patch)
	-- the Witch's thorns fill the whole patch and have their own sound there
	if patch.ground == "thorn" and SpellFx.owns(patch.source) then
		patch.thorns = {}
		return
	end
	local look = LOOKS[patch.ground]
	if look then
		patch.thorns = {}
		look(patch)
		if patch.ground ~= "arrow" then
			Sfx.play("deflect", { at = patch.at, volume = 0.35 })
		end
		return
	end
	local out = {}
	for i = 1, 5 do
		local a = i / 5 * 2 * math.pi + patch.at.X
		local far = if i == 5 then 0 else patch.radius * 0.6
		local at = GroundMark.floor(patch.at + Vector3.new(math.cos(a) * far, 0, math.sin(a) * far))
		local tall = patch.radius * (0.5 + 0.1 * (i % 3))
		local stands = CFrame.new(at) * CFrame.Angles(0, a, 0) * CFrame.Angles(math.rad(14), 0, 0)
		local thorn: BasePart? = Fx.mesh("fx2_thorn", stands, tall, BARK, Enum.Material.Wood)
		if not thorn then
			-- the meshes are not in this place
			local wedge = GroundMark.sheet(holder, BARK, "WedgePart")
			wedge.Size, wedge.CFrame = Vector3.new(0.5, tall, 0.8), stands * CFrame.new(0, tall / 2, 0)
			wedge.Transparency = 0
			thorn = wedge
		end
		table.insert(out, thorn :: BasePart)
	end
	patch.thorns = out
	Fx.sparks(patch.at + Vector3.new(0, 0.6, 0), BARK, 8, 16)
	Sfx.play("deflect", { at = patch.at, volume = 0.35 })
end

local function here(): Vector3
	local char = Players.LocalPlayer.Character
	return if char then char:GetPivot().Position else workspace.CurrentCamera.CFrame.Position
end

-- the ring has not gone over him yet
local function ahead(wave: Wave, me: Vector3, now: number): boolean
	local far = ((me - wave.at) * Vector3.new(1, 0, 1)).Magnitude
	return far > wave.inner + 1 and far < wave.reach + 2 and wave.speed * (now - wave.start) < far + 1
end

-- a ring of this enemy is still on its way to the player
function MobHazard.coming(source: number): boolean
	local now = workspace:GetServerTimeNow()
	for _, wave in waves do
		if wave.source == source and ahead(wave, here(), now) then
			return true
		end
	end
	return false
end

function MobHazard.step(now: number)
	for i = #patches, 1, -1 do
		local patch = patches[i]
		if now > patch.til then
			GroundMark.remove(patch.mark)
			for _, thorn in patch.thorns or {} do
				Fx.fade(thorn, 0.25, { CFrame = thorn.CFrame * CFrame.new(0, -patch.radius * 0.5, 0) })
			end
			table.remove(patches, i)
			continue
		end
		if now >= patch.burst and not patch.thorns then
			sprout(patch)
		end
		local share = math.clamp((now - patch.from) / math.max(patch.burst - patch.from, 0.01), 0, 1)
		local shown = math.clamp((now - patch.from) / 0.12, 0, 1) * (if patch.thorns then 0.6 else 1)
		GroundMark.place(patch.mark, CFrame.new(patch.at), share, shown)
	end
	local me = here()
	-- of each enemy only the ring that reaches the player next is bright
	local next_: { [number]: Wave } = {}
	for _, wave in waves do
		local best = next_[wave.source]
		if ahead(wave, me, now) and (not best or wave.start < best.start) then
			next_[wave.source] = wave
		end
	end
	for i = #waves, 1, -1 do
		local wave = waves[i]
		local far = wave.speed * math.max(now - wave.start, 0)
		if far > wave.reach then
			wave.folder:Destroy()
			table.remove(waves, i)
			continue
		end
		far = math.max(far, wave.inner)
		if far < 0.5 then
			continue
		end
		local loop = {}
		for j = 1, BARS do
			local a = j / BARS * 2 * math.pi
			loop[j] = { math.sin(a) * far, -math.cos(a) * far }
		end
		-- as high as what has to be jumped, thinner towards its end
		local left = 1 - far / wave.reach
		GroundMark.line(wave.bars, loop, CFrame.new(wave.at), 0.9, 0.35 + 0.35 * left)
		for _, bar in wave.bars do
			bar.Transparency = 1 - (0.8 - 0.4 * (1 - left)) * (if next_[wave.source] == wave then 1 else 0.3)
		end
	end
end

-- the edge of the arena, seen from close by while the fight is on
function MobHazard.edge(model: Model, eye: Vector3)
	local middle, radius = model:GetAttribute("BossMiddle"), model:GetAttribute("BossArena")
	if typeof(middle) ~= "Vector3" or type(radius) ~= "number" then
		return
	end
	local on = model:GetAttribute("BossStage") == "on" and (middle - eye).Magnitude < radius + 80
	local edge = edges[model]
	if on and not edge then
		local folder = Instance.new("Folder")
		local bars = {}
		for i = 1, EDGE_BARS do
			bars[i] = GroundMark.sheet(folder, EDGE, nil, true)
			bars[i].Transparency = 0.45
		end
		folder.Parent = holder
		local loop = {}
		for i = 1, EDGE_BARS do
			local a = i / EDGE_BARS * 2 * math.pi
			loop[i] = { math.sin(a) * radius, -math.cos(a) * radius }
		end
		GroundMark.line(bars, loop, CFrame.new(middle), 0.12, 0.3)
		edges[model] = { folder = folder, bars = bars, shown = 1 }
	elseif not on and edge then
		edges[model] = nil
		local hum = model:FindFirstChildOfClass("Humanoid")
		if not hum or hum.Health > 0 then
			edge.folder:Destroy()
			return
		end
		for i, bar in edge.bars do
			-- from both sides at once towards the far end
			Fx.fade(bar, 0.5, {}, QUIET * math.min(i, EDGE_BARS - i) / (EDGE_BARS / 2))
		end
		Debris:AddItem(edge.folder, QUIET + 1)
	end
end

function MobHazard.forget(model: Model)
	local edge = edges[model]
	if edge then
		edge.folder:Destroy()
		edges[model] = nil
	end
end

-- a blow that did nothing: a pale plate where it struck, sparks thrown back at whoever struck, a thin high sound and no
-- number. Looks like nothing that a real hit does
local PLATE = Color3.fromRGB(198, 214, 226)
function MobHazard.glance(at: Vector3, from: Vector3)
	local way = (from - at) * Vector3.new(1, 0, 1)
	way = if way.Magnitude > 0.1 then way.Unit else Vector3.zAxis
	local plate =
		Fx.neon(Vector3.new(0.12, 0.6, 0.6), CFrame.lookAlong(at, way) * CFrame.Angles(0, math.rad(90), 0), PLATE)
	plate.Shape = Enum.PartType.Cylinder
	plate.Transparency = 0.25
	Fx.fade(plate, 0.22, { Size = Vector3.new(0.05, 4.2, 4.2) })
	Fx.sparks(at + way * 0.4, PLATE, 7, 20)
	Sfx.play("deflect", { at = at })
end

function MobHazard.start()
	holder = Instance.new("Folder")
	holder.Name = "MobHazards"
	holder.Parent = workspace
	Net.event("MobHazard").OnClientEvent:Connect(onHazard)
end

return MobHazard
