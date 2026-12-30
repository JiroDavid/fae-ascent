--!strict
-- plays a movement clip while the root is bent so that a named part of the body meets a point in the world. It moves
-- your own root on your own machine; the server checks distance, time and target on its side (DodgeService).
--
-- the root follows its own way (a flight, or what the clip travels) and inside each window the error that is left
-- between the contact of the clip and the target is added with an ease, so it is gone when the window ends.
-- Whoever starts a warp has to sweep the way first (Probe): a warp never asks what is in it
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Traverse = require(Shared.Rules.Traverse)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))
local Rig = require(script.Parent:WaitForChild("Rig"))

local Warp = {}

-- half the space between the hands on a lip, and the middle of a palm and of a foot down to its underside
local GRIP, PALM, SOLE = 0.85, 0.15, 0.25
local UP = Vector3.yAxis

type Bend = { from: number, to: number, rise: number, cross: number, error: Vector3 }
export type Options = {
	name: string,
	root: BasePart,
	rig: Rig.Rig?,
	weapon: string?,
	-- where the hands, the feet or the root itself ("victim": both bodies of a pair share one origin) should be;
	-- the turn only counts for rotate = "match"
	targets: { [string]: CFrame },
	-- the way to face, flat
	face: Vector3,
	-- how fast time runs, the lab's slow motion
	speed: number,
	-- a flight instead of the clip's own way and length, and over the ground where to
	arc: Traverse.Arc?,
	way: Vector3?,
}
export type Run = {
	name: string,
	root: BasePart,
	move: MoveSampler.Move,
	length: number,
	-- seconds of the game to a second of the clip, a flight takes as long as it takes
	stretch: number,
	time: number,
	speed: number,
	start: Vector3,
	turn: CFrame,
	face: CFrame,
	turnTime: number,
	bends: { Bend },
	arc: Traverse.Arc?,
	way: Vector3,
	weapon: string?,
	-- where the hands hold on
	lip: CFrame?,
}

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

local function chain(rig: Rig.Rig, turns: ClipPlayer.Turns, from: CFrame, names: { string }): CFrame
	for _, name in names do
		local joint = rig.joints[name]
		from = from * joint.c0 * (turns[name] or CFrame.identity) * joint.c1:Inverse()
	end
	return from
end

local LIMBS: { [string]: { { string } } } = {
	hand = {
		{ "Root", "Waist", "RightShoulder", "RightElbow", "RightWrist" },
		{ "Root", "Waist", "LeftShoulder", "LeftElbow", "LeftWrist" },
	},
	foot = {
		{ "Root", "RightHip", "RightKnee", "RightAnkle" },
		{ "Root", "LeftHip", "LeftKnee", "LeftAnkle" },
	},
}
local USUAL: { [string]: Vector3 } = { hand = Vector3.new(0, 1.8, -0.8), foot = Vector3.new(0, -3, 0) }

-- the point of a pose that has to meet the target, seen from the root: between the palms, or under the lower foot in
-- the middle of both
function Warp.contact(rig: Rig.Rig?, turns: ClipPlayer.Turns?, what: string): Vector3
	local limbs = LIMBS[what]
	if not limbs then
		return Vector3.zero
	elseif not rig or not turns then
		return USUAL[what]
	end
	local under = CFrame.new(0, if what == "hand" then -PALM else -SOLE, 0)
	local a = (chain(rig, turns, CFrame.identity, limbs[1]) * under).Position
	local b = (chain(rig, turns, CFrame.identity, limbs[2]) * under).Position
	local middle = (a + b) / 2
	return if what == "hand" then middle else Vector3.new(middle.X, math.min(a.Y, b.Y), middle.Z)
end

local function base(run: Run, t: number): (Vector3, number)
	local arc = run.arc
	if arc then
		local along, up = Traverse.at(arc, math.min(t, arc.time))
		return run.start + run.way * along + UP * up, 0
	end
	local travel, turned = MoveSampler.travel(run.move, t / run.stretch)
	return run.start + run.face:VectorToWorldSpace(travel), turned
end

