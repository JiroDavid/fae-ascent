--!strict
-- the two that are moved by weight: the Drowned Toll's water (docs/combat/study/TOLL_FX_ORDER.md) and what the Antler
-- King's hooves throw up (BEAST_FX_ORDER.md). BossFx calls step for them. Nothing here lies on the floor like a
-- warning, the warnings are GroundMark's, and nothing here says where a blow hurts: the Toll's blows are read off the
-- hands the game has placed (model.Hands, client/TollHands)
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BossFxData = require(Shared.Data.BossFx)
local BossSounds = require(Shared.Data.BossSounds)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local player = Players.LocalPlayer

local WATER = Color3.fromRGB(42, 125, 133)
local FOAM = Color3.fromRGB(175, 195, 205)
local SOIL = Color3.fromRGB(96, 72, 46)
local DUST = Color3.fromRGB(148, 128, 100)
local TURF = Color3.fromRGB(82, 90, 70)
local UP = Vector3.yAxis
-- studs past which the wendigo's breath is not drawn
local SEEN = 150

type State = {
	folder: Model,
	drips: { ParticleEmitter },
	limp: { [string]: boolean },
	thread: BasePart?,
	-- where the Toll stands, its floor is water
	wet: Vector3?,
	-- the last time a stream was fed, by name
	fed: { [string]: number },
}

local GiantFx = {}
local states: { [number]: State } = {}

local function calm(): boolean
	return player:GetAttribute("Effects") == false
end

local function owned(name: string): string
	local id = BossFxData.TEXTURES[name]
	return if id and id > 0 then `rbxassetid://{id}` else Fx.TEX.wisp
end

local function sound(name: string, at: Vector3, pitch: number?, wait: number?)
	for _, layer in BossSounds.SPELLS[name] or {} do
		Sfx.raw(layer.ids[math.random(#layer.ids)], {
			bus = "World",
			at = at,
			volume = layer.volume,
			pitch = layer.pitch * (pitch or 1) * (1 + (math.random() * 2 - 1) * layer.spread),
			seconds = layer.seconds,
			wait = (wait or 0) + layer.offset,
			near = 40,
			far = 260,
		})
	end
end

local function hidden(at: CFrame, size: Vector3): BasePart
	local part = Instance.new("Part")
	part.Size, part.CFrame = size, at
	part.Transparency, part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = 1, true, false, false, false
	part.Parent = workspace
	return part
end

type Burst = {
	picture: string,
	colour: Color3,
	count: number,
	size: number,
	grow: number,
	life: number,
	speed: number,
	spread: number,
	fall: number,
	clear: number,
	glow: number?,
	flip: boolean?,
	stretch: boolean?,
}

-- one throw of particles from a box, toward way
local function burst(at: Vector3, way: Vector3, area: Vector3, how: Burst)
	if calm() then
		return
	end
	local part = hidden(CFrame.lookAlong(at, way, if math.abs(way.Unit.Y) > 0.99 then Vector3.xAxis else UP), area)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Texture, e.Color = how.picture, ColorSequence.new(how.colour)
	e.EmissionDirection = Enum.NormalId.Front
	e.Lifetime = NumberRange.new(how.life * 0.6, how.life)
	e.Speed = NumberRange.new(how.speed * 0.45, how.speed)
	e.SpreadAngle = Vector2.new(how.spread, how.spread)
	e.Acceleration = Vector3.new(0, -how.fall, 0)
	e.Drag = if how.fall < 20 then 2 else 0.4
	e.Size = NumberSequence.new(how.size, how.size * how.grow)
	e.Transparency = NumberSequence.new(how.clear, 1)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-60, 60)
	if how.flip then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	end
	e.LightEmission, e.LightInfluence = how.glow or 0, if how.glow then 0.3 else 1
	if how.stretch then
		-- thrown water is a streak along its way, never a round dot
		e.Orientation, e.Squash = Enum.ParticleOrientation.VelocityParallel, NumberSequence.new(1.6)
		e.Rotation, e.RotSpeed = NumberRange.new(0), NumberRange.new(0)
	end
	e.Parent = part
	e:Emit(how.count)
	Debris:AddItem(part, how.life + 0.2)
end

---------------------------------------------------------------- water

local function drops(
	at: Vector3,
	area: Vector3,
	count: number,
	speed: number,
	size: number,
	spread: number,
	way: Vector3?
)
	burst(at, way or UP, area, {
		picture = owned("drop"),
		colour = FOAM,
		count = count,
		size = size,
		grow = 0.5,
		life = 1.1,
		speed = speed,
		spread = spread,
		fall = 70,
		clear = 0.35,
	})
end

local function sheets(at: Vector3, area: Vector3, count: number, size: number, speed: number, way: Vector3?)
	burst(at, way or UP, area, {
		picture = owned("water_splash_4x4"),
		colour = Color3.fromRGB(122, 148, 166):Lerp(Color3.fromRGB(175, 195, 205), 0.6),
		count = count,
		size = size,
		grow = 1.3,
		life = 0.8,
		speed = speed,
		spread = 15,
		fall = 6,
		clear = 0.35,
		flip = true,
	})
end

-- a standing wall of water from our wave mesh, up and down again
local function wall(at: Vector3, facing: Vector3, wide: number, tall: number, stay: number)
	if calm() then
		return
	end
	local made = Fx.mesh(
		"fx2_wave",
		CFrame.lookAlong(at, facing),
		Vector3.new(wide / 2.4, tall / 1.58, wide / 2.4),
		WATER:Lerp(FOAM, 0.15),
		Enum.Material.Glass
	)
	if not made then
		return
	end
	local up = made.CFrame
	made.CFrame, made.Transparency = up - Vector3.new(0, tall, 0), 0.25
	TweenService:Create(made, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { CFrame = up })
		:Play()
	Fx.fade(made, 0.4, { CFrame = up - Vector3.new(0, tall, 0), Transparency = 1 }, stay + 0.16)
	Debris:AddItem(made, stay + 0.8)
