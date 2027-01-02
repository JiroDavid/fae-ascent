--!strict
-- the six block body: a torso, a head, two arms and two legs that are stiff, and the weapon on a joint of its own.
-- A body has it when the server gave it the attribute Body6 (server/Services/SixBody):
--   "r6"    a real R6 character: players, the people of the isles, the dummies
-- Everything that poses bodies keeps writing fifteen joints, but into stand-ins (Body6.rig) that move nothing. Once a
-- frame, after everybody has written, finish() makes six blocks out of them, or plays the move's own clip of
-- Data/Clips6 when there is one, and writes the real joints. The rules are those of art/combat/r6/body6.py.
local Players = game:GetService("Players")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clip = require(Shared.Rules.Clip)
local Lean = require(Shared.Rules.Lean)
local AirAttack = require(Shared.Rules.AirAttack)
local WeaponTypes = require(Shared.Data.WeaponTypes)
local Clips6: { [string]: any } = table.clone(require(Shared.Data.Clips6))
-- one script may not hold them all, so every race has files of its own: Clips6Noxling, Clips6NoxlingSkills
for _, more in Shared.Data:GetChildren() do
	if string.match(more.Name, "^Clips6.") then
		for name, clip in (require :: any)(more) :: { [string]: any } do
			Clips6[name] = clip
		end
	end
end

-- the left click of the anim-kit takes the place of the older drawings
local KitSwing = (require :: any)(script.Parent:WaitForChild("AnimKit"):WaitForChild("KitSwing"))
KitSwing.fill(Clips6)

type Turns = { [string]: CFrame }
type Joint = { instance: any, c0: CFrame, c1: CFrame }
type Rig = { joints: { [string]: Joint }, keys: { [any]: any }, sides: { [any]: number } }
-- Torso in the space of the root, the rest in the space of the torso; a weapon in the space of the arm that holds it,
-- "R" or "L", or of the root while nobody does ("N")
export type Pose = { cf: { [string]: CFrame }, hold: { [string]: string }, grip: number, gripAt: number }
type Track = { times: { number }, frames: { CFrame } }
type Loaded = {
	length: number,
	loop: boolean,
	tracks: { [string]: Track },
	hold: { [string]: { { any } } },
	grip: { { number } },
}
-- what a layer gets, see BodyLean, BodyFeet and BodyLook: it changes the pose that is about to be shown, on top of
-- whatever clip that is. state is a table of its own that stays with the body
export type Layer = {
	char: Model,
	root: BasePart,
	hum: Humanoid?,
	mine: boolean,
	-- "ground", "cast", "roll", "play" (a clip of the movement, see play) or "other"
	kind: string,
	clip: string?,
	-- 1 standing, 0 on his way; 0 walking, 1 sprinting; studs a second along the ground
	still: number,
	pace: number,
	speed: number,
	-- how much nearer than drawn the ground is to the root: he crouches or crawls, see client/Low
	low: number,
	dt: number,
	state: { [string]: any },
}
type Loco = { still: number, pace: number, speed: number, ahead: number, loose: number, way: Vector3, dt: number }
type Real = { instance: any, from: string, to: string, c0: CFrame, c1: CFrame }
type Body = {
	char: Model,
	kind: string,
	rig: Rig,
	real: { Real },
	-- who asked to be drawn this frame, and with what
	cast: { name: string, time: number, own: number, under: Turns?, kit: string?, move: string? }?,
	roll: number?,
	play: { name: string, time: number, by: { [string]: Vector3 }? }?,
	given: Pose?,
	pair: { key: string, pose: Pose }?,
	layers: { [string]: { [string]: any } },
	lastKind: string?,
	-- whether he walked when last seen on the ground, the second of the clip on screen, and the way the last blow went
	walked: boolean,
	at: number,
	drift: { clip: string, hips: CFrame, arms: { [string]: CFrame } }?,
	-- how far he turns into the way of a roll to the side
	turn: number,
	rolled: number,
	ground: boolean,
	loco: Loco?,
	idle: number,
	run: number,
	act: string?,
	acts: number,
	-- each weapon while he walks: how it lies in the fist, and its swing behind the arm
	carry: { [string]: { lies: CFrame, at: number, speed: number } },
	key: string,
	from: Pose?,
	age: number,
	blend: number,
	shown: Pose?,
	stale: boolean,
	-- how far the weapon is on its way to his back, whether it should be there, and since when nobody ran
	stow: number,
	away: boolean,
	calm: number,
}

local SHOULDER, HIP, REACH = 0.5, -1, 1.3
local ARM_IN, ARM_OUT, LEG_IN, LEG_OUT, SINK = -0.35, 0.7, -0.75, 0.2, 0.1
local FLOOR = -3
local DOWN = -Vector3.yAxis
-- a cycle of the walk and one of the sprint are drawn for this many studs
local WALKED, STRIDE = 9, 14

-- the weapons that have clips of their own for standing, walking and sprinting. acts are played in turn after some quiet
local OWN: { [string]: { idle: string, walk: string?, acts: { string }? } } = {
	greatsword = { idle = "idle", walk = "walk" },
	hammer = { idle = "forgekin_idle", walk = "forgekin_walk" },
	-- until they have their own: the two blades stand as the daggers did
	dual_blades = { idle = "dagger_idle", acts = { "dagger_flip", "dagger_swap" } },
}
-- every other weapon belongs to a race: its clips are used as soon as they are there. The second name borrows until the
-- weapon has <type>_idle and <type>_walk of its own
for weapon, race in
	{
		scythe = "noxling",
		umbrella = "undra",
		sword_shield = "terran",
		fan = "melodin",
		rapier = "zephyrin",
		claws = "felyn",
		katana = "umbral",
		spear = "undra",
		light_greatsword = "terran",
	}
do
	local from = if Clips6[weapon .. "_idle"] then weapon else race
	if Clips6[from .. "_idle"] then
		OWN[weapon] = { idle = from .. "_idle", walk = if Clips6[from .. "_walk"] then from .. "_walk" else nil }
	end
end
if Clips6.dual_blades_idle then
	OWN.dual_blades = { idle = "dual_blades_idle", walk = if Clips6.dual_blades_walk then "dual_blades_walk" else nil }
end
local function clipOf(race: string?, name: string?): string?
	return AirAttack.clip(Clips6, race, name)
end
local QUIET, BETWEEN = 3, 4
-- everybody sprints with empty hands
local RUN = "run"
-- faster than any walk
local RUNS = 24

-- seconds a click of the anim-kit takes to come in from any other pose, and how late it may follow the click before it
-- and still go on from exactly where that one was
local KIT_ENTRY, SEAM = 0.1, 0.06

local Body6 = {}

local bodies: { [Model]: Body } = {}

-- ------------------------------------------------------------ the clips
local loaded: { [string]: Loaded } = {}
local function load(name: string): Loaded
	local found = loaded[name]
	if found then
		return found
	end
	local raw = Clips6[name]
	local out: Loaded = { length = raw.length, loop = raw.loop, tracks = {}, hold = raw.hold, grip = raw.grip }
	if raw.make then
		out.tracks = raw.make()
		loaded[name] = out
		return out
	end
	for track, flat in raw.tracks do
		local times, frames = {}, {}
		for i = 1, #flat, 8 do
			table.insert(times, flat[i])
			table.insert(
				frames,
				CFrame.new(
					flat[i + 1] / 1000,
					flat[i + 2] / 1000,
					flat[i + 3] / 1000,
					flat[i + 4] / 10000,
					flat[i + 5] / 10000,
					flat[i + 6] / 10000,
					flat[i + 7] / 10000
				)
			)
		end
		out.tracks[track] = { times = times, frames = frames }
	end
	loaded[name] = out
	return out
end

local function holder(runs: { { any } }, frame: number): string
	local who = runs[1][2]
	for _, run in runs do
		if run[1] > frame then
			break
		end
		who = run[2]
	end
	return who
end

function Body6.has(name: string?): boolean
	return name ~= nil and Clips6[name] ~= nil
end

-- whether this body has a clip of its own for a move of a kit
function Body6.draws(char: Model, race: string?, name: string?): boolean
	return char:GetAttribute("Body6") ~= nil and clipOf(race, name) ~= nil
