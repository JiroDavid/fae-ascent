--!strict
-- all NPC motion on this client, no animation assets: named NPCs breathe, shift weight, fidget with their own
-- gestures, greet and turn toward a player who comes close; townsfolk walk their loops (timed by server time, so
-- every client sees them in the same place) or loop their work. Poses come from NpcManners and are written to the
-- rigs' AnimationConstraint.Transform in PreSimulation; the server rigs play no tracks, so nothing overwrites them.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TextChatService = game:GetService("TextChatService")

local Manners = require(ReplicatedStorage.Shared.Data.NpcManners)
local Cast = require(ReplicatedStorage.Shared.Data.NpcCast)
local Features = require(ReplicatedStorage.Shared.Features)
local BlockRules = require(ReplicatedStorage.Shared.Rules.NpcBlocks)
local TownData = require(ReplicatedStorage.Shared.Data.NpcTownsfolk)
local Lines = require(ReplicatedStorage.Shared.Data.NpcLines) :: any
-- pose distances (110 / 60 at High) and the far townsfolk step rate come from the Graphics setting
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))
local Theme = require(script.Parent:WaitForChild("Theme"))

-- speech on the paper of the windows, above the name of whoever speaks
local bubbles = TextChatService:FindFirstChildOfClass("BubbleChatConfiguration")
if bubbles then
	bubbles.BackgroundColor3, bubbles.BackgroundTransparency = Theme.panel, 0.04
	bubbles.TextColor3, bubbles.FontFace, bubbles.TextSize = Theme.ink, Theme.BODY, 16
	bubbles.VerticalStudsOffset = 1.6
end

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

local NEAR, GREET_GAP = 14, 30
local TAU = math.pi * 2
local DEG = math.pi / 180

type Seg = { a: Vector3, b: Vector3, t0: number, t1: number, pause: boolean }
type Actor = {
	model: Model,
	root: BasePart,
	head: BasePart?,
	joints: { [string]: Instance },
	id: string,
	town: boolean,
	manner: any,
	stance: { [string]: { number } },
	homeYaw: number,
	yaw: number,
	targetYaw: number,
	lift: number,
	seed: number,
	pace: number,
	gesture: any?,
	gestureAt: number,
	nextGesture: number,
	lastGreet: number,
	nearSince: number?,
	leftAt: number,
	talkUntil: number,
	lookYaw: number,
	lookPitch: number,
	tick: number,
	-- townsfolk
	segs: { Seg }?,
	period: number,
	job: any?,
	carry: { [string]: { number } }?,
	speed: number,
	gait: number,
	groundY: number?,
	groundOff: number,
	rayAt: number,
	lastBark: number,
	jobPauseAt: number,
	-- a six block one is moved by client/NpcBlocks instead of the poses here
	blocks: any,
}

-- only loaded when somebody needs it, it brings Body6 with it
local blocks: any = nil

local actors: { [Model]: Actor } = {}
local townById: { [string]: any } = {}
for _, t in TownData do
	townById[t.id] = t
end
local jointShort: { [string]: string } = {}
for short, full in Manners.JOINTS do
	jointShort[full] = short
end

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
rayParams.RespectCanCollide = true

local function hash(s: string): number
	local h = 0
	for i = 1, #s do
		h = (h * 31 + string.byte(s, i)) % 100003
	end
	return h / 100003
end

local function buildSegs(route: { { number } }, speed: number): ({ Seg }, number)
	local segs: { Seg } = {}
	local t = 0
	for i = 1, #route do
		local p = route[i]
		local a = Vector3.new(p[1], p[2], p[3])
		if p[4] and p[4] > 0 then
			table.insert(segs, { a = a, b = a, t0 = t, t1 = t + p[4], pause = true })
			t += p[4]
		end
		local q = route[i + 1]
		if q then
			local b = Vector3.new(q[1], q[2], q[3])
			local dur = (b - a).Magnitude / speed
			if dur > 0 then
				table.insert(segs, { a = a, b = b, t0 = t, t1 = t + dur, pause = false })
				t += dur
			end
		end
	end
	return segs, math.max(t, 0.1)
end