end

local function crown(at: Vector3, radius: number, tall: number)
	for i = 1, 10 do
		local a = i / 10 * 6.283
		local way = Vector3.new(math.cos(a), 0, math.sin(a))
		wall(at + way * radius * 0.7, way, radius * 0.75, tall, 0.1)
	end
	sheets(at + UP * 2, Vector3.new(radius, 1, radius), 6, radius * 0.8, tall * 1.6)
	drops(at + UP, Vector3.new(radius, 1, radius), 40, tall * 7, 1.1, 40)
end

local function flash(at: Vector3, range: number, bright: number, time: number)
	if calm() then
		return
	end
	local part = hidden(CFrame.new(at), Vector3.one)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = WATER:Lerp(FOAM, 0.4), range, bright, false
	light.Parent = part
	TweenService:Create(light, TweenInfo.new(time), { Brightness = 0 }):Play()
	Debris:AddItem(part, time + 0.1)
end

-- low white mist that spreads over the water and is gone inside a second. Never a grey puff on a wet floor
local function mist(at: Vector3, size: number, count: number)
	if calm() then
		return
	end
	local part = hidden(CFrame.new(at + UP), Vector3.new(size * 0.8, 0.5, size * 0.8))
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Texture, e.Color = Fx.TEX.wisp, ColorSequence.new(FOAM)
	e.Lifetime = NumberRange.new(0.55, 0.9)
	e.Speed, e.SpreadAngle = NumberRange.new(size * 1.2, size * 2.2), Vector2.new(88, 180)
	e.Drag = 3
	e.Size = NumberSequence.new(size * 0.25, size * 0.7)
	e.Squash = NumberSequence.new(-0.7)
	e.Transparency = NumberSequence.new(0.68, 1)
	e.Rotation = NumberRange.new(-8, 8)
	e.LightEmission, e.LightInfluence = 0, 1
	e.Parent = part
	e:Emit(count)
	Debris:AddItem(part, 1.1)
end

local PALE_WATER, DEEP_WATER = Color3.fromRGB(175, 195, 205), Color3.fromRGB(122, 148, 166)

-- a landing as big as he is: strands of water thrown up and out round it, gaps between them so the hand shows, one
-- ring of foam running out over the floor and mist after it
local function great(at: Vector3, tall: number, ring: number)
	if calm() then
		return
	end
	local climb = math.sqrt(2 * 70 * tall)
	for i = 1, 10 do
		local a = (i + math.random() * 0.4) / 10 * 6.283
		local out = Vector3.new(math.cos(a), 0, math.sin(a))
		local on = at + out * 8 + UP
		local way = (UP + out * 0.32).Unit
		local reach = 0.75 + math.random() * 0.35
		burst(on, way, Vector3.new(1.5, 1, 1.5), {
			picture = owned("drop"),
			colour = if i % 3 == 0 then DEEP_WATER else PALE_WATER,
			count = 5,
			size = 2.6,
			grow = 0.8,
			life = 1.3,
			speed = climb * reach * 1.1,
			spread = 7,
			fall = 70,
			clear = 0.35,
			stretch = true,
		})
		burst(on, way, Vector3.one, {
			picture = owned("water_splash_4x4"),
			colour = if i % 2 == 0 then DEEP_WATER else PALE_WATER,
			count = 1,
			size = tall * 0.24,
			grow = 1.3,
			life = 1,
			speed = climb * reach * 0.75,
			spread = 4,
			fall = 70,
			clear = 0.4,
			flip = true,
		})
	end
	local foam = hidden(CFrame.new(at + UP * 0.25), Vector3.new(14, 0.05, 14))
	local picture = Instance.new("Decal")
	picture.Texture, picture.Face = owned("dust_ring"), Enum.NormalId.Top
	picture.Color3, picture.Transparency = PALE_WATER, 0.25
	picture.Parent = foam
	TweenService:Create(foam, TweenInfo.new(1.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.new(ring * 2, 0.05, ring * 2),
	}):Play()
	TweenService:Create(picture, TweenInfo.new(1.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		Transparency = 1,
	}):Play()
	Debris:AddItem(foam, 1.2)
	task.delay(0.35, function()
		mist(at, ring * 0.6, 10)
	end)
end

-- a giant hand coming down, or two. False where the floor is dry: the caller draws its dust, we add the cracks
function GiantFx.giant(at: Vector3, both: boolean): boolean
	for _, state in states do
		local middle = state.wet
		if middle and state.folder.Parent and ((middle - at) * Vector3.new(1, 0, 1)).Magnitude < 110 then
			great(at, if both then 36 else 28, if both then 48 else 40)
			return true
		end
	end
	for i = 1, 6 do
		local a = i / 6 * 6.283
		local on = at + Vector3.new(math.cos(a) * 9, 0.06, math.sin(a) * 9)
		Fx.crackMark(CFrame.new(on) * CFrame.Angles(0, -a, 0), 12, 8, Color3.fromRGB(32, 30, 28), 4)
	end
	return false
end

-- what a landing throws up where the floor is water. False where it is dry, then the caller draws its dust
function GiantFx.splashdown(at: Vector3, size: number): boolean
	for _, state in states do
		local middle = state.wet
		if middle and state.folder.Parent and ((middle - at) * Vector3.new(1, 0, 1)).Magnitude < 110 then
			mist(at, size, 10)
			drops(at + UP, Vector3.new(size, 0.5, size), math.ceil(size * 2), size * 4, 0.8, 55)
			return true
		end
	end
	return false