end

-- whether this weapon is carried in a walk of its own
function Body6.strolls(weaponType: string?): boolean
	local own = OWN[weaponType or ""]
	return own ~= nil and own.walk ~= nil
end

function Body6.length(name: string): number
	return load(name).length
end

function Body6.sample(name: string, t: number): Pose
	local clip = load(name)
	t = if clip.loop then t % clip.length else math.clamp(t, 0, clip.length)
	local f = t * 60
	local out: Pose = { cf = {}, hold = {}, grip = 0, gripAt = 0.8 }
	for track, keys in clip.tracks do
		local a, b, x = Clip.span(keys.times, f)
		local runs = clip.hold[track]
		if runs then
			-- between the last frame in one hand and the first in the next there is nothing to blend
			local before, after = holder(runs, keys.times[a]), holder(runs, keys.times[b])
			if before ~= after then
				x = 0
			end
			out.hold[track] = before
		end
		out.cf[track] = if x == 0 then keys.frames[a] else keys.frames[a]:Lerp(keys.frames[b], x)
	end
	local grip = clip.grip
	for i = #grip, 1, -1 do
		if grip[i][1] <= f then
			local g, n = grip[i], grip[i + 1] or grip[i]
			local x = if n[1] > g[1] then math.clamp((f - g[1]) / (n[1] - g[1]), 0, 1) else 0
			out.grip, out.gripAt = g[2] + (n[2] - g[2]) * x, g[3] + (n[3] - g[3]) * x
			break
		end
	end
	return out
end

-- ------------------------------------------------------------ stiff limbs
local function carried(way: Vector3): CFrame
	-- the shortest turn from hanging down to there
	if way.Y > 0.9995 then
		return CFrame.Angles(math.pi, 0, 0)
	end
	local axis = DOWN:Cross(way)
	if axis.Magnitude < 1e-5 then
		return CFrame.identity
	end
	return CFrame.fromAxisAngle(axis.Unit, DOWN:Angle(way))
end

-- the block, and the fist at its end turned like the goal. All in the space of the torso
local function arm(side: number, goal: CFrame): (CFrame, CFrame)
	local joint = Vector3.new(1.5 * side, SHOULDER, 0)
	local line = goal.Position - joint
	local far = line.Magnitude
	local way = if far > 0.05 then line.Unit else DOWN
	local slide = math.clamp(far - REACH, ARM_IN, ARM_OUT)
	local cf = carried(way)
	-- a side of the fist lies along the handle
	local handle = cf:VectorToObjectSpace(goal.ZVector)
	local flat = math.sqrt(handle.X ^ 2 + handle.Z ^ 2)
	if flat > 0.3 then
		local quarter = math.pi / 2
		local a = (math.atan2(handle.X, handle.Z) + quarter / 2) % quarter - quarter / 2
		cf *= CFrame.Angles(0, a * math.clamp((flat - 0.3) / 0.3, 0, 1), 0)
	end
	return cf + joint + way * (slide + 0.5), goal.Rotation + joint + way * (slide + REACH)
end

-- foot: the sole, in the space of the root; air is 1 for a foot that is not meant for the ground
local function leg(torso: CFrame, side: number, foot: CFrame, air: number): CFrame
	local joint = torso * Vector3.new(0.5 * side, HIP, 0)
	local aim = foot.Position
	for _ = 1, 3 do
		local way = (aim - joint).Unit
		local tilt = math.sqrt(math.max(0, 1 - way.Y ^ 2))
		aim = foot.Position + Vector3.yAxis * (math.max(0, 0.5 * tilt - SINK) * (1 - air))
	end
	local line = aim - joint
	local slide = math.clamp(line.Magnitude - 2, LEG_IN, LEG_OUT)
	local way = torso:VectorToObjectSpace(line.Unit)
	local cf = carried(way)
	local toe = (torso.Rotation * cf):VectorToObjectSpace(foot.ZVector)
	cf *= CFrame.Angles(0, math.clamp(math.atan2(toe.X, toe.Z), -0.8, 0.8) * (1 - air), 0)
	return cf + Vector3.new(0.5 * side, HIP, 0) + way * (slide + 1)
end

-- ------------------------------------------------------------ fifteen into six
-- the fifteen joints the old clips are drawn on, as in art/combat/rigmath.py. No body has them
local STAND: { [string]: { any } } = {
	Root = { "HumanoidRootPart", "LowerTorso", Vector3.new(0, -1, 0), Vector3.new(0, -0.2, 0) },
	Waist = { "LowerTorso", "UpperTorso", Vector3.new(0, 0.2, 0), Vector3.new(0, -0.8, 0) },
	Neck = { "UpperTorso", "Head", Vector3.new(0, 0.8, 0), Vector3.new(0, -0.586, 0) },
}
for name, s in { Right = 1, Left = -1 } do
	STAND[name .. "Shoulder"] =
		{ "UpperTorso", name .. "UpperArm", Vector3.new(s, 0.563, 0), Vector3.new(-s * 0.5, 0.3943, 0) }
	STAND[name .. "Elbow"] =
		{ name .. "UpperArm", name .. "LowerArm", Vector3.new(0, -0.3342, 0), Vector3.new(0, 0.2586, 0) }
	STAND[name .. "Wrist"] =
		{ name .. "LowerArm", name .. "Hand", Vector3.new(0, -0.5009, 0), Vector3.new(0, 0.125, 0) }
	STAND[name .. "Hip"] =
		{ "LowerTorso", name .. "UpperLeg", Vector3.new(s * 0.5, -0.2, 0), Vector3.new(0, 0.4208, 0) }
	STAND[name .. "Knee"] =
		{ name .. "UpperLeg", name .. "LowerLeg", Vector3.new(0, -0.4009, 0), Vector3.new(0, 0.3792, 0) }
	STAND[name .. "Ankle"] =
		{ name .. "LowerLeg", name .. "Foot", Vector3.new(0, -0.5472, 0), Vector3.new(0, 0.1019, 0) }
end

local function forward(turns: Turns): { [string]: CFrame }
	local at: { [string]: CFrame } = { HumanoidRootPart = CFrame.identity }
	for _, name in Clip.JOINTS do
		local s = STAND[name]
		at[s[2]] = at[s[1]] * CFrame.new(s[3]) * (turns[name] or CFrame.identity) * CFrame.new(-s[4])
	end
	return at
end

function Body6.convert(turns: Turns): Pose
	local at = forward(turns)
	local low, up = at.LowerTorso, at.UpperTorso
	local bottom, top = low * Vector3.new(0, -0.2, 0), up * Vector3.new(0, 0.8, 0)
	local y = (top - bottom).Unit
	local z = low.Rotation:Lerp(up.Rotation, 0.7).ZVector
	z = (z - y * z:Dot(y)).Unit
	local torso = CFrame.fromMatrix(bottom + y, y:Cross(z), y, z)
	local head = torso.Rotation:Inverse() * at.Head.Rotation
	local out: Pose = { cf = { Torso = torso }, hold = { RW = "R", LW = "L" }, grip = 0, gripAt = 0.8 }
	out.cf.Head = CFrame.new(0, 1, 0) * head * CFrame.new(0, 0.5, 0)
	for name, side in { R = 1, L = -1 } do
		local long = if side == 1 then "Right" else "Left"
		local block, fist = arm(side, torso:ToObjectSpace(at[long .. "Hand"]))
		out.cf[name .. "A"], out.cf[name .. "W"] = block, block:ToObjectSpace(fist)
		local sole = at[long .. "Foot"] * CFrame.new(0, -0.15, 0)
		out.cf[name .. "L"] = leg(torso, side, sole, math.clamp((sole.Y - FLOOR) / 0.6, 0, 1))
	end
	return out
end

-- ------------------------------------------------------------ poses
local ARM_OF = { R = "RA", L = "LA" }

-- a weapon in the space of the root
local function weapon(pose: Pose, which: string): CFrame?
	local cf = pose.cf[which]
	if not cf then
		return nil
	end
	local limb = ARM_OF[pose.hold[which]]
	return if limb then pose.cf.Torso * pose.cf[limb] * cf else cf
