--!strict
-- turns a swing (where the hands, feet and weight are) into joint angles, so grips stay gripped and feet stay planted
-- everything is in studs from the middle of the character: +x right, +y up, -z forward, the floor is at -3
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Swings = require(Shared.Data.Swings)
local Body6 = require(script.Parent:WaitForChild("Body6"))

type Joint = { instance: any, c0: CFrame, c1: CFrame }
-- sides is which of its two solutions every limb used last
export type Rig = { joints: { [string]: Joint }, keys: { [any]: { Pose } }, sides: { [Joint]: number } }
export type Pose = {
	t: number,
	ease: string?,
	body: { number },
	chest: { number },
	right: CFrame,
	left: CFrame,
	grip: number,
	rightFoot: { number },
	leftFoot: { number },
	-- how much the feet turn with the body, 1 in a spin or a roll
	ride: number?,
}

local FLOOR = -3
local HIPS = CFrame.new(0, -1, 0)
-- hands travel around the chest instead of through it
local CENTRE = Vector3.new(0, 0.5, 0)
local FOOT = CFrame.new(0, 0.25, 0)

local Rig = {}

function Rig.new(char: Model): Rig?
	if char:GetAttribute("Body6") then
		return Body6.rig(char) :: any
	end
	local joints: { [string]: Joint } = {}
	for _, d in char:GetDescendants() do
		if d:IsA("Motor6D") then
			joints[d.Name] = { instance = d, c0 = d.C0, c1 = d.C1 }
		elseif d:IsA("AnimationConstraint") and d.Attachment0 and d.Attachment1 then
			joints[d.Name] = { instance = d, c0 = d.Attachment0.CFrame, c1 = d.Attachment1.CFrame }
		end
	end
	for _, name in Swings.JOINTS do
		if not joints[name] then
			return nil
		end
	end
	return { joints = joints, keys = {}, sides = {} }
end

local function turn(r: { number }, from: number): CFrame
	return CFrame.fromEulerAnglesYXZ(math.rad(r[from]), math.rad(r[from + 1]), math.rad(r[from + 2]))
end

-- how far the whole body is from standing still, turning about the hips
local function motion(body: { number }): CFrame
	return CFrame.new(body[1], body[2], body[3]) * HIPS * turn(body, 4) * HIPS:Inverse()
end

local function torso(rig: Rig, pose: { body: { number }, chest: { number } }): (CFrame, CFrame)
	local root, waist = rig.joints.Root, rig.joints.Waist
	local lower = motion(pose.body) * root.c0 * root.c1:Inverse()
	return lower, lower * waist.c0 * turn(pose.chest, 1) * waist.c1:Inverse()
end

local function vec(v: { number }): Vector3
	return Vector3.new(v[1], v[2], v[3])
end

-- -z of the hand is where the weapon points, -y is where the knuckles push
local function grasp(at: Vector3, aim: Vector3, push: Vector3): CFrame
	local z = -aim.Unit
	local y = -push
	y -= z * y:Dot(z)
	if y.Magnitude < 0.05 then
		y = Vector3.yAxis - z * z.Y
		if y.Magnitude < 0.05 then
			y = Vector3.zAxis
		end
	end
	y = y.Unit
	return CFrame.fromMatrix(at, y:Cross(z), y, z)
end

-- an arm that is not told otherwise keeps its wrist straight
local function hand(spec: { any }, shoulder: Vector3): CFrame
	local at = vec(spec[1])
	return grasp(at, vec(spec[2]), if spec[3] then vec(spec[3]) else at - shoulder)
end

local function prepare(rig: Rig, keys: { any }, rides: boolean?): { Pose }
	local out = {}
	for _, key in keys do
		local _, upper = torso(rig, if rides then { body = { 0, 0, 0, 0, 0, 0 }, chest = key.chest } else key)
		table.insert(out, {
			t = key.t,
			ease = key.ease,
			body = key.body,
			chest = key.chest,
			right = hand(key.right, (upper * rig.joints.RightShoulder.c0).Position),
			left = hand(key.left, (upper * rig.joints.LeftShoulder.c0).Position),
			grip = key.grip,
			rightFoot = key.rightFoot,
			leftFoot = key.leftFoot,
		})
	end
	return out
end

local EASE: { [string]: (number) -> number } = {
	["in"] = function(x)
		return x * x
	end,
	out = function(x)
		return 1 - (1 - x) * (1 - x)
	end,
	lin = function(x)
		return x
	end,
	-- arrives, then keeps sinking a little
	heavy = function(x)
		return 1 - (1 - x) ^ 3
	end,
}
local function smooth(x: number): number
	return x * x * (3 - 2 * x)