end

---------------------------------------------------------------- the Toll

local function hand(model: Model, side: string, finger: string?): BasePart?
	local folder = model:FindFirstChild("Hands")
	local found = folder and folder:FindFirstChild((finger or "Hand") .. side)
	return if found and found:IsA("BasePart") then found else nil
end

local function crossed(at: number?, from: number, to: number): boolean
	return at ~= nil and at > from and at <= to
end

-- true once every so often while asked
local function due(state: State, name: string, every: number): boolean
	local now = os.clock()
	if now - (state.fed[name] or 0) < every then
		return false
	end
	state.fed[name] = now
	return true
end

-- the hands that are down at a blow, or both where none is told apart
local function low(model: Model, floor: number): { BasePart }
	local all: { BasePart } = {}
	local out: { BasePart } = {}
	for _, side in { "L", "R" } do
		local part = hand(model, side)
		if part then
			table.insert(all, part)
			if part.Position.Y - floor < 9 then
				table.insert(out, part)
			end
		end
	end
	if #out == 0 and #all > 0 then
		table.sort(all, function(a: BasePart, b: BasePart): boolean
			return a.Position.Y < b.Position.Y
		end)
		return { all[1] }
	end
	return out
end

local function toll(state: State, m: any, model: Model, floor: number, from: number)
	local t: number = m.t
	local handsAt = model:GetAttribute("HandsAt")
	local ground = if typeof(handsAt) == "Vector3" then handsAt.Y else floor
	local attack = string.match(m.clip, "^attack_(%a+)")
	local bell = m.body.pieces.Bell
	local middle = if bell then bell.part.Position else model:GetPivot().Position
	local function foot(at: Vector3): Vector3
		return Vector3.new(at.X, ground, at.Z)
	end
	-- water running off a raised hand
	local function stream(part: BasePart, count: number)
		drops(part.Position - UP, Vector3.new(6, 1, 12), count, 4, 0.9, 180, -UP)
	end
	-- every stroke of the bell that is not a slam shows in it (waking, the roar)
	for i = 1, 3 do
		if attack ~= "toll" and crossed(m.marks[`stroke{i}`], from, t) then
			flash(middle, 40, 3, 0.8)
			drops(middle - UP * 10, Vector3.new(24, 1, 24), 24, 6, 1, 90)
		end
	end
	if attack == "palm" then
		if crossed(0.4, from, t) then
			sound("toll_chain", middle)
		end
		if t > 0.4 and t < 2.5 and due(state, "palm", 0.09) then
			for _, side in { "L", "R" } do
				local part = hand(model, side)
				if part and part.Position.Y - ground > 9 then
					stream(part, 5)
				end
			end
		end
		for i, at in { m.marks.hit1 or 1.6, m.marks.hit2 or 2.5 } do
			if not crossed(at, from, t) then
				continue
			end
			for _, part in low(model, ground) do
				local where = foot(part.Position)
				local along = Vector3.new(part.CFrame.LookVector.X, 0, part.CFrame.LookVector.Z)
				along = if along.Magnitude > 0.1 then along.Unit else Vector3.zAxis
				local side = along:Cross(UP)
				for k = -1, 1 do
					for _, s in { -1, 1 } do
						wall(where + along * k * 6 + side * s * 6.5, side * s, 7, 8 + i, 0.15)
					end
				end
				great(where, 28, 40)
				Fx.fling(CFrame.lookAlong(where + UP, UP, along), "chip", SOIL:Lerp(DUST, 0.6), 14, 14, 1.6, 65, 0.9)
				sound("toll_thud", where)
			end
		end
	elseif attack == "under" then
		for i = 1, 4 do
			if not crossed(m.marks[`hit{i}`], from, t) then
				continue
			end
			for _, part in low(model, ground) do
				local where = foot(part.Position)
				local radius = if i == 4 then 14 else 8
				if i == 4 then
					great(where, 42, 56)
				else
					crown(where, radius, 9)
				end
				if i == 4 then
					for k = 1, 6 do
						local a = k / 6 * 6.283
						local on = where + Vector3.new(math.cos(a) * 9, 0.06, math.sin(a) * 9)
						Fx.crackMark(CFrame.new(on) * CFrame.Angles(0, -a, 0), 6, 5, Color3.fromRGB(30, 46, 50), 3)
					end
				end
			end
			-- each a step lower, the fourth with the bell groaning
			sound("toll_thud", foot(middle), 1 - 0.11 * i)
			if i == 4 then
				sound("toll_groan", middle)
			end
		end
	elseif attack == "drag" then
		if crossed(0.6, from, t) then
			sound("toll_rush", foot(middle))
		end
		local first, last = m.marks.trail_on or 1.55, m.marks.trail_off or 2.1
		if t >= first and t <= last and due(state, "drag", 0.035) then
			for _, part in low(model, ground) do
				local where = foot(part.Position)
				local out = Vector3.new(where.X - middle.X, 0, where.Z - middle.Z)
				out = if out.Magnitude > 0.1 then out.Unit else Vector3.zAxis
				wall(where, out:Cross(UP), 11, 10, 0.05)
				sheets(where + UP * 3, Vector3.new(4, 1, 10), 2, 8, 20)
				drops(where + UP * 2, Vector3.new(4, 1, 14), 14, 45, 1, 45)
			end
		end
	elseif attack == "clap" then
		if crossed(0.5, from, t) then
			sound("toll_chain", middle)
		end
		if crossed(m.marks.hit1 or 1.8, from, t) then
			local left, right = hand(model, "L"), hand(model, "R")
			if left and right then
				local where = foot((left.Position + right.Position) / 2)
				for k = 0, 5 do
					task.delay(k * 0.03, function()
						sheets(where + UP * (3 + k * 5), Vector3.new(4, 4, 4), 3, 9 - k * 0.6, 30)
					end)
				end
				great(where, 34, 44)
				flash(where + UP * 8, 30, 1, 0.35)
				sound("toll_clap", where)
			end
		end
	elseif attack == "toll" then
		if crossed(m.marks.hit1 or 1.6, from, t) then
			flash(middle, 60, 5, 0.8)
			burst(middle, UP, Vector3.one * 6, {
				picture = Fx.TEX.flare,
				colour = WATER:Lerp(FOAM, 0.3),
				count = 10,
				size = 14,
				grow = 1.6,
				life = 0.5,
				speed = 3,
				spread = 180,
				fall = 0,
				clear = 0.3,
				glow = 0.9,
			})
			local where = foot(middle)
			for i = 1, 24 do
				local a = i / 24 * 6.283
				local way = Vector3.new(math.cos(a), 0, math.sin(a))
				sheets(where + way * 12 + UP * 2, Vector3.new(3, 1, 3), 1, 6, 30, (way + UP * 0.5).Unit)
				drops(where + way * 12 + UP, Vector3.one, 4, 50, 0.9, 20, (way + UP).Unit)
			end
		end
	end
