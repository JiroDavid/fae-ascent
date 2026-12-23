--!strict
-- the effects of the zephyrin kit. Data/Kits/zephyrin.luau names them (fx = "touch") and Casts.luau calls them, for your
-- own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the look: air that has been drawn on with a fine pen. A thrust is one hair line and the rings of air it went through, a
-- cut is a thin double curve, and what is left over is a few leaves. Lines are bright and narrow, nothing glows wide.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local JADE = Color3.fromRGB(56, 184, 112)
local MINT = Color3.fromRGB(150, 240, 184)
local PALE = Color3.fromRGB(226, 255, 236)
local MOSS = Color3.fromRGB(30, 112, 72)
local MATTE = Enum.Material.SmoothPlastic
local rad = math.rad

local zephyrin = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

-- like task.delay, but in step with the lab's slow motion
local function after(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

-- fewer loose pieces for somebody else's move
local function some(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.5)
end

-- runs every frame for some seconds, then or when the move ends early calls done once
local function during(c: Context, seconds: number, run: (number) -> (), done: () -> ())
	local passed, over = 0, false
	local link: RBXScriptConnection
	local function stop()
		if not over then
			over = true
			link:Disconnect()
			done()
		end
	end
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * c.speed
		if passed >= seconds or not c.root.Parent then
			stop()
		else
			run(passed)
		end
	end)
	c.cleanup(stop)
end

local function chest(c: Context): CFrame
	return c.cf * CFrame.new(0.5, 0.7, 0)
end

-- the caster's facing, standing on the ground
local function ground(c: Context, up: number): CFrame
	return CFrame.new(c.floor + Vector3.new(0, up, 0)) * c.cf.Rotation
end

local function towards(from: Vector3, to: Vector3): CFrame
	local steep = math.abs((to - from).Unit.Y) > 0.98
	return CFrame.lookAt(from, to, if steep then Vector3.xAxis else Vector3.yAxis)
end

-- a hair line that is pointed at both ends, from cf forwards. It stands, then shoots out of its own front
local function line(
	cf: CFrame,
	length: number,
	width: number,
	colour: Color3,
	stay: number,
	time: number,
	clear: number?
)
	local p = Fx.neon(Vector3.new(width, width, length), cf * CFrame.new(0, 0, -length / 2), colour)
	p.Transparency = clear or 0
	local round = Instance.new("SpecialMesh")
	round.MeshType = Enum.MeshType.Sphere
	round.Parent = p
	Fx.fade(p, time, {
		CFrame = cf * CFrame.new(0, 0, -length * 0.8),
		Size = Vector3.new(width * 0.15, width * 0.15, length * 0.7),
	}, stay)
end

-- the ring of air a point leaves behind when it goes through: it stands across cf and opens. from and to are widths,
-- the mesh itself is scaled by its radius
local function hoop(cf: CFrame, from: number, to: number, colour: Color3, time: number, wait: number?)
	local across = cf * CFrame.Angles(rad(90), 0, 0)
	from, to = from / 2, to / 2
	local p = Fx.mesh("fx_ring", across, Vector3.new(from, 1.6, from), colour)
	if p then
		p.Transparency = 0.12
		local turned = across * CFrame.new(0, 0.5, 0)
		Fx.morph(p, "fx_ring", turned, Vector3.new(to, 0.4, to), time, wait or 0.04)
	end
end