local function register(m: Instance)
	if not m:IsA("Model") or actors[m] then
		return
	end
	local id = m:GetAttribute("NpcId")
	local root = m:FindFirstChild("HumanoidRootPart") :: BasePart?
	if type(id) ~= "string" or not root then
		return
	end
	local joints: { [string]: Instance } = {}
	for _, d in m:GetDescendants() do
		if (d:IsA("AnimationConstraint") or d:IsA("Motor6D")) and jointShort[d.Name] then
			joints[jointShort[d.Name]] = d
		end
	end
	-- the lab's row stands where it was put, whatever that person does on the isles
	local t = if m:GetAttribute("NpcLab") then nil else townById[id]
	local manner = Manners.named[id]
	local yaw = m:GetAttribute("Yaw")
	local lift = m:GetAttribute("Lift")
	local seed = hash(id)
	local a: Actor = {
		model = m,
		root = root,
		head = m:FindFirstChild("Head") :: BasePart?,
		joints = joints,
		id = id,
		town = t ~= nil,
		manner = manner,
		stance = Manners.resolveStance(manner and manner.stance or "relaxed"),
		homeYaw = if type(yaw) == "number" then yaw else 0,
		yaw = if type(yaw) == "number" then yaw else 0,
		targetYaw = if type(yaw) == "number" then yaw else 0,
		lift = if type(lift) == "number" then lift else 3,
		seed = seed,
		pace = (manner and manner.pace or 1) * (0.92 + seed * 0.16),
		gesture = nil,
		gestureAt = 0,
		nextGesture = os.clock() + 3 + seed * 8,
		lastGreet = -100,
		nearSince = nil,
		leftAt = -100,
		talkUntil = 0,
		lookYaw = 0,
		lookPitch = 0,
		tick = math.floor(seed * 7),
		segs = nil,
		period = 1,
		job = nil,
		carry = nil,
		speed = 5,
		gait = seed,
		groundY = nil,
		groundOff = 0,
		rayAt = 0,
		lastBark = os.clock() - seed * 30,
		jobPauseAt = os.clock() + 12 + seed * 14,
		blocks = nil,
	}
	if m:GetAttribute("Body6") then
		blocks = blocks or require(script.Parent:WaitForChild("NpcBlocks"))
		-- the same person in the row and at home must not move in step either
		local named = Cast.byId[id]
		local home = if named then named.home elseif townById[id] then townById[id].home else nil
		a.blocks = blocks.new(m, root, (seed + hash(m:GetFullName() .. tostring(root.Position))) % 1, home)
	end
	if t then
		local tj = Manners.townJobs[t.job] or {}
		a.job = tj.job and (Manners.jobs :: any)[tj.job] or nil
		a.carry = tj.carry and (Manners.carry :: any)[tj.carry] or nil
		a.speed = t.speed or 5
		if t.route then
			a.segs, a.period = buildSegs(t.route, a.speed)
		end
		if t.job == "guard" or t.job == "noble" then
			a.stance = Manners.resolveStance("behind")
		end
	end
	actors[m] = a
end

local function watch(folderName: string)
	task.spawn(function()
		local f = workspace:WaitForChild(folderName)
		for _, m in f:GetChildren() do
			register(m)
		end
		f.ChildAdded:Connect(function(m)
			task.defer(register, m)
		end)
		f.ChildRemoved:Connect(function(m)
			actors[m :: Model] = nil
		end)
	end)
end
watch("Npcs")
watch("Townsfolk")
if Features.Lab then
	watch("LabNpcs")
end
if Features.TrainingMode then
	-- the stand-ins of Services/TrainingService
	watch("TrainingPeople")
end

local function startGesture(a: Actor, name: string?, now: number)
	local g = name and (Manners.gestures :: any)[name]
	if g then
		a.gesture = g
		a.gestureAt = now
	end
end

-- the six block people: whose prompt was pressed, and whose window is up. Screens says UIOpen for every window
local asked: Actor? = nil
local askedAt = 0
local spoken: Actor? = nil

local function talkWindow(now: number)
	local up = player:GetAttribute("UIOpen") == true
	if asked and up then
		spoken, asked = asked, nil
		blocks.greet(spoken.blocks, now)
	elseif asked and now - askedAt > 3 then
		asked = nil
	elseif spoken and not up then
		blocks.nod(spoken.blocks, now)
		spoken = nil
	end
	if spoken then
		spoken.talkUntil = now + 0.2
	end