end

-- slow drips from the fingertips, and what a hand that falls slack gives off
local function rest(state: State, m: any, model: Model)
	local now = workspace:GetServerTimeNow()
	local both = true
	for _, side in { "L", "R" } do
		local tip = hand(model, side, "Middle")
		if tip and due(state, "drip" .. side, 0.45) then
			drops(tip.Position - UP * 1.5, Vector3.one * 0.5, 1, 0.5, 0.8, 5, -UP)
		end
		local slack = ((model:GetAttribute("Limp" .. side) or 0) :: number) > now
		both = both and slack
		local part = hand(model, side)
		if slack and part then
			if not state.limp[side] then
				flash(part.Position, 24, 3, 1.4)
				sound("toll_slack", part.Position)
			end
			if due(state, "bubble" .. side, 0.2) then
				burst(part.Position, UP, Vector3.new(7, 2, 14), {
					picture = Fx.TEX.spark,
					colour = FOAM,
					count = 4,
					size = 0.7,
					grow = 1.4,
					life = 1.2,
					speed = 6,
					spread = 25,
					fall = -4,
					clear = 0.2,
					glow = 0.6,
				})
			end
		end
		state.limp[side] = slack
	end
	if both and not state.limp.both then
		local at = model:GetPivot().Position
		sound("toll_groan", at)
		local where = Vector3.new(at.X, m.floor, at.Z)
		for i = 1, 16 do
			local a = i / 16 * 6.283
			local way = Vector3.new(math.cos(a), 0, math.sin(a))
			wall(where + way * 16, way, 9, 6, 0.1)
			drops(where + way * 16 + UP, Vector3.one * 3, 6, 45, 1, 25, (way + UP * 0.6).Unit)
		end
	end
	state.limp.both = both
end

---------------------------------------------------------------- the Antler King

local FRONT = { "FrontLeftFoot", "FrontRightFoot" }
local HIND = { "BackLeftFoot", "BackRightFoot" }
local ALL = { "FrontLeftFoot", "FrontRightFoot", "BackLeftFoot", "BackRightFoot" }

local function clods(at: Vector3, way: Vector3, count: number, far: number)
	if calm() then
		return
	end
	Fx.fling(CFrame.lookAlong(at, way), "chip", SOIL, count, far, 0.9, 40, 0.7)
	Fx.fling(CFrame.lookAlong(at, way), "chip", TURF, math.ceil(count / 2), far * 0.8, 0.7, 50, 0.8)
end

local function cloud(at: Vector3, size: number, way: Vector3?)
	burst(at, way or UP, Vector3.new(3, 0.5, 3), {
		picture = owned("smoke_puff_4x4"),
		colour = DUST,
		count = 3,
		size = size * 0.6,
		grow = 2,
		life = 1,
		speed = if way then 22 else 4,
		spread = if way then 20 else 70,
		fall = -2,
		clear = 0.35,
		flip = true,
	})
end

-- when, which hooves, and what: kick is clods thrown back, land a small burst of dust
local BOUNDS: { [string]: { { at: number, feet: { string }, kick: boolean? } } } = {
	attack_sweep = { { at = 0.6, feet = ALL, kick = true }, { at = 0.9, feet = ALL } },
	attack_feint = { { at = 0.85, feet = ALL, kick = true }, { at = 1.1, feet = ALL } },
	attack_rear = { { at = 1.08, feet = HIND }, { at = 1.74, feet = HIND } },
	attack_thrash = { { at = 0.7, feet = FRONT }, { at = 1.52, feet = FRONT } },
	attack_kick = { { at = 0.7, feet = HIND, kick = true }, { at = 1.0, feet = ALL } },
	attack_leap = { { at = 0.95, feet = HIND, kick = true }, { at = 1.55, feet = ALL } },
}