end

-- a square arm looks the same after a quarter turn round itself, and the clips make use of that. On the way from one
-- pose to the next the turn would be seen, on the weapon most of all: this is the goal in the quarter closest to from
local QUARTERS = { CFrame.identity }
for i = 1, 3 do
	QUARTERS[i + 1] = CFrame.Angles(0, i * math.pi / 2, 0)
end
local function nearest(from: CFrame, goal: CFrame): (CFrame, CFrame)
	local best, turn, least = goal, QUARTERS[1], math.huge
	for _, quarter in QUARTERS do
		local it = goal * quarter
		-- the less the axes disagree, the smaller the turn between them
		local off = 3 - from.XVector:Dot(it.XVector) - from.YVector:Dot(it.YVector) - from.ZVector:Dot(it.ZVector)
		if off < least - 1e-4 then
			best, turn, least = it, quarter, off
		end
	end
	return best, turn
end

-- Turning the short way from one pose to another may twist a weapon round its own length, which no swing does and which
-- looks like it spins in his hands. So the way it points and its twist are blended apart, and a weapon with two like sides
-- never twists more than a quarter
local LIKE: { [string]: boolean } = {
	greatsword = true,
	light_greatsword = true,
	hammer = true,
	dual_blades = true,
	umbrella = true,
	spear = true,
}
local HALF = CFrame.Angles(0, 0, math.pi)
local function twist(from: CFrame, to: CFrame): (Vector3, number, number)
	local a, b = from.LookVector, to.LookVector
	local axis = a:Cross(b)
	local angle = math.atan2(axis.Magnitude, a:Dot(b))
	-- straight back: over the head, like every blow
	axis = if axis.Magnitude > 1e-4 then axis.Unit else from.RightVector
	local up = CFrame.fromAxisAngle(axis, angle):VectorToWorldSpace(from.UpVector)
	return axis, angle, math.atan2(up:Cross(to.UpVector):Dot(b), up:Dot(to.UpVector))
end
local function aimed(from: CFrame, to: CFrame, x: number): CFrame
	from, to = from.Rotation, to.Rotation
	local axis, angle, about = twist(from, to)
	return CFrame.fromAxisAngle(axis, angle * x) * from * CFrame.Angles(0, 0, -about * x)
end
-- turns a weapon over when that is closer to how it was last seen
local function sameSide(pose: Pose, last: Pose, weaponType: string?)
	if not LIKE[weaponType or ""] then
		return
	end
	for _, name in { "RW", "LW" } do
		local before, now = weapon(last, name), weapon(pose, name)
		if before and now then
			local _, _, about = twist(before.Rotation, now.Rotation)
			if math.abs(about) > math.pi / 2 then
				pose.cf[name] *= HALF
			end
		end
	end
end

local function blend(a: Pose, b: Pose, x: number): Pose
	if x <= 0 then
		return a
	elseif x >= 1 then
		return b
	end
	local out: Pose =
		{ cf = {}, hold = {}, grip = a.grip + (b.grip - a.grip) * x, gripAt = a.gripAt + (b.gripAt - a.gripAt) * x }
	local turned: { [string]: CFrame } = {}
	for name, goal in b.cf do
		local from = a.cf[name]
		if from and (name == "RA" or name == "LA") then
			goal, turned[name] = nearest(from, goal)
		end
		if name ~= "RW" and name ~= "LW" then
			out.cf[name] = if from then from:Lerp(goal, x) else goal
		end
	end
	-- two daggers look the same: when both have changed hands, call each by the hand it is in
	local crossed = a.hold.RW == "L" and a.hold.LW == "R" and b.hold.RW == "R"
	for _, name in { "RW", "LW" } do
		local source = if crossed then (if name == "RW" then "LW" else "RW") else name
		local goal, from = b.cf[name], a.cf[source]
		if goal then
			local hold = b.hold[name]
			local limb = ARM_OF[hold]
			if from and a.hold[source] == hold and limb and turned[limb] then
				-- the blade goes the straight way as seen by the body, the fist stays at the end of the arm
				local now = out.cf[limb]
				local blade = aimed(a.cf[limb] * from, b.cf[limb] * goal, x)
				local fist = from.Position:Lerp(turned[limb]:PointToObjectSpace(goal.Position), x)
				out.cf[name], out.hold[name] = now.Rotation:Inverse() * blade + fist, hold
			elseif from and a.hold[source] == hold and limb then
				local now = out.cf[limb]
				local blade = aimed(a.cf[limb] * from, b.cf[limb] * goal, x)
				out.cf[name], out.hold[name] =
					now.Rotation:Inverse() * blade + from.Position:Lerp(goal.Position, x), hold
			elseif not from or a.hold[source] == hold then
				out.cf[name], out.hold[name] = if from then from:Lerp(goal, x) else goal, hold
			else
				local p, q = weapon(a, source), weapon(b, name)
				out.cf[name], out.hold[name] = (p :: CFrame):Lerp(q :: CFrame, x), "N"
			end
		elseif from then
			out.cf[name], out.hold[name] = from, a.hold[source]
		end
	end
	return out
end
Body6.blend = blend

-- the other hand stays on the handle, also halfway between two poses
local function hold(pose: Pose)
	local held = weapon(pose, "RW")
	if pose.grip <= 0.02 or not held then
		return
	end
	local goal = pose.cf.Torso:ToObjectSpace(held * CFrame.new(0, 0, pose.gripAt))
	local block = arm(-1, goal)
	pose.cf.LA = pose.cf.LA:Lerp((nearest(pose.cf.LA, block)), pose.grip)
end

local function legsOf(pose: Pose, under: Pose, share: number)
	if share <= 0 then
		return
	end
	local torso = pose.cf.Torso
	for name, side in { RL = 1, LL = -1 } do
		local sole = under.cf.Torso * under.cf[name] * CFrame.new(0, -1, 0)
		local flat = CFrame.new(sole.Position) * CFrame.Angles(0, select(2, sole:ToEulerAnglesYXZ()), 0)
		local walked = leg(torso, side, flat, 1)
		pose.cf[name] = pose.cf[name]:Lerp(walked, share)
	end
end

-- ------------------------------------------------------------ bodies
-- where the pieces of a real body are in a block: from the middle of the block to the middle of the piece
local function realOf(char: Model): { Real }?
	local out: { Real } = {}
	for _, d in char:GetDescendants() do
		local c0: CFrame?, c1: CFrame? = nil, nil
		if d:IsA("Motor6D") and d.Part0 and d.Part1 then
			c0, c1 = d.C0, d.C1
		elseif d:IsA("AnimationConstraint") and d.Attachment0 and d.Attachment1 then
			c0, c1 = d.Attachment0.CFrame, d.Attachment1.CFrame
		end
		if c0 and c1 then
			local joint = d :: any
			table.insert(out, { instance = joint, from = joint.Part0.Name, to = joint.Part1.Name, c0 = c0, c1 = c1 })
		end
	end
	return if #out >= 8 then out else nil
end

local function standIn(char: Model): Rig
	local folder = Instance.new("Folder")
	folder.Name = "StandIn"
	local joints: { [string]: Joint } = {}
	for name, s in STAND do
		local motor = Instance.new("Motor6D")
		motor.Name = "Stand" .. name
		motor.C0, motor.C1 = CFrame.new(s[3]), CFrame.new(s[4])
		motor.Parent = folder
		joints[name] = { instance = motor, c0 = motor.C0, c1 = motor.C1 }
	end
	folder.Parent = char
	return { joints = joints, keys = {}, sides = {} }
end

