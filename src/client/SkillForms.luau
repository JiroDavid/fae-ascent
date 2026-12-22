--!strict
-- how the attacks of the skill tree look: a form says what happens, an element says what it is made of
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Attacks = require(Shared.Data.Attacks)
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local FEET = 2.8
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local FIRE = "rbxasset://textures/particles/fire_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"

type Element = { main: Color3, light: Color3, deep: Color3, texture: string, glow: number }
-- one hit of a move: radius and length already include the reach from the tree
type Hit = {
	cf: CFrame,
	range: number,
	width: number,
	ahead: number,
	el: Element,
	kind: string,
	first: boolean,
	last: boolean,
	waves: number,
}

local rgb = Color3.fromRGB
local ELEMENTS: { [string]: Element } = {
	fire = { main = rgb(255, 112, 36), light = rgb(255, 214, 120), deep = rgb(170, 34, 12), texture = FIRE, glow = 0.8 },
	shadow = { main = rgb(112, 98, 190), light = rgb(214, 208, 255), deep = rgb(26, 20, 48), texture = SMOKE, glow = 0 },
	wind = {
		main = rgb(120, 236, 176),
		light = rgb(236, 255, 244),
		deep = rgb(40, 150, 110),
		texture = SMOKE,
		glow = 0.6,
	},
	wild = {
		main = rgb(255, 160, 44),
		light = rgb(255, 240, 180),
		deep = rgb(170, 40, 24),
		texture = SPARK,
		glow = 0.8,
	},
	water = {
		main = rgb(48, 136, 245),
		light = rgb(196, 242, 255),
		deep = rgb(18, 66, 170),
		texture = SMOKE,
		glow = 0.4,
	},
	dark = { main = rgb(156, 64, 226), light = rgb(236, 190, 255), deep = rgb(44, 10, 78), texture = SMOKE, glow = 0.1 },
	sound = {
		main = rgb(255, 104, 182),
		light = rgb(255, 224, 242),
		deep = rgb(150, 60, 220),
		texture = SPARK,
		glow = 1,
	},
	earth = { main = rgb(196, 146, 84), light = rgb(255, 224, 156), deep = rgb(104, 80, 60), texture = SMOKE, glow = 0 },
	spark = {
		main = rgb(255, 200, 60),
		light = rgb(255, 252, 226),
		deep = rgb(120, 130, 150),
		texture = SPARK,
		glow = 1,
	},
}
-- the dark of a split in the ground
local CRACK = rgb(34, 24, 18)
local NOTES = { rgb(255, 120, 190), rgb(255, 205, 90), rgb(120, 220, 255), rgb(170, 130, 255) }

-- the Blender mesh each element throws around, and how big it is next to a plain mote
local MOTES: { [string]: { name: string, scale: number } } = {
	earth = { name = "fx_boulder", scale = 0.55 },
	water = { name = "fx_drop", scale = 0.6 },
	fire = { name = "fx_flame", scale = 0.7 },
	wind = { name = "fx_leaf", scale = 1.5 },
	shadow = { name = "fx_shard", scale = 1 },
	wild = { name = "fx_shard", scale = 0.9 },
	dark = { name = "fx_thorn", scale = 0.8 },
	spark = { name = "fx_gear", scale = 0.5 },
	sound = { name = "fx_note", scale = 0.9 },
}
-- what grows out of the ground for each element
local SPIKES: { [string]: string } = {
	earth = "fx_rock_spike",
	fire = "fx_flame",
	water = "fx_drop",
	wind = "fx_tornado",
	dark = "fx_thorn",
	shadow = "fx_shard",
	wild = "fx_shard",
	spark = "fx_bolt",
	sound = "fx_note",
}
-- long meshes are built standing up; this lays them along the way they fly
local LAY_FLAT: { [string]: number } = { fx_shard = math.rad(-90), fx_drop = math.rad(90), fx_thorn = math.rad(-90) }

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

---------------------------------------------------------------- the pieces every form is put together from

local function puff(at: Vector3, el: Element, size: number, count: number, rise: number, spread: number)
	local anchor = Fx.neon(Vector3.new(spread, 0.2, spread), CFrame.new(at), el.main)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = el.texture
	e.Color = ColorSequence.new(el.light, if el.texture == FIRE then el.deep else el.main)
	e.LightEmission, e.LightInfluence = el.glow, 0
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, size * 0.4),
		NumberSequenceKeypoint.new(0.35, size),
		NumberSequenceKeypoint.new(1, size * 0.3),
	})
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.35),
		NumberSequenceKeypoint.new(0.6, 0.6),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(0.4, 0.9)
	e.Speed = NumberRange.new(rise * 0.5, rise)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-90, 90)
	e.SpreadAngle = Vector2.new(35, 35)
	e.Rate = 0
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, 1)
end

local function flash(at: Vector3, color: Color3, range: number, time: number)
	local anchor = Fx.neon(Vector3.one * 0.2, CFrame.new(at), color)
	anchor.Transparency = 1
	local light = Instance.new("PointLight")
	-- kept short and soft so a burst lights the caster's spot, not the street (no overwhelming lights)
	light.Color, light.Range, light.Brightness = color, math.min(range, 22), 3
	light.Parent = anchor
	TweenService:Create(light, TweenInfo.new(time), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time)
end

local function note(at: CFrame, to: CFrame, color: Color3, size: number, time: number)
	for _, part in
		{
			{ 0.55, 0.4, 0.2, 0, 0, 0.35 },
			{ 0.12, 1.25, 0.12, 0.24, 0.6, 0 },
			{ 0.5, 0.16, 0.12, 0.44, 1.1, -0.6 },
		}
	do
		local offset = CFrame.new(part[4] * size, part[5] * size, 0) * CFrame.Angles(0, 0, part[6])
		local p = Fx.neon(Vector3.new(part[1], part[2], part[3]) * size, at * offset, color)
		Fx.fade(p, time, { CFrame = to * offset })
	end
end