local function king(state: State, m: any, model: Model, floor: number, from: number)
	local t: number = m.t
	local pieces = m.body.pieces
	local pivot = model:GetPivot()
	local look = Vector3.new(pivot.LookVector.X, 0, pivot.LookVector.Z)
	look = if look.Magnitude > 0.1 then look.Unit else Vector3.zAxis
	local function hoof(name: string): Vector3?
		local piece = pieces[name]
		return if piece then Vector3.new(piece.part.Position.X, floor + 0.3, piece.part.Position.Z) else nil
	end
	for _, row in BOUNDS[m.clip] or {} do
		if not crossed(row.at, from, t) then
			continue
		end
		local big = m.clip == "attack_leap"
		for _, name in row.feet do
			local at = hoof(name)
			if at then
				clods(
					at,
					(UP - look * (if row.kick then 1.2 else 0)).Unit,
					if big then 12 else 6,
					if big then 12 else 6
				)
				cloud(at, if big then 7 else 3.5)
			end
		end
		if big and not row.kick then
			local middle = Vector3.new(pivot.X, floor + 1, pivot.Z) + look * 3
			for i = 1, 10 do
				local a = i / 10 * 6.283
				cloud(
					middle + Vector3.new(math.cos(a) * 3, 0, math.sin(a) * 3),
					6,
					Vector3.new(math.cos(a), 0.2, math.sin(a))
				)
			end
		end
	end
	if m.clip == "attack_charge" and t >= 2.4 and t <= 2.8 and due(state, "skid", 0.05) then
		for _, name in FRONT do
			local at = hoof(name)
			if at then
				-- two furrows, soil thrown ahead, and the cloud rolling past him
				Fx.crackMark(CFrame.lookAlong(at - UP * 0.24, look), 3, 1, Color3.fromRGB(52, 38, 24), 4)
				clods(at, (look + UP).Unit, 4, 8)
				cloud(at + UP, 4, look)
			end
		end
	end
	if m.clip == "attack_charge" and crossed(2.4, from, t) then
		sound("king_skid", pivot.Position)
	end
	if m.clip == "attack_charge_turn" and t >= 2.36 and t <= 2.68 and due(state, "turn", 0.08) then
		local a = (t - 2.36) * 22
		for k = 0, 2 do
			local b = a + k * 2.1
			local way = Vector3.new(math.cos(b), 0, math.sin(b))
			cloud(Vector3.new(pivot.X, floor + 0.8, pivot.Z) + way * 4, 4.5, way)
		end
	end
	local camera = workspace.CurrentCamera
	if m.clip == "run" and (pivot.Position - camera.CFrame.Position).Magnitude < 70 and due(state, "run", 0.17) then
		for _, name in HIND do
			local at = hoof(name)
			if at then
				clods(at, (UP - look).Unit, 2, 4)
			end
		end
	end
end

---------------------------------------------------------------- the Slagback

local ASH = Color3.fromRGB(104, 96, 90)
local SLAG = Color3.fromRGB(84, 66, 54)
local HOT = Color3.fromRGB(255, 112, 36)

local function ash(at: Vector3, size: number, count: number, way: Vector3?)
	burst(at, way or UP, Vector3.new(3, 0.5, 3), {
		picture = owned("smoke_puff_4x4"),
		colour = ASH,
		count = count,
		size = size * 0.6,
		grow = 1.9,
		life = 0.9,
		speed = if way then 20 else 7,
		spread = if way then 25 else 75,
		fall = -1,
		clear = 0.3,
		flip = true,
	})
end

local function embers(at: Vector3, way: Vector3, count: number, speed: number)
	burst(at, way, Vector3.new(2, 0.5, 2), {
		picture = Fx.TEX.spark,
		colour = HOT,
		count = count,
		size = 0.7,
		grow = 0.3,
		life = 0.8,
		speed = speed,
		spread = 30,
		fall = 60,
		clear = 0,
		glow = 0.8,
	})
end

-- a hot streak in the floor that cools behind him
local function furrow(at: Vector3, look: Vector3)
	local part = Instance.new("Part")
	part.Size = Vector3.new(0.8, 0.08, 5)
	part.CFrame = CFrame.lookAlong(at, look)
	part.Color, part.Material = HOT, Enum.Material.Neon
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Parent = workspace
	TweenService:Create(part, TweenInfo.new(0.9), { Color = Color3.fromRGB(58, 36, 28) }):Play()
	Fx.fade(part, 1.2, { Transparency = 1 }, 1)
	Debris:AddItem(part, 2.4)
end

local SLAG_BOUNDS: { [string]: { { at: number, feet: { string }, size: number } } } = {
	attack_chomp = { { at = 0.62, feet = ALL, size = 4 }, { at = 0.82, feet = ALL, size = 5 } },
	attack_club = { { at = 0.75, feet = HIND, size = 5 }, { at = 1.15, feet = HIND, size = 4 } },
	attack_club_double = { { at = 0.4, feet = HIND, size = 5 }, { at = 0.75, feet = HIND, size = 4 } },
	attack_spit = { { at = 2.05, feet = ALL, size = 4 }, { at = 2.55, feet = ALL, size = 8 } },
}

