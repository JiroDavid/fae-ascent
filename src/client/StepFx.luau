--!strict
-- what feet and bodies throw up from the ground, soft and low: dust, grains, blades of grass, drops. Also the push of
-- air of a dash and of a jump in the air. Every particle comes out of a few emitters that are kept and moved about; how
-- much of what is in Rules/Footfall
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Footfall = require(Shared.Rules.Footfall)
local SoundRules = require(Shared.Rules.SoundRules)
local Stand = require(Shared.Rules.Stand)
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local player = Players.LocalPlayer

local StepFx = {}

-- studs from the camera in which anything is drawn
local FAR = 80
local UP, FLAT = Vector3.yAxis, Vector3.new(1, 0, 1)
local AIR = Color3.fromRGB(235, 244, 255)
-- one blurred spot is everything: wide it is dust, small a grain, pulled long a blade or a drop
local SPOT = "rbxasset://textures/particles/smoke_main.dds"

type Kind = "puff" | "grain" | "blade" | "drop"
type Slot = { place: Attachment, emitter: ParticleEmitter, til: number, count: number, frame: number }

-- how many emitters of a kind there may be. When all are busy the ground stays clean
local MOST: { [Kind]: number } = { puff = 28, grain = 8, blade = 8, drop = 8 }
local slots: { [Kind]: { Slot } } = { puff = {}, grain = {}, blade = {}, drop = {} }
local waiting: { Slot } = {}
local frame = 0

local function make(kind: Kind): Slot
	local place = Instance.new("Attachment")
	place.Name = "StepFx"
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Rate, e.EmissionDirection = SPOT, 0, Enum.NormalId.Front
	-- it takes the light of the place, by night it must not shine
	e.LightEmission, e.LightInfluence = 0, 1
	if kind == "puff" then
		e.Squash = NumberSequence.new(-0.3)
		e.Rotation, e.RotSpeed = NumberRange.new(-25, 25), NumberRange.new(-20, 20)
		e.Acceleration, e.Drag = UP * 0.8, 5
	elseif kind == "grain" then
		e.Rotation, e.Acceleration, e.Drag = NumberRange.new(0, 360), UP * -30, 1.5
	elseif kind == "blade" then
		e.Squash = NumberSequence.new(1.4)
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-260, 260)
		e.Acceleration, e.Drag = UP * -16, 2.5
	else
		e.Squash = NumberSequence.new(0.7)
		e.Orientation, e.Acceleration, e.Drag = Enum.ParticleOrientation.VelocityParallel, UP * -40, 0.5
	end
	e.Parent = place
	place.Parent = workspace.Terrain
	return { place = place, emitter = e, til = 0, count = 0, frame = 0 }
end

local function free(kind: Kind, now: number): Slot?
	local all = slots[kind]
	for _, slot in all do
		if slot.til <= now then
			return slot
		end
	end
	if #all >= MOST[kind] then
		return nil
	end
	local slot = make(kind)
	table.insert(all, slot)
	return slot
end

-- out: which way it goes. The emitter was somewhere else a moment ago and draws a line from there to here, so it emits
-- one frame after it was moved
local function throw(
	kind: Kind,
	at: Vector3,
	out: Vector3,
	count: number,
	color: Color3,
	size: number,
	thick: number,
	life: number,
	speed: number,
	spread: number
)
	local now = os.clock()
	local slot = if count > 0 and out.Magnitude > 1e-3 then free(kind, now) else nil
	if not slot then
		return
	end
	local pace = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local e = slot.emitter
	slot.place.WorldCFrame = CFrame.lookAlong(at, out.Unit, if math.abs(out.Unit.Y) > 0.99 then Vector3.xAxis else UP)
	e.Color = ColorSequence.new(color)
	e.Size = if kind == "puff"
		then NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.35, size * 0.1),
			NumberSequenceKeypoint.new(0.35, size * 0.85, size * 0.2),
			NumberSequenceKeypoint.new(1, size * 1.2, size * 0.25),
		})
		else NumberSequence.new(size, size * 0.6)
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, if kind == "puff" then 1 - thick * 0.5 else 1 - thick),
		NumberSequenceKeypoint.new(0.15, 1 - thick),
		NumberSequenceKeypoint.new(0.5, 1 - thick * (if kind == "puff" then 0.6 else 0.9)),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(life * 0.65, life)
	e.Speed = NumberRange.new(speed * 0.5, speed)
	e.SpreadAngle = Vector2.new(spread, spread)
	e.TimeScale = pace
	slot.til, slot.count, slot.frame = now + life / math.max(pace, 0.05) + 0.1, count, frame
	table.insert(waiting, slot)