end

local function mix(a: { number }, b: { number }, x: number): { number }
	local out = {}
	-- feet may leave out their last numbers
	for i = 1, math.max(#a, #b) do
		local from = a[i] or 0
		out[i] = from + ((b[i] or 0) - from) * x
	end
	return out
end

local function around(a: CFrame, b: CFrame, x: number): CFrame
	local from, to = a.Position - CENTRE, b.Position - CENTRE
	local radius = from.Magnitude + (to.Magnitude - from.Magnitude) * x
	local straight = from:Lerp(to, x)
	local angle = from:Angle(to)
	local at = straight
	if angle > 0.05 and angle < 3 then
		local s = math.sin(angle)
		at = (from.Unit * (math.sin((1 - x) * angle) / s) + to.Unit * (math.sin(x * angle) / s)) * radius
	end
	return CFrame.new(at + CENTRE) * a.Rotation:Lerp(b.Rotation, x)
end

local function step(a: { number }, b: { number }, x: number): { number }
	local out = mix(a, b, x)
	local far = math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2)
	out[3] += math.sin(math.pi * x) * math.min(0.4, far * 0.3)
	return out
end

local function span(keys: { Pose }, t: number): (Pose, Pose, number)
	local a, b = keys[1], keys[#keys]
	for i = 1, #keys - 1 do
		if t >= keys[i].t and t <= keys[i + 1].t then
			a, b = keys[i], keys[i + 1]
			break
		end
	end
	if t >= keys[#keys].t then
		a = b
	end
	local x = math.clamp((t - a.t) / math.max(b.t - a.t, 1e-3), 0, 1)
	return a, b, (EASE[b.ease or ""] or smooth)(x)
end

-- one pose out of a key that was worked out on the spot
function Rig.pose(rig: Rig, key: any): Pose
	return prepare(rig, { key })[1]
end

Rig.mix = mix

-- b decides how many times the body has turned round; steps lifts feet that have to move
function Rig.blend(a: Pose, b: Pose, x: number, steps: boolean?): Pose
	if x <= 0 then
		return a
	elseif x >= 1 then
		return b
	end
	local body = table.clone(a.body)
	for i = 4, 6 do
		body[i] += math.round((b.body[i] - body[i]) / 360) * 360
	end
	return {
		t = b.t,
		body = mix(body, b.body, x),
		chest = mix(a.chest, b.chest, x),
		right = around(a.right, b.right, x),
		left = around(a.left, b.left, x),
		grip = a.grip + (b.grip - a.grip) * x,
		rightFoot = (if steps then step else mix)(a.rightFoot, b.rightFoot, x),
		leftFoot = (if steps then step else mix)(a.leftFoot, b.leftFoot, x),
		ride = (a.ride or 0) + ((b.ride or 0) - (a.ride or 0)) * x,
	}
end

-- one swing carried over into the next: hands stay with the body while it turns, so a spin runs on instead of folding up
-- turns is how many whole turns the first one is ahead
function Rig.carry(a: Pose, b: Pose, x: number, turns: { number }): Pose
	local goal = table.clone(b.body)
	for i = 1, 3 do
		goal[i + 3] += turns[i] * 360
	end
	local out = Rig.blend(a, b, x, true)
	out.body = mix(a.body, goal, x)
	local from, to, now = motion(a.body):Inverse(), motion(b.body):Inverse(), motion(out.body)
	out.right = now * around(from * a.right, to * b.right, x)
	out.left = now * around(from * a.left, to * b.left, x)
	return out
end

-- where a swing winds up to, and when it is ready to strike from there
function Rig.entry(rig: Rig, move: any): (Pose, number)
	rig.keys[move] = rig.keys[move] or prepare(rig, move.keys, move.rides)
	local key = rig.keys[move][2]
	local pose = table.clone(key)
	if move.rides then
		local ride = motion(key.body)
		pose.right, pose.left = ride * key.right, ride * key.left
		return pose, key.t
	end
	-- a heavy weapon is still being pulled back after that
	local ready = key.t
	for i = 3, #move.keys do
		local later = move.keys[i]
		if later.t > move.hit * 0.84 or later.ease == "in" or later.ease == "lin" then
			break
		end
		ready = later.t
	end
	return pose, ready
end

-- when a swing has nothing left to do but go back to the guard
function Rig.rest(move: any, hit: number): number
	local keys = move.keys
	if not move.rides then
		for i = 2, #keys - 1 do
			if keys[i].t > hit + 0.01 then
				return keys[i].t
			end
		end
	end
	return keys[#keys - 1].t
end

function Rig.still(rig: Rig, guard: any): Pose
	rig.keys[guard] = rig.keys[guard] or prepare(rig, { guard })
	return table.clone(rig.keys[guard][1])
end

-- from is whatever the body was doing when the swing began, so attacks flow out of each other
function Rig.sample(rig: Rig, move: any, t: number, from: Pose): Pose
	rig.keys[move] = rig.keys[move] or prepare(rig, move.keys, move.rides)
	local keys = rig.keys[move]
	local start = table.clone(from)
	start.t = 0
	if move.rides then
		local back = motion(from.body):Inverse()
		start.right, start.left = back * from.right, back * from.left
	end
	keys[1] = start
	-- hips and chest go first and drag the weapon after them
	local a, b, x = span(keys, t)
	local c, d, lead = span(keys, math.min(t + (move.lead or 0.03), move.duration))
	local pose: Pose = {
		t = t,
		body = mix(c.body, d.body, lead),
		chest = mix(c.chest, d.chest, lead),
		right = around(a.right, b.right, x),
		left = around(a.left, b.left, x),
		grip = a.grip + (b.grip - a.grip) * smooth(x),
		rightFoot = step(a.rightFoot, b.rightFoot, x),
		leftFoot = step(a.leftFoot, b.leftFoot, x),
	}
	if move.rides then
		local ride = motion(pose.body)
		pose.right, pose.left = ride * pose.right, ride * pose.left
		-- the feet join the turn during the wind up and leave it on the way back to the guard
		local first, last = keys[2].t, keys[#keys - 1].t
		pose.ride = smooth(math.clamp(t / first, 0, 1))
			* (1 - smooth(math.clamp((t - last) / math.max(move.duration - last, 1e-3), 0, 1)))
	end
	return pose
end

-- after a full turn the body is back where it was
function Rig.settle(pose: Pose): Pose
	local body = table.clone(pose.body)
	for i = 4, 6 do
		body[i] = (body[i] + 180) % 360 - 180
	end
	local out = table.clone(pose)
	out.body = body
	return out
end

-- two bones from a joint to a target; bend is the way the elbow or knee points
local function limb(
	sides: { [Joint]: number },
	from: CFrame,
	socket: Joint,
	hinge: Joint,
	tip: Joint,
	target: Vector3,
	bend: Vector3,
	back: boolean
): (CFrame, CFrame)
	local s = (from * socket.c0).Position
	local first = hinge.c0.Position - socket.c1.Position
	local second = (tip.c0.Position - hinge.c1.Position).Magnitude
	local length = first.Magnitude
	local ex, ey = first.X / length, first.Y / length
	local most = math.sqrt(first.X ^ 2 + (math.abs(first.Y) + second) ^ 2) * 0.998
	local line = target - s
	-- closer than this the elbow would fold flat and snap from one side to the other
	local long = math.abs(first.Y)
	local least = math.sqrt(first.X ^ 2 + long ^ 2 + second ^ 2 - 2 * long * second * 0.88)
	local distance = math.clamp(line.Magnitude, least, most)
	local dir = if line.Magnitude > 1e-3 then line.Unit else -Vector3.yAxis
	local pole = bend - dir * bend:Dot(dir)
	pole = if pole.Magnitude > 0.02 then pole.Unit else dir:Cross(Vector3.xAxis).Unit
	local along = (length ^ 2 + distance ^ 2 - second ^ 2) / (2 * distance)
	local out = math.sqrt(math.max(length ^ 2 - along ^ 2, 0))
	local elbow = s + dir * along + pole * out
	local a = (elbow - s).Unit
	local f = (s + dir * distance - elbow).Unit
	local n = a:Cross(f)
	n = if n.Magnitude > 1e-3 then n.Unit else a:Cross(pole).Unit
	local p = n:Cross(a)
	-- the hinge axis is square to the lower bone, and the arm hangs a little to the side of its socket
	local fp = f:Dot(p)
	local beta = math.clamp(if math.abs(fp) > 1e-3 then -ex * f:Dot(a) / fp else 0, -1, 1)
	local room = math.sqrt(math.max(1 - ex * ex, 0))
	beta = math.clamp(beta, -room, room)
	local gamma = math.sqrt(math.max(1 - ex * ex - beta * beta, 0))
	local found: { [number]: CFrame }, fits: { [number]: number } = {}, {}
	for _, side in { -1, 1 } do
		local x = (a * ex + p * beta + n * gamma * side).Unit
		local y = (a - x * ex) / ey
		y = (y - x * y:Dot(x)).Unit
		local z = x:Cross(y)
		found[side], fits[side] = CFrame.fromMatrix(s, x, y, z), f:Dot(z) * (if back then 1 else -1)
	end
	-- with the limb nearly straight both fit as well, so it only changes sides when that is clearly better
	local side = sides[socket] or 1
	if fits[-side] > fits[side] + 0.3 or (not sides[socket] and fits[-side] > fits[side]) then
		side = -side
	end
	sides[socket] = side
	local best = found[side]
	local upper = best * CFrame.new(-socket.c1.Position)
	local ly = -f
	local lx = best.XVector
	lx = (lx - ly * lx:Dot(ly)).Unit
	local lower = CFrame.fromMatrix(elbow, lx, ly, lx:Cross(ly)) * CFrame.new(-hinge.c1.Position)
	return upper, lower
end

local function between(a: CFrame, joint: Joint, b: CFrame): CFrame
	return joint.c0:Inverse() * a:Inverse() * b * joint.c1
end

local function foot(spec: { number }, ride: CFrame?): CFrame
	-- a lifted heel points the toes down
	local lift = math.max(spec[3], 0)
	local at = CFrame.new(spec[1], FLOOR + lift, spec[2])
		* CFrame.Angles(0, math.rad(spec[4] or 0), 0)
		* CFrame.Angles(-math.rad(math.min(lift * 45, 55)), 0, 0)
	local heel = spec[5]
	if heel and heel ~= 0 then
		-- only the heel comes up, the ball stays down
		at *= CFrame.new(0, 0, -0.4) * CFrame.Angles(-math.rad(heel), 0, 0) * CFrame.new(0, 0, 0.4)
	end
	return if ride then ride * at else at
end

-- joint name to Transform
function Rig.solve(rig: Rig, pose: Pose): { [string]: CFrame }
	local j = rig.joints
	local out: { [string]: CFrame } = {}
	local lower, upper = torso(rig, pose)
	out.Root = between(CFrame.identity, j.Root, lower)
	out.Waist = between(lower, j.Waist, upper)

	-- eyes stay on the enemy unless the whole body is turning over
	local share = pose.ride or 0
	local whole = motion(pose.body)
	local face = CFrame.new():Lerp(whole.Rotation, share)
	local look = upper.Rotation:Inverse() * face
	local x, y, z = look:ToEulerAnglesYXZ()
	out.Neck = CFrame.fromEulerAnglesYXZ(
		math.clamp(x * 0.8, -0.9, 0.9),
		math.clamp(y * 0.85, -1.25, 1.25),
		math.clamp(z * 0.5, -0.4, 0.4)
	)

	local right = pose.right
	local left = pose.left
	if pose.grip > 0 then
		local shoulder = (upper * j.LeftShoulder.c0).Position
		local at = right * CFrame.new(0, 0, Swings.GRIP)
		local held = grasp(at.Position, right.LookVector, at.Position - shoulder)
		left = left:Lerp(held, pose.grip)
	end
	for _, side in { "Right", "Left" } do
		local goal = if side == "Right" then right else left
		local sign = if side == "Right" then 1 else -1
		local shoulder, elbow, wrist = j[side .. "Shoulder"], j[side .. "Elbow"], j[side .. "Wrist"]
		local target = (goal * wrist.c1).Position
		local bend = upper:VectorToWorldSpace(Vector3.new(sign * 0.75, -1, 0.45))
		local arm, fore = limb(rig.sides, upper, shoulder, elbow, wrist, target, bend, false)
		out[side .. "Shoulder"] = between(upper, shoulder, arm)
		out[side .. "Elbow"] = between(arm, elbow, fore)
		local at = CFrame.new((fore * wrist.c0).Position) * goal.Rotation * CFrame.new(-wrist.c1.Position)
		out[side .. "Wrist"] = between(fore, wrist, at)

		local hip, knee, ankle = j[side .. "Hip"], j[side .. "Knee"], j[side .. "Ankle"]
		local ride = if share >= 1 then whole elseif share > 0 then CFrame.new():Lerp(whole, share) else nil
		local ground = foot(if side == "Right" then pose.rightFoot else pose.leftFoot, ride) * FOOT
		local ahead = lower:VectorToWorldSpace(Vector3.new(sign * 0.35, 0, -1))
		local thigh, shin = limb(rig.sides, lower, hip, knee, ankle, ground.Position, ahead, true)
		out[side .. "Hip"] = between(lower, hip, thigh)
		out[side .. "Knee"] = between(thigh, knee, shin)
		local sole = CFrame.new((shin * ankle.c0).Position) * ground.Rotation * CFrame.new(-ankle.c1.Position)
		out[side .. "Ankle"] = between(shin, ankle, sole)
	end
	return out
end

return Rig
