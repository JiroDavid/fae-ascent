--!strict
-- moves the six block people: the looped clips of Data/Clips6Npc on Body6, one into the next, with the head turned to
-- whoever comes near. NpcMotion.client says where they are and what goes on, Rules/NpcBlocks which clip that is
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Rules = require(Shared.Rules.NpcBlocks)
local Fit = require(Shared.Rules.NpcFit)
local Tools = require(Shared.Data.NpcTools)
local Body6 = require(script.Parent:WaitForChild("Body6"))

local NpcBlocks = {}

export type Actor = {
	model: Model,
	root: BasePart,
	rig: any,
	activity: string,
	armed: boolean,
	fixed: boolean,
	rate: number,
	offset: number,
	clip: string?,
	from: any,
	shown: any,
	since: number,
	at: number,
	yaw: number,
	pitch: number,
	talks: number,
	talking: boolean,
	drawn: boolean,
	-- how much higher than drawn the thing under his hands is
	rise: number,
	home: string?,
	-- a moment of the small life, or a greeting, and when it began
	once: string?,
	onceAt: number,
	nextSmall: number,
	nodAt: number,
	key: number,
}

export type Now = { moving: boolean, talking: boolean, speed: number, look: Vector3? }

function NpcBlocks.new(model: Model, root: BasePart, seed: number, home: string?): Actor
	local activity = (model:GetAttribute("NpcClip") :: string?) or "stand"
	local rate, offset = Rules.pace(seed)
	return {
		model = model,
		root = root,
		rig = nil,
		activity = activity,
		armed = model:GetAttribute("NpcArmed") == true,
		fixed = Rules.FIXED[activity] == true,
		rate = rate,
		offset = offset,
		clip = nil,
		from = nil,
		shown = nil,
		since = 0,
		at = 0,
		yaw = 0,
		pitch = 0,
		talks = math.floor(seed * 10),
		talking = false,
		drawn = false,
		rise = (model:GetAttribute("NpcRise") :: number?) or 0,
		home = home,
		once = nil,
		onceAt = 0,
		nextSmall = os.clock() + Rules.SMALL_MIN * seed + 3,
		nodAt = -10,
		key = -1,
	}
end

-- whoever is in the middle of a moment of his own, so that two neighbours are never at it together
local busy: { [Actor]: boolean } = {}

local function standing(a: Actor, state: Now): boolean
	return a.activity == "stand" and not state.moving
end

local function start(a: Actor, name: string, now: number)
	a.once, a.onceAt = name, now
	busy[a] = true
end

-- a player walks up to him, or opens his window
function NpcBlocks.greet(a: Actor, now: number)
	local name = Rules.greeting(a.home, a.activity == "stand", a.armed)
	if name == "nod" then
		a.nodAt = now
	elseif a.once ~= name then
		start(a, name, now)
	end
end

-- and when the window shuts
function NpcBlocks.nod(a: Actor, now: number)
	a.nodAt = now
end