local function slag(state: State, m: any, model: Model, floor: number, from: number)
	local t: number = m.t
	local pieces = m.body.pieces
	local pivot = model:GetPivot()
	local look = Vector3.new(pivot.LookVector.X, 0, pivot.LookVector.Z)
	look = if look.Magnitude > 0.1 then look.Unit else Vector3.zAxis
	local side = look:Cross(UP)
	local function paw(name: string): Vector3?
		local piece = pieces[name]
		return if piece then Vector3.new(piece.part.Position.X, floor + 0.3, piece.part.Position.Z) else nil
	end
	for _, row in SLAG_BOUNDS[m.clip] or {} do
		if not crossed(row.at, from, t) then
			continue
		end
		for _, name in row.feet do
			local at = paw(name)
			if at then
				ash(at, row.size, 3)
				Fx.fling(CFrame.lookAlong(at, UP, look), "chip", SLAG, 5, row.size, 0.9, 50, 0.7)
			end
		end
	end
	if m.clip == "attack_slide" then
		if crossed(1.28, from, t) then
			sound("slag_slide", pivot.Position)
		end
		if t >= 1.28 and t <= 2.4 and due(state, "slide", 0.045) then
			for i, name in FRONT do
				local at = paw(name)
				if at then
					local out = side * (if i == 1 then -1 else 1)
					if (at - pivot.Position):Dot(out) < 0 then
						out = -out
					end
					-- a wall of slag thrown aside, sparks in it, the furrow behind
					ash(at + UP, 5, 2, (out + UP * 0.8).Unit)
					Fx.fling(CFrame.lookAlong(at, (out + UP).Unit), "chip", SLAG, 6, 10, 1.2, 30, 0.8)
					embers(at + UP, (out + UP).Unit, 8, 40)
					furrow(Vector3.new(at.X, floor + 0.05, at.Z), look)
				end
			end
		end
	end
	local camera = workspace.CurrentCamera
	if m.clip == "run" and (pivot.Position - camera.CFrame.Position).Magnitude < 80 and due(state, "run", 0.22) then
		for _, name in ALL do
			local at = paw(name)
			if at then
				ash(at, 2.6, 1)
			end
		end
	end
end

---------------------------------------------------------------- the wendigo

local COLD = Color3.fromRGB(146, 164, 182)
local GRAVE = Color3.fromRGB(128, 136, 134)
local DEAD = Color3.fromRGB(128, 102, 62)

-- a few big soft wisps, faint enough that a whole pack of them stays clean
local function breath(at: Vector3, way: Vector3, strong: boolean)
	burst(at, way, Vector3.one * 0.3, {
		picture = Fx.TEX.wisp,
		colour = COLD,
		count = if strong then 3 else 2,
		size = 0.8,
		grow = 3.1,
		life = 1,
		speed = if strong then 5 else 2.5,
		spread = 12,
		fall = -0.6,
		clear = 0.75,
	})
end

local function leaves(at: Vector3, count: number, far: number)
	if not calm() then
		Fx.fling(CFrame.lookAlong(at, UP, Vector3.zAxis), "leaf", DEAD, count, far, 0.6, 80, 1.1)
	end
end

-- three claw furrows torn in the floor, swung from one side, with the soil out of them
local function rake(at: Vector3, look: Vector3, hand: number)
	local side = look:Cross(UP)
	local way = CFrame.Angles(0, math.rad(34 * hand), 0):VectorToWorldSpace(look)
	for k = -1, 1 do
		local on = at + side * k * 1.1
		Fx.crackMark(
			CFrame.lookAlong(on + Vector3.new(0, 0.07, 0), way),
			6.5 - math.abs(k),
			0.7,
			Color3.fromRGB(40, 30, 22),
			2.5
		)
	end
	if not calm() then
		Fx.fling(CFrame.lookAlong(at + UP * 0.4, (way + UP).Unit), "chip", SOIL, 10, 7, 0.6, 35, 0.6)
	end
	leaves(at + UP, 5, 5)
end

local function wendigo(state: State, m: any, model: Model, floor: number, from: number)
	local t: number = m.t
	local pivot = model:GetPivot()
	local look = Vector3.new(pivot.LookVector.X, 0, pivot.LookVector.Z)
	look = if look.Magnitude > 0.1 then look.Unit else Vector3.zAxis
	local foot = Vector3.new(pivot.X, floor, pivot.Z)
	if (foot - workspace.CurrentCamera.CFrame.Position).Magnitude > SEEN then
		return
	end
	local head = m.body.pieces.Head
	local mouth = if head then head.part.Position + look * 1 - UP * 0.4 else foot + UP * 6
	local attack = string.match(m.clip, "^attack_(%a+)")
	local dead = string.match(m.clip, "^death") ~= nil
	-- he breathes out as he winds up, and now and then when he stands
	if attack and crossed(0.15, from, t) then
		breath(mouth, (look - UP * 0.2).Unit, true)
	elseif m.clip == "idle" and due(state, "breath", 3 + math.random()) then
		breath(mouth, (look - UP * 0.2).Unit, false)
	end
	if dead and crossed(0.1, from, t) then
		leaves(foot + UP * 3, 18, 6)
		breath(mouth, (look + UP).Unit, true)
	end
	if not attack then
		return
	end
	local ahead = foot + look * 5
	if attack == "claw" then
		for i = 1, 2 do
			if crossed(m.marks[`hit{i}`], from, t) then
				rake(ahead, look, if i == 1 then 1 else -1)
				sound("wendigo_rake", ahead)
			end
		end
	elseif attack == "stalk" then
		if crossed(m.marks.release, from, t) then
			leaves(foot + UP, 6, 4)
		end
		if crossed(m.marks.hit1, from, t) then
			rake(ahead, look, 1)
			rake(ahead, look, -1)
			sound("wendigo_rake", ahead)
		end
	elseif attack == "lunge" then
		if crossed(m.marks.release, from, t) then
			leaves(foot + UP, 10, 5)
			Fx.fling(CFrame.lookAlong(foot + UP * 0.3, (UP - look).Unit), "chip", SOIL, 8, 7, 0.6, 40, 0.6)
		end
		if crossed(m.marks.hit1, from, t) then
			rake(foot + look * 2, look, 1)
			rake(foot + look * 2, look, -1)
			leaves(foot + UP, 14, 8)
			sound("wendigo_rake", foot)
		end
	elseif attack == "quake" then
		-- the scream: frost and grave dust driven out from him, the dead leaves with it
		if crossed(m.marks.hit1, from, t) then
			sound("wendigo_scream", mouth)
			breath(mouth, (look + UP * 0.3).Unit, true)
			for i = 1, 10 do
				local a = i / 10 * 6.283
				local way = Vector3.new(math.cos(a), 0.05, math.sin(a))
				burst(foot + way * 2 + UP * 0.8, way, Vector3.one, {
					picture = Fx.TEX.wisp,
					colour = if i % 2 == 0 then COLD else GRAVE,
					count = 1,
					size = 2,
					grow = 2.8,
					life = 1,
					speed = 18,
					spread = 8,
					fall = -0.6,
					clear = 0.75,
				})
			end
			burst(foot + UP * 2, UP, Vector3.new(8, 1, 8), {
				picture = Fx.TEX.spark,
				colour = COLD,
				count = 14,
				size = 0.3,
				grow = 0.4,
				life = 1,
				speed = 12,
				spread = 90,
				fall = 14,
				clear = 0.45,
			})
			leaves(foot + UP, 24, 10)
		end
	end
