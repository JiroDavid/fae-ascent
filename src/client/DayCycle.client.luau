--!strict
-- moves the sun and moon and blends the sky between its day and night looks
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Rules = ReplicatedStorage:WaitForChild("Shared").Rules
local DayCycle = require(Rules.DayCycle)
local Weather = require(Rules.Weather)

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- { day, night }
local LOOK = {
	Lighting = {
		Brightness = { 2.6, 2.2 },
		ExposureCompensation = { 0.05, 0.3 },
		Ambient = { rgb(92, 96, 112), rgb(84, 90, 140) },
		OutdoorAmbient = { rgb(140, 148, 164), rgb(112, 126, 190) },
		ColorShift_Top = { rgb(0, 0, 0), rgb(150, 175, 255) },
	},
	Atmosphere = {
		Density = { 0.3, 0.3 },
		Haze = { 2.2, 2.2 },
		Glare = { 0.2, 0 },
		Color = { rgb(196, 214, 240), rgb(72, 86, 140) },
		Decay = { rgb(120, 150, 196), rgb(34, 38, 84) },
	},
	Clouds = { Cover = { 0.62, 0.46 }, Density = { 0.32, 0.22 }, Color = { rgb(255, 250, 245), rgb(150, 164, 214) } },
	SunRaysEffect = { Intensity = { 0.16, 0.04 }, Spread = { 0.7, 0.6 } },
	BloomEffect = { Intensity = { 0.35, 0.8 }, Size = { 28, 34 }, Threshold = { 1.4, 1 } },
	ColorCorrectionEffect = {
		Contrast = { 0.09, 0.1 },
		Brightness = { 0.01, 0.03 },
		TintColor = { rgb(255, 250, 244), rgb(226, 232, 255) },
	},
}
-- storm and spring tints
local STORM_CLOUD, STORM_AIR = rgb(84, 92, 118), rgb(104, 120, 150)
local PETAL_AIR, PETAL_TINT = rgb(255, 216, 230), rgb(255, 236, 244)
-- sunrise and sunset warm the horizon
local GOLD = rgb(255, 170, 110)

local function find(class: string): Instance?
	if class == "Lighting" then
		return Lighting
	end
	return Lighting:FindFirstChildOfClass(class) or workspace.Terrain:FindFirstChildOfClass(class)
end

local lampsOn: boolean? = nil
local function light(instance: Instance, on: boolean)
	if instance:IsA("PointLight") then
		instance.Enabled = on
	elseif instance:IsA("BasePart") then
		instance.Material = if on then Enum.Material.Neon else Enum.Material.Glass
		-- large glowing panes need a deeper colour or bloom turns them white
		local warm = instance:GetAttribute("NightColor") or rgb(255, 206, 128)
		instance.Color = if on then warm :: Color3 else rgb(122, 168, 206)
	end
end
CollectionService:GetInstanceAddedSignal("NightLight"):Connect(function(instance)
	light(instance, lampsOn == true)
end)

local function apply()
	-- ClockOverride lets the hour be pinned while testing
	local override = workspace:GetAttribute("ClockOverride")
	local clock = if typeof(override) == "number" then override else DayCycle.read(workspace:GetServerTimeNow()).clock
	local night = DayCycle.nightness(clock)
	local twilight = 1 - math.abs(night * 2 - 1)
	Lighting.ClockTime = clock
	for class, properties in LOOK do
		local target = find(class) :: any
		if target then
			for name, pair in properties :: { [string]: { any } } do
				local day, dark = pair[1], pair[2]
				local value = if typeof(day) == "Color3" then day:Lerp(dark, night) else day + (dark - day) * night
				if class == "Atmosphere" and name == "Color" then
					value = value:Lerp(GOLD, twilight * 0.6)
				end
				target[name] = value
			end
		end
	end
	local now = workspace:GetServerTimeNow()
	local sky = Weather.sky(now, workspace:GetAttribute("WeatherOverride"))
	local rain, spring = sky.rain, sky.spring
	local flash = Weather.flash(now, rain)
	if rain > 0 or spring > 0 then
		Lighting.Brightness *= 1 - 0.32 * rain * (1 - night * 0.4)
		local air = find("Atmosphere") :: any
		if air then
			air.Density += 0.14 * rain
			air.Color = air.Color:Lerp(STORM_AIR, rain * 0.75):Lerp(PETAL_AIR, spring * 0.4 * (1 - night))
		end
		local clouds = find("Clouds") :: any
		if clouds then
			clouds.Cover += (0.94 - clouds.Cover) * rain - 0.2 * spring
			clouds.Density += (0.62 - clouds.Density) * rain
			clouds.Color = clouds.Color:Lerp(STORM_CLOUD, rain * 0.85)
		end
		local grade = find("ColorCorrectionEffect") :: any
		if grade then
			grade.Saturation = 0.12 + 0.22 * spring - 0.05 * rain
			grade.TintColor = grade.TintColor:Lerp(PETAL_TINT, spring * 0.9 * (1 - night))
		end
		local bloom = find("BloomEffect") :: any
		if bloom then
			bloom.Intensity += 0.3 * spring
		end
		local rays = find("SunRaysEffect") :: any
		if rays then
			rays.Intensity *= 1 - rain
		end
	end
	if flash > 0 then
		Lighting.ExposureCompensation += flash * 1.7
		Lighting.OutdoorAmbient = Lighting.OutdoorAmbient:Lerp(rgb(255, 255, 255), flash * 0.55)
		local bloom = find("BloomEffect") :: any
		if bloom then
			bloom.Intensity += flash * 0.6
		end
	end
	local on = night > 0.5
	if on ~= lampsOn then
		lampsOn = on
		for _, instance in CollectionService:GetTagged("NightLight") do
			light(instance, on)
		end
	end
	local flies = workspace:FindFirstChild("Fireflies")
	local emitter = flies and flies:FindFirstChildOfClass("ParticleEmitter")
	if emitter then
		emitter.Enabled = on
	end
end

RunService.Heartbeat:Connect(apply)
