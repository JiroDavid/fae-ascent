--!strict
-- the feet of every six block body on stairs and slopes: a layer of Body6, after the lean and before the head. A ray under
-- each foot finds the floor, the legs slide in and out as far as they can and the pelvis sinks for the lower one. Who
-- stands keeps his feet where they are while the body turns, until one has to step after it. The numbers are in
-- Rules/FootPlant
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local FootPlant = require(Shared.Rules.FootPlant)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local BodyFeet = {}

type Foot = {
	name: string,
	side: number,
	-- the last ray: where it went down, what it hit and how long ago
	x: number,
	z: number,
	age: number,
	floor: number?,
	normal: Vector3,
	part: BasePart?,
	-- added under the sole, and the way up the slope
	height: number,
	tilt: Vector3,
	-- where it stands, in the space of what it stands on: a ferry takes it along
	plant: CFrame?,
	on: BasePart?,
	-- 0 to 1 while it steps after the body
	step: number?,
	pace: number,
}

local FAR, NEAR = 80, 40
local STILL = 0.2
local TILT = 12
local LIFT = 0.28
local OFF = {
	[Enum.HumanoidStateType.Climbing] = true,
	[Enum.HumanoidStateType.Swimming] = true,
	[Enum.HumanoidStateType.Seated] = true,
	[Enum.HumanoidStateType.Dead] = true,
}
local AIR = {
	[Enum.HumanoidStateType.Freefall] = true,
	[Enum.HumanoidStateType.Jumping] = true,
}

-- the leg of a pose with its sole somewhere else: turned the short way from where it was, so a leg that need not move
-- stays exactly as it is drawn. Torsos and sole in the space of the root, twist in radians round its own length
function BodyFeet.leg(old: CFrame, before: CFrame, torso: CFrame, side: number, sole: Vector3, twist: number): CFrame
	local block = before.Rotation * old.Rotation
	local hip = torso * Vector3.new(0.5 * side, -1, 0)
	local line = sole - hip
	if line.Magnitude < 0.1 then
		return old
	end
	local from, way = -block.YVector, line.Unit
	local axis = from:Cross(way)
	local turn = if axis.Magnitude > 1e-5
		then CFrame.fromAxisAngle(axis.Unit, math.atan2(axis.Magnitude, from:Dot(way)))
		else CFrame.identity
	local slide = math.clamp(line.Magnitude - 2, FootPlant.IN, FootPlant.OUT)
	return (torso:ToObjectSpace(turn * block * CFrame.Angles(0, twist, 0) + hip + way * (slide + 1)))
end

local function new(name: string, side: number): Foot
	return {
		name = name,
		side = side,
		x = math.huge,
		z = math.huge,
		age = math.huge,
		normal = Vector3.yAxis,
		height = 0,
		tilt = Vector3.zero,
		pace = 1,
	}
end

-- it names every character there is, so all bodies share one for a moment
local params: RaycastParams? = nil
local madeAt = -math.huge
local function solid(): RaycastParams
	local now = os.clock()
	if params and now - madeAt < 0.5 then
		return params
	end
	local made = Fx.groundOnly(nil)
	made.IgnoreWater = true
	params, madeAt = made, now
	return made
end

local function look(foot: Foot, at: Vector3, level: number)
	local top = Vector3.new(at.X, level + FootPlant.UP + 0.05, at.Z)
	local hit = workspace:Raycast(top, Vector3.yAxis * (FootPlant.DOWN - FootPlant.UP - 0.1), solid())
	foot.x, foot.z, foot.age = at.X, at.Z, 0
	foot.floor = if hit then hit.Position.Y else nil
	foot.normal = if hit then hit.Normal else Vector3.yAxis
	foot.part = if hit and hit.Instance:IsA("BasePart") then hit.Instance else nil
end

local function wanted(at: Body6.Layer, state: { [string]: any }): number
	local hum = at.hum
	if hum then
		local now = hum:GetState()
		if hum.Health <= 0 or hum.Sit or OFF[now] then
			return 0
		end
		-- FloorMaterial is only known for the own body
		local air = AIR[now] or (at.mine and hum.FloorMaterial == Enum.Material.Air)
		state.air = if air then (state.air or 0) + at.dt else 0
		-- running down stairs he is off the ground for a moment again and again
		if state.air > 0.12 then
			return 0
		end
	end
	return FootPlant.share(at.kind, at.clip, at.pace)
end

local function yawOf(cf: CFrame): number
	return math.atan2(cf.ZVector.X, cf.ZVector.Z)
end

local function plantAt(foot: Foot, place: CFrame)
	local on = foot.part
	foot.on = on
	foot.plant = if on then on.CFrame:ToObjectSpace(place) else place
end