end

---------------------------------------------------------------- the Silk Matron

local DRY = Color3.fromRGB(150, 138, 118)
local SILK = Color3.fromRGB(214, 206, 188)
local LEGS = { "MidFootL", "MidFootR", "HindFootL", "HindFootR" }
local BLADES = { "ForeBladeL", "ForeBladeR" }

local function dry(at: Vector3, size: number, count: number)
	burst(at, UP, Vector3.new(2, 0.5, 2), {
		picture = owned("smoke_puff_4x4"),
		colour = DRY,
		count = count,
		size = size * 0.6,
		grow = 1.8,
		life = 0.9,
		speed = 7,
		spread = 75,
		fall = -1,
		clear = 0.4,
		flip = true,
	})
end

local function shreds(at: Vector3, count: number, speed: number)
	burst(at, UP, Vector3.new(3, 0.5, 3), {
		picture = owned("silk_strand"),
		colour = SILK,
		count = count,
		size = 1.8,
		grow = 0.8,
		life = 1.1,
		speed = speed,
		spread = 55,
		fall = 24,
		clear = 0.25,
	})
end

-- the line she hauls herself up, from her back to the roof
local function thread(state: State, from: Vector3)
	local line = state.thread
	if not line or not line.Parent then
		local made = hidden(CFrame.new(from), Vector3.one * 0.1)
		made.Transparency, made.Color, made.Material = 0.2, SILK, Enum.Material.SmoothPlastic
		Debris:AddItem(made, 2)
		line, state.thread = made, made
	end
	local held = line :: BasePart
	held.Size = Vector3.new(0.18, 45, 0.18)
	held.CFrame = CFrame.new(from + UP * 22.5)
end

local function matron(state: State, m: any, model: Model, floor: number, from: number)
	local t: number = m.t
	local pieces = m.body.pieces
	local pivot = model:GetPivot()
	local look = Vector3.new(pivot.LookVector.X, 0, pivot.LookVector.Z)
	look = if look.Magnitude > 0.1 then look.Unit else Vector3.zAxis
	local function under(name: string): Vector3?
		local piece = pieces[name]
		return if piece then Vector3.new(piece.part.Position.X, floor + 0.3, piece.part.Position.Z) else nil
	end
	local function feet(size: number, silk: number)
		for _, name in LEGS do
			local at = under(name)
			if at then
				dry(at, size, 2)
				if silk > 0 then
					shreds(at, silk, 16)
				end
			end
		end
	end
	local back = under("Sac") or Vector3.new(pivot.X, floor + 0.3, pivot.Z)
	if m.clip == "attack_rush" then
		if crossed(0.55, from, t) then
			for _, name in BLADES do
				local piece = pieces[name]
				if piece then
					local cf, size = piece.part.CFrame, piece.part.Size
					burst(cf * Vector3.new(0, -size.Y / 2, 0), UP, Vector3.one * 0.2, {
						picture = Fx.TEX.flare,
						colour = SILK,
						count = 1,
						size = 2.6,
						grow = 0.3,
						life = 0.45,
						speed = 0.1,
						spread = 1,
						fall = 0,
						clear = 0.2,
						glow = 0.5,
					})
				end
			end
		end
		if t >= 1 and t <= 2.3 and due(state, "rush", 0.09) then
			feet(3, 1)
			dry(back, 5, 2)
			Fx.crackMark(CFrame.lookAlong(Vector3.new(back.X, floor + 0.07, back.Z), look), 6, 2.2, DRY, 2.5)
		end
	elseif m.clip == "attack_pounce" then
		if crossed(0.9, from, t) then
			feet(5, 2)
		end
		if crossed(1.6, from, t) then
			local at = Vector3.new(pivot.X, floor + 0.1, pivot.Z)
			Fx.shockDecal(at, SILK, 10, 0.5)
			Fx.crackMark(CFrame.lookAlong(at, look), 12, 8, Color3.fromRGB(44, 36, 28), 3)
			feet(6, 3)
			shreds(at + UP, 14, 24)
		end
	elseif m.clip == "attack_drop" then
		if t >= 0.9 and t <= 2.2 then
			local body = pieces.Sac or pieces.Thorax
			if body then
				thread(state, body.part.Position)
			end
		end
		if state.thread and t > 2.2 then
			(state.thread :: BasePart):Destroy()
			state.thread = nil
		end
		if crossed(m.marks.hit1, from, t) then
			local at = Vector3.new(pivot.X, floor + 0.1, pivot.Z)
			Fx.crackMark(CFrame.lookAlong(at, look), 16, 12, Color3.fromRGB(44, 36, 28), 3.5)
			for i = 1, 8 do
				local a = i / 8 * 6.283
				dry(at + Vector3.new(math.cos(a) * 8, 0.3, math.sin(a) * 8), 8, 2)
			end
			shreds(at + UP, 24, 32)
		end
	elseif m.clip == "attack_stab" or m.clip == "attack_feint" then
		if crossed(0.55, from, t) or crossed(1.05, from, t) then
			feet(2.6, 1)
		end
	elseif m.clip == "attack_roll" then
		if t >= 1 and t <= 1.27 and due(state, "roll", 0.06) then
			dry(back, 6, 3)
			shreds(back, 3, 14)
		end
	elseif m.clip == "run" and (pivot.Position - workspace.CurrentCamera.CFrame.Position).Magnitude < 90 then
		if due(state, "run", 0.25) then
			feet(2.2, 0)
		end
	end
