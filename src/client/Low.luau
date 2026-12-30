--!strict
-- crouching and crawling. Your own body really gets lower: the root sinks (HipHeight), one low box collides instead of
-- the torso and the head, and nobody stands up where there is no room. The same clips are drawn on everybody: a layer of
-- Body6 lifts the picture by as much as the root sank, and lays who crawls along the slope of the ground.
-- Only for the block body. Movement.client steps it, OtherPlayers.client shows the others
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Rules = require(Shared.Rules.Low)
local Stand = require(Shared.Rules.Stand)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))

local Low = {}

type Stance = Rules.Stance

local UP, FLAT = Vector3.yAxis, Vector3.new(1, 0, 1)
-- on stairs and edges he is off the ground for a moment
local AIR = 0.2
-- as wide as he is and not deeper than that: in a tunnel he has to be able to turn
local BOX = Vector2.new(1.7, 1.3)
-- where the clips have the ground, seen from the root
local FLOOR = -3
local FAR = 80
-- slower than this he lies or squats still
local SLOW = 1.5

-- it names every character there is, so all share one for a moment
local params: RaycastParams? = nil
local madeAt = -math.huge
local function solid(): RaycastParams
	local now = os.clock()
	if params and now - madeAt < 0.5 then
		return params
	end
	local made = Fx.groundOnly(nil)
	params, madeAt = made, now
	return made
end

------------------------------------------------------------------ your own body
export type At = {
	char: Model,
	root: BasePart,
	hum: Humanoid,
	grounded: boolean,
	-- nothing else has the body: no climb, no seat, no water, no fall
	may: boolean,
	strikes: boolean,
	-- the roll key is down
	held: boolean,
}
type Mine = {
	char: Model,
	root: BasePart,
	hum: Humanoid,
	-- as tall as he stands
	hip: number,
	stance: Stance?,
	drop: number,
	box: Part?,
	weld: Weld?,
	-- what collided before
	off: { BasePart },
	air: number,
	trapped: boolean,
}
local mine: Mine? = nil
local keys = Rules.keys()
-- he comes out of a roll, which ends as low as the crouch begins
local straight = false

local function fits(it: Mine, top: number): boolean
	local root = it.root
	local ground = root.Position.Y - Stand.of(it.hum, root)
	local way = ground + top - root.Position.Y - 0.1
	if way <= 0 then
		return true
	end
	local look = root.CFrame.LookVector * FLAT
	local from = CFrame.lookAlong(root.Position, if look.Magnitude > 0.01 then look else Vector3.zAxis)
	return workspace:Blockcast(from, Vector3.new(1.5, 0.2, 1), UP * way, solid()) == nil
end

-- the engine makes torso, head and root solid again before every step, so while he is low this is done in every one
local function collide(it: Mine)
	local stance, box = it.stance, it.box
	if not stance then
		if box and box.CanCollide then
			box.CanCollide = false
			for _, part in it.off do
				part.CanCollide = true
			end
			table.clear(it.off)
		end
		return
	end
	local root, spec = it.root, Rules.SPECS[stance]
	if not box or box.Parent ~= it.char then
		local made, weld = Instance.new("Part"), Instance.new("Weld")
		made.Name, made.Transparency, made.Massless = "LowBox", 1, true
		made.CanQuery, made.CanTouch, made.CastShadow = false, false, false
		made.CollisionGroup, made.CustomPhysicalProperties = root.CollisionGroup, PhysicalProperties.new(0.7, 0, 0)
		weld.Part0, weld.Part1, weld.Parent = root, made, made
		box, it.box, it.weld = made, made, weld
	end
	local low = box :: Part
	local size = Vector3.new(BOX.X, spec.top - Rules.STEP, BOX.Y)
	if low.Size ~= size then
		low.Size = size
		local stand = root.Size.Y / 2 + it.hip - spec.drop;
		(it.weld :: Weld).C0 = CFrame.new(0, (spec.top + Rules.STEP) / 2 - stand, 0)
	end
	low.CanCollide = true
	if low.Parent ~= it.char then
		low.CFrame = root.CFrame * (it.weld :: Weld).C0
		low.Parent = it.char
	end
	for _, part in it.char:GetChildren() do
		if part ~= low and part:IsA("BasePart") and part.CanCollide then
			part.CanCollide = false
			if not table.find(it.off, part) then
				table.insert(it.off, part)
			end
		end
	end
end

local function become(it: Mine, stance: Stance?)
	if it.stance == stance then
		return
	end
	it.stance = stance
	it.trapped = false
	ShoulderCamera.sink(if stance then Rules.SPECS[stance].sink else 0)
	collide(it)
end

function Low.press()
	Rules.press(keys, os.clock())
end
function Low.release()
	Rules.release(keys, os.clock())
end
-- a roll is over and its key is still down
function Low.keep()
	keys.kept, straight = true, true