-- where a foot of somebody standing is held in the world, how far it is turned out of the clip and how high it steps
local function held(
	foot: Foot,
	other: Foot,
	place: Vector3,
	yaw: number,
	at: Body6.Layer,
	calm: boolean
): (Vector3, number, number)
	local plant = foot.plant
	if at.kind ~= "ground" or at.still <= 0 then
		foot.plant, foot.step = nil, nil
		return place, 0, 0
	end
	if not plant then
		if calm and foot.floor then
			plantAt(foot, CFrame.new(place) * CFrame.Angles(0, yaw, 0))
		end
		return place, 0, 0
	end
	local on = foot.on
	local kept = if on then on.CFrame * plant else plant
	local way = (place - kept.Position) * Vector3.new(1, 0, 1)
	local turned = FootPlant.wrap(yaw - yawOf(kept))
	if way.Magnitude > 3 then
		foot.plant, foot.step = nil, nil
		return place, 0, 0
	end
	local step, lift = foot.step, 0
	local far = way.Magnitude > 2 * FootPlant.FAR or math.abs(turned) > 2 * FootPlant.TURNED
	if not step and at.still >= 1 and FootPlant.steps(way.Magnitude, turned) and (far or not other.step) then
		step, foot.pace = 0, FootPlant.time(way.Magnitude, turned)
	end
	local x = 0
	if step then
		step = math.min(1, step + at.dt / foot.pace)
		x, lift = FootPlant.smooth(step), LIFT * math.sin(math.pi * step)
		if step >= 1 then
			plantAt(foot, CFrame.new(place) * CFrame.Angles(0, yaw, 0))
			step = nil
		end
	end
	foot.step = step
	-- walking off, the clip gets its feet back
	local hold = FootPlant.smooth(at.still) * (1 - x)
	return place - way * hold, -turned * hold, lift
end

local function clear(state: { [string]: any })
	state.share, state.stood, state.sink = 0, 0, 0
	local feet = state.feet :: { Foot }?
	if feet then
		for _, foot in feet do
			foot.plant, foot.step, foot.floor, foot.age = nil, nil, nil, math.huge
			foot.height, foot.tilt = 0, Vector3.zero
		end
	end
end

Body6.layer("BodyFeet", function(at: Body6.Layer, pose)
	local state = at.state
	local camera = workspace.CurrentCamera
	local far = if at.mine or not camera then 0 else (camera.CFrame.Position - at.root.Position).Magnitude
	if not state.feet then
		state.feet = { new("RL", 1), new("LL", -1) }
		clear(state)
	end
	local want = if far > FAR then 0 else wanted(at, state)
	local share = FootPlant.approach(state.share, want, if want > state.share then 11 else 18, at.dt)
	if far > FAR or (want == 0 and share < 0.01) then
		if state.share > 0 then
			clear(state)
		end
		return
	end
	local fresh = state.share <= 0
	state.share = share

	local feet = state.feet :: { Foot }
	local root, torso = at.root.CFrame, pose.cf.Torso
	local level = root.Position.Y + FootPlant.FLOOR + at.low
	local rose = level - (state.level or level)
	state.level = level
	-- the clip still moves the feet into place when he has just stopped
	state.stood = if at.kind == "ground" and at.still >= 1 then state.stood + at.dt else 0
	state.frame = (state.frame or 0) + 1
	-- the own body looks under both feet, others under one at a time and further off not every frame
	local turn = if at.mine then 0 elseif far < NEAR then state.frame % 2 + 1 else state.frame % 6 // 3 + 1
	local rays = at.mine or far < NEAR or state.frame % 3 == 0

	local soles: { Vector3 }, twists: { number } = { Vector3.zero, Vector3.zero }, { 0, 0 }
	local slides, carry = { 0, 0 }, { 1, 1 }
	local moved = false
	for i, foot in feet do
		local block = torso * pose.cf[foot.name]
		local drawn = block * Vector3.new(0, -1, 0)
		local place, twist, step = held(foot, feet[3 - i], root * drawn, yawOf(root * block), at, state.stood > STILL)
		foot.age += at.dt
		if rays and (turn == 0 or turn == i) then
			local off = math.max(math.abs(place.X - foot.x), math.abs(place.Z - foot.z))
			if off > 0.04 or foot.age > 0.25 then
				look(foot, place, level)
			end
		end
		local lift = math.max(0, drawn.Y - FootPlant.FLOOR) + step
		local stands = FootPlant.carries(lift)
		local floor = foot.floor
		local goal = FootPlant.under(if floor then floor - level else nil, lift)
		-- the root bobs over the steps, a foot that stands does not
		if math.abs(rose) < 1 then
			foot.height -= rose * stands * at.still
		end
		local up = root:VectorToObjectSpace(foot.normal)
		local x, rise, z = FootPlant.tilt(up.X, up.Y, up.Z)
		local slope = if floor then Vector3.new(x, rise, z) * stands else Vector3.zero
		if fresh then
			foot.height, foot.tilt = goal, slope
		else
			-- out of a step quicker than down to one
			local rate = if at.still >= 1 then 16 elseif goal > foot.height then 45 else 26
			foot.height = FootPlant.approach(foot.height, goal, rate, at.dt)
			foot.tilt = foot.tilt:Lerp(slope, 1 - math.exp(-TILT * at.dt))
		end
		local sole = drawn
			+ root:VectorToObjectSpace(place - root * drawn) * share
			+ (foot.tilt + Vector3.yAxis * (foot.height + step)) * share
		moved = moved or (sole - drawn).Magnitude > 0.004 or math.abs(twist) > 0.01
		soles[i], twists[i], carry[i] = sole, math.clamp(twist, -0.8, 0.8) * share, stands
		slides[i] = (sole - torso * Vector3.new(0.5 * foot.side, -1, 0)).Magnitude - 2
	end
	local sink = FootPlant.sink(slides[1], slides[2], carry[1], carry[2])
	state.sink = if fresh then sink else FootPlant.approach(state.sink, sink, 18, at.dt)
	if not moved and math.abs(state.sink) < 0.004 then
		return
	end
	local lower = torso - Vector3.yAxis * state.sink
	Body6.turn(pose, lower, 0)
	for i, foot in feet do
		pose.cf[foot.name] = BodyFeet.leg(pose.cf[foot.name], torso, lower, foot.side, soles[i], twists[i])
	end
end)

return BodyFeet