end

---------------------------------------------------------------- the mire slime

local GOO = Color3.fromRGB(78, 98, 52)

-- a wet patch it leaves on the floor, drying away
local function splat(at: Vector3, size: number, stays: number)
	if calm() then
		return
	end
	local part =
		hidden(CFrame.new(at + UP * 0.06) * CFrame.Angles(0, math.random() * 6.283, 0), Vector3.new(size, 0.05, size))
	local wet = Instance.new("Decal")
	wet.Texture, wet.Face = owned("splat_ground"), Enum.NormalId.Top
	wet.Color3, wet.Transparency = GOO, 0.25
	wet.Parent = part
	TweenService:Create(wet, TweenInfo.new(1.2, Enum.EasingStyle.Sine, Enum.EasingDirection.In, 0, false, stays), {
		Transparency = 1,
	}):Play()
	Debris:AddItem(part, stays + 1.3)
end

local function goo(at: Vector3, way: Vector3, count: number, speed: number, size: number)
	burst(at, way, Vector3.new(1.5, 0.4, 1.5), {
		picture = owned("drop"),
		colour = GOO,
		count = count,
		size = size,
		grow = 0.6,
		life = 0.7,
		speed = speed,
		spread = 60,
		fall = 60,
		clear = 0.15,
	})
end

local function slime(state: State, m: any, model: Model, floor: number, from: number)
	local t: number = m.t
	local piece = m.body.pieces.Body
	if not piece then
		return
	end
	local middle = piece.part.Position
	local wide: number = piece.part.Size.X
	local foot = Vector3.new(middle.X, floor, middle.Z)
	if (foot - workspace.CurrentCamera.CFrame.Position).Magnitude > SEEN then
		return
	end
	local function splash(size: number)
		splat(foot, wide * 2.4 * size, 3.5)
		goo(foot + UP * 0.4, UP, math.ceil(14 * size), 22 * size, 0.5 * size + 0.2)
	end
	if m.clip == "attack_pounce" or m.clip == "attack_slam" then
		if crossed(m.marks.hit1, from, t) then
			splash(if m.clip == "attack_slam" then 1.4 else 1.1)
		end
		if crossed(m.marks.release, from, t) then
			goo(foot + UP, UP, 6, 10, 0.5)
		end
	elseif m.clip == "attack_bump" then
		if crossed(m.marks.hit1, from, t) then
			splash(0.6)
		end
	elseif m.clip == "attack_spit" then
		if crossed(m.marks.release, from, t) then
			local maw = m.body.pieces.Maw
			if maw then
				local ahead = model:GetPivot().LookVector
				goo(maw.part.Position, (ahead + UP * 0.3).Unit, 8, 20, 0.45)
			end
		end
	elseif string.match(m.clip, "^death") then
		if crossed(0.3, from, t) then
			splash(1.6)
		end
	elseif m.clip == "walk" or m.clip == "run" then
		if due(state, "trail", if m.clip == "run" then 0.45 else 0.8) then
			splat(foot, wide * 1.1, 2)
		end
	end
	if due(state, "drip", 0.7 + math.random()) then
		local out = Vector3.new(math.random() - 0.5, 0, math.random() - 0.5) * wide
		goo(middle + out, -UP, 1, 2, 0.4)
	end
end

---------------------------------------------------------------- per frame

function GiantFx.step(m: any, fresh: boolean, from: number)
	local model = m.body.folder.Parent
	if not model then
		return
	end
	local state = states[m.id]
	if not state or state.folder ~= m.body.folder then
		state = { folder = m.body.folder, drips = {}, limp = {}, fed = {} }
		states[m.id] = state
	end
	local one = state :: State
	local since = if fresh then -1 else from
	if (model:GetPivot().Position - workspace.CurrentCamera.CFrame.Position).Magnitude > 320 then
		return
	end
	if m.body.kind == "drowned_toll" then
		one.wet = model:GetPivot().Position
		if string.match(m.clip, "^death") then
			if fresh then
				local at = model:GetPivot().Position
				crown(Vector3.new(at.X, m.floor, at.Z), 24, 20)
				flash(at, 60, 4, 1.5)
			end
		elseif not string.match(m.clip, "^sleep") then
			toll(one, m, model, m.floor, since)
			rest(one, m, model)
		end
	elseif m.body.kind == "antler_king" then
		king(one, m, model, m.floor, since)
	elseif string.match(m.body.kind, "^mire_slime") then
		slime(one, m, model, m.floor, since)
	elseif m.body.kind == "silk_matron" then
		matron(one, m, model, m.floor, since)
	elseif m.body.kind == "slagback" then
		slag(one, m, model, m.floor, since)
	else
		wendigo(one, m, model, m.floor, since)
	end
end

function GiantFx.forget(id: number)
	states[id] = nil
end

for _, layers in BossSounds.SPELLS do
	for _, layer in layers do
		for _, id in layer.ids do
			Sfx.load(id, "World")
		end
	end
end

return GiantFx
