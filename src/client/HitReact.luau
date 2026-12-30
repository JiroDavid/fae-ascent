--!strict
-- how a training dummy takes a hit (enemies are drawn by MobView): light rocks it, heavy sends it stumbling back, launch throws it on its back and
-- slam folds it to the ground. Its root is anchored on the server; only the drawing moves, on this machine.
-- Combat.client calls play the moment your own blow touches, and for everybody else's when the server says so.
local RunService = game:GetService("RunService")

local MobView = require(script.Parent:WaitForChild("MobView"))
local Rig = require(script.Parent:WaitForChild("Rig"))

type State = {
	model: Model,
	root: BasePart,
	rig: Rig.Rig?,
	retry: number,
	kind: string?,
	time: number,
	hold: number,
	-- the way it is thrown, as it sees it
	way: Vector3,
	side: number,
	predicted: number,
}

local FAR = 140
local LENGTH = { light = 0.5, heavy = 0.95, launch = 2.1, slam = 1.5 }
local RANK = { light = 1, heavy = 2, slam = 3, launch = 4 }

local HitReact = {}
local states: { [Model]: State } = {}
-- a gust takes whoever stands round a place off his feet for a moment. Only the picture, the server moves nobody
local LIFT = 0.34
local lifts: { [Model]: { at: number, height: number } } = setmetatable({}, { __mode = "k" }) :: any

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- a blow: there in two frames, swings back past the middle and settles
local function whip(t: number, fade: number, beat: number): number
	return math.min(1, t / 0.035) * math.exp(-fade * t) * math.cos(beat * t)
end

local STAND = {
	t = 0,
	body = { 0, -0.12, 0, 0, -16, 0 },
	chest = { -4, 8, 0 },
	right = { { 0.9, 0.1, -0.95 }, { -0.2, 0.8, -0.5 } },
	left = { { -0.85, 0.35, -1.05 }, { 0.2, 0.8, -0.5 } },
	grip = 0,
	rightFoot = { 0.65, 0.5, 0, -25 },
	leftFoot = { -0.6, -0.4, 0, 8 },
}

local function add(a: { number }, x: number, y: number, z: number): { number }
	return { a[1] + x, a[2] + y, a[3] + z }
end