function Warp.start(options: Options): Run
	local move = MoveSampler.get(options.name, options.weapon)
	local arc = options.arc
	-- the player gets the body back where the clip says so, the rest of it is played on the way
	local length = if arc then arc.time else move.open or move.length
	local stretch = if arc then length / move.length else 1
	local face = CFrame.lookAlong(Vector3.zero, options.face)
	for _, window in move.windows do
		local target = options.targets[window.target]
		if target and window.rotate == "match" then
			face = target.Rotation
			break
		end
	end
	local run: Run = {
		name = options.name,
		root = options.root,
		move = move,
		length = length,
		stretch = stretch,
		time = 0,
		speed = options.speed,
		start = options.root.Position,
		turn = options.root.CFrame.Rotation,
		face = face,
		turnTime = math.min(0.08, length / 2),
		bends = {},
		arc = arc,
		way = options.way or options.face,
		weapon = options.weapon,
		lip = options.targets.hand,
	}
	-- the errors are worked out once: neither the targets nor the clip move
	local added = Vector3.zero
	for _, window in move.windows do
		local target = options.targets[window.target]
		if not target then
			continue
		end
		local at = window.at
		if not at then
			local rig = options.rig
			local turns = if rig then MoveSampler.turns(rig, options.name, window.to, options.weapon) else nil
			at = Warp.contact(rig, turns, window.target)
		end
		local goal = target.Position - face:VectorToWorldSpace(at :: Vector3)
		local at0 = base(run, window.to * stretch)
		local left = goal - at0 - added
		added += left
		table.insert(run.bends, {
			from = window.from * stretch,
			to = window.to * stretch,
			rise = (window.rise or window.to) * stretch,
			cross = (window.cross or window.from) * stretch,
			error = left,
		})
	end
	return run
end

-- the root t seconds in
function Warp.at(run: Run, t: number): CFrame
	local at, turned = base(run, t)
	for _, bend in run.bends do
		at += bend.error * Vector3.new(1, 0, 1) * Traverse.ease(t, bend.cross, bend.to)
		at += UP * bend.error.Y * Traverse.ease(t, bend.from, bend.rise)
	end
	return run.turn:Lerp(run.face, smooth(t / run.turnTime)) * CFrame.Angles(0, turned, 0) + at
end

-- the way the body faces when the move itself is done with turning it, and the speed the root has there
function Warp.facing(run: Run): Vector3
	local _, turned = base(run, run.time)
	return (run.face * CFrame.Angles(0, turned, 0)).LookVector
end
function Warp.leaving(run: Run): Vector3
	local step = 1 / 120
	return (Warp.at(run, run.length).Position - Warp.at(run, run.length - step).Position) / step
end

-- puts the root where it belongs now and gives it the speed that carries it to where it belongs after this step.
-- false when the move is over; the root is then at its end
function Warp.step(run: Run, dt: number): boolean
	local root = run.root
	if run.time >= run.length then
		root.CFrame = Warp.at(run, run.length)
		return false
	end
	local now = Warp.at(run, run.time)
	run.time = math.min(run.length, run.time + dt * run.speed)
	local after = Warp.at(run, run.time)
	root.CFrame = now
	-- the engine still pulls it down during the step
	root.AssemblyLinearVelocity = (after.Position - now.Position) / dt + UP * workspace.Gravity * dt / 2
	root.AssemblyAngularVelocity = Vector3.zero
	return true
end

-- turns shoulder and elbow so that the palm is on a point (seen from the root); the hand keeps its own turn
local function reach(rig: Rig.Rig, turns: ClipPlayer.Turns, side: string, goal: Vector3, weight: number)
	local shoulder, elbow, wrist =
		rig.joints[side .. "Shoulder"], rig.joints[side .. "Elbow"], rig.joints[side .. "Wrist"]
	local upper = chain(rig, turns, CFrame.identity, { "Root", "Waist" })
	local arm = chain(rig, turns, upper, { side .. "Shoulder" })
	local fore = chain(rig, turns, arm, { side .. "Elbow" })
	local hand = chain(rig, turns, fore, { side .. "Wrist" })
	local s, e, w = (upper * shoulder.c0).Position, (arm * elbow.c0).Position, (fore * wrist.c0).Position
	goal = w + (goal - (hand * CFrame.new(0, -PALM, 0)).Position) * weight
	local a, b = (e - s).Magnitude, (w - e).Magnitude
	local far = math.clamp((goal - s).Magnitude, math.abs(a - b) + 0.05, (a + b) * 0.998)
	local back, out = (s - e).Unit, (w - e).Unit
	local axis = back:Cross(out)
	axis = if axis.Magnitude > 1e-3 then axis.Unit else upper.RightVector
	local want = math.acos(math.clamp((a * a + b * b - far * far) / (2 * a * b), -1, 1))
	fore = CFrame.new(e) * CFrame.fromAxisAngle(axis, want - back:Angle(out)) * CFrame.new(-e) * fore
	w = (fore * wrist.c0).Position
	local line, aim = (w - s).Unit, (goal - s).Unit
	local swing = line:Cross(aim)
	if swing.Magnitude > 1e-4 then
		local turn = CFrame.new(s) * CFrame.fromAxisAngle(swing.Unit, line:Angle(aim)) * CFrame.new(-s)
		arm, fore = turn * arm, turn * fore
	end
	turns[side .. "Shoulder"] = (upper * shoulder.c0):Inverse() * arm * shoulder.c1
	turns[side .. "Elbow"] = (arm * elbow.c0):Inverse() * fore * elbow.c1
	local held = CFrame.new((fore * wrist.c0).Position) * hand.Rotation * CFrame.new(-wrist.c1.Position)
	turns[side .. "Wrist"] = (fore * wrist.c0):Inverse() * held * wrist.c1
