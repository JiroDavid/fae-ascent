--!strict
-- draws every enemy close by. The server says where they are ten times a second and which state began when; this file
-- fills in the rest: smooth walking, the clip of the state on the server's clock, the jerk of a blow, warnings, shots
-- and the end of a body. How it fits together: docs/combat/ENEMIES.md
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BossEnd = require(Shared.Rules.BossEnd)
local BossFight = require(Shared.Rules.BossFight)
local BossKeep = require(Shared.Rules.BossKeep)
local Enemy = require(Shared.Rules.Enemy)
local HomeLife = require(Shared.Data.HomeLife)
local MobClip = require(Shared.Rules.MobClip)
local MobClipIndex = require(Shared.Data.MobClipIndex)
local MobPose = require(Shared.Rules.MobPose)
local MobWire = require(Shared.Rules.MobWire)
local Mobs = require(Shared.Data.Mobs)
local NewMobs = require(Shared.Data.NewMobs)
local NightRules = require(Shared.Rules.NightSight)
local Net = require(Shared.Net)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))
local BossSeat = require(script.Parent:WaitForChild("BossSeat"))
local MobBeats = require(script.Parent:WaitForChild("MobBeats"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local CameraClear = require(script.Parent:WaitForChild("CameraClear"))
local MobEnd = require(script.Parent:WaitForChild("MobEnd"))
local MobHome = require(script.Parent:WaitForChild("MobHome"))
local MobHazard = require(script.Parent:WaitForChild("MobHazard"))
local MobShots = require(script.Parent:WaitForChild("MobShots"))
local GiantFx = require(script.Parent:WaitForChild("GiantFx"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local MobSteel = require(script.Parent:WaitForChild("MobSteel"))
local MobWarn = require(script.Parent:WaitForChild("MobWarn"))
local NightSight = require(script.Parent:WaitForChild("NightSight"))
local Ragdoll6 = require(script.Parent:WaitForChild("Ragdoll6"))
local BossScene = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Rules.BossScene)
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local DUST = Color3.fromRGB(150, 130, 105)

-- what the server last said about an enemy. It can come before the model does
type News = {
	state: string,
	start: number,
	at: Vector3,
	yaw: number,
	push: number,
	attack: string?,
	reach: number,
	react: string?,
	side: string?,
	-- it has picked its way: at, yaw and reach are final
	aimed: boolean,
	-- the last two places from MobMove
	spot: MobWire.Spot?,
	spotAt: number,
	velocity: Vector3,
	-- goes up with every state
	version: number,
}
type View = {
	id: number,
	model: Model,
	data: Mobs.Mob,
	body: MobBody.Body,
	at: Vector3,
	yaw: number,
	-- how it leans with the ground while it lies there, and the state that was felt for
	tilt: CFrame,
	lie: CFrame,
	laid: number,
	-- the clip that plays and the pose it took over from
	clip: string,
	-- what its marks set off (MobBeats)
	beat: MobBeats.Moment,
	-- the clip of the phase that lies over it, and how much of it shows on a body that a finisher moves
	dress: string?,
	worn: number,
	version: number,
	pose: MobBody.Pose?,
	from: MobBody.Pose?,
	blendAt: number,
	blend: number,
	stride: number,
	-- turning on the spot, so its feet step
	pivot: boolean?,
	warning: MobWarn.Warning?,
	-- what of its phase has been put on, see dressed
	looked: string?,
	lookedOn: MobBody.Body?,
	warned: number,
	aimed: boolean,
	glow: Highlight?,
	-- the last blow it felt
	react: string,
	felt: number,
	hold: number,
	way: Vector3,
	predicted: number,
	-- when the last blow that did nothing was drawn
	glanced: number,
	-- its health as it was, and how much of the whole the last blow took
	health: number,
	share: number,
	sharedAt: number,
	burst: boolean,
	gone: boolean,
	rebuilt: number,
	-- where a swordsman was drawn, for his blade (MobSteel)
	steel: { foot: CFrame, clip: MobClip.Clip? }?,
}

local FAR = 230
-- studs from the eye where an enemy takes its light meshes and where it gets the full ones back. Phones and low graphics
-- have the light ones everywhere
local LITE, FULL = 78, 70
-- how the dead go: seconds until they fade and how long that takes. Soft ones collapse at double speed
local FADE, SOFT_FADE, SOFT_PACE = { 0.9, 0.6 }, { 0.24, 0.16 }, 2
-- a blow that takes all of its health jerks it this much further than one that hardly scratches it
local HARDER = 1.4
-- seconds in which the body of a phase comes and goes, and in which a clip takes over when not at once
local DRESS = 0.4
local SLOW = { sleep = 0.9, wake = 0.25, death_full = 0.15, death_full2 = 0.15 } :: { [string]: number }
-- into what it does at home and out of it again it takes its time, unless it has noticed somebody
local HOME = { busy = 0.6, alert = 0.14, leap = 0.14 } :: { [string]: number }
local LEAVES = 0.7
-- studs around it in which the slope under it is felt
local SPAN = 1.6
local GOLD = Color3.fromRGB(255, 226, 120)
local TINT = Color3.fromRGB(255, 228, 196)

local MobView = {}
local news: { [number]: News } = {}
local views: { [Model]: View } = {}
local seats: { [View]: { seat: BossSeat.Seat?, asked: number, cut: number?, sat: number? } } = setmetatable(
	{},
	{ __mode = "k" }
) :: any
local folder: Instance? = nil
local heard = 0

local function look(yaw: number): Vector3
	local x, z = Enemy.look(yaw)
	return Vector3.new(x, 0, z)
end

local function turned(from: number, to: number, x: number): number
	return from + ((to - from + math.pi) % (2 * math.pi) - math.pi) * x
end

-- taken off their feet by a gust (client/HitReact.lift). Something as big as a boss stays down
local lifted: { [View]: { at: number, height: number } } = setmetatable({}, { __mode = "k" }) :: any

---------------------------------------------------------------- news

local function onPlaces(data: buffer)
	local time, spots = MobWire.unpack(data)
	-- a packet that was overtaken by a newer one. Two of one moment belong together
	if time < heard then
		return
	end
	heard = time
	for _, spot in spots do
		local n = news[spot.id]
		if not n then
			continue
		end
		local old, gap = n.spot, time - n.spotAt
		if old and spot.speed > 0 and gap > 0.02 and gap < 0.35 then
			n.velocity = Vector3.new(spot.x - old.x, spot.y - old.y, spot.z - old.z) / gap
		else
			n.velocity = Vector3.zero
		end
		n.spot, n.spotAt = spot, time
	end
end

-- a body coming down has to be felt, or the fall looks like it weighs nothing
local function thump(at: Vector3)
	if not GiantFx.splashdown(at, 6) then
		Fx.dust(at, 4.5, DUST, 0.6, 14)
		Fx.shockDecal(at, DUST, 3.5, 0.4)
	end
	Sfx.play("slam", { at = at, volume = 0.6 })
	if (at - workspace.CurrentCamera.CFrame.Position).Magnitude < 45 then
		ShoulderCamera.kick(0.7)
	end
end

local function onState(
	id: number,
	state: string,
	start: number,
	at: Vector3,
	yaw: number,
	push: number,
	attack: string?,
	reach: number,
	react: string?,
	side: string?,
	aimed: boolean
)
	local old = news[id]
	if old and old.state ~= state then
		if state == "dead" then
			for _, view in views do
				if view.id == id then
					Sfx.play("voice_death", { at = at, kind = view.body.kind })
				end
			end
		elseif state == "kneel" or state == "stagger" then
			Sfx.play("stagger", { at = at })
		elseif state == "downed" and (old.state == "launched" or old.state == "slammed") then
			thump(at)
		end
	end
	news[id] = {
		state = state,
		start = start,
		at = at,
		yaw = yaw,
		push = push,
		attack = attack,
		reach = reach,
		react = react,
		side = side,
		aimed = aimed,
		spot = old and old.spot,
		spotAt = if old then old.spotAt else 0,
		velocity = if old then old.velocity else Vector3.zero,
		version = if old then old.version + 1 else 1,
	}
end

---------------------------------------------------------------- one enemy

local function newView(model: Model, id: number, data: Mobs.Mob, root: BasePart): View
	local _, yaw = root.CFrame:ToEulerAnglesYXZ()
	local body = MobBody.new(model:GetAttribute("Kind") :: string, model)
	return {
		id = id,
		model = model,
		data = data,
		body = body,
		beat = { id = id, body = body, clip = "", marks = {}, length = 0, t = 0, floor = 0, held = false },
		at = root.Position - Vector3.new(0, data.stand, 0),
		yaw = yaw,
		tilt = CFrame.identity,
		lie = CFrame.identity,
		laid = -1,
		clip = "",
		dress = nil,
		worn = 0,
		version = 0,
		pose = nil,
		from = nil,
		blendAt = 0,
		blend = 0.15,
		stride = 0,
		warning = nil,
		warned = -1,
		aimed = false,
		glow = nil,
		react = "light",
		felt = -math.huge,
		hold = 0,
		way = Vector3.zAxis,
		predicted = -math.huge,
		glanced = -math.huge,
		health = math.huge,
		share = 0,
		sharedAt = -math.huge,
		burst = false,
		gone = false,
		rebuilt = 0,
		looked = nil,
		lookedOn = nil,
	}
end

local function unwarn(view: View, landed: boolean)
	if view.warning then
		MobWarn.stop(view.warning, landed)
		view.warning = nil
	end
end

local function forget(model: Model)
	local view = views[model]
	if view then
		unwarn(view, false)
		MobHazard.forget(model)
		MobBeats.forget(view.id)
		MobHome.forget(view.id)
		MobEnd.forget(view.id)
		MobSteel.forget(view.id)
		NightSight.forget(view.body.folder)
		view.body.folder:Destroy()
		local mine = seats[view]
		if mine and mine.seat then
			BossSeat.forget(mine.seat)
		end
		seats[view] = nil
		views[model] = nil
	end
end

-- what is laid over the clips so that a body has weight and attention: speed gathered and lost, a lean into turns,
-- eyes after the nearest player, a tail that follows late. None of it while a blow is under way
type Motion = {
	vx: number,
	vz: number,
	from: Vector3,
	yaw: number,
	speed: number,
	accel: number,
	spin: number,
	weight: number,
	look: number,
	up: number,
	lift: number,
	tail: number,
	tailV: number,
	tip: number,
	tipV: number,
	eyes: Vector3?,
	asked: number,
}
local motions: { [View]: Motion } = setmetatable({}, { __mode = "k" }) :: any
-- the joints the layer moves, found once for every body: "chest" turns everything above the hips, "back" also carries
-- front legs and so only bends while it walks, a number is how late a tail or a cloth follows
type Limbs = { { name: string, part: string, late: number? } }
local limbs: { [MobBody.Body]: Limbs } = setmetatable({}, { __mode = "k" }) :: any
-- the turn a second in radians the turn clips were drawn for
local TURNS: { [string]: number } =
	NewMobs.dress({ antler_king = 0.7, silk_matron = 0.52, slagback = 0.29, red_cradle = 0.9, ridge_wolf = 2.4 })
-- studs from the eye up to which the layer is worked out, and in which a body looks after somebody
local ALIVE, NOTICES = 120, 70

local function motion(view: View): Motion
	local known = motions[view]
	if not known then
		known = {
			vx = 0,
			vz = 0,
			from = view.at,
			yaw = view.yaw,
			speed = 0,
			accel = 0,
			spin = 0,
			weight = 0,
			look = 0,
			up = 0,
			lift = 0,
			tail = 0,
			tailV = 0,
			tip = 0,
			tipV = 0,
			eyes = nil,
			asked = 0,
		}
		motions[view] = known
	end
	return known :: Motion
end

local function calmly(view: View, n: News): boolean
	return n.state == "chase" or n.state == "leash" or (n.state == "idle" and not view.data.boss)
end

-- how fast it goes and turns as drawn
local function moving(view: View, m: Motion, dt: number)
	if dt <= 0 then
		return
	end
	local step = (view.at - m.from) * Vector3.new(1, 0, 1)
	local spun = (view.yaw - m.yaw + math.pi) % (2 * math.pi) - math.pi
	m.from, m.yaw = view.at, view.yaw
	if step.Magnitude > 12 then
		m.speed, m.accel, m.spin = 0, 0, 0
		return
	end
	local ease = 1 - math.exp(-10 * dt)
	local speed = m.speed + (step.Magnitude / dt - m.speed) * ease
	m.accel += ((speed - m.speed) / dt - m.accel) * ease
	m.speed = speed
	m.spin += (spun / dt - m.spin) * ease
end

local function watched(at: Vector3): Vector3?
	local best: Vector3?, far = nil, NOTICES
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character.PrimaryPart
		if root and (root.Position - at).Magnitude < far then
			best, far = root.Position, (root.Position - at).Magnitude
		end
	end
	return best
end

local function jointsOf(body: MobBody.Body): Limbs
	local known = limbs[body]
	if known then
		return known
	end
	local out: Limbs = {}
	local four = body.pieces.FrontLeftUpper ~= nil
	for _, joint in body.joints do
		local name = joint.name
		if name == "Waist" then
			table.insert(out, { name = name, part = "chest" })
		elseif name == "Thorax" or (string.match(name, "^Spine%d*$") and name ~= "Spine1") then
			table.insert(out, { name = name, part = "back" })
		elseif name == "Neck" or name == "Head" then
			table.insert(out, { name = name, part = string.lower(name) })
		elseif
			string.match(name, "^Tail")
			or string.match(name, "^Veil")
			or string.match(name, "^Feeler")
			or string.match(name, "^Cloak")
			or string.match(name, "^Tabard")
			or string.match(name, "^Cape")
			or (not four and string.match(name, "^Skirt"))
		then
			local depth = tonumber(string.match(name, "%d")) or 1
			table.insert(out, { name = name, part = "tail", late = depth })
		end
	end
	limbs[body] = out
	return out
end

-- the pose with the layer on it, and the ground frame it is drawn in
local function lively(
	view: View,
	n: News,
	pose: MobBody.Pose,
	foot: CFrame,
	now: number,
	dt: number
): (MobBody.Pose, CFrame)
	local m = motion(view)
	local want = if calmly(view, n) then 1 else 0
	-- away fast when a blow begins, back gently
	m.weight += (want - m.weight) * (1 - math.exp(-(if want > m.weight then 6 else 16) * dt))
	local w = m.weight
	if not view.body.jointed or w < 0.02 then
		m.lift = 0
		return pose, foot
	end
	if now - m.asked > 0.3 then
		m.asked, m.eyes = now, watched(view.at)
	end
	local yaw, up = 0, 0
	local eyes = m.eyes
	if eyes then
		local way = eyes - (view.at + Vector3.new(0, view.data.stand, 0))
		local off = (Enemy.facing(way.X, way.Z) - view.yaw + math.pi) % (2 * math.pi) - math.pi
		-- what is behind it, it does not look at
		if math.abs(off) < math.rad(130) then
			yaw = math.clamp(off, -MobPose.LOOK.yaw, MobPose.LOOK.yaw)
			local level = math.sqrt(way.X * way.X + way.Z * way.Z)
			up = math.clamp(math.atan2(way.Y, level), -MobPose.LOOK.pitch, MobPose.LOOK.pitch)
		end
	end
	local ease = 1 - math.exp(-7 * dt)
	m.look += (yaw - m.look) * ease
	m.up += (up - m.up) * ease
	local swing = math.clamp(-m.spin * 0.22, -0.5, 0.5)
	-- two springs one behind the other, loose enough to swing over once
	local step = math.min(dt, 1 / 30)
	m.tailV += ((swing - m.tail) * 70 - m.tailV * 7) * step
	m.tail += m.tailV * step
	m.tipV += ((m.tail * 1.5 - m.tip) * 55 - m.tipV * 5) * step
	m.tip += m.tipV * step
	local going = math.clamp((m.speed - 0.5) / 3, 0, 1)
	local bend = math.clamp(m.spin * 0.1, -0.16, 0.16) * going
	local turns = table.clone(pose.turns)
	for _, limb in jointsOf(view.body) do
		local turn = CFrame.identity
		if limb.part == "chest" then
			turn = CFrame.Angles(0, (m.look * MobPose.LOOK.chest + bend) * w, 0)
		elseif limb.part == "back" then
			turn = CFrame.Angles(0, (m.look * MobPose.LOOK.chest * 0.5 + bend) * going * w, 0)
		elseif limb.part == "neck" then
			turn = CFrame.Angles(m.up * MobPose.LOOK.neck * w, m.look * MobPose.LOOK.neck * w, 0)
		elseif limb.part == "head" then
			turn = CFrame.Angles(m.up * MobPose.LOOK.head * w, m.look * MobPose.LOOK.head * w, 0)
		else
			turn = CFrame.Angles(0, (if limb.late == 1 then m.tail else m.tip * 0.7) * w, 0)
		end
		turns[limb.name] = turn * (turns[limb.name] or CFrame.identity)
	end
	-- a quick step to the side leaves the ground
	local own = CFrame.Angles(0, view.yaw, 0):VectorToObjectSpace(Vector3.new(m.vx, 0, m.vz))
	local hop = if math.abs(own.X) > math.max(view.data.walk * 1.8, 8) then 0.9 else 0
	m.lift += (hop - m.lift) * (1 - math.exp(-16 * dt))
	local roll, pitch = MobPose.lean(m.speed, m.spin, m.accel, view.data.radius)
	foot = (foot + Vector3.new(0, m.lift * w, 0)) * CFrame.Angles(pitch * w, 0, roll * w)
	return { turns = turns, root = pose.root, squash = pose.squash }, foot
end

local function walk(view: View, n: News, attack: Mobs.Attack?, now: number, dt: number)
	local t = now - n.start
	local goal, facing, quick = view.at, n.yaw, 14
	if attack and view.aimed and attack.travel and t < attack.travel.to + 0.1 then
		-- the same way the server goes, on the same clock
		local moves = (attack :: any).moves
		if moves then
			local ahead, right = BossFight.offset(moves, t, n.reach)
			local forward = look(n.yaw)
			goal = n.at + forward * ahead + forward:Cross(Vector3.yAxis) * right
		else
			goal = n.at + look(n.yaw) * n.reach * Enemy.travelled(attack, t)
		end
		quick = 45
	elseif n.spot and n.spotAt >= n.start - 0.2 then
		local spot = n.spot
		goal = Vector3.new(spot.x, spot.y, spot.z) + n.velocity * math.clamp(now - n.spotAt, 0, 0.2)
		facing = if attack and view.aimed then n.yaw else spot.yaw
	else
		goal = n.at
	end
	local m = motion(view)
	if (goal - view.at).Magnitude > 25 then
		view.at, view.yaw = goal, facing
		m.vx, m.vz = 0, 0
	else
		if quick < 45 and calmly(view, n) then
			-- it gathers speed and has to brake; a big one takes longer over both
			local w = if view.data.radius >= 4 then 14 else 26
			local x, vx = MobPose.spring(view.at.X, m.vx, goal.X, w, dt)
			local z, vz = MobPose.spring(view.at.Z, m.vz, goal.Z, w, dt)
			m.vx, m.vz = vx, vz
			view.at = Vector3.new(x, view.at.Y + (goal.Y - view.at.Y) * (1 - math.exp(-quick * dt)), z)
		else
			local was = view.at
			view.at = was:Lerp(goal, 1 - math.exp(-quick * dt))
			if dt > 0 then
				m.vx, m.vz = (view.at.X - was.X) / dt, (view.at.Z - was.Z) / dt
			end
		end
		view.yaw = turned(view.yaw, facing, 1 - math.exp(-12 * dt))
	end
end

local function wholeBody(p: MobPose.Pose): MobBody.Pose
	local tilt = Vector3.new(p.tiltX, 0, p.tiltZ)
	local root = CFrame.new(p.x, p.y, p.z)
	if tilt.Magnitude > 1e-3 then
		root *= CFrame.fromAxisAngle(tilt.Unit, tilt.Magnitude)
	end
	local wide = 1 / math.sqrt(math.max(p.tall, 0.2))
	return { turns = {}, root = root, squash = Vector3.new(wide, p.tall, wide) }
end

-- the clip of the phase its fight is in. It comes from the model, so whoever arrives late sees the same
local function dressOf(view: View): string?
	local phase = view.model:GetAttribute("BossPhase")
	if not view.body.jointed or type(phase) ~= "number" then
		return nil
	end
	local kind = view.body.kind
	return MobClip.dress(phase, function(name)
		return MobClipIndex.has(kind, name)
	end)
end

local function wear(view: View, pose: MobBody.Pose, name: string, now: number, x: number): MobBody.Pose
	local clip = MobClipIndex.get(view.body.kind, name)
	return if clip then MobBody.wear(pose, clip, MobClip.at(name, clip.length, now), x) else pose
end

-- which way it goes, seen from itself
local function wayOf(yaw: number, velocity: Vector3): "front" | "back" | "left" | "right"
	local own = CFrame.Angles(0, yaw, 0):VectorToObjectSpace(velocity)
	if math.abs(own.X) > math.abs(own.Z) then
		return if own.X > 0 then "right" else "left"
	end
	return if own.Z > 0 then "back" else "front"
end

-- a dead boss in a finisher: true while that holds its body, then since when it falls in its own way
local held: { [View]: boolean | number } = setmetatable({}, { __mode = "k" }) :: any

-- how far into its state it is drawn. A boss dies slowly at first, and from a finisher when that lets go of it
local function passed(view: View, n: News, now: number): number
	local since = now - n.start
	if n.state == "dead" and view.data.boss then
		local by = held[view]
		return BossScene.dying(since, if type(by) == "number" then now - by else by)
	end
	return since
end

local function posed(view: View, n: News, attack: Mobs.Attack?, now: number, dt: number): MobBody.Pose
	local kind = view.body.kind
	local t = passed(view, n, now)
	local flat = n.velocity * Vector3.new(1, 0, 1)
	local calm = n.state == "idle" or n.state == "chase" or n.state == "leash"
	local speed = if calm and now - n.spotAt < 0.35 then flat.Magnitude else 0
	local moment: MobClip.Moment = {
		state = n.state,
		attack = n.attack,
		react = n.react,
		side = n.side,
		speed = speed,
		sleeps = view.data.boss,
		phase = view.model:GetAttribute("BossPhase") :: number?,
		duel = view.data.duel ~= nil,
		way = if view.data.duel then wayOf(view.yaw, flat) else nil,
	}
	local row = (view.data :: any).fight
	-- a beast with sideways steps of its own shows them while it circles
	if (row and row.waits.side > 0) or MobClipIndex.get(kind, "walk_left") then
		moment.duel, moment.way = true, wayOf(view.yaw, flat)
	end
	if n.state == "dead" and view.data.soft then
		-- small ones are gone at once, the whole clip is too long to look at
		t *= SOFT_PACE
	end
	local name, clip = "", nil
	-- how fast it turns on the spot: its feet have to step, it never pivots under its idle
	local m = motion(view)
	local spin = 0
	if view.body.jointed then
		local names = MobClip.names(moment)
		if calm and speed <= 0.4 and calmly(view, n) then
			local turning = string.sub(view.clip, 1, 4) == "turn" or view.pivot == true
			if math.abs(m.spin) > (if turning then 0.12 else 0.3) then
				spin = m.spin
				table.insert(names, 1, "walk")
				table.insert(names, 1, if spin > 0 then "turn_left" else "turn_right")
			end
		elseif speed > 0.4 and calm then
			if moment.way and moment.way ~= "front" and moment.way ~= "back" and speed > 9 then
				names = { `walk_{moment.way}`, "walk", "idle" }
			elseif names[1] == "walk" or names[1] == "run" then
				local slow = MobClipIndex.get(kind, "walk")
				local fast = MobClipIndex.get(kind, "run")
				if slow and fast and slow.marks.stride and fast.marks.stride then
					local pick = MobPose.gait(speed, slow.marks.stride / slow.length, fast.marks.stride / fast.length)
					names = { pick, "walk", "idle" }
				end
			end
		end
		view.pivot = spin ~= 0
		if row then
			local plays = attack and (attack :: any).plays
			if plays and names[1] == `attack_{n.attack}` then
				names = { plays }
			end
			for i, wanted in names do
				names[i] = BossFight.clip(row, moment.phase or 1, wanted)
			end
		end
		for _, wanted in names do
			clip = MobClipIndex.get(kind, wanted)
			if clip then
				name = wanted
				break
			end
		end
		local borrow = attack and attack.clip
		if not clip and borrow then
			clip = MobClipIndex.get(kind, `attack_{borrow.of}`)
			if clip then
				name, t = `attack_{borrow.of}`, MobClip.warp(borrow.knots, t)
			end
		end
	end
	local change = if row and moment.phase then row.phases[moment.phase].change else nil
	local changes = change ~= nil and n.state == "roar" and n.react ~= "wake" and name == change.clip
	if changes then
		t = BossFight.changing(change, t)
	end
	-- a new clip, or the same one from its start, takes over from wherever the body was
	local fresh = if calm then name ~= view.clip else name ~= view.clip or n.version ~= view.version
	if attack and view.version > 0 and name == view.clip then
		-- the second message of an attack only says where it goes
		fresh = false
	end
	-- a clip that holds the joints of the phase itself is left alone
	local dress = if clip and clip.marks.own then nil else dressOf(view)
	if fresh then
		view.from, view.blendAt = view.pose, now
		local left = calm and string.sub(view.clip, 1, 5) == "home_"
		view.blend = SLOW[name] or HOME[n.state] or (if left then LEAVES elseif calm then 0.18 else 0.1)
		if changes or string.sub(view.clip, 1, 4) == "roar" then
			-- a change may begin in the middle of its clip and end before it is over
			view.blend = math.max(view.blend, 0.26)
		end
		view.clip = name
	elseif dress ~= view.dress then
		view.from, view.blendAt, view.blend = view.pose, now, DRESS
	end
	view.dress = dress
	view.version = n.version

	local pose: MobBody.Pose
	if clip then
		local stride = clip.marks.stride
		if stride and calm and speed > 0 then
			view.stride += dt * MobPose.rate(speed, stride / clip.length)
			t = view.stride
		elseif spin ~= 0 and (stride or string.sub(name, 1, 4) == "turn") then
			local rate = if stride
				then MobPose.rate(math.abs(spin) * view.data.radius, stride / clip.length)
				else math.clamp(math.abs(spin) / (TURNS[kind] or 0.7), MobPose.SLOWEST, 2)
			view.stride += dt * rate
			t = view.stride % clip.length
		elseif calm then
			t = now + view.id * 0.7
			if view.data.duel then
				-- it begins where the last clip has left him
				view.stride = if fresh then 0 else view.stride + dt
				t = view.stride
			end
		end
		pose = MobBody.sample(view.body, clip, MobClip.at(name, clip.length, t))
		view.beat.marks, view.beat.length = clip.marks, clip.length
	else
		view.beat.marks = {}
		local way = CFrame.Angles(0, view.yaw, 0):VectorToObjectSpace(look(n.push))
		pose = wholeBody(MobPose.at({
			state = n.state,
			t = t,
			attack = attack,
			react = n.react,
			wayX = way.X,
			wayZ = way.Z,
			speed = speed,
			clock = now % 1000,
			seed = view.id * 1.3,
		}, view.data.stand, view.data.radius))
	end
	view.beat.clip, view.beat.t = name, t
	if dress then
		pose = wear(view, pose, dress, now, 1)
	end
	if view.from then
		local x = (now - view.blendAt) / view.blend
		if x < 1 then
			pose = MobBody.blend(view.from, pose, math.max(x, 0) * math.max(x, 0) * (3 - 2 * math.max(x, 0)))
		else
			view.from = nil
		end
	end
	view.pose = pose
	return pose
end

-- the way the ground leans under it, from four rays
local function slope(at: Vector3): CFrame
	local params = Fx.groundOnly()
	local function height(x: number, z: number): number
		local hit = workspace:Raycast(at + Vector3.new(x, 3, z), Vector3.new(0, -8, 0), params)
		return if hit then hit.Position.Y else at.Y
	end
	local dx = (height(SPAN, 0) - height(-SPAN, 0)) / (2 * SPAN)
	local dz = (height(0, SPAN) - height(0, -SPAN)) / (2 * SPAN)
	local up = Vector3.new(-dx, 1, -dz).Unit
	local axis = Vector3.new(0, 1, 0):Cross(up)
	return if axis.Magnitude < 0.02
		then CFrame.identity
		else CFrame.fromAxisAngle(axis.Unit, math.min(math.asin(math.min(axis.Magnitude, 1)), 0.7))
end

-- what lies or has its nose in the dirt leans with the ground
local function lean(view: View, n: News, dt: number): CFrame
	local lies = n.state == "busy" and n.react ~= nil and HomeLife.slope[n.react] == true
	if not lies then
		view.lie = CFrame.identity
	elseif view.laid ~= n.version and (n.at - view.at).Magnitude < 1 then
		view.lie, view.laid = slope(n.at), n.version
	end
	view.tilt = view.tilt:Lerp(view.lie, 1 - math.exp(-dt * (if n.state == "alert" then 9 else 5)))
	return view.tilt
end

local function cue(view: View, n: News, attack: Mobs.Attack?, root: BasePart, now: number)
	local first = attack and (attack.hits[1] or attack.release)
	-- one that only stands open (overheated) warns of nothing
	-- a broken rule is struck on the breaker alone, nothing on the floor to run from
	local lands = attack ~= nil and not (attack :: any).law and (#attack.hits > 0 or attack.sweep ~= nil)
	if attack and first and lands and view.warned ~= n.start and now < n.start + first then
		unwarn(view, false)
		view.warned, view.aimed = n.start, false
		view.warning = MobWarn.new(attack, n.start, root)
		Sfx.play("voice_attack", { at = root, kind = view.body.kind })
	end
	local warning = view.warning
	if not attack then
		-- broken off, or over
		unwarn(view, false)
		view.aimed = false
		return
	end
	if n.aimed and not view.aimed and view.warned == n.start then
		view.aimed = true
	end
	if warning then
		if now > warning.til then
			unwarn(view, true)
			return
		end
		local from = if view.aimed then n.at else view.at
		local yaw = if view.aimed then n.yaw else view.yaw
		local foot = CFrame.new(from) * CFrame.Angles(0, yaw, 0)
		local tall, quiet = view.data.height * 0.5 + 1.8, MobHazard.coming(view.id)
		MobWarn.step(warning, foot, n.reach, view.aimed, root.Position, tall, now, n.start, quiet)
	end
end

local function shine(view: View, on: boolean)
	if on and not view.glow then
		local glow = Instance.new("Highlight")
		-- the outline says it, the body keeps its own colours
		glow.FillColor, glow.FillTransparency = GOLD, 1
		glow.OutlineColor, glow.DepthMode = GOLD, Enum.HighlightDepthMode.Occluded
		glow.Adornee = view.body.folder
		glow.Parent = view.body.folder
		view.glow = glow
	elseif not on and view.glow then
		view.glow:Destroy()
		view.glow = nil
	end
end

-- the moonlight on it and its eyes, more of both until the blow
local function moonlit(view: View, n: News, attack: Mobs.Attack?, night: number, now: number, dt: number)
	local windup = attack ~= nil and now - n.start < (attack.hits[#attack.hits] or attack.release)
	local alive = n.state ~= "dead"
	local asleep = n.state == "busy" and (n.react == "sleep" or n.react == "doze")
	if asleep then
		MobBody.shut(view.body)
	else
		MobBody.glow(view.body, NightRules.eyes(if alive then night else 0, windup))
	end
	local _, piece = next(view.body.pieces)
	-- CameraClear makes it see-through when it stands in the way
	local clear = if piece then piece.part.LocalTransparencyModifier else 0
	local who = if windup then "windup" else "enemy"
	if alive and n.state ~= "idle" and n.state ~= "leash" and n.state ~= "busy" then
		NightSight.engaged(view.at)
	end
	NightSight.step(
		view.body.folder,
		who,
		view.at,
		if alive then night else 0,
		clear,
		dt,
		if alive then NightSight.gloom(view.at) else 0
	)
end

-- his throne: whole behind him at home, cut as he rises, and left where it stood (BossSeat)
local function seated(view: View, n: News, foot: CFrame, now: number)
	local row = (view.data :: any).fight
	if not row or not row.seat then
		return
	end
	local mine = seats[view]
	if not mine then
		mine = { seat = nil, asked = 0, cut = nil }
		seats[view] = mine
	end
	local stage = view.model:GetAttribute("BossStage")
	local waking = n.state == "roar" and n.react == "wake"
	if not mine.seat and now > mine.asked then
		-- its mesh may still be on its way
		mine.asked = now + 1
		mine.seat = BossSeat.new(view.body.kind)
		-- whoever comes late has not seen him sit: the server says where that was
		local at, yaw = view.model:GetAttribute("BossMiddle"), view.model:GetAttribute("BossYaw")
		if mine.seat and typeof(at) == "Vector3" and type(yaw) == "number" then
			BossSeat.stand(mine.seat, CFrame.new(at) * CFrame.Angles(0, yaw, 0))
		end
	end
	local seat = mine.seat
	if not seat then
		return
	elseif n.state == "dead" then
		if not mine.cut then
			mine.cut = 0
			BossSeat.cut(seat, now)
		end
		BossSeat.fade(seat, passed(view, n, now) - BossEnd.begins(view.body.kind) - 1)
	elseif stage == "asleep" and not waking then
		if mine.cut then
			-- nobody was left to fight him: he sits as if nothing had been
			BossSeat.forget(seat)
			mine.seat, mine.cut, mine.asked = nil, nil, 0
			return
		end
		mine.sat = now
		BossSeat.stand(seat, foot)
	elseif waking and not mine.cut then
		local clip = MobClipIndex.get(view.body.kind, "wake")
		local up = clip and clip.marks.stand1 or 2
		mine.cut = BossKeep.cut(stage, n.start, up, now)
		if not mine.cut then
			BossSeat.stand(seat, foot)
		end
	elseif not mine.cut and now - (mine.sat or -9) > 1 then
		-- his stage may be known a moment before his rising is
		mine.cut = BossKeep.cut(stage, nil, 0, now)
	end
	local cut = mine.cut
	if cut then
		BossSeat.cut(seat, now - cut)
	end
end

-- a trail of dust along the ground from where it went to where it comes up, and two glints of gold at the end of it
local trailed: { [View]: number } = setmetatable({}, { __mode = "k" }) :: any
local PALE = Color3.fromRGB(214, 202, 178)
local function trail(view: View, n: News)
	local from, to = view.at, n.at
	local way = to - from
	if way.Magnitude < 3 then
		return
	end
	local steps = math.clamp(math.floor(way.Magnitude / 3), 2, 9)
	for i = 0, steps do
		task.delay(0.1 * i / steps, function()
			local at = from + way * (i / steps)
			MobBeats.puff(at, 1.6 + 1.4 * i / steps, 4)
			Fx.wisps(at + Vector3.new(0, 1.6, 0), PALE, 3, 0.5, 2)
		end)
	end
	local high = Vector3.new(0, view.data.height * 0.5, 0)
	local side = look(n.yaw):Cross(Vector3.yAxis) * 1.7
	for _, at in { to + high + side, to + high - side } do
		Fx.burstStar(at, 2.4, GOLD, 0.24)
	end
end

-- which parts its phase shows and which glow (Data/BossFights), at the marks of the change into it
local function dressed(view: View, n: News, now: number)
	local row = (view.data :: any).fight
	local phase = view.model:GetAttribute("BossPhase")
	if not row or not view.body.jointed or type(phase) ~= "number" then
		return
	end
	local change = row.phases[phase].change
	local since = if change and n.state == "roar" and n.react ~= "wake" then now - n.start else nil
	local clip = change and MobClipIndex.get(view.body.kind, change.clip)
	local worn = BossFight.look(row, phase, since, clip and clip.marks :: any)
	-- it is not there between leaving one place and coming up in the other, and it is seen well before it strikes
	local gone = false
	local attack = if n.state == "attack" and n.attack then row.attacks[n.attack] else nil
	for _, step in attack and attack.moves or {} do
		local drawn = step.blink and MobClipIndex.get(view.body.kind, `attack_{n.attack}`)
		local marks = drawn and drawn.marks :: any
		if marks and marks.vanish1 and marks.appear1 then
			local t = now - n.start
			-- the server says where it went the moment it has gone
			gone = t >= marks.vanish1
				and t < BossFight.unseen(marks.vanish1, marks.appear1, marks.hit1 or marks.appear1 + 1, n.aimed)
			if n.aimed and trailed[view] ~= n.start and t < marks.appear1 + 0.5 then
				trailed[view] = n.start
				trail(view, n)
			end
		end
	end
	local veil = row.veil
	if veil then
		local waking = view.model:GetAttribute("BossStage") == "asleep" or (n.state == "roar" and n.react == "wake")
		local under = if waking then veil.wake elseif since then veil.change else {}
		table.move(under, 1, #under, #worn.hide + 1, worn.hide)
	end
	local key = `{table.concat(worn.hide, " ")}/{table.concat(worn.show, " ")}/{gone}`
	for name, glow in worn.glow do
		key ..= `/{name}{glow}`
	end
	if view.looked == key and view.lookedOn == view.body then
		return
	end
	view.looked, view.lookedOn = key, view.body
	for name, piece in view.body.pieces do
		local hidden = gone or table.find(worn.hide, name) ~= nil
		local shown = table.find(worn.show, name) ~= nil
		if hidden and since and name == "Crown" and piece.faded < 1 then
			MobEnd.shed(piece.part, 25)
		end
		if hidden or shown or piece.covered then
			piece.covered = true
			piece.faded = if hidden then 1 else 0
			piece.part.Transparency = piece.faded
		end
		local skin = worn.glow[name] and piece.part:FindFirstChildOfClass("SurfaceAppearance")
		if skin then
			pcall(function()
				(skin :: any).EmissiveStrength = worn.glow[name]
			end)
		end
	end
end

-- how far a boss is bent away from the last blow, whatever it is doing: only chest and head, so no attack is broken. A
-- blow on top of a blow goes on from where the first one has brought it
local bent: { [View]: Vector3 } = setmetatable({}, { __mode = "k" }) :: any
local function recoil(view: View, since: number, dt: number): Vector3
	local was = bent[view] or Vector3.zero
	local e = MobPose.recoil(view.react, since) * math.clamp(#view.body.flinch, 1, 2)
	local way = view.way
	-- struck on one side it turns to the other
	local round = if math.abs(way.X) > 0.3 then -math.sign(way.X) elseif view.felt * 10 % 2 < 1 then 1 else -1
	local now = was:Lerp(Vector3.new(way.Z * e, round * e * 0.6, -way.X * e), 1 - math.exp(-dt * 40))
	bent[view] = now
	return now
end

local function step(
	view: View,
	root: BasePart,
	now: number,
	dt: number,
	night: number,
	parts: { BasePart },
	places: { CFrame }
)
	local known = news[view.id]
	local n: News = known
	if not known then
		-- too far away for the server to tell: it stands where it was left
		n = {
			state = "idle",
			start = 0,
			at = view.at,
			yaw = view.yaw,
			push = 0,
			attack = nil,
			reach = 0,
			react = nil,
			side = nil,
			aimed = false,
			spot = nil,
			spotAt = 0,
			velocity = Vector3.zero,
			version = 0,
		}
	end
	local attack = n.attack and view.data.attacks[n.attack]
	cue(view, n, attack, root, now)
	dressed(view, n, now)
	walk(view, n, attack, now, dt)
	moving(view, motion(view), dt)
	local pose = posed(view, n, attack, now, dt)
	local foot = CFrame.new(view.at) * CFrame.Angles(0, view.yaw, 0)
	seated(view, n, foot, now)
	local leant = CFrame.new(view.at) * lean(view, n, dt) * CFrame.Angles(0, view.yaw, 0)
	-- so everything that looks for an enemy finds it where it is drawn
	root.CFrame = foot * CFrame.new(0, view.data.stand, 0)
	foot = leant
	if (view.at - workspace.CurrentCamera.CFrame.Position).Magnitude < ALIVE then
		pose, foot = lively(view, n, pose, foot, now, dt)
	end
	local up = lifted[view]
	if up and os.clock() - up.at < 0.34 then
		foot += Vector3.new(0, up.height * math.sin(math.pi * (os.clock() - up.at) / 0.34), 0)
	end

	local hum = view.model:FindFirstChildOfClass("Humanoid")
	if hum then
		if hum.Health < view.health and view.health < math.huge then
			view.share = math.clamp((view.health - hum.Health) / hum.MaxHealth, 0, 1)
			view.sharedAt = os.clock()
		end
		view.health = hum.Health
	end
	local since = os.clock() - view.felt
	local jerk = Vector3.zero
	if view.data.boss then
		jerk = recoil(view, since, dt)
	end
	if since < MobPose.FLINCH + view.hold then
		local frozen = since < view.hold
		local e = MobPose.flinch(view.react, if frozen then math.min(since, 0.045) else since - view.hold + 0.045)
		-- the number may come a little before or after the blow is drawn
		if math.abs(view.sharedAt - view.felt) < 0.4 then
			e *= 1 + HARDER * view.share
		end
		if not view.data.boss then
			jerk = Vector3.new(view.way.Z * e, 0, -view.way.X * e)
		end
		if view.data.soft then
			-- pressed flat along the blow and pushed out to the sides, then it swings back
			local flat = math.clamp(e * 1.3, -0.35, 0.6)
			local x, z = math.abs(view.way.X), math.abs(view.way.Z)
			local squash = Vector3.new(1 - flat * x + flat * 0.4 * z, 1 + flat * 0.45, 1 - flat * z + flat * 0.4 * x)
			pose = { turns = pose.turns, root = pose.root, squash = pose.squash * squash }
			foot *= CFrame.new(view.way * e * 1.6)
		end
		if frozen then
			foot *= CFrame.new(math.sin(os.clock() * 95) * 0.08, 0, 0)
		end
	end
	-- held by a finisher, both bodies follow its clip (client/Finishers)
	local pair, own, drawn = (MobView :: any).pair, pose, 0
	local falls: boolean? = nil
	if pair then
		foot, pose, drawn, falls = pair(view.model, view.body, foot, pose)
	end
	local paired = pose ~= own
	if falls == nil then
		held[view] = nil
	elseif type(held[view]) ~= "number" then
		held[view] = if falls then now else true
	end
	view.beat.floor, view.beat.held = view.at.Y, paired and not falls
	view.worn = math.clamp(view.worn + (if view.dress then dt else -dt) / DRESS, 0, 1)
	local over = if paired and view.worn > 0 then dressOf(view) else nil
	if over then
		-- the clips of a finisher know nothing of phases, unless they draw this body themselves
		pose = wear(view, pose, over, now, view.worn * (1 - drawn))
	end
	jerk = if paired then Vector3.zero else jerk
	if n.state == "dead" and not paired then
		pose, jerk = Ragdoll6.mob(view.id, view.body, foot, pose, jerk, passed(view, n, now), view.way, view.share)
	end
	if
		n.state == "dead"
		and MobEnd.draw(view.id, view.body, foot, pose, jerk, view.at, passed(view, n, now), paired, parts, places)
	then
		shine(view, false)
		return
	end
	if n.state == "dead" and view.data.boss and view.body.jointed then
		MobEnd.boss(view.id, view.body, foot, pose, jerk, passed(view, n, now), parts, places)
		view.steel = nil
		shine(view, false)
		moonlit(view, n, attack, night, now, dt)
		return
	end
	MobBody.place(view.body, foot, pose, jerk, parts, places)
	if view.data.duel and view.body.jointed then
		view.steel = if paired then nil else { foot = foot, clip = MobClipIndex.get(view.body.kind, view.clip) }
	end

	-- held by a stun, or open for a finisher
	shine(view, n.state == "kneel" or (n.state == "stagger" and n.react == nil))
	moonlit(view, n, attack, night, now, dt)
	if n.state == "dead" then
		local t = passed(view, n, now)
		local fade = if view.data.soft and not paired then SOFT_FADE else FADE
		local full = if string.find(view.clip, "^death_full") then MobClipIndex.get(view.body.kind, view.clip) else nil
		if full then
			fade = { full.length, FADE[2] }
		elseif Ragdoll6.falls(view.id) then
			fade = { Ragdoll6.LIES, FADE[2] }
		end
		if not view.burst then
			view.burst = true
			local colour = MobBody.colour(view.body.kind)
			if view.data.soft then
				Fx.sparks(root.Position, colour, 22, 26)
				Fx.wisps(root.Position, colour, 14, view.data.radius * 1.4, 2)
			else
				Fx.flare(root.Position, colour:Lerp(Color3.new(1, 1, 1), 0.4), view.data.height * 0.7, 0.18)
			end
		end
		if t > fade[1] then
			if not view.gone then
				view.gone = true
				MobEnd.small(view.id, view.body, view.at)
				if not view.data.soft then
					Fx.wisps(root.Position, MobBody.colour(view.body.kind), 12, view.data.radius, 3)
				end
			end
			MobBody.fade(view.body, math.clamp((t - fade[1]) / fade[2], 0, 1))
		end
	end
end

-- one body a frame at most, and never in the middle of an attack
local function detail(view: View, away: number, low: boolean): boolean
	local n = news[view.id]
	-- the pieces of a dying body are held one by one (MobEnd)
	if n and (n.attack or n.state == "dead") then
		return false
	end
	local want = low or away > (if view.body.lite then FULL else LITE)
	return MobBody.lite(view.body, want)
end

-- until when a view is frozen on screen, see MobView.halt
local halted: { [View]: number } = setmetatable({}, { __mode = "k" }) :: any

local function lowEnd(): boolean
	local slider = GraphicsMode.robloxLevel()
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
		or GraphicsMode.level == "Low"
		or (slider >= 1 and slider <= 3)
end

---------------------------------------------------------------- outside

-- what an enemy is doing as far as this screen knows: a state of Rules/Enemy, or nil
function MobView.state(model: Model): string?
	local view = views[model]
	local n = view and news[view.id]
	return if n then n.state else nil
end

-- the blow did nothing
local function glance(view: View, from: Vector3)
	if os.clock() - view.glanced < 0.35 then
		return
	end
	view.glanced = os.clock()
	if view.data.duel then
		MobSteel.parry(view.id, from)
		return
	end
	local way = (from - view.at) * Vector3.new(1, 0, 1)
	way = if way.Magnitude > 0.1 then way.Unit else look(view.yaw)
	local at = view.at + Vector3.new(0, math.min(view.data.height * 0.55, 6), 0) + way * view.data.radius
	MobHazard.glance(at, from)
end

-- the part of a body closest to a point, by its box and not its middle, or a long arm would never be it
local function struck(body: MobBody.Body, from: Vector3): BasePart?
	local best: BasePart?, closest = nil, math.huge
	for _, piece in body.pieces do
		local part = piece.part
		if piece.faded >= 1 then
			continue
		end
		local at, half = part.CFrame:PointToObjectSpace(from), part.Size / 2
		local out = (at - at:Max(-half):Min(half)).Magnitude
		if out < closest then
			best, closest = part, out
		end
	end
	return best
end

local function giant(view: View): boolean
	local root = view.model:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return false
	end
	local drawn = {}
	for _, piece in view.body.pieces do
		table.insert(drawn, piece.part)
	end
	local size = CameraClear.sizeOf(root, drawn)
	return math.max(size.X, size.Y, size.Z) > BossScene.GIANT
end

-- the one whose blow was thrown back stops dead for a moment, mid motion
function MobView.halt(from: Vector3, seconds: number)
	local nearest: View?, closest = nil, 6
	for _, view in views do
		local away = ((view.at - from) * Vector3.new(1, 0, 1)).Magnitude
		if away < closest then
			nearest, closest = view, away
		end
	end
	if nearest then
		halted[nearest] = os.clock() + seconds
	end
end

-- the jerk of a blow the moment it touches. The server decides whether its stance breaks, that arrives as a state
function MobView.flinch(model: Model, react: string?, from: Vector3, stop: number?, predicted: boolean?)
	local view = views[model]
	if not view then
		return
	end
	local now = os.clock()
	local state = MobView.state(model)
	if state == "leash" or state == "roar" then
		glance(view, from)
		return
	end
	if predicted then
		view.predicted = now
	elseif now - view.predicted < 0.6 then
		return
	end
	local away = (view.at - from) * Vector3.new(1, 0, 1)
	away = if away.Magnitude > 0.1 then away.Unit else -look(view.yaw)
	view.way = CFrame.Angles(0, view.yaw, 0):VectorToObjectSpace(away)
	view.react, view.felt, view.hold = react or "light", now, stop or 0.05
	if view.data.boss or giant(view) then
		-- a fill over something this large, or over one of its large parts, is a flat slab: only the place that was hit
		-- flashes and throws sparks
		local part = struck(view.body, from)
		if part then
			local half = part.Size / 2
			local near = part.CFrame:PointToObjectSpace(from):Max(-half):Min(half)
			local at = part.CFrame:PointToWorldSpace(near) - away * 0.4
			local heavy = view.react ~= "light"
			Fx.contact(at, TINT, (if view.data.height > BossScene.GIANT then 3.5 else 2.6) * (if heavy then 1.3 else 1))
			Fx.sparks(at, TINT, if heavy then 12 else 8, 22)
		end
		return
	end
	local flash = Instance.new("Highlight")
	flash.OutlineTransparency, flash.DepthMode = 1, Enum.HighlightDepthMode.Occluded
	flash.FillColor, flash.FillTransparency = Color3.new(1, 1, 1), 0.35
	flash.Adornee, flash.Parent = view.body.folder, view.body.folder
	Debris:AddItem(flash, 0.06)
end

function MobView.lift(at: Vector3, radius: number, height: number)
	for _, view in views do
		if not view.data.boss and ((view.at - at) * Vector3.new(1, 0, 1)).Magnitude <= radius then
			lifted[view] = { at = os.clock(), height = height }
		end
	end
end

function MobView.start()
	MobWarn.start()
	MobHazard.start()
	Net.event("Deflect").OnClientEvent:Connect(function(model: Model, from: Vector3)
		local view = views[model]
		if view then
			glance(view, from)
		end
	end)
	Net.event("MobState").OnClientEvent:Connect(onState)
	Net.event("MobShot").OnClientEvent:Connect(MobShots.fire);
	(ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("MobMove") :: UnreliableRemoteEvent).OnClientEvent:Connect(
		onPlaces
	)
	local player = Players.LocalPlayer
	Net.event("Hurt").OnClientEvent:Connect(function(from: Vector3, _: number, blow: string, stagger: number)
		player:SetAttribute("HurtFrom", from)
		player:SetAttribute("HurtBlow", blow)
		player:SetAttribute("HurtStagger", stagger)
		player:SetAttribute("HurtAt", os.clock())
		Sfx.play(if blow == "heavy" then "hurt_heavy" else "hurt_light")
	end)
	local mobs = workspace:WaitForChild("Mobs")
	folder = mobs
	mobs.ChildRemoved:Connect(function(model)
		forget(model :: Model)
		local id = model:GetAttribute("Id")
		if type(id) == "number" then
			news[id] = nil
		end
	end)
	local low, asked = lowEnd(), 0
	RunService.PreRender:Connect(function(dt)
		local swapped = false
		if os.clock() - asked > 2 then
			low, asked = lowEnd(), os.clock()
		end
		local now = workspace:GetServerTimeNow()
		local eye = workspace.CurrentCamera.CFrame.Position
		local parts: { BasePart }, places: { CFrame } = {}, {}
		local warnings, drawn = {}, {}
		local night = NightSight.night()
		for _, model in mobs:GetChildren() do
			local id, kind = model:GetAttribute("Id"), model:GetAttribute("Kind")
			local root = model:FindFirstChild("HumanoidRootPart")
			if not model:IsA("Model") or not root or not root:IsA("BasePart") or not Mobs[kind :: any] then
				-- streamed out
				forget(model :: Model)
				continue
			end
			local view: View? = views[model]
			if view and not view.body.jointed and now > view.rebuilt then
				-- the meshes of its rig may still be on their way
				view.rebuilt = now + 3
				if MobBody.ready(view.body.kind) then
					forget(model)
					view = nil
				end
			end
			if not view then
				view = newView(model, id :: number, Mobs[kind :: string], root)
				views[model] = view :: View
			end
			local seen = view :: View
			local away = (root.Position - eye).Magnitude
			-- a body out of sight is not posed, so it must not stand anywhere either: before its first pose all its parts
			-- lie in the middle of the map
			local shape = seen.body.folder
			local home = if away < FAR then model else nil
			if shape.Parent ~= home then
				shape.Parent = home
			end
			if away < FAR then
				swapped = swapped or detail(seen, away, low)
				if os.clock() >= (halted[seen] or 0) then
					step(seen, root, now, dt, night, parts, places)
				end
				table.insert(drawn, seen.beat)
			else
				MobBeats.forget(seen.id)
				MobHome.forget(seen.id)
			end
			if seen.data.boss then
				MobHazard.edge(model, eye)
			end
			if seen.warning then
				table.insert(warnings, seen.warning)
			end
		end
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		for _, beat in drawn do
			MobBeats.step(beat, now, dt)
			MobHome.step(beat, now)
		end
		for _, view in views do
			local steel = view.steel
			if steel then
				MobSteel.step(view.id, view.body, view.beat.clip, steel.clip, view.beat.t, steel.foot)
				view.steel = nil
			end
		end
		MobWarn.edges(warnings, now)
		MobHazard.step(now)
		MobEnd.step(now, dt)
		MobShots.step(now, folder)
	end)
end

return MobView