-- the key pose of a moment, in the terms of Swings: body, chest, hands and feet
local function key(state: State): any
	local breathe = math.sin(os.clock() * 2)
	local body, chest = table.clone(STAND.body), table.clone(STAND.chest)
	body[2] += breathe * 0.03
	chest[1] += breathe * 1.2
	local right, left = STAND.right[1], STAND.left[1]
	local rightAim, leftAim = STAND.right[2], STAND.left[2]
	local rightFoot, leftFoot = table.clone(STAND.rightFoot), table.clone(STAND.leftFoot)
	local kind, t, way, side = state.kind, state.time, state.way, state.side
	local x, z = way.X, way.Z
	if kind == "light" then
		-- the attacker stands in front of it, so the snap has to be big enough to show past him
		local e, late = whip(t, 7, 9), whip(math.max(0, t - 0.03), 6.5, 8.5)
		body[1] += x * 0.75 * e
		body[3] += z * 0.75 * e
		body[2] -= 0.15 * math.abs(e)
		body[4] += z * 17 * e
		body[5] += side * 22 * e
		body[6] -= x * 17 * e
		chest[1] += z * 26 * late
		chest[2] += side * 38 * late
		chest[3] += side * 14 * late - x * 18 * late
		right = add(right, 0.5 * e + x * 0.3 * e, 0.35 * late, z * 0.5 * late)
		left = add(left, -0.5 * e + x * 0.3 * e, 0.3 * late, z * 0.5 * late)
	elseif kind == "heavy" then
		local e = whip(t, 4.2, 5.5)
		-- it is pushed back, then walks home
		local far = 2.1 * smooth(t / 0.22) * (1 - smooth((t - 0.5) / 0.42))
		body[1] += x * far
		body[3] += z * far
		body[2] -= 0.55 * math.max(0, e)
		body[4] += z * 26 * e
		body[5] += side * 24 * e
		body[6] -= x * 26 * e
		chest[1] += z * 30 * whip(math.max(0, t - 0.04), 4, 6)
		chest[2] += side * 38 * e
		right = add(right, x * far + 1.1 * e, 0.8 * e, z * far + z * 0.4 * e)
		left = add(left, x * far - 1.1 * e, 0.6 * e, z * far + z * 0.4 * e)
		local first, second =
			smooth(t / 0.16) * (1 - smooth((t - 0.5) / 0.2)), smooth((t - 0.1) / 0.16) * (1 - smooth((t - 0.68) / 0.22))
		rightFoot[1] += x * 2.1 * first
		rightFoot[2] += z * 2.1 * first
		rightFoot[3] = 0.5
			* (math.sin(math.pi * math.clamp(t / 0.16, 0, 1)) + math.sin(math.pi * math.clamp((t - 0.5) / 0.2, 0, 1)))
		leftFoot[1] += x * 2.1 * second
		leftFoot[2] += z * 2.1 * second
		leftFoot[3] = 0.5
			* (
				math.sin(math.pi * math.clamp((t - 0.1) / 0.16, 0, 1))
				+ math.sin(math.pi * math.clamp((t - 0.68) / 0.22, 0, 1))
			)
	elseif kind == "launch" or kind == "slam" then
		-- up, over on the back, a moment on the ground and up again; a slam goes straight down on its face
		local air = if kind == "launch" then 0.62 else 0.12
		local high = if kind == "launch" then 5 else 0.3
		local down = smooth(t / air)
		local up = smooth((t - (LENGTH :: any)[kind] + 0.62) / 0.6)
		local lie = down * (1 - up)
		local fly = math.clamp(t / air, 0, 1)
		local bounce = math.max(0, math.sin(math.clamp((t - air) / 0.22, 0, 1) * math.pi)) * 0.5
		local pitch = if kind == "launch" then 88 else -84
		-- fall along the blow, whichever way the dummy is facing
		local far = (if kind == "launch" then 3 else 0.5) * lie
		body[1] += x * far
		body[3] += z * far
		body[2] += 4 * high * fly * (1 - fly) + bounce - 2.05 * lie
		body[4] += pitch * lie
		body[5] += side * 14 * lie
		chest[1] += (if kind == "launch" then 14 else -8) * math.sin(math.pi * fly)
		local flail = math.sin(math.pi * fly)
		-- the hands and feet are given as if it stood, ride turns them with the body
		return {
			t = 0,
			body = body,
			chest = chest,
			right = { add(right, 0.9 * lie, 0.5 * lie + 0.8 * flail, 0.8 * lie), rightAim },
			left = { add(left, -0.9 * lie, 0.2 * lie + 1 * flail, 0.7 * lie), leftAim },
			grip = 0,
			rightFoot = { rightFoot[1], rightFoot[2] - 0.9 * flail, 0.5 * flail, rightFoot[4] },
			leftFoot = { leftFoot[1], leftFoot[2] + 0.4 * flail, 0.15 * lie, leftFoot[4] },
			ride = lie,
		}
	end
	return {
		t = 0,
		body = body,
		chest = chest,
		right = { right, rightAim },
		left = { left, leftAim },
		grip = 0,
		rightFoot = rightFoot,
		leftFoot = leftFoot,
	}
end