end

-- where a hand is, seen from the root; -z of it is where the weapon points
function Warp.hand(rig: Rig.Rig, turns: ClipPlayer.Turns, side: string): CFrame
	return chain(rig, turns, CFrame.identity, { "Root", "Waist", side .. "Shoulder", side .. "Elbow", side .. "Wrist" })
end

-- moves a hand by some studs without turning it, as far as the arm goes
function Warp.shift(rig: Rig.Rig, turns: ClipPlayer.Turns, side: string, by: Vector3)
	reach(rig, turns, side, (Warp.hand(rig, turns, side) * CFrame.new(0, -PALM, 0)).Position + by, 1)
end

-- lays a palm flat on a wall, at and into (the way into the wall) as the root sees them
function Warp.press(rig: Rig.Rig, turns: ClipPlayer.Turns, side: string, at: Vector3, into: Vector3, weight: number)
	local wrist = rig.joints[side .. "Wrist"]
	local names = { "Root", "Waist", side .. "Shoulder", side .. "Elbow" }
	-- the fingers point up, the palm is the underside of the hand
	local flat = CFrame.fromMatrix(Vector3.zero, into:Cross(Vector3.yAxis).Unit, -into, -Vector3.yAxis)
	for _ = 1, 2 do
		-- once to get there, once more because the arm has turned the hand on the way
		local socket = chain(rig, turns, CFrame.identity, names) * wrist.c0
		local want = socket.Rotation:Inverse() * flat * wrist.c1.Rotation
		local now = turns[side .. "Wrist"] or CFrame.identity
		turns[side .. "Wrist"] = now:Lerp(want.Rotation, weight)
		reach(rig, turns, side, at, weight)
	end
end

-- holds both palms on a lip that looks into the wall; root is where the body is now
function Warp.pin(rig: Rig.Rig, turns: ClipPlayer.Turns, root: CFrame, lip: CFrame, weight: number)
	if weight <= 0 then
		return
	end
	for side, across in { Right = GRIP, Left = -GRIP } :: { [string]: number } do
		reach(rig, turns, side, root:PointToObjectSpace(lip * Vector3.new(across, 0, 0)), math.min(weight, 1))
	end
end

-- The clips of the block body have the fists on the lip where the clip has it. From when to when, and which: a warp that
-- still bends the way of the root would pull them off
local FISTS: { [string]: { from: number, to: number, limbs: { string } } } = {
	hang_in = { from = 0.1, to = math.huge, limbs = { "RA", "LA" } },
	hang_idle = { from = 0, to = math.huge, limbs = { "RA", "LA" } },
	mantle = { from = 0, to = 11 / 60, limbs = { "RA", "LA" } },
	vault_l = { from = 5 / 60, to = 7 / 60, limbs = { "LA" } },
	vault_r = { from = 5 / 60, to = 7 / 60, limbs = { "RA" } },
}
local function fists(rig: Rig.Rig, name: string, t: number, root: CFrame, lip: CFrame, weapon: string?)
	local hold = FISTS[name]
	if not hold or not Body6.is(rig) then
		return
	end
	local weight = math.min(smooth((t - hold.from) / 0.05 + 1), smooth((hold.to - t) / 0.06 + 1))
	-- he hangs where hang_in has left him
	local move = MoveSampler.get(if name == "hang_idle" then "hang_in" else name, weapon)
	local window = move.windows[1]
	if weight <= 0 or not window or window.target ~= "hand" or not window.at then
		return
	end
	local drawn = window.at
	if name ~= "hang_idle" then
		drawn += (MoveSampler.travel(move, window.to)) - (MoveSampler.travel(move, t))
	end
	local by = (root:PointToObjectSpace(lip.Position) - drawn) * weight
	for _, limb in hold.limbs do
		Body6.shift(rig, limb, by)
	end
end

-- the pose of a move t seconds into its clip, with the hands on the lip for as long as it holds on
function Warp.pose(rig: Rig.Rig, name: string, t: number, root: CFrame, lip: CFrame?, weapon: string?): ClipPlayer.Turns
	local turns = MoveSampler.turns(rig, name, t, weapon)
	local move = MoveSampler.get(name, weapon)
	local pin = move.pin
	if lip then
		fists(rig, name, t, root, lip, weapon)
	end
	if lip and pin then
		-- the grip closes just before the contact and lets go just after the pull
		local weight = if move.loop
			then 1
			else math.min(smooth((t - pin[1]) / 0.05 + 1), smooth((pin[2] - t) / 0.06 + 1))
		Warp.pin(rig, turns, root, lip, weight)
	end
	return turns
end

return Warp