-- a leaf on the wind: it is thrown, turns over and is gone
local function leaf(c: Context, from: Vector3, way: Vector3, size: number, time: number)
	local turn = CFrame.Angles(between(-3, 3), between(-3, 3), between(-3, 3))
	local colour = if math.random() < 0.35 then MINT else JADE
	local p = Fx.mesh("fx_leaf", CFrame.new(from) * turn, size, colour, MATTE)
	if not p then
		return
	end
	local half = CFrame.new(from + way * 0.75) * turn * CFrame.Angles(1.6, 0.9, 0)
	local at, scale = Fx.fit("fx_leaf", half, size)
	local info = TweenInfo.new(time * 0.45 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(p, info, { CFrame = at, Size = scale }):Play()
	after(c, time * 0.45, function()
		local rest = CFrame.new(from + way + Vector3.new(between(-0.6, 0.6), -0.9, between(-0.6, 0.6)))
		Fx.morph(p, "fx_leaf", rest * turn * CFrame.Angles(3, 2, 0.8), size * 0.5, time * 0.55)
	end)
end

local function leaves(c: Context, at: CFrame, count: number, wide: number, far: number)
	for i = 1, some(c, count) do
		local out = CFrame.Angles(0, 0, rad(i * 137)) * Vector3.new(between(0.4, 1) * wide, 0, 0)
		leaf(
			c,
			at.Position,
			at:VectorToWorldSpace(out + Vector3.new(0, 0.4, -between(0.4, 1) * far)),
			between(0.45, 0.8),
			0.6
		)
	end
end

-- a thrust: a pale core in a green line, and the rings of air along it, each one wider and a moment later
local function lance(c: Context, cf: CFrame, length: number, rings: number, size: number)
	line(cf, length, 0.34 * size, JADE, 0.06, 0.2, 0.15)
	line(cf * CFrame.new(0, 0, -length * 0.1), length, 0.13 * size, PALE, 0.08, 0.16)
	for i = 1, rings do
		after(c, 0.012 * i, function()
			local at = cf * CFrame.new(0, 0, -length * (0.3 + 0.6 * i / rings))
			local wide = (0.7 + 0.55 * i) * size
			hoop(at, wide * 0.45, wide, if i == rings then MINT else JADE, 0.24)
		end)
	end
end

-- a cut: two thin curves close together, the outer one paler, sweeping on through the blow.
-- tilt rolls it (right side up), way is 1 for right to left and -1 for left to right
local function curve(cf: CFrame, radius: number, tilt: number, way: number, stay: number, time: number)
	local base = cf * CFrame.Angles(0, 0, rad(tilt))
	local layers = {
		{ size = 1, thick = 0.9, colour = JADE, turn = 30, clear = 0.15 },
		{ size = 1.07, thick = 0.4, colour = PALE, turn = 22, clear = 0 },
		{ size = 0.8, thick = 0.5, colour = MINT, turn = 44, clear = 0.35 },
	}
	for _, layer in layers do
		local from = base * CFrame.Angles(0, rad(-layer.turn * way), 0)
		local to = base * CFrame.Angles(0, rad((50 - layer.turn) * way), 0)
		local r = radius * layer.size
		-- squeezed along the depth, so it is a line and not a blade of light
		local p = Fx.mesh("fx_slash", from, Vector3.new(r, layer.thick, r), layer.colour)
		if p then
			p.Transparency = layer.clear
			Fx.morph(p, "fx_slash", to, Vector3.new(r * 1.06, 0.15, r * 1.02), time, stay)
		end
	end
end

-- a flat breath over the ground
local function breath(at: Vector3, from: number, to: number, time: number, clear: number?)
	local cf = CFrame.new(at + Vector3.new(0, 0.15, 0)) * CFrame.Angles(0, between(0, 6), 0)
	local p = Fx.mesh("fx_gust", cf, Vector3.new(from, 1.4, from), MINT)
	if p then
		p.Transparency = clear or 0.55
		Fx.morph(p, "fx_gust", cf * CFrame.Angles(0, 1.8, 0), Vector3.new(to, 0.5, to), time)
	end
end

-- a stroke of wind that runs round an upright axis: from and to are angle, radius and height
local function swirl(
	c: Context,
	axis: CFrame,
	from: { number },
	to: { number },
	length: number,
	width: number,
	time: number
)
	local p = Fx.neon(Vector3.new(width, width, length), axis, if math.random() < 0.4 then PALE else MINT)
	local round = Instance.new("SpecialMesh")
	round.MeshType = Enum.MeshType.Sphere
	round.Parent = p
	p.Transparency = 1
	during(c, time, function(t)
		local x = t / time
		local a, r, y =
			from[1] + (to[1] - from[1]) * x, from[2] + (to[2] - from[2]) * x, from[3] + (to[3] - from[3]) * x
		local at = axis * CFrame.Angles(0, a, 0) * CFrame.new(0, y, -r)
		-- along its way, a little up or down with it
		local steep = math.atan2(to[3] - from[3], math.abs(to[1] - from[1]) * math.max(r, 1))
		p.CFrame = at * CFrame.Angles(0, rad(90), 0) * CFrame.Angles(steep, 0, 0)
		p.Transparency = 0.1 + 0.9 * math.abs(x * 2 - 1) ^ 3
	end, function()
		p:Destroy()
	end)
end

-- what the point leaves on a body: a needle straight through it, a ring of air round the wound, a leaf or two
function zephyrin.impact(at: Vector3, from: Vector3, heavy: boolean)
	local look = towards(from, Vector3.new(at.X, from.Y, at.Z))
	local size = if heavy then 1.5 else 1
	local spot = CFrame.new(at) * look.Rotation * CFrame.new(between(-0.3, 0.5), between(0.3, 1), 0.7)
	local through = spot * CFrame.Angles(rad(between(-14, 14)), rad(between(-16, 16)), 0)
	line(through * CFrame.new(0, 0, 1.6 * size), 4.6 * size, 0.2 * size, PALE, 0.05, 0.16)
	hoop(spot, 0.6 * size, 2.2 * size, MINT, 0.22)
	if heavy then
		hoop(spot * CFrame.new(0, 0, -0.8), 1, 4.6, JADE, 0.3)
	end
	-- fine strokes thrown on past the body, never back at the camera
	for i = 1, if heavy then 5 else 3 do
		local turn = spot * CFrame.Angles(0, 0, rad(i * 137)) * CFrame.Angles(0, rad(-between(40, 65)), 0)
		line(turn * CFrame.new(0, 0, -0.7), between(1, 1.9) * size, 0.09, MINT, 0.03, 0.2)
	end
end

---------------------------------------------------------------- the combo

function zephyrin.touch(c: Context)
	lance(c, chest(c) * CFrame.new(0.1, 0.1, -3.2), 7.5, 1, 1)
end

-- up out of the lunge, from low on the left to high on the right
function zephyrin.flick(c: Context)
	curve(chest(c) * CFrame.new(-0.3, 0.3, -1), 5.6, 46, -1, 0.07, 0.2)
end

-- from under the guard: the ground breathes out and the line climbs
function zephyrin.under(c: Context)
	breath(c.floor + c.cf.LookVector * 1.5, 1.4, 4.2, 0.35)
	lance(c, c.cf * CFrame.new(0.6, -0.5, -3.4) * CFrame.Angles(rad(17), 0, 0), 8, 2, 1)
end

function zephyrin.two(c: Context)
	if c.index == 1 then
		lance(c, chest(c) * CFrame.new(0.1, 1.1, -3) * CFrame.Angles(rad(-15), 0, 0), 7, 1, 1)
	else
		lance(c, chest(c) * CFrame.new(0.2, -0.1, -3.6), 9, 2, 1.1)
	end
end

-- the turn on one foot winds a thread of air round her
function zephyrin.turn(c: Context)
	local axis = ground(c, 0)
	for i = 1, some(c, 5) do
		after(c, i * 0.03, function()
			local a = i * 1.26
			swirl(c, axis, { a, 1.9, 0.4 + i * 0.5 }, { a + 4.2, 2.3, 2 + i * 0.7 }, 2.4, 0.12, 0.3)
		end)
	end
end

function zephyrin.arabesque(c: Context)
	local cf = chest(c) * CFrame.new(0.1, -0.1, -4)
	lance(c, cf, 12, 3, 1.35)
	leaves(c, cf * CFrame.new(0, 0, -4), 6, 2.6, 6)
	breath(c.floor + c.cf.LookVector * 2, 1.2, 4.6, 0.4)
end

---------------------------------------------------------------- Q: skylark thrust

-- light runs up the blade she salutes with
function zephyrin.salute(c: Context)
	after(c, 0.05, function()
		local hand, tip = c.hand().Position, c.tip()
		line(towards(hand, tip), (tip - hand).Magnitude * 1.15, 0.16, PALE, 0.07, 0.2)
	end)
	breath(c.floor, 1, 3.4, 0.4)
end

function zephyrin.leave(c: Context)
	breath(c.floor, 1.6, 6, 0.4)
	hoop(c.cf * CFrame.new(0, 0, -1), 0.8, 3.4, MINT, 0.28)
end

-- she is a bird for three frames: two long wings open behind the point
function zephyrin.skylark(c: Context)
	local cf = c.cf * CFrame.new(0.4, 0.6, -3)
	lance(c, cf, 14, 4, 1.4)
	for _, side in { -1, 1 } do
		local wing = cf * CFrame.new(side * 0.5, 0.2, -0.5) * CFrame.Angles(0, 0, rad(side * 24))
		for i = 1, 3 do
			local feather = wing * CFrame.Angles(0, rad(-side * (118 - i * 13)), 0)
			line(feather, 6.6 - i * 1.2, 0.26 - i * 0.04, if i == 1 then PALE else MINT, 0.07, 0.26)
		end
	end
	leaves(c, cf * CFrame.new(0, 0, -5), 7, 3, 7)
end

function zephyrin.land(c: Context)
	breath(c.floor + c.cf.LookVector * 1.6, 1.4, 4.4, 0.35)
end

---------------------------------------------------------------- E: hundred petals

type Flower = { petals: { { part: MeshPart, at: CFrame, turn: number } }, cf: CFrame }
local flowers: { [Model]: Flower } = setmetatable({}, { __mode = "k" }) :: any
local PETAL = Vector3.new(2.6, 1, 2.1)

local function wither(flower: Flower)
	for _, petal in flower.petals do
		if petal.part.Parent then
			Fx.morph(petal.part, "fx_leaf", petal.at, PETAL * 0.3, 0.25)
		end
	end
	table.clear(flower.petals)
end

-- every touch leaves two petals hanging in the air, five of them make the flower
function zephyrin.petal(c: Context)
	local reach = 1 + c.reach
	local flower = flowers[c.char]
	if c.index == 1 or not flower then
		if flower then
			wither(flower)
		end
		local made: Flower = { petals = {}, cf = c.cf * CFrame.new(0.9, 1.1, -9 * reach) }
		flowers[c.char], flower = made, made
		c.cleanup(function()
			wither(made)
		end)
	end
	local heart = flower.cf
	local lean = rad(c.index * 72)
	local from = chest(c) * CFrame.new(math.sin(lean) * 0.7, math.cos(lean) * 0.7, -3)
	local to = heart * CFrame.new(math.sin(lean) * 1.1, math.cos(lean) * 1.1, 0)
	lance(c, towards(from.Position, to.Position), 6.5, 1, 0.9)
	for i = 0, 1 do
		local turn = rad(c.index * 36 + i * 180)
		-- a petal stands out from the heart like the hand of a clock, its tip bent towards us
		local at = heart * CFrame.Angles(0, 0, turn) * CFrame.new(0, 1.7, 0) * CFrame.Angles(rad(74), 0, 0)
		local part = Fx.mesh("fx_leaf", at, PETAL * 0.25, if i == 0 then MINT else JADE)
		if part then
			part.Transparency = 0.12
			local goal, size = Fx.fit("fx_leaf", at, PETAL)
			local info = TweenInfo.new(0.12 / c.speed, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
			TweenService:Create(part, info, { CFrame = goal, Size = size }):Play()
			table.insert(flower.petals, { part = part, at = at, turn = turn })
		end
	end
end

-- the point draws its circle and the flower turns with it
function zephyrin.circle(c: Context)
	local flower = flowers[c.char]
	if not flower then
		return
	end
	for _, petal in flower.petals do
		local at = flower.cf
			* CFrame.Angles(0, 0, petal.turn - rad(72))
			* CFrame.new(0, 1.3, 0)
			* CFrame.Angles(rad(60), 0, 0)
		petal.at, petal.turn = at, petal.turn - rad(72)
		local goal, size = Fx.fit("fx_leaf", at, PETAL * 0.9)
		local info = TweenInfo.new(0.3 / c.speed, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		TweenService:Create(petal.part, info, { CFrame = goal, Size = size }):Play()
	end
end

-- through the heart of it, and all petals fly
function zephyrin.bloom(c: Context)
	local flower = flowers[c.char]
	flowers[c.char] = nil
	local heart = if flower then flower.cf else c.cf * CFrame.new(0.9, 1.1, -9)
	local from = chest(c) * CFrame.new(0, 0.2, -3)
	lance(c, towards(from.Position, heart.Position), 15, 4, 1.4)
	if flower then
		for i, petal in flower.petals do
			local out = heart * CFrame.Angles(0, 0, petal.turn + 0.5) * CFrame.new(0, 5.2 + (i % 3), -2.5 - i % 4)
			Fx.morph(petal.part, "fx_leaf", out * CFrame.Angles(rad(30), rad(i * 50), 0), PETAL * 0.7, 0.5, 0.05)
		end
		table.clear(flower.petals)
	end
	hoop(heart, 1.2, 6, PALE, 0.32)
	leaves(c, heart, 14, 6, 5)
	Fx.flare(heart.Position, MINT, 3.4, 0.14)
end

---------------------------------------------------------------- R: gathering gale

-- the air of the whole circle starts to run inwards, faster the closer it gets
function zephyrin.gather(c: Context)
	local reach = 1 + c.reach
	local axis = ground(c, 0)
	for i = 1, some(c, 20) do
		after(c, 0.012 * i, function()
			local a = i * 2.4
			local y = between(0.4, 3.6)
			swirl(c, axis, { a, 17 * reach, y }, { a + 3.4, 3, y + 0.6 }, 4.2, 0.17, 0.34)
		end)
	end
	-- the edge of the circle it takes, seen for a moment
	local rim = Fx.mesh("fx_ring", axis * CFrame.new(0, 0.2, 0), Vector3.new(20 * reach, 1.5, 20 * reach), MINT)
	if rim then
		rim.Transparency = 0.5
		Fx.morph(rim, "fx_ring", axis * CFrame.new(0, 0.4, 0), Vector3.new(4, 2, 4), 0.42)
	end
end

-- shut: a knot of air tightens round her and stands as one upright line
function zephyrin.shut(c: Context)
	local axis = ground(c, 0)
	for i = 0, 2 do
		local at = axis * CFrame.new(0, 1.2 + i * 1.5, 0) * CFrame.Angles(rad(8), 0, rad(-6 + i * 6))
		local knot = Fx.mesh("fx_ring", at, Vector3.new(6.4 - i, 2, 6.4 - i), if i == 1 then PALE else MINT)
		if knot then
			knot.Transparency = 0.15
			Fx.morph(knot, "fx_ring", at, Vector3.new(2.1, 2, 2.1), 0.26, 0.03)
		end
	end
	local foot = (axis * CFrame.new(0.6, 3.4, -1.6)).Position
	line(towards(foot, foot + Vector3.yAxis), 9, 0.2, PALE, 0.1, 0.3)
	-- a slow thread keeps running while she holds it
	for i = 1, some(c, 6) do
		after(c, i * 0.04, function()
			swirl(c, axis, { i * 1.7, 3, 0.5 + i * 0.5 }, { i * 1.7 + 4, 2.4, 1 + i * 0.6 }, 2.6, 0.13, 0.26)
		end)
	end
end

-- the bow lets go of it
function zephyrin.release(c: Context)
	local reach = 1 + c.reach
	local axis = ground(c, 0.4)
	curve(c.cf * CFrame.new(0.4, 0.6, -0.6), 6.4, -62, 1, 0.08, 0.24)
	Fx.shock(c.floor, 15 * reach, JADE, 0.45)
	breath(c.floor, 3, 15 * reach, 0.5, 0.7)
	local count = some(c, 12)
	for i = 1, count do
		-- not straight back, there is the camera
		local a = -145 + 290 * (i - 0.5) / count
		local out = axis * CFrame.Angles(0, rad(a), 0) * CFrame.new(0, 0, -3) * CFrame.Angles(rad(between(4, 16)), 0, 0)
		line(out, between(6, 9) * reach, 0.24, if i % 3 == 0 then PALE else MINT, 0.05, 0.3)
	end
	leaves(c, axis * CFrame.new(0, 1.5, -3), 12, 7, 8)
end

---------------------------------------------------------------- C: cyclone

-- a screw of air follows the blade from the ground to over her head
function zephyrin.wind(c: Context)
	local axis = ground(c, 0)
	for i = 1, some(c, 12) do
		after(c, 0.028 * i, function()
			local a, y = i * 0.62, 0.3 + i * 0.42
			swirl(c, axis, { a, 4.4 - i * 0.16, y }, { a + 3, 3.4 - i * 0.12, y + 1 }, 3.4, 0.17, 0.32)
		end)
	end
	breath(c.floor, 2, 5.5, 0.5)
end

-- she points, and it goes where she points: it grows on the way until the real one stands there
function zephyrin.send(c: Context)
	local shape = c.move.shape :: any
	local far = shape.ahead or 13
	local start = ground(c, 0) * CFrame.new(0.6, 0, -4)
	lance(c, chest(c) * CFrame.new(0.3, 0.7, -3.6) * CFrame.Angles(rad(4), 0, 0), 10, 3, 1.2)
	for i, look in
		{
			{ name = "fx_tornado", colour = JADE, clear = 0.45, wide = 1 },
			{ name = "fx_funnel", colour = PALE, clear = 0.75, wide = 0.75 },
		}
	do
		local twister = Fx.mesh(look.name, start, 0.5, look.colour)
		if twister then
			twister.Transparency = look.clear
			during(c, 0.42, function(t)
				local x = 1 - (1 - t / 0.42) ^ 2
				local wide = (0.8 + 3.2 * x) * look.wide
				local at = start
					* CFrame.new(0, 0, -(far - 4) * x)
					* CFrame.Angles(0, t * (if i == 1 then 16 else -11), 0)
				twister.CFrame, twister.Size = Fx.fit(look.name, at, Vector3.new(wide, 1 + 5 * x, wide))
			end, function()
				Fx.fade(twister, 0.3, {})
			end)
		end
	end
	for i = 1, some(c, 5) do
		after(c, i * 0.05, function()
			breath((start * CFrame.new(0, 0, -(far - 4) * i / 5)).Position, 1, 3.6, 0.35, 0.65)
		end)
	end
end

---------------------------------------------------------------- X: heaven's edge

-- the ground the ultimate really hits: ahead and range in Data/Kits/zephyrin.luau
local AHEAD, WIDE = 12, 18

-- the light turns cool and clear on the caster's own screen, and always comes back
local function clearing(c: Context, time: number)
	if not c.mine then
		return
	end
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name, grade.Parent = "ZephyrinSky", Lighting
	TweenService:Create(grade, TweenInfo.new(0.5 / c.speed), {
		Contrast = 0.05,
		Saturation = -0.28,
		TintColor = Color3.fromRGB(204, 238, 220),
	}):Play()
	local lifted = false
	local function lift()
		if lifted then
			return
		end
		lifted = true
		TweenService:Create(grade, TweenInfo.new(0.3 / c.speed), {
			Contrast = 0,
			Saturation = 0,
			TintColor = Color3.new(1, 1, 1),
		}):Play()
		after(c, 0.35, function()
			grade:Destroy()
		end)
	end
	after(c, time, lift)
	c.cleanup(lift)
end

-- a wheel of cloud opens over the place where it will come down
function zephyrin.heaven(c: Context)
	clearing(c, 2.8)
	zephyrin.salute(c)
	local axis = ground(c, 0) * CFrame.new(0, 25, -AHEAD)
	for i, look in { { MINT, 0.72, 15, 0.9 }, { PALE, 0.6, 9, 1.6 }, { JADE, 0.7, 19, 0.55 } } do
		local wheel = Fx.mesh("fx_gust", axis, 1, look[1] :: Color3)
		if wheel then
			local clear, wide, pace = look[2] :: number, look[3] :: number, look[4] :: number
			wheel.Transparency = 1
			during(c, 2.77, function(t)
				local open = math.min(t / 0.9, 1)
				wheel.Transparency = 1 - (1 - clear) * open
				local at = axis * CFrame.new(0, i * 0.8, 0) * CFrame.Angles(0, t * pace * 2.4, 0)
				wheel.CFrame, wheel.Size = Fx.fit("fx_gust", at, Vector3.new(wide, 5, wide) * (0.5 + 0.5 * open))
			end, function()
				-- the thrust blows the sky open
				Fx.morph(wheel, "fx_gust", axis * CFrame.Angles(0, 2, 0), Vector3.new(wide * 2, 1, wide * 2), 0.6)
			end)
		end
	end
end

function zephyrin.lift(c: Context)
	local axis = ground(c, 0)
	breath(c.floor, 2, 8, 0.5)
	for i = 1, some(c, 14) do
		after(c, 0.03 * i, function()
			local a = i * 1.1
			swirl(c, axis, { a, 3.6, 0.2 + i * 0.35 }, { a + 3.6, 2.4, 3 + i * 0.4 }, 3.4, 0.16, 0.42)
		end)
	end
end

-- the sky comes down to the raised point
function zephyrin.peak(c: Context)
	local tip = c.tip()
	line(towards(tip, tip + Vector3.yAxis), 18, 0.26, PALE, 0.22, 0.25)
	for i = 1, 3 do
		after(c, i * 0.05, function()
			hoop(
				CFrame.new(tip + Vector3.yAxis * (12 - i * 3.5)) * CFrame.Angles(rad(90), 0, 0),
				3.6 - i * 0.7,
				0.6,
				MINT,
				0.3
			)
		end)
	end
	Fx.flare(tip, PALE, 3, 0.2)
end

-- the storm stands on the ground: upright strokes that run round the middle until the last thrust
function zephyrin.plunge(c: Context)
	local reach = 1 + c.reach
	local middle = ground(c, 0) * CFrame.new(0, 0, -AHEAD)
	local spot = middle.Position
	line(towards(spot + Vector3.yAxis * 26, spot), 27, 0.7, MINT, 0.08, 0.3, 0.1)
	line(towards(spot + Vector3.yAxis * 26, spot), 27, 0.26, PALE, 0.12, 0.26)
	Fx.shock(spot, WIDE * reach, JADE, 0.5)
	breath(spot, 4, WIDE * reach, 0.6, 0.7)
	for i = 1, 3 do
		hoop(
			CFrame.new(spot + Vector3.yAxis * i * 4) * CFrame.Angles(rad(90), 0, 0),
			1.5,
			3 + i * 1.8,
			MINT,
			0.35,
			i * 0.03
		)
	end
	leaves(c, middle * CFrame.new(0, 1.5, 0) * CFrame.Angles(rad(90), 0, 0), 14, 9, 6)
	-- hit1 at f94 to hit4 at f166
	local stands = 1.2
	for i = 1, some(c, 26) do
		after(c, stands * (i - 1) / some(c, 26) * 0.85, function()
			local a = i * 2.4
			local r = between(9, 14) * reach
			swirl(c, middle, { a, r, between(0.5, 3) }, { a + 2.6, r * 0.7, between(5, 12) }, between(5, 8), 0.2, 0.45)
		end)
	end
end

-- she cuts it from one side, and the wind repeats the cut further in
function zephyrin.cross(c: Context)
	local first = c.index == 2
	local tilt, way = if first then 8 else 58, if first then -1 else 1
	curve(chest(c) * CFrame.new(0, 0.4, -1), 7, tilt, way, 0.08, 0.24)
	for i = 1, 2 do
		after(c, i * 0.055, function()
			local at = c.cf * CFrame.new(0, 1.2 + i * 0.6, -3 - i * 4.5)
			curve(at, 7 + i * 2, tilt * (1 - i * 0.15), way, 0.07, 0.26)
		end)
	end
end

-- all of it stops, only the blade shines
function zephyrin.still(c: Context)
	for i = 1, some(c, 8) do
		local a = i * 0.8
		local axis = c.cf * CFrame.new(0.9, 0.6, -2.4)
		local from = axis * CFrame.Angles(0, 0, a) * CFrame.new(between(2.4, 3.6), 0, 0)
		after(c, i * 0.02, function()
			line(towards(from.Position, axis.Position), 1.6, 0.11, MINT, 0.05, 0.25)
		end)
	end
	Fx.flare(c.tip(), PALE, 2.2, 0.16)
end

-- one thrust through the eye
function zephyrin.eye(c: Context)
	local reach = 1 + c.reach
	local cf = chest(c) * CFrame.new(0.2, 0.2, -3.4)
	line(cf, 34 * reach, 0.8, JADE, 0.1, 0.34, 0.15)
	line(cf, 38 * reach, 0.3, PALE, 0.14, 0.3)
	for i = 1, 6 do
		after(c, i * 0.018, function()
			local wide = 1.6 + i * 1.7
			hoop(cf * CFrame.new(0, 0, -3 - i * 4.4), wide * 0.35, wide, if i % 2 == 0 then PALE else MINT, 0.42, 0.06)
		end)
	end
	-- the storm is blown out to both sides of the line
	for i = 1, some(c, 16) do
		local side = if i % 2 == 0 then 1 else -1
		local at = cf * CFrame.new(side * between(1, 3), between(-1.5, 4), -4 - i * 1.3)
		local out = at * CFrame.Angles(rad(between(-6, 24)), rad(-side * between(38, 70)), 0)
		line(out, between(4, 8), 0.17, if i % 3 == 0 then PALE else MINT, 0.07, 0.36)
	end
	Fx.shock((ground(c, 0) * CFrame.new(0, 0, -AHEAD)).Position, WIDE * 1.1 * reach, MOSS, 0.5)
	leaves(c, cf * CFrame.new(0, 0, -8), 20, 8, 14)
end

return zephyrin
