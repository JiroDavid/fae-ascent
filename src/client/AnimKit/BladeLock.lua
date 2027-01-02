--!nonstrict
--[[
	BladeLock: stops a held weapon rolling around its own long axis.

	Runs after the animation has posed the rig and corrects ONLY the roll of the
	weapon in the hand. Where the blade points, and where the hand is, never change.

	local lock = BladeLock.new(character, gripMotor, {
		bladeAxis = Vector3.new(0, 1, 0), -- hilt to tip, in the weapon part's own space
		edgeAxis  = Vector3.new(0, 0, 1), -- cutting edge, same space
		doubleEdged = true,               -- false for katana, scythe, single-edged blades
	})
	lock:setMode("thrust") -- from the START of the wind-up until the blade is pulled back
	lock:setMode("slash")  -- edge leads the cut
	lock:setMode("free")   -- eases back to whatever the animation has
	lock:destroy()

	Client only. gripMotor must be the Motor6D whose Part1 is the weapon.
]]

local BladeLock = {}
BladeLock.__index = BladeLock

local EPS = 1e-5

-- Carry v along the shortest arc from one direction to another: adds zero roll.
local function transport(v, from, to)
	local axis = from:Cross(to)
	local s = axis.Magnitude
	if s < EPS then
		return v
	end
	return CFrame.fromAxisAngle(axis / s, math.atan2(s, from:Dot(to))):VectorToWorldSpace(v)
end

local function flatten(v, axis)
	local p = v - axis * v:Dot(axis)
	local m = p.Magnitude
	return if m > EPS then p / m else nil
end

-- Angle that turns a into b around axis, in (-pi, pi].
local function signedAngle(a, b, axis)
	return math.atan2(a:Cross(b):Dot(axis), a:Dot(b))
end

local function steer(edge, want, axis, maxStep, doubleEdged)
	local angle = signedAngle(edge, want, axis)
	if doubleEdged then
		-- either edge will do, so never turn more than a quarter
		if angle > math.pi / 2 then
			angle -= math.pi
		elseif angle < -math.pi / 2 then
			angle += math.pi
		end
	end
	angle = math.clamp(angle, -maxStep, maxStep)
	return CFrame.fromAxisAngle(axis, angle):VectorToWorldSpace(edge)
end

-- Pure step, kept separate so it can be tested outside Studio.
function BladeLock.advance(edge, prevDir, dir, rawEdge, tipVelocity, mode, opts, dt)
	edge = flatten(transport(edge, prevDir, dir), dir) or rawEdge
	if mode == "slash" then
		local want = flatten(tipVelocity, dir)
		if want and tipVelocity.Magnitude > opts.minTipSpeed then
			edge = steer(edge, want, dir, opts.slashTurnRate * dt, opts.doubleEdged)
		end
	elseif mode == "free" then
		edge = steer(edge, rawEdge, dir, opts.freeTurnRate * dt, opts.doubleEdged)
	end
	return edge -- "thrust": carried only, so the blade cannot roll
end

function BladeLock.correction(rawEdge, edge, dir)
	return signedAngle(rawEdge, edge, dir)
end

local function jointRelative(motor)
	return motor.C0 * motor.Transform * motor.C1:Inverse()
end

-- Joints from the weapon up to HumanoidRootPart, using this frame's Transforms.
local function buildChain(character, grip)
	local root = character:WaitForChild("HumanoidRootPart")
	local byPart1 = {}
	for _, d in character:GetDescendants() do
		if d:IsA("Motor6D") and d.Part1 then
			byPart1[d.Part1] = d
		end
	end
	local chain, part = {}, grip.Part0
	while part ~= root do
		local m = byPart1[part]
		assert(m, "BladeLock: no Motor6D leads to " .. part:GetFullName()
			.. ". If this rig uses AnimationConstraint joints, adapt buildChain.")
		table.insert(chain, 1, m)
		part = m.Part0
	end
	return chain
end

function BladeLock.new(character, grip, opts)
	assert(grip:IsA("Motor6D"), "BladeLock: the weapon grip must be a Motor6D")
	local self = setmetatable({
		grip = grip,
		chain = buildChain(character, grip),
		mode = "free",
		opts = {
			bladeAxis = opts.bladeAxis.Unit,
			edgeAxis = opts.edgeAxis.Unit,
			doubleEdged = opts.doubleEdged == true,
			bladeLength = opts.bladeLength or 5,
			minTipSpeed = opts.minTipSpeed or 12, -- studs/s
			slashTurnRate = opts.slashTurnRate or math.rad(900),
			freeTurnRate = opts.freeTurnRate or math.rad(360),
		},
	}, BladeLock)
	-- PreSimulation runs after the Animator has written Motor6D.Transform
	self.conn = game:GetService("RunService").PreSimulation:Connect(function(dt)
		self:_step(dt)
	end)
	return self
end

function BladeLock:setMode(mode)
	assert(mode == "thrust" or mode == "slash" or mode == "free", "BladeLock: bad mode")
	self.mode = mode
end

function BladeLock:_step(dt)
	local grip, o = self.grip, self.opts
	if not grip.Parent or dt <= 0 then
		return
	end
	local cf = CFrame.identity
	for _, m in self.chain do
		cf *= jointRelative(m)
	end
	cf *= jointRelative(grip)

	local dir = cf:VectorToWorldSpace(o.bladeAxis)
	local rawEdge = flatten(cf:VectorToWorldSpace(o.edgeAxis), dir)
	if not rawEdge then
		return
	end
	local tip = cf.Position + dir * o.bladeLength
	if not self.edge then
		self.edge, self.dir, self.tip = rawEdge, dir, tip
	end
	self.edge = BladeLock.advance(
		self.edge, self.dir, dir, rawEdge, (tip - self.tip) / dt, self.mode, o, dt)
	self.dir, self.tip = dir, tip

	local roll = BladeLock.correction(rawEdge, self.edge, dir)
	if math.abs(roll) > 1e-4 then
		local axisInJoint = grip.C1:VectorToObjectSpace(o.bladeAxis)
		grip.Transform *= CFrame.fromAxisAngle(axisInJoint, roll)
	end
end

function BladeLock:destroy()
	self.conn:Disconnect()
end

return BladeLock
