--!nonstrict
--[[
	PoseKit: author R6 attacks by saying where things POINT, not with joint angles.

	A key says "arm points here, blade points there, feet are planted here" and
	PoseKit works out the Motor6D Transforms. Because it blends directions and not
	joint rotations:
	  - a thrust travels straight and the blade cannot roll
	  - planted feet stay planted
	  - the off hand follows the handle

	Directions and positions use V(right, up, forward), relative to HumanoidRootPart.
	The floor is up = -3 on a standard R6 rig.

	Key fields (anything left out carries over from the key before):
	  f      frame at 60 fps
	  ease   how we ARRIVE here: "out" (wind-up), "in" or "linear" (cut), "smooth",
	         "heave" (a heavy weapon that barely moves, then goes)
	  root   V  body offset                 lean   degrees, + is forward
	  twist  degrees, + turns left          tilt   degrees, + tips left
	  arm    V  right arm direction         off    V direction, or "grip" to hold the handle
	  blade  V  hilt to tip direction       edge   V  where the cutting edge faces
	                                         (leave edge out and the blade keeps its roll)
	  rf, lf V  right / left foot position
	  slide  where the off hand sits: -1 towards the pommel (default), 1 towards the head

	Dual wielding: off is the left arm, blade2 and edge2 are the left weapon.

	Big movement, for the flashy stuff:
	  go     V  where the whole body is, in studs from where the attack began
	  spin   degrees, + turns left. Keep counting up: 720 is two full turns
	  flip   degrees, + is a front flip
	  fly    0 in the hand, 1 loose in the air at flyAt (V), turning flySpin degrees
]]

local PoseKit = {}

function PoseKit.V(right, up, forward)
	return Vector3.new(right, up, -forward)
end

local EPS = 1e-5
local MAX_STRETCH = 0.75 -- how far a limb may slide from its socket, in studs

local EASE = {
	linear = function(x) return x end,
	["in"] = function(x) return x * x end,
	heave = function(x) return x * x * x end, -- heavy things are slow to get going
	out = function(x) return 1 - (1 - x) ^ 3 end,
	smooth = function(x) return x * x * (3 - 2 * x) end,
}

local function fromTo(a, b)
	local axis = a:Cross(b)
	local s, c = axis.Magnitude, a:Dot(b)
	if s < EPS then
		if c > 0 then
			return CFrame.new()
		end
		local other = if math.abs(a.Y) < 0.9 then Vector3.new(0, 1, 0) else Vector3.new(1, 0, 0)
		return CFrame.fromAxisAngle(a:Cross(other).Unit, math.pi)
	end
	return CFrame.fromAxisAngle(axis / s, math.atan2(s, c))
end

local function slerpDir(a, b, t)
	a, b = a.Unit, b.Unit
	local axis = a:Cross(b)
	local s = axis.Magnitude
	if s < EPS then
		return if t < 1 then a else b
	end
	return CFrame.fromAxisAngle(axis / s, math.atan2(s, a:Dot(b)) * t):VectorToWorldSpace(a)
end

local function rotationOf(cf)
	return cf - cf.Position
end

-- Rotation that sends local axes (main, side) to world directions (mainTo, near sideTo).
local function orient(main, side, mainTo, sideTo)
	local function basis(m, s)
		m = m.Unit
		s = s - m * s:Dot(m)
		if s.Magnitude < 1e-3 then
			s = m:Cross(if math.abs(m.Y) < 0.9 then Vector3.new(0, 1, 0) else Vector3.new(1, 0, 0))
		end
		s = s.Unit
		return CFrame.fromMatrix(Vector3.new(), m, s, m:Cross(s))
	end
	return basis(mainTo, sideTo) * basis(main, side):Inverse()
end

local function flatten(v, axis)
	axis = axis.Unit
	local p = v - axis * v:Dot(axis)
	if p.Magnitude < 1e-3 then
		p = axis:Cross(if math.abs(axis.Y) < 0.9 then Vector3.new(0, 1, 0) else Vector3.new(1, 0, 0))
	end
	return p.Unit
end

-- Carry the edge along as the blade turns, adding no roll.
local function carryEdge(edge, from, to)
	return flatten(fromTo(from.Unit, to.Unit):VectorToWorldSpace(flatten(edge, from)), to)