-- the stand-ins of a body, nothing when it is an ordinary one
function Body6.rig(char: Model): Rig?
	local kind = char:GetAttribute("Body6")
	if type(kind) ~= "string" then
		return nil
	end
	local found = bodies[char]
	if found then
		return found.rig
	end
	local real = realOf(char)
	if not real then
		return nil
	end
	local body: Body = {
		char = char,
		kind = kind,
		rig = standIn(char),
		real = real,
		turn = 0,
		rolled = -math.huge,
		ground = false,
		walked = false,
		at = 0,
		idle = 0,
		run = 0,
		acts = 0,
		carry = {},
		layers = {},
		key = "",
		age = 0,
		blend = 0,
		stale = false,
		stow = 0,
		away = false,
		calm = 0,
	}
	bodies[char] = body
	-- new clothes may bring new joints
	char.DescendantAdded:Connect(function(d)
		if
			(d:IsA("Motor6D") or d:IsA("AnimationConstraint"))
			and not d:IsDescendantOf(body.rig.joints.Root.instance.Parent)
		then
			body.stale = true
		end
	end)
	char.AncestryChanged:Connect(function()
		if not char:IsDescendantOf(workspace) then
			bodies[char] = nil
		end
	end)
	return body.rig
end

local function bodyOf(rig: any): Body?
	local folder = rig.joints.Root.instance.Parent
	local char = folder and folder.Parent
	return if char then bodies[char] else nil
end

function Body6.is(rig: any): boolean
	return bodyOf(rig) ~= nil
end

-- a move of a kit is at this second of its clip. own: 0 leaves the legs to under
-- the spin of a jump attack: the whole body goes round the middle of its torso, arms, legs and weapon with it
local function spun(pose: Pose, kit: string?, name: string?, clip: string, t: number)
	-- a clip with a mark "spin" is drawn turning, the code does not turn it a second time
	if Clips6[clip].marks.spin then
		return
	end
	local pitch, yaw = AirAttack.spin(kit, name, t, Clips6[clip].marks.hit1)
	if pitch ~= 0 or yaw ~= 0 then
		local torso = pose.cf.Torso
		pose.cf.Torso = CFrame.new(torso.Position) * CFrame.Angles(pitch, yaw, 0) * torso.Rotation
	end
end

function Body6.cast(rig: any, race: string?, name: string?, t: number, own: number, under: Turns?)
	local body = bodyOf(rig)
	local clip = clipOf(race, name)
	if body and clip then
		body.cast = { name = clip, time = t, own = own, under = under, kit = race, move = name }
	end
end

-- a stiff body rolls the way it looks, so to the side it turns there first. Backwards it goes as the old clip does
local SIDE: { [string]: number } = { roll_f = 0, roll_l = math.pi / 2, roll_r = -math.pi / 2 }
function Body6.roll(rig: any, clip: string, t: number)
	local body = bodyOf(rig)
	local turn = SIDE[clip]
	if body and turn then
		body.roll, body.turn = t, turn
	end
end

-- a movement clip (jump_l, land, mantle, swim ...) drawn for six blocks: Clips6 has it as move_<name>. False when there
-- is none and the old one has to do. It carries no weapon, that stays in the fist or on the back
function Body6.play(rig: any, name: string, t: number): boolean
	local body = bodyOf(rig)
	local full = "move_" .. name
	if not body or not Clips6[full] then
		return false
	end
	body.play = { name = full, time = t }
	return true
end

-- after play: a fist of that clip (RA or LA) belongs this far from where it is drawn, in the space of the root
function Body6.shift(rig: any, limb: string, by: Vector3)
	local body = bodyOf(rig)
	local play = body and body.play
	if play then
		local all = play.by or {}
		all[limb] = by
		play.by = all
	end
end

-- a pose from somewhere else, a body that falls by itself: shown as it is this frame
function Body6.give(rig: any, pose: Pose)
	local body = bodyOf(rig)
	if body then
		body.given = pose
	end
end

-- the clip of a move for this body, nothing when it is an ordinary one or the move is not drawn for six blocks
function Body6.clip(char: Model, race: string?, name: string): string?
	return if char:GetAttribute("Body6") ~= nil then clipOf(race, name) else nil
end

-- the clip as it is written in Data/Clips6*, for whoever counts in plain numbers (Rules/FinisherShot)
function Body6.raw(name: string): any
	return Clips6[name]
end

-- half of a finisher: comes in and goes out like a move, but nothing leans, looks or steps on top of it, for the other
-- body only fits to this one. key: the same for as long as it is the same finisher
function Body6.pair(rig: any, key: string, pose: Pose)
	local body = bodyOf(rig)
	if body then
		body.pair = { key = key, pose = pose }
	end
end

-- a weapon in the space of the root
function Body6.weapon(pose: Pose, which: string): CFrame?
	return weapon(pose, which)
end

-- puts the weapon in a fist (the right one, if not told) somewhere else, seen from the root: the arm follows as far as
-- it reaches
function Body6.wield(pose: Pose, goal: CFrame, left: boolean?)
	local cf = pose.cf
	local limb, held = if left then "LA" else "RA", if left then "LW" else "RW"
	local block, fist = arm(if left then -1 else 1, cf.Torso:ToObjectSpace(goal))
	block = nearest(cf[limb], block)
	cf[limb], cf[held] = block, block:ToObjectSpace(fist)
end

-- what is on the screen now, without the layers
function Body6.now(rig: any): Pose?
	local body = bodyOf(rig)
	return body and body.shown
end

-- what Locomotion does with this body, and that nobody drew anything over it
function Body6.loco(rig: any, loco: Loco)
	local body = bodyOf(rig)
	if body then
		body.loco = loco
	end
end
function Body6.ground(rig: any)
	local body = bodyOf(rig)
	if body then
		body.ground = true
	end
end

-- where the blade is held in the space of the root, for its ribbon
function Body6.blade(rig: any, turns: Turns, race: string?, name: string?, t: number, left: boolean): CFrame?
	if not bodyOf(rig) then
		return nil
	end
	local clip = clipOf(race, name)
	local pose = if clip then Body6.sample(clip, t) else Body6.convert(turns)
	if clip then
		spun(pose, race, name, clip, t)
	end
	return weapon(pose, if left then "LW" else "RW")
end

local function smooth(x: number): number
	return x * x * (3 - 2 * x)
end

local function turnsOf(body: Body): Turns
	local out: Turns = {}
	for name, joint in body.rig.joints do
		out[name] = joint.instance.Transform
	end
	return out
end

-- The old steps keep the blade pointing one way, so the wrist works against the arm in every step and the weapon looks
-- nailed to the air. Here the arms swing against the legs, the weapon lies still in the fist and goes along, and its
-- weight comes after the arm on a spring
local SWING, SPRINT, HEAVY = 0.45, 0.85, 0.5
-- the weapon drops when a foot lands and comes up between the steps
local BOUNCE = 0.5
local SETTLE, SPRING, DAMP, MOST = 1.8, 17, 0.35, 0.6
local function swinging(body: Body, pose: Pose, loco: Loco, share: number, aside: number)
	if share <= 0 then
		table.clear(body.carry)
		return
	end
	local cf = pose.cf
	local both = pose.grip > 0.5
	-- above 0 while the left leg is in front, as the hips see it: to the side they point elsewhere than the chest
	local front = Vector3.new(math.sin(aside), 0, math.cos(aside))
	local step = math.clamp((cf.LL.YVector - cf.RL.YVector):Dot(front), -1.4, 1.4)
	local wide = math.abs(step)
	local swing = SWING + (SPRINT - SWING) * loco.pace
	local dt = math.min(loco.dt, 1 / 30)
	for side, name in { R = "RW", L = "LW" } do
		local sign = if side == "R" then 1 else -1
		local limb = side .. "A"
		local shoulder = CFrame.new(1.5 * sign, SHOULDER, 0)
		local angle = swing * step * sign * share * (if both then HEAVY else 1)
		local before = cf[limb]
		local block = shoulder * CFrame.Angles(angle, 0, 0) * shoulder:Inverse() * before
		local rel = cf[name]
		cf[limb] = block
		if rel and pose.hold[name] == side then
			-- against the way of the arm and not its roll, which jumps by quarters
			local lies = carried(-before.YVector):Inverse() * (before * rel).Rotation
			local pitch = math.atan2(block.YVector.Z, block.YVector.Y)
			local carry = body.carry[name]
			if not carry then
				carry = { lies = lies, at = pitch, speed = 0 }
				body.carry[name] = carry
			end
			-- while he sets off or changes pace the grip still moves into place
			local settled = share >= 0.99 * loco.loose and (loco.pace <= 0 or loco.pace >= 1)
			carry.lies = if settled then carry.lies:Lerp(lies, 1 - math.exp(-dt * SETTLE)) else lies
			local goal = pitch - BOUNCE * (wide - 0.45) * share
			-- an arm that goes over the top starts a new round
			if math.abs(goal - carry.at) > 2 then
				carry.at, carry.speed = goal, 0
			end
			carry.speed += (SPRING * SPRING * (goal - carry.at) - 2 * DAMP * SPRING * carry.speed) * dt
			carry.at += carry.speed * dt
			local behind = math.clamp(carry.at - pitch, -MOST, MOST) * share
			local blade = CFrame.Angles(behind, 0, 0) * carried(-block.YVector) * lies:Lerp(carry.lies, share)
			cf[name] = block.Rotation:Inverse() * blade + rel.Position
		end
	end