end

ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt, who: Player)
	if who ~= player then
		return
	end
	local m = prompt:FindFirstAncestorOfClass("Model")
	local a = m and actors[m]
	if a and a.blocks then
		-- greeted when his window is up, see talkWindow
		asked, askedAt = a, os.clock()
		return
	end
	if a then
		local now = os.clock()
		a.talkUntil = now + 9
		startGesture(a, if now - a.lastGreet > 6 and a.manner then a.manner.greet else "talk", now)
		a.lastGreet = now
	end
end)

local function angleDiff(a: number, b: number): number
	return (a - b + math.pi) % TAU - math.pi
end

local acc: { [string]: { number } } = {}
local function clearAcc()
	for _, v in acc do
		v[1], v[2], v[3] = 0, 0, 0
	end
end
local function addTo(key: string, x: number, y: number, z: number)
	local o = acc[key]
	if not o then
		o = { 0, 0, 0 }
		acc[key] = o
	end
	o[1] += x
	o[2] += y
	o[3] += z
end

local function writePose(a: Actor)
	for short, j in a.joints do
		local v = acc[short]
		local cf = if v then CFrame.Angles(v[1] * DEG, v[2] * DEG, v[3] * DEG) else CFrame.identity
		if short == "R" then
			local p = acc.RP
			if p then
				cf = CFrame.new(p[1], p[2], p[3]) * cf
			end
		end
		(j :: any).Transform = cf
	end
end

-- breathing and a slow weight shift, so nobody stands frozen
local function idleLayer(t: number, sway: number)
	local b = math.sin(t * TAU / 4.2)
	addTo("W", 1.4 * b, 0, 0)
	addTo("N", -0.7 * b, 0, 0)
	addTo("RS", 0, 0, 1.6 * b)
	addTo("LS", 0, 0, -1.6 * b)
	local s = math.sin(t * TAU / 9.5) * sway
	addTo("R", 0, 2 * s, 1.8 * s)
	addTo("RP", 0.07 * s, -0.02 * math.abs(s), 0)
	addTo("RH", 0, -2 * s, -1.8 * s)
	addTo("LH", 0, -2 * s, -1.8 * s)
	addTo("W", 0, -1.2 * s, -1.4 * s)
	if s > 0 then
		addTo("LK", -7 * s, 0, 0)
		addTo("LH", 3.5 * s, 0, 0)
		addTo("LA", 3.5 * s, 0, 0)
	else
		addTo("RK", 7 * s, 0, 0)
		addTo("RH", -3.5 * s, 0, 0)
		addTo("RA", -3.5 * s, 0, 0)
	end
end

local function lookLayer(a: Actor, target: Vector3?, dt: number, maxYaw: number)
	local wantYaw, wantPitch = 0, 0
	if target and a.head then
		local rel = a.root.CFrame:PointToObjectSpace(target)
		local flat = math.sqrt(rel.X * rel.X + rel.Z * rel.Z)
		wantYaw = math.atan2(-rel.X, -rel.Z) / DEG
		if math.abs(wantYaw) > 110 then
			wantYaw = 0
		end
		wantYaw = math.clamp(wantYaw, -maxYaw, maxYaw)
		local headY = a.head.Position.Y
		wantPitch = math.clamp(math.atan2(target.Y - headY, math.max(flat, 0.5)) / DEG, -25, 25)
	end
	local k = math.min(1, dt * 5)
	a.lookYaw += (wantYaw - a.lookYaw) * k
	a.lookPitch += (wantPitch - a.lookPitch) * k
	addTo("N", a.lookPitch * 0.8, a.lookYaw * 0.65, 0)
	addTo("W", a.lookPitch * 0.2, a.lookYaw * 0.35, 0)
end

local function gestureLayer(a: Actor, now: number)
	local g = a.gesture
	if not g then
		return
	end
	local t = now - a.gestureAt
	if t >= g.length then
		a.gesture = nil
		return
	end
	Manners.sample(g, t, 1, acc)
end

local function setYaw(a: Actor, pos: Vector3)
	a.root.CFrame = CFrame.new(pos) * CFrame.Angles(0, a.yaw, 0)
end