local function step(state: State, dt: number)
	if not state.rig then
		state.retry -= dt
		if state.retry > 0 then
			return
		end
		state.rig, state.retry = Rig.new(state.model), 0.5
	end
	local rig = state.rig
	if not rig then
		return
	end
	local kind = state.kind
	if kind then
		if state.hold > 0 then
			state.hold -= dt
			state.time = math.min(state.time + dt, 0.045)
		else
			state.time += dt
		end
		if state.time >= (LENGTH :: any)[kind] then
			state.kind = nil
		end
	end
	local spec = key(state)
	local pose = Rig.pose(rig, spec)
	if spec.ride and spec.ride > 0 then
		pose.ride = spec.ride
		-- the hands travel with the body while it falls
		local hips = CFrame.new(0, -1, 0)
		local whole = CFrame.new(spec.body[1], spec.body[2], spec.body[3])
			* hips
			* CFrame.fromEulerAnglesYXZ(math.rad(spec.body[4]), math.rad(spec.body[5]), math.rad(spec.body[6]))
			* hips:Inverse()
		pose.right = pose.right:Lerp(whole * pose.right, spec.ride)
		pose.left = pose.left:Lerp(whole * pose.left, spec.ride)
	end
	if state.hold > 0 then
		-- the one who is hit shakes, not the one who hits
		local shiver = math.sin(os.clock() * 95) * 0.09
		pose.body = table.clone(pose.body)
		pose.body[1] += shiver * math.abs(state.way.Z) + shiver * 0.3
		pose.body[3] += shiver * math.abs(state.way.X)
	end
	local up = lifts[state.model]
	if up and os.clock() - up.at < LIFT then
		pose.body = table.clone(pose.body)
		pose.body[2] += up.height * math.sin(math.pi * (os.clock() - up.at) / LIFT)
	end
	for name, cf in Rig.solve(rig, pose) do
		rig.joints[name].instance.Transform = cf
	end
end

local function watch(model: Instance)
	if not model:IsA("Model") or states[model] then
		return
	end
	local root = model:WaitForChild("HumanoidRootPart", 10)
	if root and root:IsA("BasePart") then
		states[model] = {
			model = model,
			root = root,
			retry = 0,
			time = 0,
			hold = 0,
			way = Vector3.zAxis,
			side = 1,
			predicted = -math.huge,
		}
	end
end

-- from is where the blow came from; stop is how long the hit freezes. predicted marks your own blow, shown before the
-- server has confirmed it, so the confirmation does not play it twice
function HitReact.play(model: Model, kind: string?, from: Vector3, stop: number?, predicted: boolean?)
	local state = states[model]
	if not state then
		-- an enemy: it jerks at once, whether it staggers or flies is up to the server
		MobView.flinch(model, kind, from, stop, predicted)
		return
	end
	local now = os.clock()
	if predicted then
		state.predicted = now
	elseif now - state.predicted < 0.6 then
		return
	end
	local new = if kind and (LENGTH :: any)[kind] then kind else "light"
	-- a tap does not pick up somebody who is flying
	if
		state.kind
		and (RANK :: any)[new] < (RANK :: any)[state.kind]
		and state.time < (LENGTH :: any)[state.kind] * 0.7
	then
		return
	end
	local away = (state.root.Position - from) * Vector3.new(1, 0, 1)
	away = if away.Magnitude > 0.1 then away.Unit else -state.root.CFrame.LookVector
	state.way = state.root.CFrame:VectorToObjectSpace(away)
	state.side = -state.side
	state.kind, state.time, state.hold = new, 0, stop or 0.05
end

function HitReact.lift(at: Vector3, radius: number, height: number)
	for model, state in states do
		if ((state.root.Position - at) * Vector3.new(1, 0, 1)).Magnitude <= radius then
			lifts[model] = { at = os.clock(), height = height }
		end
	end
	MobView.lift(at, radius, height)
end

function HitReact.start()
	task.spawn(function()
		local folder = workspace:WaitForChild("Dummies")
		folder.ChildAdded:Connect(watch)
		folder.ChildRemoved:Connect(function(model)
			states[model :: Model] = nil
		end)
		for _, model in folder:GetChildren() do
			task.spawn(watch, model)
		end
	end)
	RunService.PreSimulation:Connect(function(dt: number)
		local eye = workspace.CurrentCamera.CFrame.Position
		dt *= (workspace:GetAttribute("LabSpeed") :: number?) or 1
		for _, state in states do
			if (state.root.Position - eye).Magnitude < FAR then
				step(state, dt)
			end
		end
	end)
end

return HitReact