end

-- where he really goes, as seen by the body, and where his hips point for it. On a spring, so that turning round on the
-- spot swings the hips through the front instead of flipping them
type Way = { way: Vector3, hips: number, speed: number, back: boolean }
local HIPS = 15
local function heading(body: Body, loco: Loco): Way
	local it = body.layers.steer :: any
	local root = body.char:FindFirstChild("HumanoidRootPart")
	local way = loco.way
	if root and root:IsA("BasePart") then
		-- along a wall or pushed by something he goes another way than he wants to
		local flat = root.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity) * Vector3.new(1, 0, 1)
		if flat.Magnitude > 4 then
			way = flat.Unit
		elseif it then
			way = it.way
		end
	end
	if not it or loco.still >= 1 then
		local hips, back = Lean.hips(way.X, way.Z, false)
		it = { way = way, hips = hips, speed = 0, back = back }
		body.layers.steer = it
	end
	it.way = it.way:Lerp(way, 1 - math.exp(-loco.dt * 14))
	local goal = it.hips
	-- halfway through turning round he goes nowhere for a moment
	if it.way.Magnitude > 0.2 then
		goal, it.back = Lean.hips(it.way.X, it.way.Z, it.back)
	end
	it.hips, it.speed = Lean.spring(it.hips, it.speed, goal, HIPS, 1, loco.dt)
	return it
end

-- walks and the sprint are drawn straight ahead: here the feet go the way he is going, the hips point there, the chest
-- goes along by its share, the bend of the back leans that way and the head still looks where it did
local CHEST = 0.6
local function steer(pose: Pose, to: Way)
	local way, hips = to.way, to.hips
	if way.Z < -0.999 and math.abs(hips) < 0.01 then
		return
	end
	local cf = pose.cf
	local before = cf.Torso
	local back = math.clamp(way.Z, 0, 1)
	local across = CFrame.Angles(0, hips, 0).XVector
	-- a point drawn for straight ahead: what is in front of him goes along the way, what is beside him along the hips
	local function placed(at: Vector3): Vector3
		return across * at.X - way * at.Z + Vector3.yAxis * at.Y
	end
	local up = before.UpVector
	local bent = across * up.X + way * Lean.bend(-up.Z, way.Z)
	up = Vector3.new(bent.X, math.sqrt(math.max(0.2, 1 - bent.X ^ 2 - bent.Z ^ 2)), bent.Z).Unit
	local twisted = carried(-before.UpVector):Inverse() * before.Rotation
	local torso = carried(-up) * CFrame.Angles(0, hips * CHEST, 0) * twisted
		+ placed(before * Vector3.new(0, HIP, 0))
		- up * HIP
	local head = cf.Head
	cf.Head = CFrame.new(head * Vector3.new(0, -0.5, 0))
		* (torso.Rotation:Inverse() * before.Rotation * head.Rotation)
		* CFrame.new(0, 0.5, 0)
	for name, side in { RL = 1, LL = -1 } do
		local old = cf[name]
		local sole = placed(before * old * Vector3.new(0, -1, 0))
		-- backwards the heels do not kick up as high
		sole = Vector3.new(sole.X, FLOOR + (sole.Y - FLOOR) * (1 - 0.45 * back), sole.Z)
		local turned = carried(-old.YVector):Inverse() * old.Rotation
		local block = leg(torso, side, CFrame.new(sole), 1)
		cf[name] = block * CFrame.Angles(0, hips * (1 - CHEST), 0) * turned
	end
	for name, held in pose.hold do
		if held == "N" and cf[name] then
			cf[name] = torso * before:Inverse() * cf[name]
		end
	end
	cf.Torso = torso
end

