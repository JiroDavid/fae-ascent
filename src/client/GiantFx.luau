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
local FOAM = Color3.fromRGB(202, 228, 224)
local SOIL = Color3.fromRGB(96, 72, 46)
local DUST = Color3.fromRGB(148, 128, 100)
local TURF = Color3.fromRGB(82, 90, 70)
local UP = Vector3.yAxis

type State = {
	folder: Model,
	drips: { ParticleEmitter },
	limp: { [string]: boolean },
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
	return if id and id > 0 then `rbxassetid://{id}` else Fx.TEX.puff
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
		clear = 0.1,
		glow = 0.25,
	})
end

local function sheets(at: Vector3, area: Vector3, count: number, size: number, speed: number, way: Vector3?)
	burst(at, way or UP, area, {
		picture = owned("water_splash_4x4"),
		colour = WATER:Lerp(FOAM, 0.35),
		count = count,
		size = size,
		grow = 1.3,
		life = 0.8,
		speed = speed,
		spread = 15,
		fall = 6,
		clear = 0.15,
		glow = 0.2,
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
				sheets(where + UP * 3, Vector3.new(12, 1, 18), 6, 9, 18)
				drops(where + UP, Vector3.new(12, 1, 18), 50, 55, 1.2, 50)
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
				crown(where, radius, if i == 4 then 16 else 9)
				flash(where + UP * 4, 30, 2, 0.4)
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
				drops(where + UP * 8, Vector3.new(5, 10, 5), 80, 80, 1.1, 30)
				crown(where, 7, 7)
				flash(where + UP * 8, 40, 3, 0.35)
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
	else
		king(one, m, model, m.floor, since)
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