end

RunService.PostSimulation:Connect(function()
	frame += 1
	for i = #waiting, 1, -1 do
		local slot = waiting[i]
		if frame - slot.frame > 1 then
			slot.emitter:Emit(slot.count)
			waiting[i] = waiting[#waiting]
			waiting[#waiting] = nil
		end
	end
end)

local function seen(at: Vector3): boolean
	return player:GetAttribute("Effects") ~= false and (at - workspace.CurrentCamera.CFrame.Position).Magnitude < FAR
end

---------------------------------------------------------------- the ground

export type Floor = { at: Vector3, normal: Vector3, ground: string, color: Color3 }

local params: RaycastParams? = nil
local madeAt = -math.huge
-- through everybody who stands about. It names every character, so all share one for a moment
local function solid(): RaycastParams
	local now = os.clock()
	if params and now - madeAt < 0.5 then
		return params
	end
	local made = Fx.groundOnly(nil)
	local town = workspace:FindFirstChild("Townsfolk")
	if town then
		made:AddToFilter(town)
	end
	params, madeAt = made, now
	return made
end

local function look(from: Vector3, way: Vector3): Floor?
	local hit = workspace:Raycast(from, way, solid())
	if not hit then
		return nil
	end
	local ground, on = SoundRules.ground(hit.Material.Name), hit.Instance
	local base = Footfall.look(ground).color
	local color = Color3.fromRGB(base[1], base[2], base[3])
	if on:IsA("Terrain") then
		color = if hit.Material == Enum.Material.Water then color else on:GetMaterialColor(hit.Material)
	elseif on:IsA("BasePart") and on.Transparency < 0.9 then
		-- the colour of a block nobody sees means nothing
		color = on.Color
	end
	return { at = hit.Position, normal = hit.Normal, ground = ground, color = color }
end
StepFx.look = look

function StepFx.floor(from: Vector3, reach: number): Floor?
	return look(from, UP * -reach)
end

local function mixed(it: Footfall.Look, own: Color3, share: number): Color3
	return Color3.fromRGB(it.color[1], it.color[2], it.color[3]):Lerp(own, share)
end

local SIZES: { [string]: number } = { grain = 0.09, blade = 0.16, drop = 0.13 }
local function bits(it: Footfall.Look, floor: Floor, out: Vector3, count: number, speed: number, spread: number)
	local kind = it.bits
	if kind and count > 0 then
		-- a blade has the colour of its meadow, a drop is lighter than the mud it comes from
		local color = mixed(it, floor.color, if kind == "blade" then 0.85 else it.own)
		throw(kind, floor.at + UP * 0.1, out, count, color, SIZES[kind], 0.85, 0.55, speed, spread)
	end
end

---------------------------------------------------------------- what is thrown

-- one foot: low and backwards
function StepFx.step(floor: Floor, velocity: Vector3, kick: Footfall.Kick)
	if not seen(floor.at) then
		return
	end
	local it = Footfall.look(floor.ground)
	local flat = velocity * FLAT
	local back = if flat.Magnitude > 0.5 then -flat.Unit else Vector3.zero
	local size = kick.size
	throw(
		"puff",
		floor.at + UP * 0.12 * size,
		back + UP * 0.3,
		kick.puffs,
		mixed(it, floor.color, it.own),
		size,
		kick.thick,
		0.5,
		3 + 3 * size,
		22
	)
	bits(it, floor, back * 0.8 + UP, kick.bits, 4 + flat.Magnitude * 0.16, 28)
end

type Burst = { count: number, size: number, thick: number, speed: number, life: number, color: Color3 }

-- clouds that roll away from a point over a surface, further on the side of lean. Never evenly: that would be a ring
local function burst(at: Vector3, normal: Vector3, lean: Vector3, b: Burst)
	local base = CFrame.lookAlong(at, normal, if math.abs(normal.Y) > 0.9 then Vector3.xAxis else UP)
	local turn = math.random() * 6.28
	for i = 1, b.count do
		local angle = turn + (i + math.random() * 0.7) * 6.28 / b.count
		local out = base:VectorToWorldSpace(Vector3.new(math.cos(angle), math.sin(angle), 0))
		local far = 0.7 + math.random() * 0.5
		local way = out + lean + normal * 0.16
		throw(
			"puff",
			at + out * 0.4 * b.size + normal * 0.15 * b.size,
			way,
			1,
			b.color,
			b.size * far,
			b.thick,
			b.life * far,
			b.speed * far * math.clamp(way.Magnitude, 0.5, 1.6),
			14
		)
	end
end

-- a body that comes down: outwards, and on in the way he was going
function StepFx.land(floor: Floor, velocity: Vector3, landing: Footfall.Landing)
	if not seen(floor.at) then
		return
	end
	local it = Footfall.look(floor.ground)
	local flat = velocity * FLAT
	local lean = flat / 36
	if lean.Magnitude > 0.9 then
		lean = lean.Unit * 0.9
	end
	burst(floor.at, floor.normal, lean, {
		count = landing.puffs,
		size = landing.size,
		thick = landing.thick,
		speed = 7 + 11 * landing.force,
		life = 0.55 + 0.4 * landing.force,
		color = mixed(it, floor.color, it.own),
	})
	bits(it, floor, UP + lean * 0.6, landing.bits, 8 + 10 * landing.force, 62)
end

-- a push with the feet: a jump, a roll, a hop
function StepFx.puff(at: Vector3)
	local floor = if seen(at) then StepFx.floor(at + UP * 1.5, 2.6) else nil
	if not floor then
		return
	end
	local it = Footfall.look(floor.ground)
	burst(floor.at, floor.normal, Vector3.zero, {
		count = 3,
		size = 0.6 + 0.3 * it.puff,
		thick = math.max(it.thick * 0.8, 0.14),
		speed = 6,
		life = 0.4,
		color = mixed(it, floor.color, it.own),
	})
	bits(it, floor, UP, it.many, 7, 50)
end

-- off a wall: the dust of that wall comes with him. into: the way to it
function StepFx.kick(at: Vector3, into: Vector3)
	if not seen(at) then
		return
	end
	local wall = look(at, into.Unit * 5)
	local it = Footfall.look(if wall then wall.ground else "stone")
	burst(if wall then wall.at else at + into, if wall then wall.normal else -into.Unit, UP * -0.4, {
		count = 5,
		size = 1.1,
		thick = math.max(it.thick, 0.24),
		speed = 8,
		life = 0.5,
		color = if wall then mixed(it, wall.color, 0.5) else AIR,
	})
end

-- a jump in the middle of the air: it gives way under his feet
function StepFx.lift(at: Vector3)
	if seen(at) then
		burst(at, -UP, UP * -0.5, { count = 5, size = 1.1, thick = 0.2, speed = 9, life = 0.42, color = AIR })
	end
end

-- a dash: air closes behind him, and the ground is swept when there is any under him
function StepFx.dash(root: BasePart, way: Vector3, stand: number)
	local at = root.Position
	if not seen(at) or way.Magnitude < 0.1 then
		return
	end
	local ahead = way.Unit
	for _, high in { 0.7, -0.6, -1.7 } do
		local side = ahead:Cross(UP) * (math.random() - 0.5) * 1.4
		throw("puff", at + UP * high + side, -ahead + UP * 0.08, 2, AIR, 1.3, 0.16, 0.38, 16, 16)
	end
	local floor = StepFx.floor(at, stand + 1)
	if floor then
		local it = Footfall.look(floor.ground)
		burst(floor.at, floor.normal, ahead * -1.1, {
			count = 4,
			size = 0.8 + 0.4 * it.puff,
			thick = math.max(it.thick, 0.18),
			speed = 10,
			life = 0.5,
			color = mixed(it, floor.color, it.own),
		})
		bits(it, floor, UP - ahead, it.many * 2, 12, 35)
	end
end

local FEET: { [string]: boolean } = { roll_f = true, roll_b = true, hop = true, wall_up = true, push_off = true }
-- what somebody else said he does (Rules/MoveWire)
function StepFx.move(id: string, root: BasePart, value: number?)
	local hum = root.Parent and root.Parent:FindFirstChildOfClass("Humanoid")
	local stand = if hum then Stand.of(hum, root) else 3
	if id == "dash" then
		StepFx.dash(root, (root.CFrame * CFrame.Angles(0, value or 0, 0)).LookVector * FLAT, stand)
	elseif id == "flip" then
		StepFx.lift(root.Position - UP * (stand - 0.4))
	elseif FEET[id] then
		StepFx.puff(root.Position - UP * stand)
	end
end

return StepFx