-- standing, walking and sprinting have clips; a walk without one is worked out from the old steps
local function moving(body: Body, loco: Loco): Pose
	local owner: Instance = Players:GetPlayerFromCharacter(body.char) or body.char
	local own = OWN[(owner:GetAttribute("WeaponType") :: string?) or ""]
	local pose: Pose? = nil
	local pace = loco.pace
	local to = heading(body, loco)
	-- the old steps turn their hips by themselves
	local aside = to.hips * (1 - CHEST)
	local strolls = own and own.walk
	body.run += loco.speed * loco.dt / (if strolls then WALKED + (STRIDE - WALKED) * smooth(pace) else STRIDE)
	-- out of a roll he runs on as before, while the old steps still come up to speed
	local running = loco.speed > RUNS and os.clock() - body.rolled < 0.4
	if running then
		pace = 1
	end
	local still = if running then 0 else loco.still
	if still < 1 and (pace < 1 or not own) then
		if strolls then
			pose = Body6.sample(strolls, body.run % 1 * Body6.length(strolls))
		else
			pose = Body6.convert(turnsOf(body))
		end
	end
	local fast = if pace > 0 and still < 1 then Body6.sample(RUN, body.run % 1 * Body6.length(RUN)) else nil
	if fast and not strolls then
		steer(fast, to)
	end
	if not own then
		local old = pose or Body6.convert(turnsOf(body))
		swinging(body, old, loco, (1 - still) * loco.loose * (1 - pace), aside)
		return if fast then blend(old, fast, smooth(pace * (1 - still))) else old
	end
	if fast then
		pose = if pose then blend(pose, fast, smooth(pace)) else fast
	end
	if pose and strolls then
		steer(pose, to)
	end
	if pose and not strolls then
		swinging(body, pose, loco, (1 - still) * loco.loose * (1 - pace), aside)
	end
	if still <= 0 then
		body.idle, body.act, body.acts = 0, nil, 0
		return pose :: Pose
	end
	body.idle += loco.dt
	local act = body.act
	local rest: Pose
	if act then
		rest = Body6.sample(act, body.idle)
		if body.idle >= Body6.length(act) then
			body.act, body.idle = nil, 0
		end
	else
		rest = Body6.sample(own.idle, body.idle)
		-- an act begins where the idle is at its start, so nothing jumps
		local length = Body6.length(own.idle)
		local round = body.idle % length
		if own.acts and still >= 1 and body.idle > (if body.acts == 0 then QUIET else BETWEEN) and round < 0.1 then
			body.act = own.acts[body.acts % #own.acts + 1]
			body.acts += 1
			body.idle = 0
		end
	end
	return if pose then blend(pose, rest, smooth(still)) else rest
end

-- settle: out of a swing into a walk, a heavy weapon is brought back and does not jump
-- pair: into a finisher. Into a swing see Rules/Clip.entry
local BLEND: { [string]: number } =
	{ cast = Clip.ENTRY, pair = 0.13, roll = 0.05, play = 0.07, ground = 0.12, settle = 0.24, other = 0.08 }

-- the block body rolls an arm to the nearest quarter from nothing each frame, which now and then shows as a snap of a
-- quarter turn. The quarter closest to the last frame looks the same, the weapon stays where it is
local function unrolled(pose: Pose, last: Pose)
	for limb, side in { RA = "R", LA = "L" } do
		local before, now = last.cf[limb], pose.cf[limb]
		if before and now then
			local x, z = before.XVector, before.ZVector
			local quarter = Clip.quarter(x:Dot(now.XVector), x:Dot(now.ZVector), z:Dot(now.XVector), z:Dot(now.ZVector))
			if quarter ~= 0 then
				local turn = QUARTERS[quarter + 1]
				pose.cf[limb] = now * turn
				for _, name in { "RW", "LW" } do
					if pose.hold[name] == side and pose.cf[name] then
						pose.cf[name] = turn:Inverse() * pose.cf[name]
					end
				end
			end
		end
	end
end

-- how far a blow still goes on into the next one, radians
local DRIFT_HIPS, DRIFT_ARM = math.rad(8), math.rad(10)
local function way(from: Vector3, to: Vector3, most: number): CFrame
	local axis = from:Cross(to)
	local angle = math.atan2(axis.Magnitude, from:Dot(to))
	return if axis.Magnitude > 1e-4 then CFrame.fromAxisAngle(axis.Unit, math.min(angle, most)) else CFrame.identity
end

-- the way the blow of the clip on screen went, nothing when it was cut short before it landed or the next one is drawn
-- to carry it on by itself (mark "carried")
local function blowOf(before: string, at: number, clip: string)
	if Clips6[clip].marks.carried then
		return nil
	end
	local hit: number? = nil
	for name, t in Clips6[before].marks do
		if string.match(name, "^hit%d+$") and t <= at + 3 / 60 and t > (hit or -1) then
			hit = t
		end
	end
	if not hit then
		return nil
	end
	local a, b = Body6.sample(before, hit - 3 / 60), Body6.sample(before, hit + 1 / 60)
	local turn = b.cf.Torso.Rotation * a.cf.Torso.Rotation:Inverse()
	local axis, angle = turn:ToAxisAngle()
	local arms = {}
	for _, limb in { "RA", "LA" } do
		arms[limb] = way(-a.cf[limb].YVector, -b.cf[limb].YVector, DRIFT_ARM)
	end
	return { clip = clip, hips = CFrame.fromAxisAngle(axis, math.min(angle, DRIFT_HIPS)), arms = arms }
end

local function put(body: Body, pose: Pose)
	local torso = pose.cf.Torso
	local at: { [string]: CFrame } = { HumanoidRootPart = CFrame.identity }
	at.RightGrip = weapon(pose, "RW") or torso
	at.LeftGrip = weapon(pose, "LW") or torso * pose.cf.LA * CFrame.new(0, -0.8, 0)
	at.Torso, at.Head = torso, torso * pose.cf.Head
	at["Right Arm"], at["Left Arm"] = torso * pose.cf.RA, torso * pose.cf.LA
	at["Right Leg"], at["Left Leg"] = torso * pose.cf.RL, torso * pose.cf.LL
	for _, joint in body.real do
		local a, b = at[joint.from], at[joint.to]
		if a and b then
			joint.instance.Transform = joint.c0:Inverse() * a:Inverse() * b * joint.c1
		end
	end
end

-- on the shoulder and dragged behind point nearly opposite ways, where the short way round can change sides from one frame
-- to the next. On his feet the weapon turns no faster than this, in radians a second
local TURN = 14
local function steady(pose: Pose, last: Pose, dt: number)
	for name, held in pose.hold do
		local limb = ARM_OF[held]
		if limb and last.hold[name] == held then
			local before, now = weapon(last, name), weapon(pose, name)
			if before and now then
				local _, angle = (before.Rotation:Inverse() * now.Rotation):ToAxisAngle()
				local most = TURN * dt
				if math.abs(angle) > most then
					local blade = aimed(before, now, most / math.abs(angle))
					pose.cf[name] = (pose.cf.Torso * pose.cf[limb]).Rotation:Inverse() * blade + pose.cf[name].Position
				end
			end
		end
	end
end

-- where a weapon hangs while he runs: the place of the fist on it, the way it points and the way its edge looks, all as
-- seen by the torso. take: how far up the handle the hand grabs it there. Claws are worn, they stay where they are
local function slung(at: Vector3, points: Vector3, edge: Vector3): CFrame
	local z = -points.Unit
	local x = edge:Cross(z).Unit
	return CFrame.fromMatrix(at, x, z:Cross(x), z)
end
type Slot = { at: CFrame, take: number }
local BACK_PLANE = Vector3.new(0.8, 0.6, 0)
local SLOTS: { [string]: { [string]: Slot } } = {
	greatsword = {
		RW = { at = slung(Vector3.new(0.95, 1.25, 0.8), Vector3.new(-0.68, -0.72, 0.08), BACK_PLANE), take = 0 },
	},
	blade = { RW = { at = slung(Vector3.new(0.9, 1.1, 0.72), Vector3.new(-0.62, -0.78, 0.05), BACK_PLANE), take = 0 } },
	rapier = { RW = { at = slung(Vector3.new(0.9, 1.1, 0.85), Vector3.new(-0.62, -0.78, 0.05), BACK_PLANE), take = 0 } },
	-- the head hangs low: up at the shoulder it would hide his own
	hammer = {
		RW = {
			at = slung(Vector3.new(1.2, 2.2, 1.45), Vector3.new(-0.72, -0.69, 0.05), Vector3.new(0.69, -0.72, 0)),
			take = 0,
		},
	},
	scythe = {
		RW = {
			at = slung(Vector3.new(-0.55, -1.0, 0.8), Vector3.new(0.45, 0.89, 0.02), Vector3.new(0.89, -0.45, 0)),
			take = 2.2,
		},
	},
	light_greatsword = {
		RW = { at = slung(Vector3.new(0.9, 1.15, 0.78), Vector3.new(-0.65, -0.75, 0.06), BACK_PLANE), take = 0 },
	},
	umbrella = {
		RW = {
			at = slung(Vector3.new(-0.45, -0.7, 0.8), Vector3.new(0.5, 0.86, 0.03), Vector3.new(0.86, -0.5, 0)),
			take = 1.6,
		},
	},
	spear = {
		RW = {
			at = slung(Vector3.new(-0.45, -0.7, 0.86), Vector3.new(0.45, 0.89, 0.03), Vector3.new(0.89, -0.45, 0)),
			take = 2.0,
		},
	},
	sword_shield = {
		RW = { at = slung(Vector3.new(0.9, 1.15, 0.68), Vector3.new(-0.62, -0.78, 0), BACK_PLANE), take = 0 },
		LW = { at = CFrame.fromMatrix(Vector3.new(-0.1, 0, 0.62), Vector3.new(0, 0, -1), Vector3.yAxis), take = 0 },
	},
	fan = {
		RW = {
			at = slung(Vector3.new(0.75, 0.95, 1.0), Vector3.new(-0.55, -0.83, 0.05), Vector3.new(-0.83, 0.55, 0)),
			take = 0,
		},
	},
	-- crossed over the back, one hilt over each shoulder
	dual_blades = {
		RW = { at = slung(Vector3.new(0.9, 1.15, 0.72), Vector3.new(-0.62, -0.78, 0.05), BACK_PLANE), take = 0 },
		LW = {
			at = slung(Vector3.new(-0.9, 1.15, 0.9), Vector3.new(0.62, -0.78, 0.05), Vector3.new(-0.8, -0.6, 0)),
			take = 0,
		},
	},
}
-- what is worn in a scabbard hangs where Data/WeaponTypes says
for kind, info in WeaponTypes do
	local sheath = info.sheath
	if sheath then
		SLOTS[kind] = {
			RW = {
				at = slung(
					Vector3.new(unpack(sheath.at)),
					Vector3.new(unpack(sheath.points)),
					Vector3.new(unpack(sheath.edge))
				),
				take = 0,
			},
		}
	end
end
-- seconds for putting it away, for taking it out again, and for taking it out with a blow
local AWAY, OUT, QUICK = 0.34, 0.3, 0.09
-- he may stop for a moment without reaching for it
local REST = 0.3
-- the hand has the weapon up to here, after that it is free
local LET_GO = 0.62

-- both hands are busy or in the way: the weapon goes to his back for these
local HANDS =
	{ "mantle", "hang", "vault", "wall", "push_off", "swim", "tread", "climb", "glide", "crawl", "hop", "sit" }
local function empties(clip: string): boolean
	for _, name in HANDS do
		if string.find(clip, name, 1, true) then
			return true
		end
	end
	return false
end

-- these clips go over into the sprint: which part of its cycle they begin and end at, or would, so that the feet are in step
local INTO: { [string]: { number } } = {
	move_land_run = { 0, 0.5 },
	move_dash = { -0.59, 0.5 },
	move_sprint_start = { -0.43, 0 },
	move_turn_180 = { -0.21, 0.5 },
}

-- a weapon for two hands is not let go for these
local FIRM = { "jump", "rise", "fall", "land", "crouch", "low", "sprint_st", "turn_180", "double_jump" }
local function firm(clip: string): boolean
	for _, name in FIRM do
		if string.find(clip, name, 1, true) then
			return true
		end
	end
	return false
end

-- claws are worn on the hand and always point where the arm does
local WORN: { [string]: boolean } = { claws = true }
-- few movement clips say where the weapon points: else it lies in the fist as it does when he stands
local function armed(body: Body, pose: Pose, held: string?, dt: number)
	local own = OWN[held or ""]
	local rest = if own then Body6.sample(own.idle, 0) else Body6.convert(turnsOf(body))
	local clip = if body.play then body.play.name else ""
	if rest.grip > 0.5 and body.stow < 0.5 and not body.away and firm(clip) then
		-- both hands stay on it: only its weight drags it down on the way up and lifts it on the way down
		local state = body.layers.Hold or { at = 0 }
		body.layers.Hold = state
		local root = body.char:FindFirstChild("HumanoidRootPart")
		local up = if root and root:IsA("BasePart") then root.AssemblyLinearVelocity.Y else 0
		state.at += (math.clamp(-up / 110, -0.28, 0.34) - state.at) * (1 - math.exp(-dt * 12))
		local pivot = CFrame.new(0, SHOULDER, 0)
		local swing = pivot * CFrame.Angles(state.at, 0, 0) * pivot:Inverse()
		pose.cf.RA, pose.cf.LA = swing * rest.cf.RA, swing * rest.cf.LA
		pose.cf.RW, pose.hold.RW = rest.cf.RW, rest.hold.RW
		pose.grip, pose.gripAt = rest.grip, rest.gripAt
		return
	end
	for name, limb in { RW = "RA", LW = "LA" } do
		if rest.cf[name] and (not pose.cf[name] or WORN[held or ""]) then
			local side = if name == "RW" then "R" else "L"
			if rest.hold[name] == side then
				-- as seen by the body, tilted along with the arm
				local swing = carried(-pose.cf[limb].YVector) * carried(-rest.cf[limb].YVector):Inverse()
				local blade = swing * (rest.cf[limb] * rest.cf[name]).Rotation
				pose.cf[name] = pose.cf[limb].Rotation:Inverse() * blade + rest.cf[name].Position
			else
				pose.cf[name] = rest.cf[name]
			end
			pose.hold[name] = rest.hold[name]
		end
	end
end

local function stowing(body: Body, kind: string, loco: Loco?, held: string?, dt: number)
	local slot = SLOTS[held or ""]
	local speed, char = OUT, body.char
	if not slot then
		body.away = false
	elseif kind == "cast" or (kind ~= "roll" and (char:GetAttribute("Attacking") or char:GetAttribute("Blocking"))) then
		-- not every blow is a clip of this body: those of a jump and the held one come from the old one
		body.away, body.calm, speed = false, REST, QUICK
	elseif kind == "play" and body.play and empties(body.play.name) then
		body.away, body.calm = true, 0
	elseif kind == "ground" and loco then
		if loco.pace > 0.5 and loco.still < 0.5 then
			body.away, body.calm = true, 0
		else
			body.calm += dt
			body.away = body.away and body.calm < REST
		end
	end
	body.stow = if body.away then math.min(1, body.stow + dt / AWAY) else math.max(0, body.stow - dt / speed)
end

-- the pose with the weapon on its way over the shoulder, or on the back
local function stowed(pose: Pose, body: Body, held: string?, ground: boolean): Pose
	local slots = SLOTS[held or ""]
	if body.stow <= 0 or not slots then
		return pose
	end
	local out: Pose =
		{ cf = table.clone(pose.cf), hold = table.clone(pose.hold), grip = pose.grip, gripAt = pose.gripAt }
	local torso = pose.cf.Torso
	local gone = smooth(math.clamp(body.stow / LET_GO, 0, 1))
	local free = smooth(math.clamp((body.stow - LET_GO) / (1 - LET_GO), 0, 1))
	local pumping = if ground then Body6.sample(RUN, body.run % 1 * Body6.length(RUN)).cf else pose.cf
	-- a hand that only helped has nothing left to hold
	for limb, name in { RA = "RW", LA = "LW" } do
		if not slots[name] then
			out.cf[limb] = pose.cf[limb]:Lerp((nearest(pose.cf[limb], pumping[limb])), gone)
		end
	end
	for name, slot in slots do
		local from = weapon(pose, name)
		if from then
			local limb, side = if name == "RW" then "RA" else "LA", if name == "RW" then 1 else -1
			local start = torso:ToObjectSpace(from)
			-- out to the side and over the shoulder, not through the chest
			local info = WeaponTypes[held or ""]
			-- a scabbard at the hip is not reached over the shoulder
			local hip = info ~= nil and info.sheath ~= nil
			local over = math.sin(math.pi * gone) * Vector3.new(0.75 * side, if hip then 0 else 0.8, 0)
			local now = aimed(start, slot.at, gone) + start.Position:Lerp(slot.at.Position, gone) + over
			local block = arm(side, now * CFrame.new(0, 0, -slot.take * gone))
			block = nearest(pose.cf[limb], block)
			local rest = pumping[limb]
			out.cf[limb] = block:Lerp((nearest(block, rest)), free)
			out.cf[name], out.hold[name] = torso * now, "N"
		end
	end
	return out
end

-- ------------------------------------------------------------ layers
-- turns the torso and leaves the feet where they stand (feet 1) or takes them along (0). Something on the back goes with it
function Body6.turn(pose: Pose, torso: CFrame, feet: number)
	local cf = pose.cf
	local before = cf.Torso
	for name, side in { RL = 1, LL = -1 } do
		if feet > 0 then
			local sole = before * cf[name] * CFrame.new(0, -1, 0)
			local flat = CFrame.new(sole.Position) * CFrame.Angles(0, select(2, sole:ToEulerAnglesYXZ()), 0)
			cf[name] = cf[name]:Lerp(leg(torso, side, flat, 1), feet)
		end
	end
	for name, held in pose.hold do
		if held == "N" and cf[name] then
			cf[name] = torso * before:Inverse() * cf[name]
		end
	end
	cf.Torso = torso
end
-- the leg whose sole is there, all in the space of the root. air: 1 for a foot that need not lie flat
function Body6.leg(torso: CFrame, side: number, sole: CFrame, air: number): CFrame
	return leg(torso, side, sole, air)
end
-- the arm whose fist is there, in the space of the root
function Body6.arm(torso: CFrame, side: number, fist: CFrame): CFrame
	return (arm(side, torso:ToObjectSpace(fist)))
end

type Apply = (at: Layer, pose: Pose) -> ()
local layers: { { name: string, apply: Apply } } = {}
-- in this order: the lean of the body, then the feet on the ground, then the head
local ORDER = { BodyLean = 1, BodyFeet = 2, BodyLook = 3, BodyLow = 4 }
function Body6.layer(name: string, apply: Apply)
	table.insert(layers, { name = name, apply = apply })
	table.sort(layers, function(a, b)
		return (ORDER[a.name] or 9) < (ORDER[b.name] or 9)
	end)
end

local function drifting(body: Body, pose: Pose, t: number)
	local drift = body.drift
	local w = Clip.drift(t)
	if not drift or w <= 0 then
		return
	end
	local torso = pose.cf.Torso
	local hips = CFrame.new():Lerp(drift.hips, w)
	Body6.turn(pose, CFrame.new(torso.Position) * hips * torso.Rotation, w)
	for name, limb in { RW = "RA", LW = "LA" } do
		if pose.hold[name] == (if name == "RW" then "R" else "L") then
			local shoulder = CFrame.new(if limb == "RA" then 1.5 else -1.5, SHOULDER, 0)
			local turn = CFrame.new():Lerp(drift.arms[limb], w)
			pose.cf[limb] = shoulder * turn * shoulder:Inverse() * pose.cf[limb]
		end
	end
end

-- umbrella and fan are two models in the hand, one open and one shut: the meshes called ..._open and ..._closed, or
-- parts with the attribute Form. Without them nothing happens
local RESTS: { [string]: string } = { umbrella = "closed", fan = "open" }
local forms: { [string]: string } = {}
local function formOf(part: BasePart): string?
	local said = part:GetAttribute("Form")
	if type(said) == "string" then
		return said
	end
	if not part:IsA("MeshPart") then
		return nil
	end
	local found = forms[part.MeshId]
	if not found then
		local meshes = game:GetService("ReplicatedStorage"):FindFirstChild("Meshes")
		for _, folder in if meshes then meshes:GetChildren() else {} do
			for _, mesh in folder:GetChildren() do
				if mesh:IsA("MeshPart") then
					local open = string.find(mesh.Name, "_open") ~= nil
					local shut = string.find(mesh.Name, "_closed") ~= nil or string.find(mesh.Name, "_shut") ~= nil
					if open or shut then
						forms[mesh.MeshId] = if open then "open" else "closed"
					end
				end
			end
		end
		found = forms[part.MeshId]
	end
	return found
end
local function shaped(char: Model, form: string)
	for _, part in char:GetChildren() do
		if part.Name == "Weapon" and part:IsA("BasePart") then
			local its = formOf(part)
			if its then
				part.Transparency = if its == form then 0 else 1
			end
		end
	end
end

local function layered(body: Body, pose: Pose, kind: string, clip: string?, loco: Loco?, dt: number): Pose
	local root = body.char:FindFirstChild("HumanoidRootPart")
	if #layers == 0 or not (root and root:IsA("BasePart")) then
		return pose
	end
	local out: Pose =
		{ cf = table.clone(pose.cf), hold = table.clone(pose.hold), grip = pose.grip, gripAt = pose.gripAt }
	for _, one in layers do
		local state = body.layers[one.name]
		if not state then
			state = {}
			body.layers[one.name] = state
		end
		one.apply({
			char = body.char,
			root = root,
			hum = body.char:FindFirstChildOfClass("Humanoid"),
			mine = body.char == (Players.LocalPlayer and Players.LocalPlayer.Character),
			kind = kind,
			clip = clip,
			still = if loco then loco.still else 0,
			pace = if loco then loco.pace else 0,
			speed = if loco then loco.speed else 0,
			low = ((body.layers.BodyLow or {}) :: any).drop or 0,
			dt = dt,
			state = state,
		}, out)
	end
	return out
end

-- after everybody has written the stand-ins. drawn: somebody with more say than the attack and the ground poses the body
function Body6.finish(rig: any, dt: number, drawn: boolean, rolls: boolean)
	local body = bodyOf(rig)
	if not body then
		return
	end
	if body.stale then
		body.real = realOf(body.char) or body.real
		body.stale = false
	end
	local given = body.given
	if given then
		put(body, given)
		body.shown, body.key, body.from = given, "given", nil
		body.cast, body.roll, body.ground, body.loco, body.play, body.given = nil, nil, false, nil, nil, nil
		body.pair = nil
		return
	end
	local owner: Instance = Players:GetPlayerFromCharacter(body.char) or body.char
	local held = owner:GetAttribute("WeaponType") :: string?
	local cast, loco, play, pair = body.cast, body.loco, body.play, body.pair
	local pose: Pose
	local key, kind = "other", "other"
	if pair then
		pose = pair.pose
		key, kind = pair.key, "cast"
	elseif rolls and body.roll and Body6.has("roll") then
		pose = Body6.sample("roll", body.roll)
		pose.cf.Torso = CFrame.Angles(0, body.turn, 0) * pose.cf.Torso
		key, kind = "roll", "roll"
		body.rolled = os.clock()
	elseif not drawn and cast then
		pose = Body6.sample(cast.name, cast.time)
		if cast.own < 1 and cast.under then
			legsOf(pose, Body6.convert(cast.under), 1 - cast.own)
		end
		spun(pose, cast.kit, cast.move, cast.name, cast.time)
		key, kind = cast.name, "cast"
	elseif play and (drawn or not cast) then
		pose = Body6.sample(play.name, play.time)
		if loco and play.name == "move_crouch_walk" then
			steer(pose, heading(body, loco))
		end
		for limb, by in play.by or {} do
			local before = pose.cf[limb]
			local fist = pose.cf.Torso * before * CFrame.new(0, SHOULDER - REACH, 0) + by
			pose.cf[limb] = nearest(before, Body6.arm(pose.cf.Torso, if limb == "RA" then 1 else -1, fist))
		end
		armed(body, pose, held, dt)
		local into = INTO[play.name]
		if into then
			body.run = into[1] + (into[2] - into[1]) * play.time / Body6.length(play.name)
		end
		key, kind = play.name, "play"
	elseif not drawn and loco and body.ground then
		pose = moving(body, loco)
		key, kind = "ground", "ground"
	else
		pose = Body6.convert(turnsOf(body))
	end
	if key ~= body.key then
		body.drift = if kind == "cast"
				and body.lastKind == "cast"
				and not pair
				and Clips6[body.key]
				and Clips6[key]
				-- these overshoot and settle by themselves
				and not Clips6[body.key].make
				and not Clips6[key].make
			then blowOf(body.key, body.at, key)
			else nil
		local last = if body.lastKind == "cast" then body.key else nil
		body.key, body.from, body.age = key, body.shown, 0
		table.clear(body.carry)
		body.blend = if pair and body.lastKind ~= "other"
			then BLEND.pair
			elseif kind == "cast" and Clips6[key] and Clips6[key].make then (if Clips6[key].after == last
					and last ~= nil
					and body.at <= Clips6[last].cancel + SEAM
				then 0
				else KIT_ENTRY)
			elseif kind == "cast" then Clip.entry(body.lastKind == "ground" and body.walked)
			elseif kind == "ground" and body.lastKind == "cast" then BLEND.settle
			else BLEND[kind]
		if kind ~= "ground" then
			body.idle, body.act, body.acts = 0, nil, 0
		end
	end
	body.lastKind = kind
	body.age += dt
	if kind == "ground" then
		body.walked = loco ~= nil and loco.still < 0.5
	end
	local from = body.from
	if from then
		sameSide(pose, from, held)
	end
	if from and body.age < body.blend then
		pose = blend(from, pose, smooth(body.age / body.blend))
	end
	local drawnClip = not pair and kind == "cast" and cast
	if drawnClip then
		body.at = drawnClip.time
		if body.drift and body.drift.clip == key then
			drifting(body, pose, drawnClip.time)
		end
	end
	if body.shown and not pair then
		unrolled(pose, body.shown)
	end
	if body.shown then
		sameSide(pose, body.shown, held)
	end
	local rest = RESTS[held or ""]
	if rest then
		shaped(body.char, if drawnClip then Clip.shape(Clips6[drawnClip.name].marks, drawnClip.time, rest) else rest)
	end
	if key == "ground" and body.shown and not body.act then
		steady(pose, body.shown, dt)
	end
	hold(pose)
	body.shown = pose
	stowing(body, kind, loco, held, dt)
	pose = stowed(pose, body, held, kind == "ground")
	put(body, if pair then pose else layered(body, pose, if drawnClip and Clips6[key] and Clips6[key].make then "kit" else kind, if kind == "other" then nil else key, loco, dt))
	body.pair = nil
	body.cast, body.roll, body.ground, body.loco, body.play = nil, nil, false, nil, nil
end

-- draws a pose as it is, for the lab's stage
function Body6.show(rig: any, pose: Pose)
	local body = bodyOf(rig)
	if body then
		hold(pose)
		put(body, pose)
	end
end

-- bodies of others: whoever poses them has no last word, so they get theirs here
function Body6.others(mine: Model?, dt: number)
	for char, body in bodies do
		if char ~= mine and not char:GetAttribute("Stage6") then
			Body6.finish(body.rig, dt, body.cast == nil and not body.ground, false)
		end
	end
end

return Body6
