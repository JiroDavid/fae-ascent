--!strict
-- the spells that fill their whole area: what the Bramble Witch gathers, throws out and leaves behind. BossFx hands on
-- the moments of her clips, and the zones of her roots and thicket come from the one message of the server
-- (MobHazard), so every patch breaks where its warning lies. The shapes are the rows of Data/Mobs, nothing here says
-- where a blow hurts. Nothing is a plain shape: thorns, leaves, splinters, dust and cracks
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BossFxData = require(Shared.Data.BossFx)
local BossSounds = require(Shared.Data.BossSounds)
local Mobs = require(Shared.Data.Mobs)
local Net = require(Shared.Net)
local BossFxRules = require(Shared.Rules.BossFx)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local GroundMark = require(script.Parent:WaitForChild("GroundMark"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local player = Players.LocalPlayer

local BARK, THORN = Color3.fromRGB(124, 90, 56), Color3.fromRGB(74, 62, 40)
-- the points of her thorns turn to old gold, the same gold green gathers at her staff
local OLD_GOLD = Color3.fromRGB(172, 142, 66)
local VENOM = Color3.fromRGB(168, 156, 78)
local EARTH = Color3.fromRGB(112, 84, 52)
local MOSS, LEAF = Color3.fromRGB(94, 127, 114), Color3.fromRGB(140, 144, 122)
local DUST = Color3.fromRGB(128, 116, 92)
local SPORE = Color3.fromRGB(158, 160, 116)
-- patches that get particles and stand sounds at once, the others only thorns and cracks
local NEAR_PATCHES = 4
local SEEN, FELT = 170, 60

export type Cast = {
	id: number,
	kind: string,
	-- where her body is, the height of the floor under it and which way she faces along it
	at: Vector3,
	floor: number,
	look: Vector3,
	-- the particle share of this creature (Rules/BossFx)
	spent: { BossFxRules.Spent },
	parts: { BasePart },
}

type Thorn = { part: BasePart, up: CFrame, depth: number }
type Patch = {
	source: number,
	at: Vector3,
	radius: number,
	from: number,
	burst: number,
	til: number,
	thorns: { Thorn }?,
	spore: number,
	near: boolean,
}
type Whirl = { source: number, parts: { BasePart }, born: number, release: number, let: number, centre: () -> Vector3 }

local SpellFx = {}
local patches: { Patch } = {}
local whirls: { Whirl } = {}
-- creatures whose zones are drawn here, so MobHazard leaves them out
local casters: { [number]: Cast } = {}
local running: RBXScriptConnection? = nil

local function calm(): boolean
	return player:GetAttribute("Effects") == false
end

function SpellFx.owns(source: number): boolean
	return casters[source] ~= nil
end

local function admit(cast: Cast, count: number, life: number): number
	if calm() then
		return 0
	end
	return BossFxRules.admit(cast.spent, count, life, os.clock())
end

local function fling(
	cast: Cast,
	at: CFrame,
	kind: string,
	colour: Color3,
	n: number,
	far: number,
	size: number,
	spread: number,
	life: number
)
	local count = admit(cast, n, life)
	if count > 0 then
		Fx.fling(at, kind, colour, count, far, size, spread, life)
	end
end

local function dust(cast: Cast, at: Vector3, size: number, time: number)
	if admit(cast, 1, time) > 0 then
		Fx.smokeAt(at, DUST, size, time)
	end
end

local function play(layers: { BossSounds.Layer }, at: Vector3, seconds: number?, wait: number?)
	for _, layer in layers do
		local how = {
			bus = "World",
			at = at,
			volume = layer.volume,
			pitch = layer.pitch * (1 + (math.random() * 2 - 1) * layer.spread),
			seconds = seconds or layer.seconds,
			wait = (wait or 0) + layer.offset,
			near = 24,
			far = 150,
		}
		-- a picked file that is not there leaves its stand-in
		if not Sfx.raw(layer.ids[math.random(#layer.ids)], how) and layer.spare then
			Sfx.raw(layer.spare, how)
		end
	end
end

for _, layers in BossSounds.SPELLS do
	for _, layer in layers do
		for _, id in layer.ids do
			Sfx.load(id, "World")
		end
		if layer.spare then
			Sfx.load(layer.spare, "World")
		end
	end
end

local function shake(at: Vector3, strength: number)
	local char = player.Character
	if not char then
		return
	end
	local near = 1 - (char:GetPivot().Position - at).Magnitude / FELT
	if near > 0 then
		ShoulderCamera.trauma(strength * math.sqrt(near))
	end
end

local function wood(wide: number, tall: number, cf: CFrame, colour: Color3, material: Enum.Material): BasePart
	local part: BasePart? = Fx.mesh("fx2_thorn", cf, Vector3.new(wide, tall / 1.346, wide * 0.8), colour, material)
	if part then
		return part
	end
	local wedge = Instance.new("WedgePart")
	wedge.Size = Vector3.new(tall * 0.16, tall, tall * 0.3)
	wedge.CFrame = cf * CFrame.new(0, tall / 2, 0)
	wedge.Color, wedge.Material = colour, material
	wedge.Anchored, wedge.CanCollide, wedge.CanQuery, wedge.CanTouch = true, false, false, false
	wedge.Parent = workspace
	return wedge
end

-- a thorn that comes up out of the floor at base, leaning out by lean (it curves toward -Z of its turn), with its
-- point alight
local function thorn(out: { Thorn }, base: Vector3, tall: number, turn: number, lean: number, wait: number)
	local stands = CFrame.new(base) * CFrame.Angles(0, turn, 0) * CFrame.Angles(-lean, 0, 0)
	local wide = tall * 0.7
	local body = wood(wide, tall, stands, BARK:Lerp(THORN, (turn * 1.7) % 1), Enum.Material.Wood)
	-- the mesh ends 0.52 of its width ahead of its root and bends 47 degrees there
	local tip = Vector3.new(0, tall, -0.52 * wide * 0.8)
	local bend = CFrame.Angles(math.rad(-38), 0, 0)
	-- a point of length k of the thorn, laid over its end
	local function cap(k: number, colour: Color3, material: Enum.Material): BasePart
		local foot = tip - bend:VectorToWorldSpace(Vector3.new(0, k * tall, -0.2 * k * wide))
		local made = wood(wide * k * 1.04, k * tall * 1.03, stands * CFrame.new(foot) * bend, colour, material)
		made.CastShadow = false
		return made
	end
	-- dark wood that turns to old gold over the last quarter, in two steps so there is no hard edge
	local turning = cap(0.3, body.Color:Lerp(OLD_GOLD, 0.45), Enum.Material.Wood)
	turning.Transparency = 0.2
	local point = cap(0.17, OLD_GOLD, Enum.Material.Wood)
	-- a small tight glow as it bursts out, gone while the thorn still stands
	local glint = cap(0.12, OLD_GOLD, Enum.Material.Neon)
	glint.Transparency = 0.6
	TweenService
		:Create(glint, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, wait + 0.1), {
			Transparency = 1,
		})
		:Play()
	Debris:AddItem(glint, wait + 0.45)
	local depth = tall + 0.4
	for _, part in { body, turning, point, glint } do
		local up = part.CFrame
		part.CFrame = up - Vector3.new(0, depth, 0)
		TweenService
			:Create(part, TweenInfo.new(0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, wait), {
				CFrame = up,
			})
			:Play()
		if part ~= glint then
			table.insert(out, { part = part, up = up, depth = depth })
			-- nothing of it may stay behind, whatever becomes of the patch
			Debris:AddItem(part, 14)
		end
	end
end

local function sink(list: { Thorn }, time: number)
	for i, one in list do
		local wait = (i // 3 % 4) * 0.05
		Fx.fade(one.part, time, { CFrame = one.up - Vector3.new(0, one.depth, 0), Transparency = 1 }, wait)
		Debris:AddItem(one.part, wait + time + 0.05)
	end
end

local function floorAt(x: number, z: number, y: number): Vector3
	return GroundMark.floor(Vector3.new(x, y, z))
end

-- thorns over a whole disc, tallest in the middle of each cluster, coming up from where from lies
local function fill(
	centre: Vector3,
	inner: number,
	outer: number,
	tall: number,
	from: Vector3,
	speed: number
): { Thorn }
	local out: { Thorn } = {}
	local ring = math.max(inner, 1.2)
	while ring <= outer - 0.4 do
		local count = math.max(math.floor(ring * 6.283 / 4.4), 3)
		for i = 1, count do
			local a = i / count * 6.283 + ring
			local r = math.min(ring + ((i * 37) % 10) / 10 - 0.5, outer - 0.3)
			local at = floorAt(centre.X + math.cos(a) * r, centre.Z + math.sin(a) * r, centre.Y)
			-- no two alike: some knee high, some half as tall again
			local high = tall * (0.45 + 0.85 * ((i * 53 + math.floor(ring * 3)) % 7) / 6)
			local wait = (at - from).Magnitude / speed
			-- leaning away from the middle
			thorn(out, at, high, math.atan2(-math.cos(a), -math.sin(a)), math.rad(10 + (i % 3) * 11), wait)
		end
		ring += 2.6
	end
	return out
end

local function crackAt(at: Vector3, side: number, stay: number)
	Fx.crackMark(CFrame.new(at) * CFrame.Angles(0, at.X * 1.3 + at.Z, 0), side / 1.25, side / 1.25, THORN, stay)
end

-- a short sharp flare of sap where a blow lands: a light that stays tight and motes thrown high
local function flare(cast: Cast, at: Vector3, reach: number)
	if calm() then
		return
	end
	local part = Instance.new("Part")
	part.Size = Vector3.one * 0.2
	part.CFrame = CFrame.new(at + Vector3.new(0, 2.5, 0))
	part.Transparency, part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = 1, true, false, false, false
	part.Parent = workspace
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = SPORE, math.min(reach + 4, 16), 2.4, false
	light.Parent = part
	TweenService:Create(light, TweenInfo.new(0.35), { Brightness = 0 }):Play()
	Debris:AddItem(part, 0.4)
	fling(cast, CFrame.lookAlong(at + Vector3.yAxis, Vector3.yAxis, cast.look), "ember", SPORE, 14, reach, 0.4, 70, 0.8)
end

local function tick(dt: number)
	local now = workspace:GetServerTimeNow()
	for i = #whirls, 1, -1 do
		local whirl = whirls[i]
		local t = os.clock() - whirl.born
		local gone = t - whirl.release
		if t > whirl.let then
			for _, part in whirl.parts do
				part:Destroy()
			end
			table.remove(whirls, i)
			continue
		end
		local share = math.clamp(t / whirl.release, 0, 1)
		local centre = whirl.centre()
		for k, part in whirl.parts do
			-- slow and close at first, wide and fast when it is let go, then thrown to the end of the ring
			local lane = k % 2
			local radius = 3 + 2 * lane + 6 * share * share + math.max(gone, 0) * 70
			local turn = k / #whirl.parts * 6.283 + t * (2.5 + 6 * share)
			local height = 1 + (k % 4) * 1.4 * share
			part.CFrame = CFrame.new(centre + Vector3.new(math.cos(turn) * radius, height, math.sin(turn) * radius))
				* CFrame.Angles(t * 7 + k, -turn, t * 5)
			if gone > 0 then
				part.Transparency = math.clamp(gone / 0.25, 0, 1)
			end
		end
	end
	for i = #patches, 1, -1 do
		local patch = patches[i]
		if now > patch.til then
			local thorns = patch.thorns
			if thorns then
				sink(thorns, 0.6)
				play(BossSounds.SPELLS.sink, patch.at)
			end
			table.remove(patches, i)
			continue
		end
		local cast = casters[patch.source]
		if now >= patch.burst and not patch.thorns then
			patch.thorns = fill(patch.at, 0, patch.radius, math.min(1.5 + patch.radius * 0.6, 6), patch.at, 60)
			-- the tall one in the middle
			thorn(patch.thorns, patch.at, math.min(3 + patch.radius * 0.5, 7), patch.at.X, 0.1, 0.03)
			if patch.near then
				play(BossSounds.SPELLS.erupt, patch.at)
				if cast then
					local up = CFrame.lookAlong(patch.at + Vector3.new(0, 0.4, 0), Vector3.yAxis, Vector3.zAxis)
					-- the earth goes up with them
					fling(cast, up, "chip", EARTH, 14, patch.radius * 1.3, 0.9, 55, 0.8)
					flare(cast, patch.at, patch.radius)
					fling(
						cast,
						CFrame.lookAlong(patch.at + Vector3.new(0, 0.5, 0), Vector3.yAxis, Vector3.zAxis),
						"splinter",
						BARK,
						8,
						patch.radius,
						0.9,
						70,
						0.6
					)
					fling(
						cast,
						CFrame.lookAlong(patch.at + Vector3.new(0, 1, 0), Vector3.yAxis, Vector3.zAxis),
						"leaf",
						MOSS,
						6,
						patch.radius,
						0.7,
						80,
						0.9
					)
					dust(cast, patch.at + Vector3.new(0, 1, 0), patch.radius * 1.2, 0.7)
				end
				shake(patch.at, 0.25)
			end
		end
		local thorns = patch.thorns
		if thorns and patch.til - patch.burst > 1 then
			-- they creak and sway while they stand
			for k, one in thorns do
				if now - patch.burst > 0.4 and (k % 2 == 0 or patch.near) then
					one.part.CFrame = one.up
						* CFrame.Angles(math.sin(now * 2.4 + k) * 0.03, 0, math.cos(now * 1.9 + k) * 0.03)
				end
			end
			patch.spore += dt
			if patch.near and cast and patch.spore > 0.6 then
				patch.spore = 0
				local at = patch.at + Vector3.new(math.random(-3, 3), 0.6, math.random(-3, 3))
				fling(cast, CFrame.lookAlong(at, Vector3.yAxis, Vector3.zAxis), "leaf", SPORE, 2, 2, 0.3, 40, 1.4)
			end
		end
	end
	if #patches == 0 and #whirls == 0 and running then
		running:Disconnect()
		running = nil
	end
end

local function wake()
	if not running then
		running = RunService.RenderStepped:Connect(tick)
	end
end

-- motes and leaves drawn in to her from all round, for as long as she gathers
local function inward(cast: Cast, chest: Vector3, time: number, size: number)
	if calm() or time <= 0.1 then
		return
	end
	local rate = 24
	if admit(cast, math.floor(rate * 0.5), time + 0.5) == 0 then
		return
	end
	local ball = Instance.new("Part")
	ball.Shape = Enum.PartType.Ball
	ball.Size = Vector3.one * size
	ball.CFrame = CFrame.new(chest)
	ball.Transparency, ball.Anchored, ball.CanCollide, ball.CanQuery, ball.CanTouch = 1, true, false, false, false
	ball.Parent = workspace
	for i, colour in { SPORE, MOSS } do
		local e = Instance.new("ParticleEmitter")
		e.Texture = if i == 1 then Fx.TEX.spark else "rbxassetid://79466350653366"
		e.Color = ColorSequence.new(colour)
		e.Shape = Enum.ParticleEmitterShape.Sphere
		e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
		e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
		e.Rate = rate / 2
		e.Lifetime = NumberRange.new(0.45)
		e.Speed = NumberRange.new(size * 0.9, size * 1.05)
		e.Size = NumberSequence.new(if i == 1 then 0.25 else 0.6, if i == 1 then 0.5 else 0.3)
		e.Transparency = NumberSequence.new(1, 0.1)
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-200, 200)
		e.LightEmission, e.LightInfluence = if i == 1 then 0.5 else 0, if i == 1 then 0.2 else 1
		e.Parent = ball
		task.delay(time, function()
			e.Enabled = false
		end)
	end
	Debris:AddItem(ball, time + 0.6)
end

local function chest(cast: Cast): Vector3
	return cast.at + Vector3.new(0, 1, 0)
end

local function feet(cast: Cast): Vector3
	return Vector3.new(cast.at.X, cast.floor, cast.at.Z)
end

local GATHER: { [string]: (Cast, any, number) -> () } = {
	coil = function(cast, shape, release)
		local parts: { BasePart } = {}
		for i = 1, 14 do
			local made: BasePart? = Fx.mesh(
				if i % 3 == 0 then "fx2_thorn" else "fx2_leaf",
				CFrame.new(cast.at),
				if i % 3 == 0 then 1.1 else 1.5,
				if i % 3 == 0 then BARK else LEAF:Lerp(MOSS, (i % 5) / 5),
				Enum.Material.Wood
			)
			if made then
				table.insert(parts, made)
			end
		end
		local id = cast.id
		table.insert(whirls, {
			source = id,
			parts = parts,
			born = os.clock(),
			release = release,
			let = release + 0.3,
			centre = function()
				local now = casters[id]
				return if now then feet(now) else feet(cast)
			end,
		})
		inward(cast, chest(cast), release, 14)
		for i = 1, 10 do
			local a = i / 10 * 6.283
			local at = floorAt(
				cast.at.X + math.cos(a) * (shape.inner + 2),
				cast.at.Z + math.sin(a) * (shape.inner + 2),
				cast.floor
			)
			crackAt(at, 5, release)
		end
		wake()
	end,
}

-- what one sees of a charge from across the arena: a knot of green and gold light at the head of the staff that grows
-- until the release
local function charge(cast: Cast, time: number)
	local staff = cast.parts[1]
	if calm() or not staff or time <= 0.15 then
		return
	end
	local a, b =
		staff.CFrame * Vector3.new(0, staff.Size.Y * 0.46, 0), staff.CFrame * Vector3.new(0, -staff.Size.Y * 0.46, 0)
	local head = Instance.new("Attachment")
	head.CFrame = CFrame.new(staff.CFrame:PointToObjectSpace(if a.Y > b.Y then a else b))
	head.Parent = staff
	for i, look in
		{
			{
				texture = Fx.TEX.flare,
				colour = OLD_GOLD:Lerp(Color3.new(1, 1, 1), 0.25),
				size = 3,
				rate = 14,
				glow = 0.5,
			},
			{ texture = Fx.TEX.wisp, colour = VENOM, size = 3.7, rate = 22, glow = 0.7 },
			{ texture = Fx.TEX.spark, colour = VENOM, size = 0.55, rate = 26, glow = 0.6 },
		}
	do
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.Color = look.texture, ColorSequence.new(look.colour)
		e.Rate, e.Lifetime = look.rate, NumberRange.new(0.3, 0.45)
		e.Size = NumberSequence.new(look.size * 0.3, look.size * 0.6)
		e.Transparency = NumberSequence.new(0.2, 1)
		e.Speed = NumberRange.new(0)
		if i == 3 then
			e.Speed, e.SpreadAngle = NumberRange.new(4, 9), Vector2.new(180, 180)
		end
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-240, 240)
		e.LockedToPart = i < 3
		e.LightEmission, e.LightInfluence = look.glow, 0
		e.ZOffset = 0.5
		e.Parent = head
		-- it swells as the cast comes
		task.delay(time * 0.5, function()
			e.Size = NumberSequence.new(look.size * 0.6, look.size)
		end)
		task.delay(time, function()
			if i < 3 then
				e:Emit(3)
			else
				e:Emit(20)
			end
			e.Enabled = false
		end)
	end
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = VENOM, 10, 0, false
	light.Parent = head
	TweenService:Create(light, TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Brightness = 2 })
		:Play()
	task.delay(time, function()
		TweenService:Create(light, TweenInfo.new(0.3), { Brightness = 0 }):Play()
	end)
	Debris:AddItem(head, time + 0.7)
end

-- what every attack does while she winds up, and what some do on top
function SpellFx.gather(cast: Cast, attack: string, release: number)
	casters[cast.id] = cast
	local spec: any = Mobs[cast.kind] and Mobs[cast.kind].attacks[attack]
	if not spec then
		return
	end
	charge(cast, release)
	local special = GATHER[attack]
	if special then
		special(cast, spec.shape, release)
	else
		inward(cast, chest(cast), release, if attack == "thicket" then 16 else 8)
	end
	if attack == "thorns" then
		crackAt(feet(cast), spec.shape.radius * 1.6, release + 0.2)
	end
end

-- the throw: what leaves her on the release
function SpellFx.release(cast: Cast, attack: string)
	casters[cast.id] = cast
	local way = CFrame.lookAlong(chest(cast), cast.look)
	if attack == "lash" or attack == "fan" then
		for _, angle in if attack == "fan" then { -36, 0, 36 } else { 0 } do
			local turned = way * CFrame.Angles(0, math.rad(angle), 0)
			fling(cast, turned, "leaf", MOSS, 8, 22, 0.8, 8, 0.45)
			fling(cast, turned, "splinter", BARK, 6, 18, 0.9, 6, 0.4)
		end
	elseif attack == "vault" then
		dust(cast, feet(cast) + Vector3.new(0, 1, 0), 5, 0.6)
		fling(cast, CFrame.lookAlong(feet(cast), -cast.look), "leaf", LEAF, 12, 7, 0.7, 50, 0.9)
	elseif attack == "roots" or attack == "thicket" then
		fling(cast, CFrame.lookAlong(chest(cast), Vector3.yAxis, cast.look), "leaf", MOSS, 16, 9, 0.8, 90, 0.9)
		dust(cast, feet(cast) + Vector3.new(0, 1, 0), 6, 0.5)
	end
end

local HIT: { [string]: (Cast, any) -> () } = {
	thorns = function(cast, shape)
		local centre = feet(cast)
		local made = fill(centre, 2, shape.radius, 4.5, centre, 90)
		crackAt(centre, shape.radius * 2, 1.4)
		for i = 1, 6 do
			local a = i / 6 * 6.283
			dust(cast, centre + Vector3.new(math.cos(a) * 6, 1, math.sin(a) * 6), 4.5, 0.55)
		end
		fling(
			cast,
			CFrame.lookAlong(centre + Vector3.yAxis, Vector3.yAxis, cast.look),
			"splinter",
			BARK,
			14,
			shape.radius,
			0.9,
			80,
			0.6
		)
		task.delay(0.7, sink, made, 0.5)
		flare(cast, centre, 9)
		shake(centre, 0.4)
	end,
	coil = function(cast, shape)
		local centre = feet(cast)
		-- a crown of thorns just outside the hole and one at the far edge, the roots of RootLane run between them
		local made = fill(centre, shape.inner + 0.8, shape.inner + 2.6, 4, centre, 110)
		for _, one in fill(centre, shape.radius - 2.4, shape.radius, 5.5, centre, 90) do
			table.insert(made, one)
		end
		for i = 1, 10 do
			local a = i / 10 * 6.283
			local at = centre + Vector3.new(math.cos(a) * 18, 1.5, math.sin(a) * 18)
			dust(cast, at, 8, 0.8)
			if i % 2 == 0 then
				local out = Vector3.new(math.cos(a), 0.6, math.sin(a))
				fling(cast, CFrame.lookAlong(at, out), "splinter", BARK, 6, 9, 1.1, 45, 0.7)
				fling(cast, CFrame.lookAlong(at, out), "leaf", MOSS, 6, 8, 0.8, 70, 1)
			end
		end
		task.delay(0.9, sink, made, 0.6)
		flare(cast, centre, 12)
		shake(centre, 0.7)
	end,
	vault = function(cast, shape)
		local ahead = shape.ahead or 0
		local centre = feet(cast) + cast.look * ahead
		local made = fill(centre, 1.5, shape.radius, 4.8, centre, 70)
		crackAt(centre, shape.radius * 2.2, 2)
		for i = 1, 5 do
			local a = i / 5 * 6.283
			dust(cast, centre + Vector3.new(math.cos(a) * 3.5, 1, math.sin(a) * 3.5), 5.5, 0.7)
		end
		local up = CFrame.lookAlong(centre + Vector3.yAxis, Vector3.yAxis, cast.look)
		fling(cast, up, "splinter", BARK, 16, 9, 1.1, 70, 0.7)
		fling(cast, up, "chip", THORN, 10, 7, 0.7, 70, 0.6)
		fling(cast, up, "leaf", LEAF, 10, 8, 0.7, 85, 1.1)
		task.delay(0.8, sink, made, 0.6)
		flare(cast, centre, shape.radius)
		shake(centre, 0.6)
	end,
}

function SpellFx.hit(cast: Cast, attack: string)
	casters[cast.id] = cast
	local spec: any = Mobs[cast.kind] and Mobs[cast.kind].attacks[attack]
	local special = HIT[attack]
	if spec and special then
		special(cast, spec.shape)
	elseif spec and (attack == "lash" or attack == "fan") then
		-- RootLane lays the roots flat along the lanes, here they burst up one after another
		local made: { Thorn } = {}
		for _, angle in spec.shape.angles or { 0 } do
			local way = CFrame.Angles(0, math.rad(angle), 0):VectorToWorldSpace(cast.look)
			local side = way:Cross(Vector3.yAxis)
			local turn = math.atan2(-way.X, -way.Z)
			local count = math.floor(spec.shape.length / 2.6)
			for step = 1, count do
				local d = step * spec.shape.length / count
				local off = side * (if step % 2 == 0 then 1 else -1) * spec.shape.half * 0.35
				local at = feet(cast) + way * d + off
				local wait = d / 75
				thorn(made, at, 3 + 2 * ((step * 3) % 5) / 4, turn + (if step % 2 == 0 then -0.6 else 0.6), 0.35, wait)
				if step % 3 == 0 then
					task.delay(wait, function()
						fling(cast, CFrame.lookAlong(at, Vector3.yAxis, way), "chip", EARTH, 6, 4, 0.7, 50, 0.7)
					end)
				end
			end
		end
		task.delay(1, sink, made, 0.5)
		for _, angle in spec.shape.angles or { 0 } do
			local way = CFrame.Angles(0, math.rad(angle), 0):VectorToWorldSpace(cast.look)
			for step = 1, 3 do
				local at = feet(cast) + way * (spec.shape.length * step / 3.3) + Vector3.new(0, 0.8, 0)
				dust(cast, at, 3.5, 0.6)
				fling(cast, CFrame.lookAlong(at, Vector3.yAxis, way), "leaf", MOSS, 3, 4, 0.6, 70, 0.8)
			end
		end
		flare(cast, feet(cast) + cast.look * 6, 8)
		shake(feet(cast), 0.3)
	end
end

-- from the moment she is seen, so that her first cast is drawn here too
function SpellFx.join(cast: Cast)
	casters[cast.id] = cast
end

---------------------------------------------------------------- afloat

-- the clips she is on the floor in (art/mobs/clips_bramble_witch_new.py)
local GROUNDED = {
	attack_coil = true,
	attack_thicket = true,
	attack_vault = true,
	kneel = true,
	pinned = true,
	sleep = true,
	wake = true,
	death = true,
	death_full = true,
}
local under: { [number]: { shade: BasePart, drop: number } } = {}

local function land(id: number)
	local one = under[id]
	if one then
		one.shade:Destroy()
		under[id] = nil
	end
end

-- while she floats: her shadow on the floor, so that one can tell where she is, and dry leaves falling from the hem.
-- A broken guard drops her with a thud, and she lifts off again with thorns heaving up under her
function SpellFx.float(cast: Cast, clip: string, fresh: boolean, dt: number)
	casters[cast.id] = cast
	if cast.kind ~= "bramble_witch_new" then
		return
	end
	local foot = feet(cast)
	if fresh and clip == "kneel" then
		crackAt(foot, 8, 3)
		dust(cast, foot + Vector3.yAxis, 6, 0.7)
		fling(
			cast,
			CFrame.lookAlong(foot + Vector3.yAxis, Vector3.yAxis, cast.look),
			"chip",
			THORN,
			10,
			5,
			0.6,
			80,
			0.6
		)
		shake(foot, 0.35)
		play(BossSounds.SPELLS.erupt, foot)
	elseif fresh and clip == "rise" then
		local made = fill(foot, 0.8, 4.5, 3.8, foot, 40)
		dust(cast, foot + Vector3.yAxis, 6, 0.8)
		play(BossSounds.SPELLS.erupt, foot)
		task.delay(0.8, sink, made, 0.5)
	end
	if GROUNDED[clip] then
		land(cast.id)
		return
	end
	local one = under[cast.id]
	if not one then
		local shade = Instance.new("Part")
		shade.Size = Vector3.new(6, 0.05, 6)
		shade.Transparency, shade.Anchored, shade.CanCollide, shade.CanQuery, shade.CanTouch =
			1, true, false, false, false
		local decal = Instance.new("Decal")
		local id = BossFxData.TEXTURES.shadow_pool
		decal.Texture = if id > 0 then `rbxassetid://{id}` else Fx.TEX.scorch
		decal.Face, decal.Color3, decal.Transparency = Enum.NormalId.Top, Color3.fromRGB(20, 22, 14), 0.4
		decal.Parent = shade
		shade.Parent = workspace
		one = { shade = shade, drop = 0 }
		under[cast.id] = one
	end
	local shade = one :: { shade: BasePart, drop: number }
	shade.shade.CFrame = CFrame.new(foot + Vector3.new(0, 0.06, 0)) * CFrame.Angles(0, os.clock() * 0.25, 0)
	shade.drop += dt
	if shade.drop > 0.22 and (cast.at - workspace.CurrentCamera.CFrame.Position).Magnitude < SEEN then
		shade.drop = 0
		local at = foot + Vector3.new(math.random(-20, 20) / 10, 2.2, math.random(-20, 20) / 10)
		fling(
			cast,
			CFrame.lookAlong(at, -Vector3.yAxis, cast.look),
			"leaf",
			if math.random() < 0.5 then LEAF else MOSS,
			1,
			1,
			0.45,
			40,
			0.9
		)
	end
end

-- she was broken out of a cast: what was gathering goes out
function SpellFx.broken(id: number)
	for _, whirl in whirls do
		if whirl.source == id then
			whirl.release = os.clock() - whirl.born
			whirl.let = whirl.release + 0.25
		end
	end
end

function SpellFx.forget(id: number)
	-- what stands keeps standing until its time is over
	casters[id] = nil
	land(id)
end

-- the zones of her casts, told by the server with their times
local function onHazard(kind: string, source: number, ...: any)
	if kind == "clear" then
		for _, patch in patches do
			if patch.source == source then
				patch.til = 0
			end
		end
		return
	end
	local cast = casters[source]
	if kind ~= "patch" or not cast then
		return
	end
	local places: { Vector3 }, radius: number, _, burst: number, stay: number, ground: string = ...
	if ground ~= "thorn" or (cast.at - workspace.CurrentCamera.CFrame.Position).Magnitude > SEEN then
		return
	end
	local now = workspace:GetServerTimeNow()
	local warn = math.max(burst - now, 0.1)
	local eye = workspace.CurrentCamera.CFrame.Position
	local order = table.clone(places)
	table.sort(order, function(a: Vector3, b: Vector3): boolean
		return (a - eye).Magnitude < (b - eye).Magnitude
	end)
	for i, at in order do
		local near = i <= NEAR_PATCHES
		crackAt(at, radius * 1.9, warn + math.max(stay, 0.4) + 0.3)
		table.insert(patches, {
			source = source,
			at = at,
			radius = radius,
			from = now,
			burst = burst,
			til = burst + math.max(stay, 0.7),
			thorns = nil,
			spore = 0,
			near = near,
		})
		if not near then
			continue
		end
		-- the root runs to it: puffs stepping from her feet to the patch, then it breaks
		local start = feet(cast)
		for k = 1, 5 do
			local share = k / 5
			task.delay(warn * 0.75 * share, function()
				local on = start:Lerp(at, share)
				local spot = floorAt(on.X, on.Z, on.Y)
				crackAt(spot, 3.5, 0.6)
				fling(
					cast,
					CFrame.lookAlong(spot + Vector3.new(0, 0.3, 0), Vector3.yAxis, Vector3.zAxis),
					"chip",
					THORN,
					3,
					2,
					0.4,
					60,
					0.4
				)
			end)
		end
		play(BossSounds.SPELLS.crawl, at, nil, warn * 0.3)
		if stay > 1 then
			play(BossSounds.SPELLS.stand, at, stay - 0.5, warn)
		end
	end
	wake()
end

task.spawn(function()
	Net.event("MobHazard").OnClientEvent:Connect(onHazard)
end)

return SpellFx