end

---------------------------------------------------------------- timeline

local FIELDS = { "root", "lean", "twist", "tilt", "arm", "off", "blade", "edge", "rf", "lf", "slide",
	"blade2", "edge2", "go", "spin", "flip", "fly", "flyAt", "flySpin" }
local OPTIONAL = { blade2 = true, edge2 = true }
local PAIRS = { { "blade", "edge" }, { "blade2", "edge2" } }
local IS_DIRECTION = { arm = true, off = true, blade = true, blade2 = true }

local function fill(attack)
	if attack._filled then
		return attack._filled
	end
	local out, last = {}, { tilt = 0, lean = 0, twist = 0, slide = -1, root = Vector3.new(),
		go = Vector3.new(), spin = 0, flip = 0, fly = 0, flyAt = Vector3.new(), flySpin = 0 }
	for i, key in attack.keys do
		local k = { f = key.f, ease = key.ease or "smooth" }
		for _, name in FIELDS do
			k[name] = if key[name] ~= nil then key[name] else last[name]
			assert(k[name] ~= nil or OPTIONAL[name], ("PoseKit: first key needs '%s'"):format(name))
		end
		for _, pair in PAIRS do
			local b, e = pair[1], pair[2]
			if k[b] and i > 1 then
				-- no edge given: carried over, so the blade does not roll
				k[e] = if key[e] then flatten(key[e], k[b]) else carryEdge(last[e], last[b], k[b])
			end
		end
		assert(i == 1 or key.f > out[i - 1].f, "PoseKit: keys must go forward in time")
		out[i], last = k, k
	end
	attack._filled = out
	return out
end

local function blendKeys(a, b, t, lift)
	local p = {}
	for _, name in FIELDS do
		local x, y = a[name], b[name]
		if name == "edge" or name == "edge2" or x == nil then
			continue
		elseif x == "grip" or y == "grip" then
			p[name] = if t < 0.5 then x else y
		elseif IS_DIRECTION[name] then
			p[name] = slerpDir(x, y, t)
		else
			p[name] = x + (y - x) * t
		end
	end
	for _, foot in { "rf", "lf" } do
		local travel = (b[foot] - a[foot]).Magnitude
		if lift and travel > 0.3 then -- a step leaves the floor, it does not skate
			p[foot] += Vector3.new(0, math.sin(math.pi * t) * math.min(0.6, travel * 0.25), 0)
		end
	end
	-- spread any roll the keys ask for evenly, instead of letting it flip mid-swing
	for _, pair in PAIRS do
		local bn, en = pair[1], pair[2]
		if a[bn] then
			local carried = carryEdge(a[en], a[bn], b[bn])
			local axis = b[bn].Unit
			local goal = flatten(b[en], axis)
			local roll = math.atan2(carried:Cross(goal):Dot(axis), carried:Dot(goal))
			p[en] = CFrame.fromAxisAngle(p[bn], roll * t):VectorToWorldSpace(carryEdge(a[en], a[bn], p[bn]))
		end
	end
	return p
end

