--!strict
-- the server's side of a boss that fights with two great hands (Rules/Hands): it picks where each blow of a hand comes
-- down, keeps a body for each hand that can be struck, and counts what they have taken
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Enemy = require(Shared.Rules.Enemy)
local Hands = require(Shared.Rules.Hands)

local SIDES: { Hands.Side } = { "L", "R" }
local NAMES = { L = "Left hand", R = "Right hand" }

export type Spot = { x: number, z: number, yaw: number }
type Planned = Hands.Move & { attack: string, index: number }
export type State = {
	boss: Model,
	bars: Hands.Bars,
	moves: { Planned },
	-- of the attack under way, by the number of its blow
	spots: { [number]: Spot },
	planned: { [number]: boolean },
	start: number?,
	bodies: { [string]: Model },
	-- the floor of the arena and where the bell is
	floor: number,
	at: Hands.Boss,
	-- who struck when, so that one blow does not count on the bell and on a hand
	struck: { [Player]: number },
}
export type Now = {
	brain: any,
	data: any,
	-- how far the arena reaches from the boss's home
	arena: number,
	floor: number,
	-- who it is after
	target: Vector3?,
	t: number,
	send: (kind: string, ...any) -> (),
}

local MobHands = {}

-- hand body -> its boss and side
MobHands.of = {} :: { [Model]: { state: State, side: Hands.Side } }

function MobHands.create(folder: Instance, boss: Model, health: number): State
	local state: State = {
		boss = boss,
		bars = Hands.new(),
		moves = {},
		spots = {},
		planned = {},
		bodies = {},
		floor = 0,
		at = { x = 0, z = 0, yaw = 0 },
		struck = setmetatable({}, { __mode = "k" }) :: any,
	}
	for _, side in SIDES do
		local model = Instance.new("Model")
		model.Name = NAMES[side]
		local root = Instance.new("Part")
		root.Name = "HumanoidRootPart"
		root.Anchored, root.CanCollide, root.CanTouch = true, false, false
		root.Transparency = 1
		root.Size = Vector3.new(Hands.WIDE, Hands.THICK, Hands.LONG)
		root.Parent = model
		local hum = Instance.new("Humanoid")
		hum.RequiresNeck, hum.BreakJointsOnDeath = false, false
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.MaxHealth = health * Hands.SHARE
		hum.Health = hum.MaxHealth
		hum.DisplayName = NAMES[side]
		hum.Parent = model
		model.PrimaryPart = root
		model.Parent = folder
		state.bodies[side] = model
		MobHands.of[model] = { state = state, side = side }
	end
	return state
end

function MobHands.destroy(state: State)
	for _, model in state.bodies do
		MobHands.of[model] = nil
		model:Destroy()
	end
	table.clear(state.bodies)
end

function MobHands.pose(state: State, side: Hands.Side, t: number): Hands.Pose
	if Hands.limp(state.bars, side, t) then
		return Hands.lie(side, state.at)
	end
	return Hands.pose(state.moves :: any, side, state.at, t)
end

local function down(state: State, side: Hands.Side, t: number): boolean
	return Hands.limp(state.bars, side, t)
end

-- which hands can carry out a blow that asks for this one
local function free(state: State, asked: string, t: number): { Hands.Side }
	local left, right = not down(state, "L", t), not down(state, "R", t)
	local out: { Hands.Side } = {}
	if asked == "both" then
		if left then
			table.insert(out, "L")
		end
		if right then
			table.insert(out, "R")
		end
	else
		local side: Hands.Side = if asked == "L" then "L" else "R"
		if down(state, side, t) then
			side = if side == "L" then "R" else "L"
		end
		if not down(state, side, t) then
			table.insert(out, side)
		end
	end
	return out
end

local function show(state: State, now: Now)
	now.send("hands", now.brain.id, state.moves)
end