-- read only, shared by every named NPC without a manner of its own
local PLAIN_MANNER = { gestures = { "lookAround" }, greet = "nod", sway = 1 }
local TALK_GESTURES = { "talk", "nod" }

local function stepNamed(a: Actor, now: number, dt: number, me: Vector3?, pose: boolean)
	local m = a.manner or PLAIN_MANNER
	local d = me and (me - a.root.Position) or nil
	local flatDist = d and Vector3.new(d.X, 0, d.Z).Magnitude or math.huge
	local near = flatDist < NEAR
	local talking = now < a.talkUntil
	if near then
		if not a.nearSince then
			a.nearSince = now
			if now - a.lastGreet > GREET_GAP and now - a.leftAt > 8 then
				a.lastGreet = now
				startGesture(a, m.greet, now)
				if a.blocks then
					blocks.greet(a.blocks, now)
				end
				local idle = Lines.quest and Lines.quest[a.id]
				local head = a.head
				if idle and head and #idle > 0 and now - a.lastBark > 40 then
					a.lastBark = now
					pcall(function()
						TextChatService:DisplayBubble(head, idle[math.random(1, #idle)])
					end)
				end
			end
		end
	elseif a.nearSince then
		a.nearSince = nil
		a.leftAt = now
	end

	-- facing: head first; the body turns for a talk or when someone lingers off to the side
	local face = false
	if d and (talking or (near and a.nearSince and now - a.nearSince > 1.4)) then
		local want = math.atan2(-d.X, -d.Z)
		if talking or math.abs(angleDiff(want, a.yaw)) > 0.9 or math.abs(angleDiff(want, a.targetYaw)) < 0.9 then
			a.targetYaw = want
			face = true
		end
	end
	if (not face and not near and now - a.leftAt > 2.5) or (a.blocks and a.blocks.fixed) then
		a.targetYaw = a.homeYaw
	end
	local diff = angleDiff(a.targetYaw, a.yaw)
	if math.abs(diff) > 0.002 then
		a.yaw += math.clamp(diff * math.min(1, dt * 3), -dt * 2.6, dt * 2.6)
		setYaw(a, a.root.Position)
	end

	if not pose then
		return
	end
	if a.blocks then
		local look = if me and flatDist < BlockRules.NEAR then me + Vector3.new(0, 1.5, 0) else nil
		blocks.step(a.blocks, now, { moving = false, talking = talking, speed = 0, look = look })
		return
	end
	if not a.gesture and now > a.nextGesture then
		local list = if talking then TALK_GESTURES else m.gestures
		startGesture(a, list[math.random(1, #list)], now)
		a.nextGesture = now + (if talking then 2.5 else 6 + math.random() * 8) / a.pace
	end
	clearAcc()
	local t = now * a.pace + a.seed * 50
	Manners.add(a.stance, 1, acc)
	if m.hunch then
		addTo("W", -m.hunch, 0, 0)
		addTo("N", m.hunch * 0.6, 0, 0)
	end
	if m.wide then
		addTo("RH", 0, 0, m.wide)
		addTo("LH", 0, 0, -m.wide)
		addTo("RA", 0, 0, -m.wide)
		addTo("LA", 0, 0, m.wide)
	end
	idleLayer(t, m.sway or 1)
	local job = m.job and (Manners.jobs :: any)[m.job]
	if job and not talking and not a.gesture then
		Manners.sample(job, t, 1, acc)
	end
	gestureLayer(a, now)
	local headTarget = if near and me then me + Vector3.new(0, 1.5, 0) else nil
	lookLayer(a, headTarget, dt, 70)
	writePose(a)
end

local function bark(a: Actor, now: number)
	local entry = Lines.townsfolk and Lines.townsfolk[a.id]
	local head = a.head
	if not entry or not head or #entry.barks == 0 then
		return
	end
	a.lastBark = now
	pcall(function()
		TextChatService:DisplayBubble(head, entry.barks[math.random(1, #entry.barks)])
	end)
end

local pushFrom: { Vector3 } = {}
local lastBarkAny = 0

local function stepTown(a: Actor, now: number, dt: number, me: Vector3?, pose: boolean, serverNow: number)
	local pos = a.root.Position - Vector3.new(0, a.lift, 0)
	local moving = false
	local dir: Vector3? = nil
	local segs = a.segs
	if segs then
		local phase = (serverNow + a.seed * a.period) % a.period
		local s = segs[#segs]
		for _, sg in segs do
			if phase < sg.t1 then
				s = sg
				break
			end
		end
		local f = if s.t1 > s.t0 then math.clamp((phase - s.t0) / (s.t1 - s.t0), 0, 1) else 0
		pos = s.a:Lerp(s.b, f)
		if not s.pause then
			moving = true
			dir = s.b - s.a
		end
		-- step aside for named NPCs and the player instead of walking through them
		local onRoute = pos
		for _, q in pushFrom do
			local off = Vector3.new(pos.X - q.X, 0, pos.Z - q.Z)
			local dist = off.Magnitude
			if dist < 2.8 then
				local side = if dist > 0.05 then off.Unit else Vector3.new(1, 0, 0)
				if dir then
					local fwd = Vector3.new(dir.X, 0, dir.Z)
					if fwd.Magnitude > 0 then
						local right = fwd.Unit:Cross(Vector3.yAxis)
						side = right * (if side:Dot(right) >= 0 then 1 else -1)
					end
				end
				pos += side * (2.8 - dist)
			end
		end
		-- routes hug walls, so a sidestep with no room is dropped (1 stud of body clearance)
		local step = pos - onRoute
		if step.Magnitude > 0.01 and workspace:Raycast(onRoute + Vector3.new(0, 3, 0), step + step.Unit, rayParams) then
			pos = onRoute
		end
		if now >= a.rayAt then
			a.rayAt = now + (if pose then 0.15 else 0.6)
			local hit = workspace:Raycast(pos + Vector3.new(0, 3, 0), Vector3.new(0, -8, 0), rayParams)
			-- keep the offset from the route height, so slopes between rays follow the path waypoints
			a.groundY = if hit and math.abs(hit.Position.Y - pos.Y) < 3 then hit.Position.Y - pos.Y else nil
		end
		-- rays come every 0.15-0.6 s, so the offset glides to each new reading instead of popping a stud in one frame
		local target = a.groundY or 0
		a.groundOff += (target - a.groundOff) * math.min(1, dt * 8)
		pos += Vector3.new(0, a.groundOff, 0)
		if dir and Vector3.new(dir.X, 0, dir.Z).Magnitude > 0.01 then
			a.targetYaw = math.atan2(-dir.X, -dir.Z)
		end
		local diff = angleDiff(a.targetYaw, a.yaw)
		a.yaw += math.clamp(diff * math.min(1, dt * 6), -dt * 4, dt * 4)
		setYaw(a, pos + Vector3.new(0, a.lift, 0))
	end

	local d = me and (me - pos) or nil
	local near = d ~= nil and d.Magnitude < 16
	if near and now - a.lastBark > 45 and now - lastBarkAny > 10 and math.random() < dt * 0.25 then
		lastBarkAny = now
		bark(a, now)
	end
	if near and not moving and d and d.Magnitude < 7 and not a.gesture and now - a.lastGreet > 40 then
		a.lastGreet = now
		startGesture(a, if math.random() < 0.5 then "nod" else "wave", now)
		if a.blocks then
			blocks.greet(a.blocks, now)
		end
	end
	if not pose then
		-- beyond the drawn ones the legs still go, as far as the old poses did
		if
			a.blocks
			and moving
			and (a.root.Position - camera.CFrame.Position).Magnitude < GraphicsMode.preset.poseFar
		then
			blocks.far(a.blocks, serverNow, a.speed)
		end
		return
	end
	if a.blocks then
		local look = if me and d and d.Magnitude < 9 then me + Vector3.new(0, 1.5, 0) else nil
		blocks.step(a.blocks, now, { moving = moving, talking = false, speed = a.speed, look = look })
		return
	end
	clearAcc()
	local t = now + a.seed * 50
	if moving then
		a.gait += dt * a.speed / 3.4
		local ph = a.gait * TAU
		local sw = math.sin(ph)
		addTo("RH", 26 * sw, 0, 0)
		addTo("LH", -26 * sw, 0, 0)
		addTo("RK", -6 - 34 * math.max(0, math.sin(ph + 1.3)), 0, 0)
		addTo("LK", -6 - 34 * math.max(0, math.sin(ph + 1.3 + math.pi)), 0, 0)
		addTo("RA", 8 * math.sin(ph - 0.5), 0, 0)
		addTo("LA", -8 * math.sin(ph - 0.5), 0, 0)
		addTo("RP", 0, -0.2 * math.abs(sw), 0)
		addTo("R", 0, 5 * sw, 0)
		addTo("W", 2, -7 * sw, 0)
		addTo("N", 0, 2 * sw, 0)
		if a.carry then
			Manners.add(a.carry, 1, acc)
			addTo("RE", 4 * math.abs(sw), 0, 0)
			addTo("LE", 4 * math.abs(sw), 0, 0)
		else
			addTo("RS", -22 * sw, 0, 5)
			addTo("LS", 22 * sw, 0, -5)
			addTo("RE", 16 + 10 * math.max(0, -sw), 0, 0)
			addTo("LE", 16 + 10 * math.max(0, sw), 0, 0)
		end
	else
		a.gait = 0
		Manners.add(a.stance, 1, acc)
		idleLayer(t, 0.8)
		if a.carry and segs then
			Manners.add(a.carry, 1, acc)
		end
		local working = a.job ~= nil and not segs and not a.gesture
		if working and now > a.jobPauseAt then
			if now > a.jobPauseAt + 4 then
				a.jobPauseAt = now + 14 + math.random() * 14
			else
				working = false
				if not a.gesture then
					startGesture(a, "lookAround", now)
				end
			end
		end
		if working then
			Manners.sample(a.job, t, 1, acc)
		elseif segs and not a.gesture and math.random() < dt * 0.3 then
			startGesture(a, "lookAround", now)
		end
		gestureLayer(a, now)
	end
	lookLayer(a, if near and me and d and d.Magnitude < 9 then me + Vector3.new(0, 1.5, 0) else nil, dt, 55)
	writePose(a)
end

local filterAt = 0
RunService.PreSimulation:Connect(function(dt: number)
	local now = os.clock()
	local serverNow = workspace:GetServerTimeNow()
	local char = player.Character
	local myRoot = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local me = myRoot and myRoot.Position
	local eye = camera.CFrame.Position
	if now > filterAt then
		filterAt = now + 2
		local ignore: { Instance } = {}
		for _, n in { "Npcs", "Townsfolk" } do
			local f = workspace:FindFirstChild(n)
			if f then
				table.insert(ignore, f)
			end
		end
		for _, p in Players:GetPlayers() do
			if p.Character then
				table.insert(ignore, p.Character)
			end
		end
		rayParams.FilterDescendantsInstances = ignore
	end
	table.clear(pushFrom)
	for _, a in actors do
		if not a.town then
			table.insert(pushFrom, a.root.Position)
		end
	end
	if me then
		table.insert(pushFrom, me)
	end
	if blocks then
		talkWindow(now)
	end
	local preset = GraphicsMode.preset
	local POSE_FAR, POSE_MID, TOWN_EVERY = preset.poseFar, preset.poseMid, preset.townEvery
	-- the block people have a limit of their own, the nearest first
	local apart: { [Actor]: number } = {}
	for _, a in actors do
		if a.blocks and a.root.Parent then
			apart[a] = (a.root.Position - eye).Magnitude
		end
	end
	local chosen = BlockRules.choose(apart)
	for _, a in actors do
		if not a.root.Parent then
			continue
		end
		local dist = (a.root.Position - eye).Magnitude
		a.tick += 1
		local pose = dist < POSE_FAR and (dist < POSE_MID or a.tick % 2 == 0)
		if a.blocks then
			-- once however far off, so that a sitter does not stand until somebody walks up
			pose = not a.blocks.drawn or (chosen[a] == true and (dist < BlockRules.FULL or a.tick % 2 == 0))
		end
		local step = if dist < POSE_MID then dt else dt * 2
		if a.town then
			if dist < 400 or a.tick % TOWN_EVERY == 0 or (a.blocks and not a.blocks.drawn) then
				stepTown(a, now, step, me, pose, serverNow)
			end
		elseif dist < 200 or (a.blocks and not a.blocks.drawn) then
			stepNamed(a, now, step, me, pose)
		end
	end
end)