-- one loose piece of the element, flying from one place to another
local function mote(h: Hit, from: CFrame, to: CFrame, size: number, time: number)
	local el, kind = h.el, h.kind
	local look = MOTES[kind]
	if look and Fx.has(look.name) then
		local name = look.name
		local s = size * look.scale
		local way = if (to.Position - from.Position).Magnitude > 0.05
			then CFrame.lookAt(from.Position, to.Position)
			else from
		local lay = LAY_FLAT[name]
		local tumble = name == "fx_boulder" or name == "fx_gear"
		local start = if lay
			then way * CFrame.Angles(lay, 0, 0)
			elseif tumble then from * CFrame.Angles(between(0, 6), between(0, 6), 0)
			else from
		local finish = if lay
			then (way + (to.Position - from.Position)) * CFrame.Angles(lay, 0, 0)
			elseif tumble then to * CFrame.Angles(between(1, 4), between(1, 4), between(0, 2))
			else to
		local color = if kind == "sound"
			then NOTES[math.random(#NOTES)]
			elseif kind == "earth" then el.deep:Lerp(el.main, math.random() * 0.5)
			elseif math.random() < 0.4 then el.light
			else el.main
		local p = Fx.mesh(
			name,
			start,
			s,
			color,
			if kind == "earth" then Enum.Material.Slate elseif kind == "water" then Enum.Material.Glass else nil
		)
		if p then
			p.Transparency = if kind == "water" or kind == "wind" then 0.15 else 0
			Fx.morph(p, name, finish, s * (if kind == "earth" then 0.8 else 0.35), time)
			return
		end
	end
	if kind == "sound" then
		note(from, to, NOTES[math.random(#NOTES)], size * 1.3, time)
	elseif kind == "earth" then
		local rock = Fx.neon(
			Vector3.new(between(0.7, 1.2), between(0.6, 1), 1) * size,
			from,
			el.deep:Lerp(el.main, math.random() * 0.5)
		)
		rock.Material = Enum.Material.Slate
		Fx.fade(rock, time, { CFrame = to * CFrame.Angles(between(1, 4), between(1, 4), 0) })
	elseif kind == "water" then
		local drop = Fx.neon(
			Vector3.one * size * 0.8,
			from,
			if math.random() < 0.4 then el.light else el.main,
			Enum.PartType.Ball
		)
		drop.Transparency = 0.15
		Fx.fade(drop, time, { CFrame = to, Size = Vector3.one * size * 0.2 })
	elseif kind == "shadow" or kind == "wind" or kind == "wild" then
		-- thin blades, leaves of wind, sharp claws
		local blade = Fx.neon(
			Vector3.new(0.12, 0.12, 2.2) * size,
			CFrame.lookAt(from.Position, to.Position + Vector3.new(0, 0.01, 0)),
			if math.random() < 0.5 then el.light else el.main
		)
		Fx.fade(blade, time, {
			CFrame = CFrame.lookAt(to.Position, to.Position + (to.Position - from.Position) + Vector3.new(0, 0.01, 0)),
			Size = Vector3.new(0.03, 0.03, 2.6) * size,
		})
	else
		local shard = Fx.neon(
			Vector3.one * size * 0.7,
			from * CFrame.Angles(1, 1, 0),
			if math.random() < 0.5 then el.light else el.main
		)
		Fx.fade(shard, time, { CFrame = to * CFrame.Angles(3, 2, 1), Size = Vector3.one * 0.05 })
	end
end

local function scatter(h: Hit, at: CFrame, count: number, reach: number, lift: number)
	for i = 1, count do
		local out = at * CFrame.Angles(0, math.rad(i * 360 / count + between(-15, 15)), 0)
		mote(
			h,
			out * CFrame.new(0, 0.3, -reach * 0.2),
			out * CFrame.new(0, between(0.2, 1) * lift, -reach * between(0.6, 1)),
			between(0.6, 1.2),
			between(0.45, 0.85)
		)
	end
end

-- a mesh that stays put for a while, turning slowly, then fades
local function linger(
	name: string,
	cf: CFrame,
	scale: Vector3 | number,
	color: Color3,
	time: number,
	turn: number,
	material: Enum.Material?
): BasePart?
	local p = Fx.mesh(name, cf, scale, color, material)
	if not p then
		return nil
	end
	local at = Fx.fit(name, cf * CFrame.Angles(0, turn, 0), scale)
	TweenService:Create(p, TweenInfo.new(time, Enum.EasingStyle.Linear), { CFrame = at }):Play()
	task.delay(time, function()
		Fx.morph(p, name, cf * CFrame.Angles(0, turn * 1.2, 0), scale, 0.4)
	end)
	return p
end

local function circle(h: Hit, at: Vector3, radius: number, time: number)
	Fx.ring(at, radius, h.el.main, time)
	-- the inner ring is hotter than the outer but not white: a pale ring this wide reads as a flat white disc at night
	task.delay(0.07, Fx.ring, at, radius * 0.7, h.el.light:Lerp(h.el.main, 0.5), time * 0.8)
end

-- glowing marks on the floor that show exactly where the hit was
local function brand(h: Hit, floor: CFrame, radius: number, time: number)
	local up = floor * CFrame.new(0, 0.12, 0)
	if h.kind == "earth" then
		local crack =
			linger("fx_crack", up, Vector3.new(radius, 0.6, radius), CRACK, time + 0.4, 0, Enum.Material.SmoothPlastic)
		if crack then
			linger(
				"fx_crack",
				up * CFrame.Angles(0, 1.1, 0),
				Vector3.new(radius * 0.7, 3, radius * 0.7),
				h.el.main,
				time,
				0
			)
			return
		end
	end
	local rune = linger("fx_rune_circle", up, Vector3.new(radius, 2, radius), h.el.main, time + 0.2, math.rad(50))
	if rune then
		-- a brand marks the ground, it does not light it: see-through, and the inner ring no paler than the outer
		rune.Transparency = 0.4
		local inner = linger(
			"fx_rune_circle",
			up * CFrame.new(0, 0.05, 0),
			Vector3.new(radius * 0.55, 2, radius * 0.55),
			h.el.light:Lerp(h.el.main, 0.6),
			time,
			math.rad(-80)
		)
		if inner then
			inner.Transparency = 0.45
		end
		return
	end
	local n = 36
	for i = 1, n do
		local at = floor * CFrame.Angles(0, math.rad(i * 360 / n), 0) * CFrame.new(0, 0.1, -radius)
		Fx.fade(Fx.neon(Vector3.new(radius * 0.14, 0.1, 0.25), at, h.el.main), 0.5, {}, time)
	end
	for i = 1, 8 do
		local at = floor * CFrame.Angles(0, math.rad(i * 45), 0)
		local spoke = Fx.neon(Vector3.new(0.18, 0.1, radius * 0.45), at * CFrame.new(0, 0.1, -radius * 0.6), h.el.light)
		Fx.fade(spoke, 0.5, {}, time)
	end
end

-- something that grows out of the ground: stone, thorn, geyser or flame
local function spike(h: Hit, at: CFrame, tall: number, wide: number, time: number)
	local el = h.el
	local lean = at * CFrame.Angles(between(-0.25, 0.25), between(0, 6), between(-0.25, 0.25))
	local round = h.kind == "water" or h.kind == "fire" or h.kind == "wind"
	local name = SPIKES[h.kind]
	if name and Fx.has(name) then
		local _, base = Fx.fit(name, CFrame.new(), 1)
		local k = wide / math.max(base.X, base.Z) * 1.3
		local full = Vector3.new(k, tall / base.Y, k)
		local color = if h.kind == "earth"
			then el.deep:Lerp(el.main, math.random() * 0.6)
			elseif h.kind == "sound" then NOTES[math.random(#NOTES)]
			elseif h.kind == "dark" then el.deep:Lerp(el.main, 0.4 + math.random() * 0.6)
			elseif h.kind == "fire" and math.random() < 0.75 then el.main:Lerp(el.deep, math.random() * 0.7)
			elseif math.random() < 0.35 then el.light
			else el.main
		local root = lean * CFrame.new(0, -0.3, 0)
		local p = Fx.mesh(
			name,
			root,
			full * Vector3.new(0.3, 0.05, 0.3),
			color,
			if h.kind == "earth" then Enum.Material.Slate elseif h.kind == "water" then Enum.Material.Glass else nil
		)
		if p then
			p.Transparency = if round then 0.2 else 0
			local goal, size = Fx.fit(name, root, full)
			TweenService:Create(p, TweenInfo.new(0.14, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
				CFrame = goal,
				Size = size,
			}):Play()
			if h.kind == "water" then
				local ring = Fx.mesh("fx_splash", at, Vector3.new(k * 0.6, k * 0.4, k * 0.6), el.light)
				if ring then
					ring.Transparency = 0.2
					Fx.morph(ring, "fx_splash", at, Vector3.new(k * 1.2, k, k * 1.2), 0.5)
				end
			end
			task.delay(time, function()
				Fx.morph(
					p,
					name,
					lean * CFrame.new(0, if round then tall * 0.3 else -tall * 0.5, 0),
					full * (if round then Vector3.new(0.3, 1.2, 0.3) else Vector3.new(1, 0.4, 1)),
					0.3
				)
			end)
			Debris:AddItem(p, time + 1)
			return
		end
	end
	local p = Fx.neon(Vector3.new(wide, 0.4, wide), at, if math.random() < 0.35 then el.light else el.main)
	if h.kind == "earth" then
		p.Material, p.Color = Enum.Material.Slate, el.deep:Lerp(el.main, math.random() * 0.6)
	elseif round then
		p.Transparency = 0.25
	end
	local up = TweenInfo.new(0.14, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	TweenService:Create(p, up, {
		Size = Vector3.new(wide * 0.55, tall, wide * 0.55),
		CFrame = lean * CFrame.new(0, tall / 2 - 0.3, 0),
	}):Play()
	task.delay(time, function()
		Fx.fade(p, 0.3, {
			Size = Vector3.new(0.1, if round then tall * 1.3 else 0.3, 0.1),
			CFrame = lean * CFrame.new(0, if round then tall * 0.8 else 0, 0),
		})
	end)
	Debris:AddItem(p, time + 1)
end

-- a crescent standing in the air that flies forward
-- a mesh that runs forward along the ground and fades near the end
local function charge(
	name: string,
	from: CFrame,
	travel: Vector3,
	scale: Vector3 | number,
	color: Color3,
	time: number,
	clear: number,
	spin: number?,
	material: Enum.Material?
): boolean
	local p = Fx.mesh(name, from, scale, color, material)
	if not p then
		return false
	end
	p.Transparency = clear
	local at = Fx.fit(name, (from + travel) * CFrame.Angles(0, spin or 0, 0), scale)
	TweenService:Create(p, TweenInfo.new(time, Enum.EasingStyle.Linear), { CFrame = at }):Play()
	Fx.fade(p, time * 0.35, {}, time * 0.65)
	return true
end

local function crescent(h: Hit, from: CFrame, distance: number, radius: number, time: number)
	local travel = from.LookVector * distance
	local ground = from * CFrame.new(0, -(FEET - 0.8), 0)
	if h.kind == "water" and Fx.has("fx_wave") then
		local s = Vector3.new(radius / 1.2, radius * 0.75 / 1.54, radius * 0.6 / 1.54)
		charge("fx_wave", ground, travel, s, h.el.main, time, 0.3, nil, Enum.Material.Glass)
		charge(
			"fx_wave",
			ground * CFrame.new(0, 0.3, 0.6),
			travel,
			s * Vector3.new(0.85, 0.8, 0.8),
			h.el.light,
			time,
			0.65
		)
		return
	elseif h.kind == "wild" and Fx.has("fx_beast") then
		local s = math.clamp(radius * 0.32, 0.7, 1.5)
		charge("fx_beast", ground, travel, s, h.el.main, time, 0.3)
		charge("fx_claw", from * CFrame.new(0, 0.5, -2), travel, s * 1.2, h.el.light, time * 0.8, 0.1)
		return
	elseif h.kind == "wind" and Fx.has("fx_gust") then
		charge("fx_gust", from, travel, Vector3.new(radius, 3, radius), h.el.main, time, 0.25, math.rad(200))
		charge(
			"fx_gust",
			from * CFrame.new(0, 0.8, 0),
			travel,
			Vector3.new(radius * 0.7, 3, radius * 0.7),
			h.el.light,
			time,
			0.4,
			math.rad(-160)
		)
		return
	end
	if h.kind == "wild" then
		for i = -1, 1 do
			Fx.arc(from * CFrame.new(0, i * 0.9, 0), radius, 12, h.el.main, 1, travel, time, h.el.light)
		end
	else
		Fx.arc(from, radius, 8, h.el.main, 3.4, travel, time, h.el.light)
		Fx.arc(from * CFrame.new(0, 0.2, 1.2), radius * 0.75, -6, h.el.deep, 1.8, travel, time * 1.1, h.el.main)
		if Fx.has("fx2_crescent") then
			-- a wider dimmer crescent riding behind the arcs gives the wave its weight
			charge(
				"fx2_crescent",
				from * CFrame.Angles(0, 0, math.rad(8)) * CFrame.new(0, 0.1, 0.4),
				travel,
				Vector3.new(radius * 1.15, 1.4, radius * 1.15),
				h.el.main,
				time * 1.05,
				0.45
			)
		end
		Fx.streaks(from * CFrame.new(0, 0.3, -1), h.el.light, 6, 3)
	end
end

local function slash(h: Hit, radius: number, tilt: number, turn: number)
	local cf = h.cf * CFrame.new(0, 0.2, 0) * CFrame.Angles(0, math.rad(turn), 0)
	if h.kind == "wild" and Fx.has("fx_claw") then
		local at = cf * CFrame.new(0, 0, -radius * 0.6) * CFrame.Angles(0, 0, math.rad(tilt * 0.6))
		local p = Fx.mesh("fx_claw", at, radius * 0.5, h.el.light)
		if p then
			Fx.morph(p, "fx_claw", at * CFrame.new(-0.6, -0.6, -0.8), radius * 0.62, 0.3)
		end
		Fx.arc(cf, radius, tilt, h.el.main, 1.4, nil, 0.3, h.el.light)
		return
	end
	if h.kind == "wild" then
		for i = -1, 1 do
			Fx.arc(
				cf * CFrame.new(0, i * 0.8, 0),
				radius - math.abs(i) * 0.6,
				tilt,
				h.el.main,
				0.9,
				nil,
				0.3,
				h.el.light
			)
		end
	else
		Fx.arc(cf, radius, tilt, h.el.main, 2.8, nil, 0.36, h.el.light)
		Fx.arc(cf * CFrame.new(0, -0.4, 0), radius * 0.72, tilt + 6, h.el.deep, 1.8, nil, 0.42, h.el.main)
	end
end

---------------------------------------------------------------- the forms

local Forms: { [string]: (Hit) -> () } = {}
local swap = 1

function Forms.sweep(h)
	swap = -swap
	local r = h.range * (if h.last then 0.85 else 0.7)
	slash(h, r, 26 * swap, 0)
	if h.last then
		slash(h, r, -26 * swap, 0)
	end
	for i = -3, 3 do
		local out = h.cf * CFrame.Angles(0, math.rad(i * 22), 0)
		mote(
			h,
			out * CFrame.new(0, -0.5, -r * 0.6),
			out * CFrame.new(0, between(0, 2.5), -h.range),
			between(0.6, 1),
			0.5
		)
	end
	puff((h.cf * CFrame.new(0, -1, -r * 0.7)).Position, h.el, 4, 8, 8, 6)
end

function Forms.rush(h)
	local far = h.range
	for i = 1, 8 do
		local off = CFrame.new(between(-h.width, h.width) * 0.6, between(-2, 2), -far * 0.4)
		local line =
			Fx.neon(Vector3.new(0.16, 0.16, far * 0.6), h.cf * off, if i % 2 == 0 then h.el.light else h.el.main)
		Fx.fade(line, 0.35, { Size = Vector3.new(0.02, 0.02, far * 0.8), CFrame = h.cf * off * CFrame.new(0, 0, -3) })
	end
	slash(h, h.width * 1.3, 90, 0)
	local front = h.cf * CFrame.new(0, -FEET + 0.4, -far * 0.6)
	circle(h, front.Position, h.width * 1.4, 0.4)
	scatter(h, front, 10, h.width * 1.5, 4)
	puff(front.Position, h.el, 4, 10, 10, 4)
end

function Forms.lance(h)
	local from = h.cf * CFrame.new(0, 0.4, -3)
	local to = h.cf * CFrame.new(0, 0.4, -h.range)
	local time = 0.12 + h.range / 260
	for _, layer in { { 0.7, 10, h.el.light, 0 }, { 1.7, 8, h.el.main, 0.45 } } :: { any } do
		local spear = Fx.neon(Vector3.new(layer[1], layer[1], layer[2]), from, layer[3])
		local tip = Instance.new("SpecialMesh")
		tip.MeshType = Enum.MeshType.Sphere
		tip.Parent = spear
		spear.Transparency = layer[4]
		TweenService:Create(spear, TweenInfo.new(time, Enum.EasingStyle.Linear), { CFrame = to }):Play()
		Debris:AddItem(spear, time)
	end
	local steps = math.floor(h.range / 4)
	for i = 1, steps do
		task.delay(time * i / steps, function()
			local at = h.cf * CFrame.new(0, 0.4, -h.range * i / steps)
			Fx.arc(at * CFrame.Angles(math.rad(90), 0, 0), 1.6, 0, h.el.main, 0.6, nil, 0.3, h.el.light)
			mote(h, at, at * CFrame.new(between(-3, 3), between(-1, 3), -2), between(0.5, 0.9), 0.45)
		end)
	end
	task.delay(time, function()
		Fx.sparks(to.Position, h.el.main, 40, 32)
		puff(to.Position, h.el, 5, 14, 10, 2)
		flash(to.Position, h.el.main, 18, 0.35)
	end)
end

function Forms.wave(h)
	local count = h.waves
	local low = h.cf * CFrame.new(0, -0.8, -2)
	for i = 0, count do
		task.delay(i * Attacks.WAVE_GAP, function()
			local side = if count == 0 then 0 else (i % 3 - 1) * h.width * 0.45
			local from = low * CFrame.new(side, 0, 0)
			crescent(h, from, h.range - 4, h.width * (if count == 0 then 0.95 else 0.7), 0.6)
			if h.kind == "wild" and not Fx.has("fx_beast") then
				-- two eyes and a pair of ears make it a beast
				for _, x in { -0.7, 0.7 } do
					for _, piece in { { 0.4, 1.6 }, { 0.25, 2.8 } } do
						local at = from * CFrame.new(x, piece[2], -2)
						local eye = Fx.neon(Vector3.new(piece[1], piece[1] * 2, piece[1]), at, h.el.light)
						Fx.fade(eye, 0.6, { CFrame = at + low.LookVector * (h.range - 4) })
					end
				end
			end
			for k = 1, 5 do
				task.delay(k * 0.07, function()
					local at = from * CFrame.new(between(-3, 3), -1.4, -h.range * k / 5.5)
					puff(at.Position, h.el, 4, 5, 9, 3)
					mote(h, at, at * CFrame.new(between(-2, 2), between(2, 4), -4), between(0.6, 1.1), 0.5)
				end)
			end
		end)
	end
end

function Forms.spikes(h)
	local floor = h.cf * CFrame.new(0, -FEET, 0)
	local steps = math.floor(h.range / 3)
	for i = 1, steps do
		task.delay(i * 0.035, function()
			local grow = 0.6 + 0.6 * i / steps
			for _, side in { -1, 0, 1 } do
				local at = floor
					* CFrame.new(
						side * h.width * 0.55 + between(-0.6, 0.6),
						0,
						-h.range * i / steps + between(-0.8, 0.8)
					)
				spike(h, at, between(4, 6.5) * grow * (if side == 0 then 1.2 else 0.8), between(1.1, 1.9), 0.35)
			end
			if i % 2 == 0 then
				puff((floor * CFrame.new(0, 0.2, -h.range * i / steps)).Position, h.el, 4.5, 6, 12, h.width)
			end
		end)
	end
	flash((floor * CFrame.new(0, 3, -h.range * 0.5)).Position, h.el.main, 26, 0.6)
end

function Forms.fan(h)
	local count = 9
	for i = 1, count do
		local turn = CFrame.Angles(0, math.rad((i - (count + 1) / 2) * 5.5), 0)
		local from = h.cf * turn * CFrame.new(0, between(0, 0.8), -2)
		local to = h.cf * turn * CFrame.new(0, between(-1, 1.5), -h.range)
		mote(h, from, to, 1.3, 0.35)
		local line =
			Fx.neon(Vector3.new(0.08, 0.08, h.range * 0.5), from * CFrame.new(0, 0, -h.range * 0.3), h.el.light)
		Fx.fade(
			line,
			0.3,
			{ Size = Vector3.new(0.02, 0.02, h.range * 0.8), CFrame = from * CFrame.new(0, 0, -h.range * 0.55) }
		)
	end
	if h.last then
		crescent(h, h.cf * CFrame.new(0, 0.2, -1), h.range * 0.6, 4, 0.4)
	end
	puff((h.cf * CFrame.new(0, 0, -3)).Position, h.el, 3.5, 8, 8, 2)
end

function Forms.dash(h)
	-- the body is already on the far side, the line runs back to where it came from
	local middle = h.cf * CFrame.new(0, 0, h.range * 0.45)
	local left = h.cf * CFrame.new(0, -FEET, h.range * 0.9)
	if Fx.has("fx2_afterimage") then
		for i, turn in { 0, 2.1, 4.2 } do
			local at = left * CFrame.Angles(0, turn + between(-0.3, 0.3), 0) * CFrame.new(0, -0.2, -between(0.4, 1))
			local p = Fx.mesh("fx2_afterimage", at, between(1.1, 1.6), if i == 1 then h.el.light else h.el.deep)
			if p then
				p.Transparency = if i == 1 then 0.25 else 0.4
				Fx.morph(p, "fx2_afterimage", at * CFrame.new(0, -1.5, 0), between(0.4, 0.6), 0.5, 0.25)
			end
		end
	end
	Fx.wisps((left * CFrame.new(0, 1.5, 0)).Position, h.el.deep, 6, 3, 4)
	for i = 1, 10 do
		local off = CFrame.new(between(-1.6, 1.6), between(-2.2, 2.2), 0)
		local line =
			Fx.neon(Vector3.new(0.14, 0.14, h.range * 0.9), middle * off, if i % 3 == 0 then h.el.light else h.el.main)
		Fx.fade(line, 0.4, { Size = Vector3.new(0.02, 0.02, h.range) })
	end
	for i = 1, 5 do
		local at = h.cf * CFrame.new(0, 0, h.range * 0.18 * i)
		task.delay((5 - i) * 0.03, function()
			slash({
				cf = at,
				range = h.range,
				width = h.width,
				ahead = 0,
				el = h.el,
				kind = h.kind,
				first = true,
				last = false,
				waves = 0,
			}, h.width * 0.8, if i % 2 == 0 then 50 else -50, 0)
			puff(at.Position, h.el, 4, 5, 5, 2)
		end)
	end
end

function Forms.slam(h)
	local floor = h.cf * CFrame.new(0, -FEET, 0)
	circle(h, floor.Position, h.range, 0.55)
	Fx.shock(floor.Position, h.range * 0.9, h.el.light, 0.5)
	brand(h, floor, h.range * 0.95, 0.5)
	scatter(h, floor, 18, h.range, 7)
	for i = 1, 10 do
		local out = floor * CFrame.Angles(0, math.rad(i * 36), 0) * CFrame.new(0, 0, -h.range * 0.6)
		spike(h, out, between(2.5, 4.5), between(1, 1.6), 0.4)
	end
	puff(floor.Position, h.el, 7, 24, 16, 8)
	Fx.sparks(floor.Position + Vector3.yAxis, h.el.main, 60, 40)
	flash(floor.Position + Vector3.yAxis * 4, h.el.main, h.range * 2, 0.6)
end

function Forms.spin(h)
	swap = -swap
	for i, way in { 0, 120, 240 } do
		task.delay((i - 1) * 0.04, slash, h, h.range * (0.6 + 0.14 * i), 7 * swap, way)
	end
	local waist = h.cf * CFrame.new(0, -0.5, 0)
	scatter(h, waist, 14, h.range, 2)
	circle(h, (h.cf * CFrame.new(0, -FEET, 0)).Position, h.range, 0.5)
	for i = 1, 6 do
		local out = waist * CFrame.Angles(0, math.rad(i * 60), 0)
		puff((out * CFrame.new(0, 0, -h.range * 0.65)).Position, h.el, 4, 5, 6, 3)
	end
end

function Forms.burst(h)
	local floor = h.cf * CFrame.new(0, -FEET, 0)
	-- an energy shell that sweeps out through the caster, not a glowing ball over them
	local ball = Fx.neon(Vector3.one * 3, h.cf, h.el.main, Enum.PartType.Ball)
	ball.Material, ball.Transparency = Enum.Material.ForceField, 0.2
	Fx.fade(ball, 0.5, { Size = Vector3.one * h.range * 1.7 })
	circle(h, floor.Position, h.range, 0.6)
	brand(h, floor, h.range * 0.95, 0.7)
	for i = 1, 12 do
		local out = floor * CFrame.Angles(0, math.rad(i * 30), 0)
		mote(
			h,
			out * CFrame.new(0, 0.5, -2),
			out * CFrame.new(0, between(4, 8), -h.range * between(0.5, 0.9)),
			between(0.8, 1.3),
			between(0.6, 1)
		)
	end
	puff(floor.Position, h.el, 6, 22, 16, 9)
	flash(h.cf.Position, h.el.main, h.range * 2, 0.6)
end

-- a mesh standing on the ground that keeps turning for a while
local function whirl(
	name: string,
	floor: CFrame,
	scale: Vector3,
	color: Color3,
	time: number,
	clear: number,
	speed: number,
	material: Enum.Material?
)
	local p = Fx.mesh(name, floor, scale, color, material)
	if not p then
		return
	end
	p.Transparency = clear
	local born = os.clock()
	local turning: RBXScriptConnection
	turning = RunService.PreRender:Connect(function()
		local age = os.clock() - born
		if age > time or not p.Parent then
			turning:Disconnect()
			if p.Parent then
				Fx.fade(p, 0.35, {})
			end
			return
		end
		local grow = math.min(1, age * 6)
		p.CFrame, p.Size = Fx.fit(name, floor * CFrame.Angles(0, age * speed, 0), scale * Vector3.new(1, grow, 1))
	end)
	Debris:AddItem(p, time + 1)
end

function Forms.vortex(h)
	local floor = h.cf * CFrame.new(0, -FEET, -h.ahead)
	local time = 0.55 + h.waves * Attacks.WAVE_GAP
	if h.kind == "wind" and Fx.has("fx_tornado") then
		local tall = if h.waves > 0 then h.range * 1.6 else h.range * 0.9
		local wide = h.range * 0.75
		-- the tornado stands on the caster: kept see-through so the caster stays readable inside it
		whirl("fx_tornado", floor, Vector3.new(wide, tall / 3.1, wide), h.el.deep, time, 0.45, 9)
		whirl(
			"fx_funnel",
			floor,
			Vector3.new(wide * 0.85, tall / 3.0, wide * 0.85),
			h.el.main,
			time,
			0.7,
			-6,
			Enum.Material.Glass
		)
	elseif Fx.has("fx_gust") then
		whirl("fx_gust", floor * CFrame.new(0, 0.3, 0), Vector3.new(h.range, 4, h.range), h.el.main, time, 0.2, 8)
		whirl(
			"fx_gust",
			floor * CFrame.new(0, 1.2, 0),
			Vector3.new(h.range * 0.6, 4, h.range * 0.6),
			h.el.light,
			time,
			0.35,
			-10
		)
	end
	for wave = 0, h.waves do
		task.delay(wave * Attacks.WAVE_GAP, function()
			for arm = 1, 4 do
				for i = 1, 9 do
					local turn = math.rad(arm * 90 + i * 24 + wave * 35)
					local far, near = h.range * i / 9, h.range * 0.08 * i / 3
					local lift = if h.waves > 0 then (9 - i) * 1.5 else (9 - i) * 0.35
					local from = floor * CFrame.Angles(0, turn, 0) * CFrame.new(0, 0.3 + lift, -far)
					local to = floor * CFrame.Angles(0, turn + 2, 0) * CFrame.new(0, 0.8 + lift * 1.4, -near)
					local p = Fx.neon(
						Vector3.new(0.35, 0.3, far * 0.3 + 0.6),
						from * CFrame.Angles(0, math.rad(60), 0),
						if i % 3 == 0 then h.el.light else h.el.main
					)
					p.Transparency = 0.2
					Fx.fade(p, 0.55, { CFrame = to, Size = Vector3.new(0.05, 0.05, 0.5) })
				end
			end
			puff(floor.Position, h.el, 7, 12, if h.waves > 0 then 26 else 10, h.range * 0.5)
		end)
	end
	brand(h, floor, h.range * 0.95, 0.35 + h.waves * Attacks.WAVE_GAP)
	flash(floor.Position + Vector3.yAxis * 3, h.el.main, h.range * 2, 0.7)
end

function Forms.rain(h)
	local floor = h.cf * CFrame.new(0, -FEET, -h.ahead)
	local time = (h.waves + 1) * Attacks.WAVE_GAP
	brand(h, floor, h.range * 0.97, time)
	local cloud = floor * CFrame.new(0, 17, 0)
	for i = 1, 7 do
		local at = cloud
			* CFrame.Angles(0, math.rad(i * 51), 0)
			* CFrame.new(0, between(-0.5, 0.5), -h.range * between(0.2, 0.7))
		puff(at.Position, h.el, 9, 4, 2, 5)
	end
	local count = 10 * (h.waves + 1)
	for i = 1, count do
		task.delay(time * i / count, function()
			local at = floor
				* CFrame.Angles(0, between(0, 6.28), 0)
				* CFrame.new(0, 0, -h.range * math.sqrt(math.random()))
			local drop = between(0.14, 0.2)
			mote(h, at * CFrame.new(0, 17, 0), at * CFrame.new(0, 0.4, 0), between(1.1, 1.6), drop)
			task.delay(drop, function()
				Fx.ring(at.Position, 2.2, h.el.main, 0.25)
				if i % 3 == 0 then
					puff(at.Position, h.el, 3, 4, 7, 1)
					local star = Fx.mesh("fx2_starburst", at * CFrame.new(0, 0.15, 0), 0.6, h.el.light)
					if star then
						Fx.morph(
							star,
							"fx2_starburst",
							at * CFrame.new(0, 0.15, 0) * CFrame.Angles(0, 0.5, 0),
							1.6,
							0.3
						)
					end
				end
			end)
		end)
	end
end

-- the colour of the glowing cracks in a falling body: Neon this dark renders as ember, lighter goes lemon or white
local VEIN: { [string]: Color3 } = {
	fire = rgb(255, 70, 0),
	spark = rgb(255, 95, 20),
	earth = rgb(235, 95, 25),
	dark = rgb(150, 44, 230),
	shadow = rgb(110, 90, 220),
	wild = rgb(255, 80, 10),
	wind = rgb(40, 200, 140),
	sound = rgb(240, 70, 170),
}
-- the trail behind it: an outer tongue shell and a smaller hotter one inside, both see-through
local TAIL: { [string]: { Color3 } } = {
	fire = { rgb(190, 30, 0), rgb(255, 70, 0) },
	spark = { rgb(190, 40, 0), rgb(255, 95, 20) },
	wild = { rgb(190, 40, 0), rgb(255, 80, 10) },
}

-- a body falls from high to its landing in time seconds: a dark rock (a forged hammer for the forge) with
-- thin glowing cracks and a tight trail; returns its parts, or nil when the v3 meshes are not in this place
local function fallingBody(h: Hit, high: CFrame, floor: CFrame, size: number, time: number): { BasePart }?
	local hammer = h.kind == "spark"
	local body = if hammer then "fx3_hammer" else "fx3_meteor"
	if not (Fx.has(body) and Fx.has(body .. "_veins") and Fx.has("fx3_meteor_tail")) then
		return nil
	end
	local s = if hammer then size * 0.42 else size * 0.38
	local from = high.Position
	local landAt = floor.Position + Vector3.yAxis * (if hammer then 1.05 * s else 0.55 * s)
	local way = (landAt - from).Unit
	-- the hammer falls face first with its broken haft trailing up and back; the rock tumbles
	local back = Vector3.yAxis - way * way.Y
	back = if back.Magnitude > 0.01 then back.Unit else Vector3.zAxis
	local spin = Vector3.new(between(-1, 1), between(-1, 1), between(-1, 1)).Unit
	local function pose(at: Vector3, t: number): CFrame
		if hammer then
			return CFrame.fromMatrix(at, way, back) * CFrame.Angles(math.sin(t * 9) * 0.06, 0, 0)
		end
		return CFrame.new(at) * CFrame.fromAxisAngle(spin, t * 2.6)
	end
	local trail = CFrame.lookAt(from, from + way)
	local start = pose(from, 0)
	local rock = Fx.mesh(body, start, s, Color3.new(1, 1, 1), Enum.Material.SmoothPlastic)
	local veins = Fx.mesh(body .. "_veins", start, s, VEIN[h.kind] or h.el.main)
	local colours = TAIL[h.kind] or { h.el.deep, h.el.main }
	local tails: { { p: BasePart, k: number } } = {}
	for i, layer in { { 1, 0.35 }, { 0.62, 0.5 } } do
		local p = Fx.mesh("fx3_meteor_tail", trail, s * layer[1], colours[i])
		if p then
			p.Transparency = layer[2]
			if h.kind == "earth" then
				p.Material, p.Color = Enum.Material.SmoothPlastic, if i == 1 then rgb(96, 80, 66) else rgb(140, 116, 92)
				p.Transparency += 0.15
			end
			table.insert(tails, { p = p, k = layer[1] })
		end
	end
	if not (rock and veins) then
		return nil
	end
	-- a few short flames peel off the leading face: small pieces, gone in a third of a second
	local anchor = Fx.neon(Vector3.one * 0.2, CFrame.new(from), colours[2])
	anchor.Transparency = 1
	local fire = Instance.new("ParticleEmitter")
	fire.Texture = if h.kind == "earth" then SMOKE else FIRE
	fire.Color = ColorSequence.new(colours[2], colours[1])
	fire.LightEmission, fire.LightInfluence = if h.kind == "earth" then 0 else 0.6, 0
	fire.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, s * 0.9),
		NumberSequenceKeypoint.new(1, s * 0.15),
	})
	fire.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
	fire.Lifetime = NumberRange.new(0.15, 0.3)
	fire.Speed = NumberRange.new(2, 6)
	fire.SpreadAngle = Vector2.new(25, 25)
	fire.Rotation = NumberRange.new(0, 360)
	fire.Rate = 220
	fire.Parent = anchor
	local started = os.clock()
	local follow: RBXScriptConnection
	follow = RunService.PreRender:Connect(function()
		local t = math.min((os.clock() - started) / time, 1)
		local at = from:Lerp(landAt, t * t)
		local cf = pose(at, t)
		rock:PivotTo(cf)
		veins:PivotTo(cf)
		for _, tail in tails do
			tail.p:PivotTo(CFrame.lookAt(at, at + way))
		end
		anchor.CFrame = CFrame.new(at + way * s * 0.6)
		if t >= 1 then
			follow:Disconnect()
			fire.Enabled = false
			Debris:AddItem(anchor, 0.4)
		end
	end)
	task.delay(time, function()
		-- the trail is spent on landing; the body sits in its crater, its cracks cool, then it sinks away
		for _, tail in tails do
			Fx.morph(tail.p, "fx3_meteor_tail", CFrame.lookAt(landAt, landAt + way), s * tail.k * 0.4, 0.12)
		end
		local rest = rock:GetPivot()
		TweenService:Create(veins, TweenInfo.new(1.1, Enum.EasingStyle.Quad), { Color = h.el.deep:Lerp(CRACK, 0.5) })
			:Play()
		local sunk = rest - Vector3.yAxis * s * 0.9
		Fx.morph(rock, body, sunk, s * 0.9, 0.9, 0.6)
		Fx.morph(veins, body .. "_veins", sunk, s * 0.9, 0.9, 0.6)
	end)
	Debris:AddItem(rock, time + 2)
	Debris:AddItem(veins, time + 2)
	return { rock, veins }
end

-- something enormous falls out of the sky: a dark body with glowing cracks, not a ball of light
function Forms.meteor(h)
	local floor = h.cf * CFrame.new(0, -FEET, -h.ahead)
	if not h.last then
		brand(h, floor, h.range * 0.95, 0.8)
		return
	end
	local drop = 0.16
	local size = h.range * 0.75
	local high = floor * CFrame.new(0, 46, 16)
	local landed = h.kind ~= "water" and fallingBody(h, high, floor, size, drop)
	if not landed then
		-- water comes down as a mass of clear water; any other kind without the v3 meshes as a plain dark rock
		local water = h.kind == "water"
		local mass = Fx.neon(
			Vector3.one * size * (if water then 0.9 else 0.75),
			high,
			if water then h.el.main else rgb(46, 34, 30),
			Enum.PartType.Ball
		)
		mass.Material = if water then Enum.Material.Glass else Enum.Material.Slate
		mass.Transparency = if water then 0.3 else 0
		TweenService:Create(mass, TweenInfo.new(drop, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			CFrame = floor * CFrame.new(0, size * 0.25, 0),
		}):Play()
		task.delay(drop, function()
			Fx.fade(mass, 0.5, { Size = Vector3.new(size * 1.3, size * 0.2, size * 1.3), CFrame = floor })
		end)
	end
	task.delay(drop, function()
		local crack = Fx.mesh(
			"fx_crack",
			floor * CFrame.new(0, 0.15, 0),
			Vector3.new(h.range * 1.1, if h.kind == "earth" then 0.6 else 1.2, h.range * 1.1),
			-- the forge's deep colour is steel grey, which as Neon glows near-white: its crack burns ember instead
			if h.kind == "earth" then CRACK elseif h.kind == "spark" then VEIN.spark else h.el.deep,
			if h.kind == "earth" then Enum.Material.SmoothPlastic else nil
		)
		if crack then
			crack.Transparency = if h.kind == "earth" then 0 else 0.25
			Fx.fade(crack, 0.8, {}, 1.2)
		end
		for i = 1, 3 do
			task.delay((i - 1) * 0.09, Fx.ring, floor.Position, h.range * (0.6 + i * 0.22), h.el.main, 0.7)
		end
		brand(h, floor, h.range * 0.95, 1)
		scatter(h, floor, 24, h.range * 1.2, 12)
		for i = 1, 16 do
			local out = floor
				* CFrame.Angles(0, math.rad(i * 22.5), 0)
				* CFrame.new(0, 0, -h.range * between(0.5, 0.95))
			spike(h, out, between(4, 8), between(1.4, 2.4), 0.6)
		end
		-- dust and fire kept low and thin so the body and the caster stay readable
		puff(floor.Position, h.el, 9, 22, 22, 12)
		Fx.sparks(floor.Position + Vector3.yAxis * 2, h.el.main, 70, 60)
		flash(floor.Position + Vector3.yAxis * 6, h.el.light, 60, 0.6)
		local star = Fx.mesh("fx2_starburst", floor * CFrame.new(0, 0.2, 0), h.range * 0.2, h.el.main)
		if star then
			star.Transparency = 0.35
			Fx.morph(
				star,
				"fx2_starburst",
				floor * CFrame.new(0, 0.2, 0) * CFrame.Angles(0, 0.4, 0),
				h.range * 0.5,
				0.5,
				0.1
			)
		end
		-- the white contact frame stays small and brief
		Fx.flare(floor.Position + Vector3.yAxis * 4, h.el.light, math.min(h.range * 0.5, 12), 0.25)
		Fx.shock(floor.Position, h.range * 0.85, h.el.main, 0.6)
		Fx.wisps(floor.Position + Vector3.yAxis * 2, h.el.deep, 8, 7, 10)
	end)
end

---------------------------------------------------------------- what an attack does for yourself

local SkillForms = { ELEMENTS = ELEMENTS }

function SkillForms.mend(root: BasePart)
	local green, pale = rgb(120, 235, 130), rgb(226, 255, 214)
	for i = 1, 12 do
		local at = root.CFrame * CFrame.Angles(0, math.rad(i * 30), 0) * CFrame.new(0, -2.5, -between(1.5, 3))
		task.delay(i * 0.03, function()
			for _, size in { Vector3.new(0.2, 0.8, 0.2), Vector3.new(0.8, 0.2, 0.2) } do
				local p = Fx.neon(size, at, if i % 2 == 0 then green else pale)
				Fx.fade(p, 1, { CFrame = at * CFrame.new(0, 6, 0) })
			end
		end)
	end
	flash(root.Position, green, 16, 0.8)
	local rune =
		linger("fx_rune_circle", root.CFrame * CFrame.new(0, -2.9, 0), Vector3.new(4, 2, 4), green, 0.8, math.rad(60))
	if rune then
		rune.Transparency = 0.2
	end
end

local shell: BasePart? = nil
function SkillForms.guard(root: BasePart, element: string, seconds: number)
	if shell then
		shell:Destroy()
	end
	local bubble = Fx.neon(Vector3.one * 8.5, root.CFrame, ELEMENTS[element].main, Enum.PartType.Ball)
	bubble.Material, bubble.Transparency = Enum.Material.ForceField, 0.1
	shell = bubble
	local cage = Fx.mesh("fx_shield", root.CFrame, 4.3, ELEMENTS[element].light)
	if cage then
		cage.Transparency = 0.75
		cage.Parent = bubble
	end
	local started = os.clock()
	local follow: RBXScriptConnection
	follow = RunService.PreRender:Connect(function()
		local left = seconds - (os.clock() - started)
		if left <= 0 or not root.Parent or not bubble.Parent then
			follow:Disconnect()
			bubble:Destroy()
			return
		end
		bubble.CFrame = root.CFrame
		-- it flickers when it is about to go
		local flicker = left < 1 and math.sin(left * 30) > 0
		bubble.Transparency = if flicker then 0.7 else 0.1
		if cage then
			cage:PivotTo(root.CFrame * CFrame.Angles(0, os.clock() * 0.8, 0))
			cage.Transparency = if flicker then 0.92 else 0.75
		end
	end)
end

-- small sparks of a hit that keeps hurting
function SkillForms.tick(at: Vector3, element: string)
	local el = ELEMENTS[element]
	if el then
		Fx.sparks(at, el.main, 8, 10)
	end
end

-- index is which hit of the attack this is, reach is 1 and more
function SkillForms.play(cf: CFrame, rule: any, reach: number, index: number, count: number)
	local shape = rule.shape
	local line = shape.kind == "line"
	-- what keeps going on its own starts with the last swing, the ones before it are plain cuts
	local form = if (rule.waves or 0) > 0 and index < count then "sweep" else rule.form
	Forms[form]({
		cf = cf,
		range = (if line then shape.front else rule.range) * reach,
		width = if line then shape.halfWidth else rule.range * 0.5,
		ahead = shape.ahead or 0,
		el = ELEMENTS[rule.element],
		kind = rule.element,
		first = index == 1,
		last = index == count,
		waves = rule.waves or 0,
	})
end

return SkillForms