local function small(a: Actor, now: number, state: Now)
	if a.once then
		if now - a.onceAt >= Body6.length("npc_" .. a.once) or state.moving then
			a.once = nil
			busy[a] = nil
			a.nextSmall = now + Rules.SMALL_MIN + math.random() * (Rules.SMALL_MAX - Rules.SMALL_MIN)
		end
		return
	end
	if now < a.nextSmall or not standing(a, state) or state.talking or a.armed then
		return
	end
	local near = {}
	for other in busy do
		-- one that stopped being drawn in the middle of his moment is not waited for
		if other.root.Parent and now - other.onceAt < 6 then
			table.insert(near, other.root.Position)
		else
			busy[other] = nil
		end
	end
	if Rules.quiet(a.root.Position, near) then
		start(a, Rules.SMALL[math.random(#Rules.SMALL)], now)
	else
		a.nextSmall = now + 2 + math.random() * 3
	end
end

-- too far to be seen well, but walking: two poses in turn, set only when the step changes
function NpcBlocks.far(a: Actor, now: number, speed: number)
	a.rig = a.rig or Body6.rig(a.model)
	if not a.rig then
		return
	end
	local phase = (now * speed / Tools.stride + a.offset) % 1
	local key = math.floor(phase * 4) % 2
	local name = "npc_" .. Rules.clip(a.activity, true, false, a.armed, 0, 0, 1, 1)
	if key == a.key and name == a.clip then
		return
	end
	a.key, a.clip, a.from = key, name, nil
	-- legs apart, legs together
	a.shown = Body6.sample(name, key * 0.25 * Body6.length(name))
	Body6.show(a.rig, a.shown)
end

-- where the head should be turned for that point, seen from the body
local function wanted(a: Actor, target: Vector3?): (number, number)
	if not target then
		return 0, 0
	end
	local rel = a.root.CFrame:PointToObjectSpace(target)
	local yaw = math.atan2(-rel.X, -rel.Z)
	if math.abs(yaw) > math.rad(110) then
		return 0, 0
	end
	-- the neck is 2 studs over the root
	local pitch = math.atan2(rel.Y - 1.5, math.max(Vector3.new(rel.X, 0, rel.Z).Magnitude, 0.5))
	return math.clamp(yaw, -Rules.YAW, Rules.YAW), math.clamp(pitch, -Rules.PITCH, Rules.PITCH)
end

local NECK = CFrame.new(0, 1, 0)

function NpcBlocks.step(a: Actor, now: number, state: Now)
	a.rig = a.rig or Body6.rig(a.model)
	if not a.rig then
		return
	end
	if state.talking and not a.talking then
		a.talks += 1
	end
	a.talking = state.talking
	local t = now * a.rate + a.offset
	small(a, now, state)
	local name = "npc_"
		.. Rules.clip(
			a.activity,
			state.moving,
			state.talking,
			a.armed,
			a.talks,
			t,
			Body6.length("npc_stand"),
			Body6.length("npc_look")
		)
	-- a walker's feet keep time with the ground, everybody else with his own clock
	local time = if state.moving
		then (now * state.speed / Tools.stride + a.offset) % 1 * Body6.length(name)
		else t % Body6.length(name)
	if a.once then
		name = "npc_" .. a.once
		time = math.min(now - a.onceAt, Body6.length(name))
	end
	a.key = -1
	if name ~= a.clip then
		a.from, a.since, a.clip = a.shown, now, name
	end
	local pose = Body6.sample(name, time)
	local x = (now - a.since) / Rules.BLEND
	if a.from and x < 1 then
		pose = Body6.blend(a.from, pose, x * x * (3 - 2 * x))
	end
	a.shown = pose
	local need = Rules.need(a.activity)
	if need and not state.moving and not a.once then
		pose = Fit.pose(pose, need, a.rise)
	end

	local dt = math.clamp(now - a.at, 0, 0.1)
	a.at = now
	local yaw, pitch = wanted(a, state.look)
	local share = if state.moving then 0.6 else Rules.LOOK[a.activity] or 1
	local k = math.min(1, dt * 5)
	a.yaw += (yaw * share - a.yaw) * k
	a.pitch += (pitch * share - a.pitch) * k
	local out: any = { cf = table.clone(pose.cf), hold = pose.hold, grip = pose.grip, gripAt = pose.gripAt }
	local nod = if now - a.nodAt < 0.9 then -0.28 * math.sin(math.pi * (now - a.nodAt) / 0.9) else 0
	if math.abs(a.yaw) > 0.005 or math.abs(a.pitch) > 0.005 or nod ~= 0 then
		local turned = select(2, pose.cf.Torso:ToEulerAnglesYXZ())
		-- the clip may look somewhere already: that gives way as the turn to the player comes in
		local held = math.clamp((math.abs(a.yaw) + math.abs(a.pitch)) / 0.35, 0, 1)
		local head = pose.cf.Head:Lerp(CFrame.new(0, 1.5, 0), held)
		out.cf.Head = NECK * CFrame.fromEulerAnglesYXZ(a.pitch + nod, a.yaw - turned * held, 0) * NECK:Inverse() * head
	end
	Body6.show(a.rig, out)
	a.drawn = true
end

return NpcBlocks