end

function Low.stance(): Stance?
	local it = mine
	return it and it.stance
end

-- studs a second, nothing when he is on his feet
function Low.speed(): number?
	local it = mine
	return if it and it.stance then Rules.SPECS[it.stance].speed else nil
end

-- low, and nothing over him leaves room to stand
function Low.trapped(): boolean
	local it = mine
	return it ~= nil and it.trapped
end

-- the way down is quicker than the ground under his feet, but he does not fall
function Low.sinks(): boolean
	local it = mine
	local stance = it and it.stance
	return it ~= nil and stance ~= nil and it.drop < Rules.SPECS[stance].drop
end

-- something wants him on his feet. False when there is no room. now: the root is up at once, for what goes by its height
function Low.rise(now: boolean?): boolean
	Rules.clear(keys)
	local it = mine
	if not it then
		return true
	end
	if it.stance then
		if not fits(it, Rules.TOP) then
			it.trapped = true
			return false
		end
		become(it, nil)
	end
	if now and it.drop > 0 then
		it.root.CFrame += UP * it.drop
		it.drop, it.hum.HipHeight = 0, it.hip
	end
	return true
end

-- the body is gone or beaten: it gets its height back
function Low.reset()
	local it = mine
	mine = nil
	Rules.clear(keys)
	ShoulderCamera.sink(0)
	if it and it.root.Parent then
		it.stance = nil
		collide(it)
		if it.drop > 0 then
			it.root.CFrame += UP * it.drop
			it.hum.HipHeight = it.hip
		end
	end
end

function Low.step(at: At, dt: number)
	local it = mine
	if not it or it.char ~= at.char then
		if it then
			Low.reset()
		end
		it = {
			char = at.char,
			root = at.root,
			hum = at.hum,
			hip = at.hum.HipHeight,
			stance = nil,
			drop = 0,
			off = {},
			air = 0,
			trapped = false,
		} :: Mine
		mine = it
	end
	local own = it :: Mine
	own.air = if at.grounded then 0 else own.air + dt
	if not at.held then
		keys.kept, straight = false, false
	end
	if at.strikes or (own.stance and (own.air > AIR or not at.may)) then
		Rules.clear(keys)
	end
	local want: Stance? = nil
	-- lying down needs the ground, staying low only not to have left it
	if at.may and (at.grounded or own.stance) and at.char:GetAttribute("Body6") ~= nil then
		want = Rules.wants(keys, os.clock())
	end
	if own.stance or want then
		become(
			own,
			Rules.settle(own.stance, want, function(top)
				return fits(own, top)
			end)
		)
		own.trapped = own.stance ~= nil and not fits(own, Rules.TOP)
	end
	local drop = Rules.drop(own.drop, own.stance, dt)
	if drop ~= own.drop then
		own.drop = drop
		own.hum.HipHeight = own.hip - drop
	elseif drop == 0 then
		own.hip = own.hum.HipHeight
	end
	collide(own)
end

------------------------------------------------------------------ how it looks, on everybody
type Look = {
	stance: Stance?,
	seen: number,
	-- on the way from one to the other: what is played, how far into it and what comes after
	clip: string?,
	time: number,
	after: string?,
	-- rounds of the walk, seconds of lying still
	run: number,
	idle: number,
	-- how far the whole body is turned into the way it crawls
	yaw: number,
	goal: number,
	back: boolean,
	-- the way up from the ground he lies on
	normal: Vector3,
}
local looks: { [Model]: Look } = setmetatable({}, { __mode = "k" }) :: any

local function lookOf(char: Model): Look
	local look = looks[char]
	if not look then
		look = {
			stance = nil,
			seen = -math.huge,
			time = 0,
			run = 0,
			idle = 0,
			yaw = 0,
			goal = 0,
			back = false,
			normal = UP,
		} :: Look
		looks[char] = look
	end
	return look
end