local function plan(state: State, now: Now, attack: any)
	local b = now.brain
	local added = false
	for index, strike in attack.strikes do
		if not strike.hand or state.planned[index] or now.t < b.start + strike.at - strike.warn then
			continue
		end
		state.planned[index] = true
		local sides = free(state, strike.hand, now.t)
		if #sides == 0 then
			continue
		end
		local x, z, yaw = b.x, b.z, b.yaw
		if strike.aim then
			local fx, fz = Enemy.look(b.yaw)
			local tx, tz = b.x + fx * 20, b.z + fz * 20
			if now.target then
				tx, tz = now.target.X, now.target.Z
			end
			x, z, yaw = Hands.spot(strike.aim, state.at, tx, tz, b.homeX, b.homeZ, now.arena)
			state.spots[index] = { x = x, z = z, yaw = yaw }
		end
		for _, side in sides do
			table.insert(state.moves, {
				side = side,
				path = strike.path or "fall",
				x = x,
				z = z,
				yaw = yaw,
				off = if strike.hand == "both" then 7 else 0,
				show = now.t,
				blow = b.start + strike.at,
				open = strike.open or 1,
				attack = b.attack,
				index = index,
			})
		end
		added = true
	end
	if added then
		show(state, now)
	end
end

function MobHands.step(state: State, now: Now)
	local b, t = now.brain, now.t
	state.floor = now.floor
	state.at = { x = b.x, z = b.z, yaw = b.yaw }
	local attack = b.attack and now.data.attacks[b.attack]
	local start = if attack then b.start else nil
	local changed = false
	if start ~= state.start then
		-- a new one, or one broken off: what has not come down is called back
		for i = #state.moves, 1, -1 do
			if state.moves[i].blow > t + 0.05 then
				table.remove(state.moves, i)
				changed = true
			end
		end
		state.start = start
		table.clear(state.planned)
		table.clear(state.spots)
	end
	for i = #state.moves, 1, -1 do
		if t > state.moves[i].blow + state.moves[i].open + 6 then
			table.remove(state.moves, i)
		end
	end
	if changed then
		show(state, now)
	end
	if attack and b.state ~= "dead" then
		plan(state, now, attack)
	end

	local boss = state.boss
	local where = Vector3.new(b.x, now.floor, b.z)
	local old = boss:GetAttribute("HandsAt") :: Vector3?
	if not old or (old - where).Magnitude > 0.5 then
		boss:SetAttribute("HandsAt", where)
	end
	if math.abs(((boss:GetAttribute("HandsYaw") or 0) :: number) - b.yaw) > 0.03 then
		boss:SetAttribute("HandsYaw", b.yaw)
	end
	for _, side in SIDES do
		local model = state.bodies[side]
		if not model then
			continue
		end
		local limp = Hands.limp(state.bars, side, t)
		local til = state.bars.limp[side] or 0
		if boss:GetAttribute("Limp" .. side) ~= til then
			boss:SetAttribute("Limp" .. side, til)
		end
		local pose = MobHands.pose(state, side, t)
		local root = model.PrimaryPart :: BasePart
		local cf = CFrame.new(pose.x, now.floor + pose.y, pose.z) * CFrame.Angles(0, pose.yaw, 0)
		if (root.Position - cf.Position).Magnitude > 0.5 then
			root.CFrame = cf
		end
		local hum = model:FindFirstChildOfClass("Humanoid") :: Humanoid
		if not limp then
			local health = math.max(state.bars.left[side] * hum.MaxHealth, 1)
			if math.abs(hum.Health - health) > 0.5 then
				hum.Health = health
			end
		end
	end
end

-- the hands that lie low enough to be struck, at the point nearest to who strikes
function MobHands.foes(state: State, from: Vector3?, t: number, out: { any })
	for _, side in SIDES do
		local model = state.bodies[side]
		local pose = MobHands.pose(state, side, t)
		if not model or not Hands.low(pose) then
			continue
		end
		local at = Vector3.new(pose.x, state.floor + pose.y, pose.z)
		if from then
			local x, z = Hands.near(pose, from.X, from.Z)
			at = Vector3.new(x, state.floor + math.clamp(from.Y - state.floor, 1, Hands.THICK), z)
		end
		local hum = model:FindFirstChildOfClass("Humanoid") :: Humanoid
		table.insert(out, { model = model, hum = hum, at = at })
	end
end

-- a blow on a hand, after it has counted on the boss. True when now both hands are slack
function MobHands.hit(state: State, side: Hands.Side, share: number, t: number): boolean
	if not Hands.hit(state.bars, side, share, t) then
		return false
	end
	local hum = state.bodies[side]:FindFirstChildOfClass("Humanoid") :: Humanoid
	hum.Health = 1
	return down(state, "L", t) and down(state, "R", t)
end

-- both lie as long as the bell does
function MobHands.fell(state: State, t: number)
	for _, side in SIDES do
		state.bars.limp[side] = t + Hands.DOWN + 0.5
	end
end

return MobHands
