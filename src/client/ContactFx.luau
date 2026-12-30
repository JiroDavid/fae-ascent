--!strict
-- the moment a blow touches: a bright line along the cut, sparks thrown the way the blade went, and what the race adds
-- (impact in KitFx/<race>.luau). It sits on the skin of the enemy on the side you can see. The middle of a body is
-- where the server measures, and in there a slime swallows every spark.
local Debris = game:GetService("Debris")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Impact = require(Shared.Rules.Impact)
local Mobs = require(Shared.Data.Mobs)
local Races = require(Shared.Data.Races)
local BladeTrail = require(script.Parent:WaitForChild("BladeTrail"))
local Casts = require(script.Parent:WaitForChild("Casts"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local ContactFx = {}

type Size = { line: number, count: number, grain: number, speed: number, flare: number, time: number }
-- the engine draws a particle about twice as wide as its Size, and thirty of them on one spot add up to a white ball
-- that hides both bodies: many thin grains, never big ones
local SIZES: { [string]: Size } = {
	light = { line = 4.5, count = 12, grain = 0.42, speed = 38, flare = 1.1, time = 0.26 },
	heavy = { line = 6.5, count = 18, grain = 0.52, speed = 56, flare = 1.5, time = 0.32 },
	finisher = { line = 9, count = 26, grain = 0.62, speed = 72, flare = 2, time = 0.38 },
}
-- the effects of the races lie this far in front of the place they are given
local LEAD = 0.8
local PLAIN = Color3.fromRGB(240, 228, 204)

function ContactFx.hue(race: string?): Color3
	local kin = Races[race or ""]
	local glow = kin and kin.glow
	return if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else Color3.fromRGB(150, 70, 255)
end

-- half the width and half the height of somebody who can be hit
function ContactFx.size(model: Instance?): (number, number)
	local mob = Mobs[(model and model:GetAttribute("Kind") or "") :: string]
	if mob then
		return mob.radius, mob.height / 2
	end
	return 1, 2.6
end

-- where a blow that comes from there meets this body
function ContactFx.point(model: Instance, from: Vector3): Vector3?
	local root = model:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return nil
	end
	local radius, half = ContactFx.size(model)
	local c, eye = root.Position, workspace.CurrentCamera.CFrame.Position
	local x, y, z = Impact.touch({ c.X, c.Y, c.Z }, radius, half, { from.X, from.Y, from.Z }, { eye.X, eye.Y, eye.Z })
	return Vector3.new(x, y, z)
end

local function throw(cf: CFrame, hue: Color3, size: Size, count: number, hot: boolean)
	local anchor = Fx.neon(Vector3.one * 0.2, cf, hue)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	-- the picture is a star: pressed flat and laid along its way it is a thin line. TEX.streak is a wide crescent
	e.Texture = Fx.TEX.spark
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Squash = NumberSequence.new(1.8)
	e.EmissionDirection = Enum.NormalId.Front
	-- by day a spark that only adds light is lost on the grass, so most of them are solid colour
	e.LightEmission, e.LightInfluence = if hot then 0.8 else 0.25, 0
	e.Brightness = if hot then 1.8 else 1.4
	e.Color = if hot
		then ColorSequence.new(Color3.new(1, 1, 1), hue:Lerp(Color3.new(1, 1, 1), 0.4))
		else ColorSequence.new(hue:Lerp(Color3.new(1, 1, 1), 0.25), hue)
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, size.grain),
		NumberSequenceKeypoint.new(0.5, size.grain * 0.75),
		NumberSequenceKeypoint.new(1, 0),
	})
	e.Lifetime = NumberRange.new(size.time * 0.55, size.time)
	e.Speed = NumberRange.new(size.speed * 0.45, size.speed)
	e.SpreadAngle = if hot then Vector2.new(16, 16) else Vector2.new(34, 34)
	e.Drag, e.Acceleration = 5, Vector3.new(0, -30, 0)
	-- in front of the body it came from
	e.ZOffset = 1.5
	e.Rate = 0
	local pace = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	e.TimeScale = pace
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, size.time / pace + 0.2)
end

-- draws it and says where it was and which way the cut went. char is who struck, for the way of the blade; far is
-- somebody else's blow, drawn with less; plain: the weapon has no magic in it, so nothing of the race is seen
function ContactFx.play(
	model: Instance,
	char: Model?,
	from: Vector3,
	race: string?,
	strength: Impact.Strength,
	far: boolean?,
	plain: boolean?
): (Vector3?, Vector3)
	local at = ContactFx.point(model, from)
	local ahead = (at or from) - from
	ahead = if ahead.Magnitude > 0.1 then ahead.Unit else -Vector3.zAxis
	-- something thrown, or a thrust: straight on
	local cut = (char and BladeTrail.way(char)) or ahead
	if not at then
		return nil, cut
	end
	local size, hue = SIZES[strength], if plain then PLAIN else ContactFx.hue(race)
	local eye = (workspace.CurrentCamera.CFrame.Position - at).Unit
	-- a cut that runs away from the camera would hide its own sparks behind the enemy
	local way = (cut + eye * 0.2 + Vector3.new(0, 0.2, 0)).Unit
	local cf = CFrame.lookAlong(at, way)
	local count = if far then math.ceil(size.count / 2) else size.count
	throw(cf, hue, size, count, false)
	throw(cf, hue, size, math.ceil(count / 4), true)
	if not far then
		local line = Fx.neon(
			Vector3.new(0.2, 0.2, size.line * 0.6),
			CFrame.lookAlong(at + eye * 0.3, cut),
			hue:Lerp(Color3.new(1, 1, 1), 0.7)
		)
		line.Transparency = 0
		-- it stands for the length of a light hit stop, or nobody sees it
		Fx.fade(line, 0.14, { Size = Vector3.new(0.03, 0.03, size.line) }, 0.05)
		Fx.flare(at + eye * 0.4, hue, size.flare * (if plain then 0.6 else 1), 0.09)
	end
	local flat = (from - at) * Vector3.new(1, 0, 1)
	flat = if flat.Magnitude > 0.1 then flat.Unit else Vector3.zero
	if not plain then
		Casts.impact(race, at - flat * LEAD, from, strength ~= "light")
	end
	return at, cut
end

return ContactFx