-- draws a body that is low, or that has just got up. False when there is nothing left to draw
function Low.show(rig: any, char: Model, root: BasePart, stance: Stance?, dt: number): boolean
	local look = looks[char]
	if not look then
		if not stance then
			return false
		end
		look = lookOf(char)
	end
	local now = os.clock()
	local velocity = root.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity * FLAT)
	local speed = velocity.Magnitude
	local before = if now - look.seen < 0.15 then look.stance else nil
	look.seen = now
	if before ~= stance or look.stance ~= stance then
		look.time, look.after, look.idle = 0, nil, 0
		if not stance then
			-- who walks off just does
			look.clip = if speed > 3 or not before then nil elseif before == "crawl" then "crawl_up" else "low_up"
			look.after = if look.clip == "crawl_up" then "low_up" else nil
		elseif stance == "crawl" then
			look.clip = "crawl_down"
		else
			look.clip = if before == "crawl" then "crawl_up" else "low_down"
		end
		look.stance = stance
		if straight and mine and mine.char == char then
			look.clip, straight = nil, false
		end
	end
	local slow = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local clip = look.clip
	if clip then
		look.time += dt * slow * (if speed > 3 then 1.6 else 1)
		if look.time < Body6.length("move_" .. clip) and (stance or speed <= 3) then
			Body6.play(rig, clip, look.time)
			return true
		end
		look.clip, look.after, look.time = look.after, nil, 0
	end
	if not stance then
		return look.clip ~= nil and Body6.play(rig, look.clip, 0)
	end
	if speed < SLOW then
		look.idle += dt * slow
		Body6.play(rig, stance .. "_idle", look.idle)
		return true
	end
	look.idle = 0
	local way = velocity.Unit
	if stance == "crawl" then
		look.goal, look.back = Rules.heading(way.X, way.Z, look.back)
	else
		-- a crouched body turns its hips itself, see steer in Body6
		look.goal, look.back = 0, false
	end
	look.run += speed * dt / Rules.SPECS[stance].cycle * (if look.back then -1 else 1)
	Body6.play(rig, stance .. "_walk", look.run % 1 * Body6.length(`move_{stance}_walk`))
	return true
end

-- your own, once a frame while nothing else draws it
function Low.pose(rig: any, dt: number): boolean
	local it = mine
	return it ~= nil and Low.show(rig, it.char, it.root, it.stance, dt)
end

local function under(at: Vector3, feet: number): (Vector3?, Vector3)
	local hit = workspace:Raycast(Vector3.new(at.X, feet + 1.9, at.Z), UP * -4, solid())
	if hit and math.abs(hit.Position.Y - feet) < 1.85 then
		return hit.Position, hit.Normal
	end
	return nil, UP
end

-- the way up from the ground under somebody who lies on it: from his hands to his feet, so stairs are a slope too
local function slope(root: BasePart, yaw: number, feet: number): Vector3
	local face = (root.CFrame * CFrame.Angles(0, yaw, 0)).LookVector * FLAT
	if face.Magnitude < 0.01 then
		return UP
	end
	face = face.Unit
	local at = root.Position
	local ahead, behind = under(at + face * 1.5, feet), under(at - face * 2.4, feet)
	local _, middle = under(at, feet)
	if middle.Y < 0.6 then
		middle = UP
	end
	local along = if ahead and behind then (ahead - behind).Unit else (face - middle * face:Dot(middle)).Unit
	local up = middle - along * middle:Dot(along)
	return if up.Magnitude > 0.1 then up.Unit else UP
end

local function towards(x: number, goal: number, step: number): number
	return if x < goal then math.min(goal, x + step) else math.max(goal, x - step)
end

-- drop is read by the feet as well (Layer.low): the ground they look for is that much nearer to the root
Body6.layer("BodyLow", function(at: Body6.Layer, pose: Body6.Pose)
	local state, look = at.state, looks[at.char]
	if not look then
		return
	end
	local dt = at.dt
	local stance = if os.clock() - look.seen < 0.15 then look.stance else nil
	local it = mine
	if at.mine and it and it.char == at.char then
		state.drop, stance = it.drop, it.stance
	else
		state.drop = Rules.drop(state.drop or 0, stance, dt)
	end
	local flat = towards(state.flat or 0, if stance == "crawl" then 1 else 0, dt / 0.16)
	state.flat = flat
	local drop: number = state.drop
	if drop <= 0 and flat <= 0 then
		look.yaw, look.normal = 0, UP
		if not stance and not look.clip then
			looks[at.char] = nil
		end
		return
	end
	local whole = CFrame.new(0, FLOOR + drop, 0)
	if flat > 0 then
		look.yaw += (look.goal - look.yaw) * (1 - math.exp(-dt * 10))
		local camera = workspace.CurrentCamera
		local near = at.mine or (camera and (camera.CFrame.Position - at.root.Position).Magnitude < FAR)
		local goal = if near then slope(at.root, look.yaw, at.root.Position.Y + FLOOR + drop) else UP
		look.normal = look.normal:Lerp(goal, 1 - math.exp(-dt * 12)).Unit
		local up = at.root.CFrame:VectorToObjectSpace(look.normal)
		local axis = UP:Cross(up)
		if axis.Magnitude > 1e-3 then
			whole *= CFrame.fromAxisAngle(axis.Unit, math.atan2(axis.Magnitude, up.Y) * flat)
		end
		whole *= CFrame.Angles(0, look.yaw * flat, 0)
	end
	whole *= CFrame.new(0, -FLOOR, 0)
	local cf = pose.cf
	cf.Torso = whole * cf.Torso
	for name, held in pose.hold do
		if held == "N" and cf[name] then
			cf[name] = whole * cf[name]
		end
	end
end)

return Low