-- Pose at a (fractional) frame.
function PoseKit.sample(attack, frame)
	local keys = fill(attack)
	if frame <= keys[1].f then
		return blendKeys(keys[1], keys[1], 0)
	end
	for i = 2, #keys do
		local a, b = keys[i - 1], keys[i]
		if frame <= b.f then
			return blendKeys(a, b, EASE[b.ease]((frame - a.f) / (b.f - a.f)), true)
		end
	end
	return blendKeys(keys[#keys], keys[#keys], 1)
end

-- Keys with every carried-over field filled in.
PoseKit.keys = fill

function PoseKit.length(attack)
	return attack.keys[#attack.keys].f
end

---------------------------------------------------------------- motion
-- Keys alone look robotic, because everything starts and stops together. motion()
-- turns them into something that moves like a body: hips go first, the arm follows,
-- the weapon drags last, and each part overshoots a little and settles.

-- mass = how much the weapon pushes the body around: the body leans away to balance
-- it, and gets dragged along when the swing carries on. This is what sells weight.
-- lead = frames ahead of the blade, hz = how quickly it follows, damp < 1 overshoots
local FEEL = {
	light = { mass = 0, lead = { body = 2.5, arm = 0.5 }, body = { 7, 0.6 }, arm = { 17, 0.6 }, blade = { 17, 0.6 } },
	medium = { mass = 0.35, lead = { body = 3, arm = 1.5 }, body = { 5, 0.58 }, arm = { 9, 0.58 }, blade = { 13, 0.55 } },
	heavy = { mass = 0.6, lead = { body = 3.5, arm = 1.5 }, body = { 5, 0.56 }, arm = { 9.5, 0.58 }, blade = { 13, 0.58 } },
	veryHeavy = { mass = 1, lead = { body = 5, arm = 2 }, body = { 4, 0.5 }, arm = { 7.5, 0.6 }, blade = { 11, 0.6 } },
}
local GROUP = {
	root = "body", lean = "body", twist = "body", tilt = "body",
	arm = "arm", off = "body", slide = "arm", blade = "blade", blade2 = "blade",
}
local SUBSTEPS = 4

function PoseKit.motion(attack)
	if attack._motion then
		return attack._motion
	end
	local feel = FEEL[attack.weight or "medium"]
	local last = PoseKit.length(attack)
	local state, frames = {}, {}
	local dt = 1 / 60 / SUBSTEPS
	local pull, lastBlade = Vector3.new(), nil
	-- added to the kit: a later click of a chain goes on with the speed and the swing of the one before it. Without
	-- that every part started at rest a few frames ahead, and the body jumped between two clicks
	local carried = nil
	if attack.before then
		PoseKit.motion(attack.before)
		carried = attack.before._carry
		pull, lastBlade = carried.pull, carried.lastBlade
	end
	for step = 0, last * SUBSTEPS do
		local f = step / SUBSTEPS
		local now = PoseKit.sample(attack, f)
		local ahead = {
			body = PoseKit.sample(attack, f + feel.lead.body),
			arm = PoseKit.sample(attack, f + feel.lead.arm),
			blade = now,
		}
		local out = { rf = now.rf, lf = now.lf, go = now.go, spin = now.spin, flip = now.flip,
			fly = now.fly, flyAt = now.flyAt, flySpin = now.flySpin }
		for name, group in GROUP do
			if now[name] == nil then
				continue
			elseif name == "off" and now.blade2 then
				group = "arm" -- a left hand holding a weapon is as quick as the right
			end
			local target = ahead[group][name]
			if target == "grip" then
				out[name] = target
				continue
			end
			if IS_DIRECTION[name] then
				target = target.Unit
			end
			local st = state[name]
			if not st then
				local was = carried and carried.state[name]
				st = if was
					then { pos = was.pos, vel = was.vel, prev = target }
					else { pos = target, vel = target * 0, prev = target }
				state[name] = st
			end
			local w, damp = feel[group][1] * 2 * math.pi, feel[group][2]
			local speed = (target - st.prev) / dt
			st.prev = target
			-- spring that also feels the target's speed, so fast cuts stay fast
			local accel = (target - st.pos) * (w * w) + (speed * 0.75 - st.vel) * (2 * damp * w)
			st.vel += accel * dt
			st.pos += st.vel * dt
			out[name] = if IS_DIRECTION[name] then st.pos.Unit else st.pos
		end
		if feel.mass > 0 then
			local swing = (out.blade - (lastBlade or out.blade)) / dt
			lastBlade = out.blade
			-- momentum reaches the body late and fades slowly
			pull += (swing - pull) * math.min(1, dt / 0.07)
			local flat = Vector3.new(pull.X, pull.Y * 0.35, pull.Z)
			if flat.Magnitude > 14 then
				flat = flat.Unit * 14
			end
			local turn = math.rad(out.twist)
			local side = out.blade.X * math.cos(turn) - out.blade.Z * math.sin(turn)
			local ahead2 = -out.blade.Z * math.cos(turn) - out.blade.X * math.sin(turn)
			local pullSide = flat.X * math.cos(turn) - flat.Z * math.sin(turn)
			out.root += flat * 0.045 * feel.mass - Vector3.new(out.blade.X, 0, out.blade.Z) * 0.22 * feel.mass
			out.tilt += (side * 7 - pullSide * 0.9) * feel.mass
			out.lean += (-ahead2 * 5) * feel.mass
		end
		if step == (attack.cancel or last) * SUBSTEPS then
			local copy = {}
			for name, st in state do
				copy[name] = { pos = st.pos, vel = st.vel }
			end
			attack._carry = { state = copy, pull = pull, lastBlade = lastBlade }
		end
		if step % SUBSTEPS == 0 then
			-- breathing, so a held pose is never frozen
			out.lean += math.sin(f / 60 * 7) * 0.8
			out.root += Vector3.new(0, math.sin(f / 60 * 7) * 0.03, 0)
			for _, pair in PAIRS do
				if out[pair[1]] then
					out[pair[2]] = carryEdge(now[pair[2]], now[pair[1]], out[pair[1]])
				end
			end
			frames[f] = out
		end
	end
	attack._motion = frames
	return frames
end

-- Final pose at a fractional frame. Use this, not sample(), for anything on screen.
function PoseKit.pose(attack, frame)
	local frames, last = PoseKit.motion(attack), PoseKit.length(attack)
	frame = math.clamp(frame, 0, last)
	local i = math.min(math.floor(frame), last - 1)
	local p = blendKeys(frames[i], frames[i + 1], frame - i)
	return p
end

-- Joins attacks so each hold flows straight into the next wind-up, with no trip
-- back to guard. Momentum carries across the joins.
function PoseKit.combo(attacks)
	local out = { weight = attacks[1].weight, keys = {}, events = {}, steps = {} }
	local offset = 0
	for n, a in attacks do
		local cut = if n < #attacks then a.cancel or PoseKit.length(a) else PoseKit.length(a)
		for i, key in fill(a) do
			if key.f <= cut and not (n > 1 and i == 1) then
				local k = table.clone(key)
				k.f += offset
				table.insert(out.keys, k)
			end
		end
		for f, name in a.events or {} do
			if not (n > 1 and f == 0 and name ~= "open" and name ~= "close") then
				out.events[f + offset] = name
			end
		end
		table.insert(out.steps, { f = offset + (a.stepAt or 4), studs = a.move or 0, burst = a.burst })
		offset += cut
	end
	return out
end

---------------------------------------------------------------- solver

-- rig = { root, neck, rs, ls, rh, lh, grip } Motor6Ds, plus weapon settings:
--   bladeAxis, edgeAxis (weapon part space), offhand (studs between the two hands),
--   length (right hand to tip), tipRadius (half the depth of a hammer head)
-- Returns joint Transforms, and part CFrames relative to HumanoidRootPart.
function PoseKit.solve(rig, pose)
	local T, parts = {}, {}

	local function place(name, parentCf, cf)
		local m = rig[name]
		T[name] = (parentCf * m.C0):Inverse() * cf * m.C1
		parts[name] = cf
	end

	local torso = CFrame.new(pose.root)
		* CFrame.Angles(0, math.rad(pose.twist), 0)
		* CFrame.Angles(math.rad(-pose.lean), 0, 0)
		* CFrame.Angles(0, 0, math.rad(pose.tilt))
	place("root", CFrame.new(), torso)

	-- head keeps mostly looking at the enemy
	local headRot = rotationOf(torso):Lerp(CFrame.new(), 0.75)
	local neckAt = torso * rig.neck.C0.Position
	place("neck", torso, CFrame.new(neckAt) * headRot * CFrame.new(-rig.neck.C1.Position))

	local down = torso:VectorToWorldSpace(Vector3.new(0, -1, 0))
	local function aim(name, dir)
		local m = rig[name]
		local rot = fromTo(down, dir.Unit) * rotationOf(torso)
		return CFrame.new(torso * m.C0.Position) * rot * CFrame.new(-m.C1.Position)
	end

	-- Put the far end of a limb on a point, sliding in its socket if it must.
	local function reach(name, point)
		local m = rig[name]
		local socket = torso * (m.C0.Position - Vector3.new(m.C1.Position.X, 0, 0))
		local cf = aim(name, point - socket)
		local slide = point - cf * Vector3.new(0, -1, 0)
		local gap = math.max(0, slide.Magnitude - MAX_STRETCH)
		if gap > 0 then
			slide = slide.Unit * MAX_STRETCH
		end
		return CFrame.new(slide) * cf, gap
	end

	local rightArm = aim("rs", pose.arm)
	place("rs", torso, rightArm)

	local gripAt = rightArm * rig.grip.C0.Position
	-- the weapon rests on the floor instead of passing through it
	if rig.length and pose.go.Y < 0.3 and pose.flip == 0 then
		local lowest = ((rig.floor or -3) + (rig.tipRadius or 0) - gripAt.Y) / rig.length
		local b = pose.blade.Unit
		if b.Y < lowest and lowest < 0.9 then
			local side = Vector3.new(b.X, 0, b.Z)
			if side.Magnitude > 0.05 then
				local keep = math.sqrt(1 - math.min(0, lowest) ^ 2)
				local fixed = side.Unit * keep + Vector3.new(0, lowest, 0)
				pose.edge = carryEdge(pose.edge, b, fixed)
				pose.blade = fixed
			end
		end
	end
	local weapon = CFrame.new(gripAt)
		* orient(rig.bladeAxis, rig.edgeAxis, pose.blade, pose.edge)
		* CFrame.new(-rig.grip.C1.Position)
	place("grip", rightArm, weapon)

	local gaps = {}
	if pose.off == "grip" then
		local cf
		cf, gaps.ls = reach("ls", gripAt + pose.blade.Unit * pose.slide * (rig.offhand or 0.8))
		place("ls", torso, cf)
	else
		place("ls", torso, aim("ls", pose.off))
	end
	for name, foot in { rh = pose.rf, lh = pose.lf } do
		local cf
		cf, gaps[name] = reach(name, foot)
		place(name, torso, cf)
	end
	if rig.grip2 and pose.blade2 then
		local hand = parts.ls * rig.grip2.C0.Position
		place("grip2", parts.ls, CFrame.new(hand)
			* orient(rig.bladeAxis2 or rig.bladeAxis, rig.edgeAxis2 or rig.edgeAxis, pose.blade2, pose.edge2)
			* CFrame.new(-rig.grip2.C1.Position))
	end

	-- dashes, spins and flips move everything at once, so only the RootJoint changes
	local centre = Vector3.new(0, pose.root.Y, 0)
	local whole = CFrame.new(pose.go)
		* CFrame.Angles(0, math.rad(pose.spin), 0)
		* CFrame.new(centre) * CFrame.Angles(-math.rad(pose.flip), 0, 0) * CFrame.new(-centre)
	for name, cf in parts do
		parts[name] = whole * cf
	end
	T.root = rig.root.C0:Inverse() * parts.root * rig.root.C1

	if pose.fly > 0 then
		local loose = CFrame.new(pose.flyAt) * CFrame.Angles(0, math.rad(pose.flySpin), 0)
			* orient(rig.bladeAxis, rig.edgeAxis, rig.flyBlade or Vector3.new(1, 0, 0), rig.flyEdge or Vector3.new(0, 0, -1))
			* CFrame.new(-rig.bladeAxis * (rig.flyCentre or 0))
		parts.grip = parts.grip:Lerp(loose, pose.fly)
		T.grip = (parts.rs * rig.grip.C0):Inverse() * parts.grip * rig.grip.C1
	end
	return T, parts, gaps
end

---------------------------------------------------------------- Studio side

local R6 = {
	root = "RootJoint", neck = "Neck", rs = "Right Shoulder",
	ls = "Left Shoulder", rh = "Right Hip", lh = "Left Hip",
}

function PoseKit.rig(character, gripMotor, weapon)
	local rig = {
		grip = gripMotor,
		bladeAxis = weapon.bladeAxis,
		edgeAxis = weapon.edgeAxis,
		bladeAxis2 = weapon.bladeAxis2, -- left hand item, if it is built differently. For
		edgeAxis2 = weapon.edgeAxis2, -- a shield: the way its face points, and its top
		offhand = weapon.offhand,
		length = weapon.length,
		tipRadius = weapon.tipRadius,
		grip2 = weapon.grip2, -- left hand Motor6D when dual wielding
		flyCentre = weapon.flyCentre, -- studs up the blade that a thrown weapon turns around
	}
	for key, name in R6 do
		local m = character:FindFirstChild(name, true)
		assert(m and m:IsA("Motor6D"), "PoseKit: R6 Motor6D missing: " .. name)
		rig[key] = m
	end
	return rig
end

-- Plays on this client only: Motor6D.Transform does not replicate. Good for tuning
-- in the lab. For the real game, bake() it or run play() on every client.
-- opts.onMove(offset) is called with how far to move this step, as V(right, 0, forward)
-- relative to where the character faced at the start. Feed it to the game's own attack
-- movement. Without it, dashes are only visual and snap back at the end.
-- opts.onEvent(name) fires for attack.events = { [frame] = "hit" }.
function PoseKit.play(rig, attack, opts)
	opts = opts or {}
	local frame, freeze, stopped = 0, 0, false
	local last = PoseKit.length(attack)
	local fired = {}
	local blendIn, blendOut = opts.blendIn or 3, opts.blendOut or 6
	local handle, conn = {}, nil
	local moved = Vector3.new()

	function handle:hitstop(frames)
		freeze = math.max(freeze, frames)
	end
	function handle:stop()
		stopped = true
		conn:Disconnect()
	end
	-- last joint Transforms, so the next attack can start from exactly this pose
	handle.transforms = opts.from
	function handle:frame()
		return frame
	end
	handle.isPlaying = function()
		return not stopped
	end

	conn = game:GetService("RunService").PreSimulation:Connect(function(dt)
		local step = dt * 60 * (opts.speed or 1)
		if freeze > 0 then
			freeze -= dt * 60
			step *= 0.05
		end
		frame += step
		for at, name in attack.events or {} do
			if frame >= at and not fired[at] then
				fired[at] = true
				if opts.onEvent then
					opts.onEvent(name)
				end
			end
		end
		local weight = math.min(1, frame / blendIn, (last + blendOut - frame) / blendOut)
		if weight <= 0 then
			handle:stop()
			return
		end
		local pose = PoseKit.pose(attack, frame)
		if opts.onMove then
			local flat = Vector3.new(pose.go.X, 0, pose.go.Z)
			opts.onMove(flat - moved)
			moved = flat
			pose.go -= flat
			pose.flyAt -= flat
		end
		local T = PoseKit.solve(rig, pose)
		local fading = frame > last
		for name, transform in T do
			local m = rig[name]
			local base = if opts.from and not fading and opts.from[name] then opts.from[name] else m.Transform
			T[name] = base:Lerp(transform, weight)
			m.Transform = T[name]
		end
		handle.transforms = T
	end)
	return handle
end

-- Makes a KeyframeSequence to upload like any other animation. Dashes (go) are left
-- out sideways and forward: move the character yourself with PoseKit.pose(a, f).go.
function PoseKit.bake(rig, attack, name)
	local seq = Instance.new("KeyframeSequence")
	seq.Name, seq.Loop = name, false
	seq.Priority = Enum.AnimationPriority.Action
	for f = 0, PoseKit.length(attack) do
		local p = PoseKit.pose(attack, f)
		local flat = Vector3.new(p.go.X, 0, p.go.Z)
		p.go -= flat
		p.flyAt -= flat
		local T = PoseKit.solve(rig, p)
		local key = Instance.new("Keyframe")
		key.Time = f / 60
		local function pose(partName, parent, transform)
			local p = Instance.new("Pose")
			p.Name = partName
			p.CFrame = transform or CFrame.new()
			p.Weight = if transform then 1 else 0
			p.Parent = parent
			return p
		end
		local torso = pose("Torso", pose("HumanoidRootPart", key), T.root)
		pose("Head", torso, T.neck)
		local leftArm = pose("Left Arm", torso, T.ls)
		pose("Left Leg", torso, T.lh)
		pose("Right Leg", torso, T.rh)
		pose(rig.grip.Part1.Name, pose("Right Arm", torso, T.rs), T.grip)
		if T.grip2 then
			pose(rig.grip2.Part1.Name, leftArm, T.grip2)
		end
		if attack.events and attack.events[f] then
			local marker = Instance.new("KeyframeMarker")
			marker.Name = attack.events[f]
			marker.Parent = key
		end
		key.Parent = seq
	end
	return seq
end

return PoseKit
