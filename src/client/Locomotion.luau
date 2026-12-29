--!strict
-- what one body does while it is not attacking: standing guard, idling, walking and running
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Gaits = require(Shared.Data.Gaits)
local Gait = require(Shared.Rules.Gait)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local Rig = require(script.Parent:WaitForChild("Rig"))

local WALK, RUN = 18, 36

export type Now = {
	style: Gaits.Style,
	-- the battle stance of the weapon in hand
	guard: any,
	-- the way to go as seen by the body, zero when standing
	way: Vector3,
	speed: number,
	sprint: boolean,
	grounded: boolean,
	-- nobody has been fighting for a while
	calm: boolean,
}
export type Mover = {
	ground: number,
	still: number,
	pace: number,
	ease: number,
	phase: number,
	way: Vector3,
	act: Gaits.Act?,
	actTime: number,
	actFrom: Rig.Pose?,
	nextAct: number,
	turn: number,
	style: Gaits.Style?,
	update: (Mover, Rig.Rig, Now, number) -> (Rig.Pose, number),
	-- where a dragged weapon touches the ground, as seen by the body
	scrape: Vector3?,
}

local Locomotion = {}

local function towards(x: number, goal: number, step: number): number
	return if x < goal then math.min(goal, x + step) else math.max(goal, x - step)
end

local function smooth(x: number): number
	return x * x * (3 - 2 * x)
end

local function standing(self: Mover, rig: Rig.Rig, now: Now, dt: number): Rig.Pose
	local guard = Rig.still(rig, now.guard)
	local breathe = math.sin(os.clock() * 2.2)
	guard.body, guard.chest = table.clone(guard.body), table.clone(guard.chest)
	guard.body[2] += breathe * 0.035
	guard.chest[1] += breathe * 1.5
	if self.ease <= 0 then
		return guard
	end
	local style = now.style
	local rest = Rig.pose(rig, Gait.rest(style, os.clock()))
	local act = self.act
	if act then
		self.actTime += dt
		if self.actTime >= act.duration then
			self.act, self.nextAct = nil, 5 + math.random() * 5
		else
			local pose = Rig.sample(rig, act, self.actTime, self.actFrom or rest)
			-- slips back into breathing instead of stopping on the last frame
			rest = Rig.blend(pose, rest, smooth(math.clamp(1 - (act.duration - self.actTime) / 0.5, 0, 1)))
		end
	elseif self.ease >= 1 and self.still >= 1 and #style.acts > 0 then
		self.nextAct -= dt
		if self.nextAct <= 0 then
			self.turn = self.turn % #style.acts + 1
			self.act, self.actTime, self.actFrom = style.acts[self.turn], 0, rest
		end
	end
	return Rig.blend(guard, rest, smooth(self.ease))
end

-- who floats has no feet to keep on the ground
local function steps(stride: Gaits.Stride, size: number, share: number, speed: number): (Gaits.Stride, number)
	if stride.hover then
		return stride, stride.rate * math.clamp(share, 0.45, 1.5)
	end
	return Gait.match(stride, size, speed)
end

-- a movement clip that ends in the middle of a run says where the legs are then, for whoever walks this body
local joined: { [Instance]: number } = setmetatable({}, { __mode = "k" }) :: any
function Locomotion.join(rig: Rig.Rig, phase: number)
	joined[rig.joints.Root.instance] = phase
end

local function update(self: Mover, rig: Rig.Rig, now: Now, dt: number): (Rig.Pose, number)
	-- who pushes against a wall stands
	local moving = now.way.Magnitude > 0.05 and now.speed > 1.2
	if self.style ~= now.style then
		self.style, self.act, self.turn, self.nextAct = now.style, nil, 0, 4
	end
	self.ground = towards(self.ground, if now.grounded then 1 else 0, dt * (if now.grounded then 9 else 12))
	self.still = towards(self.still, if moving then 0 else 1, dt * (if moving then 7 else 4.5))
	self.pace = towards(self.pace, if now.sprint then 1 else 0, dt * 4)
	self.ease = towards(self.ease, if now.calm then 1 else 0, dt * (if now.calm then 1.6 else 8))
	if (moving or not now.calm or not now.grounded) and self.act then
		self.act, self.nextAct = nil, 4 + math.random() * 3
	end
	if moving then
		self.way = self.way:Lerp(now.way.Unit, 1 - math.exp(-dt * 11))
	end

	Body6.loco(rig, {
		still = self.still,
		pace = self.pace,
		speed = now.speed,
		ahead = math.clamp((-self.way.Z - 0.6) * 5, 0, 1),
		loose = Gait.loose(now.style.walk) * (1 - self.pace) + Gait.loose(now.style.run) * self.pace,
		way = self.way,
		dt = dt,
	})
	local joint = rig.joints.Root.instance
	local from = joined[joint]
	if from then
		joined[joint] = nil
		if moving then
			self.phase, self.still, self.ground = from, 0, 1
			self.pace = if now.sprint then 1 else self.pace
		end
	end

	self.scrape = nil
	if self.still >= 1 then
		self.phase = 0.2
		return standing(self, rig, now, dt), self.ground
	end
	local style = now.style
	local share = now.speed / (WALK + (RUN - WALK) * self.pace)
	local size = math.clamp(share, 0.35, 1)
	local walk, slow = steps(style.walk, size, share, now.speed)
	local run, quick = steps(style.run, size, share, now.speed)
	self.phase += dt * (slow + (quick - slow) * self.pace)
	local x, z = self.way.X, self.way.Z
	local pose: Rig.Pose
	if self.pace < 1 then
		pose = Rig.pose(rig, Gait.step(walk, self.phase, x, z, size))
	end
	if self.pace > 0 then
		local fast = Rig.pose(rig, Gait.step(run, self.phase, x, z, size))
		pose = if self.pace < 1 then Rig.blend(pose, fast, smooth(self.pace)) else fast
		local drag = style.run.drag
		if drag and self.pace > 0.7 and self.still <= 0 and now.grounded then
			self.scrape = (pose.right * CFrame.new(0, 0, -drag)).Position
		end
	end
	if self.still > 0 then
		pose = Rig.blend(pose, standing(self, rig, now, dt), smooth(self.still))
	end
	return pose, self.ground
end

function Locomotion.new(): Mover
	return {
		ground = 1,
		still = 1,
		pace = 0,
		ease = 0,
		phase = 0,
		way = Vector3.new(0, 0, -1),
		actTime = 0,
		nextAct = 4,
		turn = 0,
		update = update,
	} :: any
end

return Locomotion
