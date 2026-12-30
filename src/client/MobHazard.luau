--!strict
-- what bosses do to the ground, from the one message the server sends about it (Services/Hazards): patches of thorns
-- that burst and may stay, waves that run out, and the edge of the arena while a fight is on
local Debris = game:GetService("Debris")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local WarnShape = require(Shared.Rules.WarnShape)
local Net = require(Shared.Net)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local GroundMark = require(script.Parent:WaitForChild("GroundMark"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

type Patch = {
	source: number,
	at: Vector3,
	mark: GroundMark.Mark,
	radius: number,
	from: number,
	burst: number,
	til: number,
	thorns: { BasePart }?,
	-- nothing comes out of the ground: arrows fall on it
	bare: boolean?,
}
type Wave = {
	source: number,
	at: Vector3,
	start: number,
	speed: number,
	reach: number,
	folder: Folder,
	bars: { BasePart },
}

local MobHazard = {}
local BARK, EDGE = Color3.fromRGB(84, 58, 50), Color3.fromRGB(214, 160, 92)
local BARS, EDGE_BARS = 36, 64
local holder: Folder
local patches: { Patch } = {}
local waves: { Wave } = {}
local edges: { [Model]: { folder: Folder, bars: { BasePart }, shown: number } } = {}
-- seconds in which the edge goes out, bar after bar, when its boss has died
local QUIET = 1.8

local function onHazard(kind: string, source: number, ...: any)
	if kind == "patch" then
		local places: { Vector3 }, radius: number, from: number, burst: number, stay: number, bare: boolean? = ...
		for _, at in places do
			local mark = GroundMark.new(
				holder,
				{ WarnShape.round(0, 0, radius) },
				{ { kind = "disc", x = 0, z = 0, radius = radius } }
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
				bare = bare,
			})
		end
	elseif kind == "wave" then
		local at: Vector3, start: number, speed: number, reach: number = ...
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
			folder = folder,
			bars = bars,
		})
		Fx.shock(at + Vector3.new(0, 0.3, 0), 14, BARK, 0.4)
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

local function sprout(patch: Patch)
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
			if patch.bare then
				patch.thorns = {}
			else
				sprout(patch)
			end
		end
		local share = math.clamp((now - patch.from) / math.max(patch.burst - patch.from, 0.01), 0, 1)
		local shown = math.clamp((now - patch.from) / 0.12, 0, 1) * (if patch.thorns then 0.6 else 1)
		GroundMark.place(patch.mark, CFrame.new(patch.at), share, shown)
	end
	for i = #waves, 1, -1 do
		local wave = waves[i]
		local far = wave.speed * math.max(now - wave.start, 0)
		if far > wave.reach then
			wave.folder:Destroy()
			table.remove(waves, i)
			continue
		end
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
			bar.Transparency = 0.2 + 0.4 * (1 - left)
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
