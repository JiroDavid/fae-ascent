--!strict
-- the count of blows in a row with the damage they did together (SkillBar draws it), and the weapon that catches fire in
-- the colour of its race from the fifth on (Rules/ComboCount). Only blows the server confirmed count. Combat.client
-- tells it.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local ComboCount = require(Shared.Rules.ComboCount)
local Imbue = require(Shared.Rules.Imbue)
local Races = require(Shared.Data.Races)
local BladeTrail = require(script.Parent:WaitForChild("BladeTrail"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local SkillBar = require(script.Parent:WaitForChild("SkillBar"))

local ComboView = {}

local player = Players.LocalPlayer
local state = ComboCount.new()

-- what burns on the blade: the picture, how big in studs, how many a second, how long, how fast it rises, how much it
-- glows. Small and close to the steel, nothing that fills the screen
type Look = { tex: string, size: number, rate: number, life: number, rise: number, glow: number, dark: boolean? }
local LOOKS: { [string]: Look } = {
	cindren = { tex = Fx.TEX.wisp, size = 0.75, rate = 34, life = 0.32, rise = 3.2, glow = 0.7 },
	umbral = { tex = Fx.TEX.wisp, size = 0.7, rate = 26, life = 0.45, rise = 1.2, glow = 0.25 },
	zephyrin = { tex = Fx.TEX.streak, size = 0.6, rate = 26, life = 0.26, rise = 4.5, glow = 0.7 },
	felyn = { tex = Fx.TEX.spark, size = 0.4, rate = 30, life = 0.28, rise = 2.4, glow = 0.8 },
	undra = { tex = Fx.TEX.wisp, size = 0.55, rate = 26, life = 0.5, rise = -1.6, glow = 0.45 },
	noxling = { tex = Fx.TEX.wisp, size = 0.85, rate = 24, life = 0.5, rise = 1.8, glow = 0.35 },
	melodin = { tex = Fx.TEX.flare, size = 0.6, rate = 14, life = 0.4, rise = 1.8, glow = 0.7 },
	terran = { tex = Fx.TEX.spark, size = 0.35, rate = 24, life = 0.5, rise = -2.2, glow = 0.6 },
	forgekin = { tex = Fx.TEX.spark, size = 0.32, rate = 34, life = 0.24, rise = 5, glow = 0.9 },
}

local lit = false
local lamp: { light: PointLight, brightness: number, range: number }? = nil
local burning: { [BasePart]: ParticleEmitter } = {}

local function hue(): Color3
	local kin = Races[(player:GetAttribute("Race") or "") :: string]
	local glow = kin and kin.glow
	return if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else Color3.fromRGB(150, 70, 255)
end

local function kindle(blade: BasePart, colour: Color3): ParticleEmitter
	local look = LOOKS[(player:GetAttribute("Race") or "") :: string] or LOOKS.terran
	local e = Instance.new("ParticleEmitter")
	e.Name = "ComboFire"
	e.Texture = look.tex
	e.Color = ColorSequence.new(colour:Lerp(Color3.new(1, 1, 1), 0.45), colour)
	e.LightEmission, e.LightInfluence = look.glow, 0
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, look.size * 0.5),
		NumberSequenceKeypoint.new(0.3, look.size),
		NumberSequenceKeypoint.new(1, 0),
	})
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.6),
		NumberSequenceKeypoint.new(0.25, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(look.life * 0.6, look.life)
	e.Rate = look.rate
	e.Speed = NumberRange.new(0.1, 0.5)
	e.Acceleration = Vector3.new(0, look.rise * 2, 0)
	e.Rotation = NumberRange.new(0, 360)
	-- it stays with the steel instead of hanging where the blade was
	e.VelocityInheritance = 0.25
	e.TimeScale = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	e.Parent = blade
	e:Emit(6)
	return e
end

local function douse()
	for _, e in burning do
		e.Enabled = false
		task.delay(1, e.Destroy, e)
	end
	table.clear(burning)
	local l = lamp
	if l and l.light.Parent then
		l.light.Brightness, l.light.Range = l.brightness, l.range
	end
	lamp = nil
end

local function ignite(char: Model)
	local colour = hue()
	for blade in burning do
		if blade.Parent ~= char then
			-- another weapon in hand, or a new body
			douse()
			break
		end
	end
	for _, blade in char:GetChildren() do
		if blade.Name == "Blade" and blade:IsA("BasePart") and not burning[blade] then
			burning[blade] = kindle(blade, colour)
			local light = blade:FindFirstChildOfClass("PointLight")
			if light and not lamp then
				-- one small light, also with a weapon in each hand
				lamp = { light = light, brightness = light.Brightness, range = light.Range }
				light.Brightness, light.Range = 1.3, 8
			end
		end
	end
end

-- what the running combo did so far, and how much of it is on screen
local dealt, told = 0, 0

-- a blow of yours that the server confirmed
function ComboView.hit(damage: number)
	local hits = ComboCount.hit(state, os.clock())
	if hits <= 1 then
		dealt, told = 0, 0
	end
	dealt += damage
end

function ComboView.reset()
	ComboCount.reset(state)
end

function ComboView.lit(): boolean
	return lit
end

function ComboView.start()
	RunService.PreRender:Connect(function(dt: number)
		local now = os.clock()
		local hits = ComboCount.value(state, now)
		local char = player.Character
		local hot = ComboCount.lit(state, now) and char ~= nil
		-- a weapon without magic does not catch fire, its combo still counts
		local plain = char ~= nil and Imbue.plain(char:GetAttribute("Make"))
		if hot and char and not plain then
			ignite(char)
		elseif lit then
			douse()
		end
		if hot and not lit and not plain then
			Sfx.play("combo_lit")
		end
		lit = hot
		BladeTrail.power = if hot then 1 else 0
		if hits > 0 and told ~= dealt then
			-- it counts up instead of jumping
			told = if dealt - told < 1 then dealt else told + (dealt - told) * math.min(1, dt * 14)
		end
		SkillBar.combo(hits, ComboCount.left(state, now), hot, told)
	end)
end

return ComboView
