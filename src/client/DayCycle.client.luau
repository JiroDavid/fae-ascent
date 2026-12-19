--!strict
-- the one owner of the sky and grade: time of day from the server clock, a grade per homeland blended by distance,
-- then the weather on top. Other scripts read Lighting attributes Night, Rain, Spring and W<Zone> instead of writing light.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Rules = ReplicatedStorage:WaitForChild("Shared").Rules
local DayCycle = require(Rules.DayCycle)
local Weather = require(Rules.Weather)
local LookZones = require(script.Parent:WaitForChild("LookZones"))

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local STORM_CLOUD, STORM_AIR = rgb(84, 92, 118), rgb(104, 120, 150)

-- one of each effect; extra copies left in the place (DojoBloom, DojoDOF...) are switched off so they never stack
local function own(class: string, parent: Instance): any
	local keep: Instance? = nil
	for _, child in parent:GetChildren() do
		if child.ClassName == class then
			if not keep then
				keep = child
			elseif child:IsA("PostEffect") then
				child.Enabled = false
			end
		end
	end
	if not keep then
		local made = Instance.new(class)
		made.Parent = parent
		keep = made
	end
	return keep
end
local air = own("Atmosphere", Lighting)
local bloom = own("BloomEffect", Lighting)
local grade = own("ColorCorrectionEffect", Lighting)
local rays = own("SunRaysEffect", Lighting)
local focus = own("DepthOfFieldEffect", Lighting)
local clouds = own("Clouds", workspace.Terrain)
local sky = Lighting:FindFirstChildOfClass("Sky")
focus.Enabled = false
bloom.Enabled, grade.Enabled, rays.Enabled = true, true, true
if sky then
	sky.SunAngularSize, sky.MoonAngularSize = 7, 13
end

local last: { [Instance]: { [string]: any } } = {}
local function put(target: any, name: string, value: any)
	local seen = last[target]
	if not seen then
		seen = {}
		last[target] = seen
	end
	local old = seen[name]
	if old ~= nil then
		if typeof(value) == "number" then
			if math.abs(old - value) < 1e-4 then
				return
			end
		elseif typeof(value) == "Color3" then
			if math.abs(old.R - value.R) + math.abs(old.G - value.G) + math.abs(old.B - value.B) < 1 / 900 then
				return
			end
		elseif old == value then
			return
		end
	end
	seen[name] = value
	target[name] = value
end

local function mix(a: any, b: any, t: number): any
	if typeof(a) == "Color3" then
		return a:Lerp(b, t)
	end
	return a + (b - a) * t
end

local function ease(t: number): number
	return t * t * (3 - 2 * t)
end

local KEYS = LookZones.KEYS
local function base(clock: number): { [string]: any }
	local lo, hi = KEYS[#KEYS], KEYS[1]
	local span = 24 - lo.at + hi.at
	local into = (clock - lo.at) % 24
	for i = 1, #KEYS - 1 do
		if clock >= KEYS[i].at and clock < KEYS[i + 1].at then
			lo, hi = KEYS[i], KEYS[i + 1]
			span = hi.at - lo.at
			into = clock - lo.at
			break
		end
	end
	local t = ease(math.clamp(into / span, 0, 1))
	local out = {}
	for name, value in lo do
		if name ~= "at" then
			out[name] = mix(value, hi[name], t)
		end
	end
	return out
end

local function lum(c: Color3): number
	return c.R * 0.3 + c.G * 0.59 + c.B * 0.11
end
-- lays a hue on a colour at that colour's own brightness
local function hue(c: Color3, h: Color3, k: number): Color3
	local hl = lum(h)
	local f = if hl > 0 then lum(c) / hl else 0
	return c:Lerp(Color3.new(math.min(1, h.R * f), math.min(1, h.G * f), math.min(1, h.B * f)), k)
end

local COLOURS = {
	Air = "AirColor",
	Decay = "AirDecay",
	Ambient = "Ambient",
	Outdoor = "OutdoorAmbient",
	Top = "ColorShift_Top",
	Cloud = "CloudColor",
	Tint = "Tint",
}
local NUMBERS = {
	Density = { "AirDensity", true },
	Brightness = { "Brightness", true },
	Haze = { "AirHaze", false },
	Glare = { "AirGlare", false },
	Saturation = { "Saturation", false },
	Contrast = { "Contrast", false },
	Bloom = { "BloomIntensity", false },
	Threshold = { "BloomThreshold", false },
	Exposure = { "ExposureCompensation", false },
	Rays = { "RaysIntensity", false },
	Cover = { "CloudCover", false },
	Offset = { "AirOffset", false },
	Diffuse = { "EnvironmentDiffuseScale", false },
}

local function graded(look: { [string]: any }, zone: LookZones.Zone, night: number): { [string]: any }
	local out = table.clone(look)
	local g = zone.grade
	for key, field in COLOURS do
		local pair = g[key]
		if pair then
			local k = mix(g[key .. "K"][1], g[key .. "K"][2], night)
			out[field] = hue(out[field], pair[1]:Lerp(pair[2], night), k)
		end
	end
	for key, spec in NUMBERS do
		local pair = g[key]
		if pair then
			local v = mix(pair[1], pair[2], night)
			out[spec[1]] = if spec[2] then out[spec[1]] * v else out[spec[1]] + v
		end
	end
	local fill = g.Fill
	if fill then
		local f = mix(fill[1], fill[2], night)
		for _, field in { "Ambient", "OutdoorAmbient" } do
			local c = out[field]
			out[field] = Color3.new(math.min(1, c.R * f), math.min(1, c.G * f), math.min(1, c.B * f))
		end
	end
	out.GeographicLatitude = zone.latitude
	out.StarCount = zone.stars
	for name, value in zone.water do
		out[name] = value
	end
	out.Spring = zone.spring
	out.Motes = zone.motes
	return out
end

local function weights(at: Vector3): { { any } }
	local list = {}
	local left = 1
	for _, zone in LookZones.ZONES do
		local d = ((at - zone.centre) * Vector3.new(1, 0, 1)).Magnitude
		local w = ease(math.clamp((zone.far - d) / (zone.far - zone.near), 0, 1))
		w = math.min(w, left)
		if w > 0 then
			table.insert(list, { zone, w })
			left -= w
		end
		Lighting:SetAttribute("W" .. zone.name, w)
	end
	Lighting:SetAttribute("WAster", left)
	if left > 0 then
		table.insert(list, { LookZones.ASTER, left })
	end
	return list
end

local lampsOn: boolean? = nil
local function light(instance: Instance, on: boolean)
	if instance:IsA("PointLight") then
		instance.Enabled = on
	elseif instance:IsA("BasePart") then
		instance.Material = if on then Enum.Material.Neon else Enum.Material.Glass
		local warm = instance:GetAttribute("NightColor") or rgb(255, 206, 128)
		instance.Color = if on then warm :: Color3 else rgb(122, 168, 206)
	end
end
CollectionService:GetInstanceAddedSignal("NightLight"):Connect(function(instance)
	light(instance, lampsOn == true)
end)

local function clockAt(): number
	local override = workspace:GetAttribute("ClockOverride")
	return if typeof(override) == "number" then override else DayCycle.read(workspace:GetServerTimeNow()).clock
end

local function apply()
	local camera = workspace.CurrentCamera
	local at = if camera then camera.CFrame.Position else Vector3.zero
	local clock = clockAt()
	local list = weights(at)
	-- a pinned zone only takes over the clock once the camera is mostly inside it
	for _, entry in list do
		local zone: LookZones.Zone = entry[1]
		if zone.clock and entry[2] > 0.5 then
			clock = zone.clock
		end
	end
	local night = DayCycle.nightness(clock)
	local look = base(clock)
	local final: { [string]: any } = {}
	local total = 0
	for _, entry in list do
		local one = graded(look, entry[1], night)
		total += entry[2]
		if total == entry[2] then
			final = one
		else
			local t = entry[2] / total
			for name, value in one do
				final[name] = mix(final[name], value, t)
			end
		end
	end

	local now = workspace:GetServerTimeNow()
	local weather = Weather.sky(now, workspace:GetAttribute("WeatherOverride"))
	local rain, spring = weather.rain, weather.spring
	local flash = Weather.flash(now, rain)
	if rain > 0 then
		final.Brightness *= 1 - 0.34 * rain * (1 - night * 0.4)
		final.ExposureCompensation -= 0.25 * rain * (1 - night)
		final.AirDensity += 0.12 * rain
		final.AirHaze += 1.3 * rain
		final.AirGlare *= 1 - rain
		final.AirColor = final.AirColor:Lerp(hue(STORM_AIR, final.AirColor, 0.3), rain * 0.85)
		final.CloudCover += (0.94 - final.CloudCover) * rain
		final.CloudDensity += (0.62 - final.CloudDensity) * rain
		final.CloudColor = final.CloudColor:Lerp(STORM_CLOUD, rain * 0.9)
		final.RaysIntensity *= 1 - rain
		-- wet streets: more sky reflection, less flat fill, a touch more contrast
		final.EnvironmentSpecularScale += 0.35 * rain
		final.EnvironmentDiffuseScale -= 0.12 * rain
		final.Contrast += 0.03 * rain
		final.Saturation -= 0.05 * rain
		final.ShadowSoftness += 0.25 * rain
	end
	if spring > 0 then
		local day = 1 - night
		final.CloudCover -= 0.2 * spring
		final.Saturation += 0.1 * spring
		final.BloomIntensity += 0.08 * spring
		final.Tint = final.Tint:Lerp(final.Spring, spring * 0.35 * day)
		final.AirColor = final.AirColor:Lerp(hue(final.Spring, final.AirColor, 0.5), spring * 0.3 * day)
	end
	if flash > 0 then
		final.ExposureCompensation += flash * 1.5
		final.OutdoorAmbient = final.OutdoorAmbient:Lerp(rgb(220, 228, 255), flash * 0.55)
		final.BloomIntensity += flash * 0.5
	end

	put(Lighting, "ClockTime", clock)
	put(Lighting, "GeographicLatitude", final.GeographicLatitude)
	for _, name in { "Brightness", "ExposureCompensation", "ShadowSoftness", "Ambient", "OutdoorAmbient", "ColorShift_Top", "ColorShift_Bottom", "EnvironmentDiffuseScale", "EnvironmentSpecularScale" } do
		put(Lighting, name, final[name])
	end
	put(air, "Density", math.clamp(final.AirDensity, 0, 1))
	put(air, "Offset", final.AirOffset)
	put(air, "Color", final.AirColor)
	put(air, "Decay", final.AirDecay)
	put(air, "Glare", math.max(0, final.AirGlare))
	put(air, "Haze", math.max(0, final.AirHaze))
	put(clouds, "Cover", math.clamp(final.CloudCover, 0, 1))
	put(clouds, "Density", math.clamp(final.CloudDensity, 0, 1))
	put(clouds, "Color", final.CloudColor)
	put(bloom, "Intensity", final.BloomIntensity)
	put(bloom, "Size", final.BloomSize)
	put(bloom, "Threshold", final.BloomThreshold)
	put(grade, "Brightness", 0)
	put(grade, "Contrast", final.Contrast)
	put(grade, "Saturation", final.Saturation)
	put(grade, "TintColor", final.Tint)
	put(rays, "Intensity", math.max(0, final.RaysIntensity))
	put(rays, "Spread", final.RaysSpread)
	for _, name in { "WaterColor", "WaterTransparency", "WaterReflectance", "WaterWaveSize", "WaterWaveSpeed" } do
		put(workspace.Terrain, name, final[name])
	end
	if sky then
		put(sky, "StarCount", math.floor(final.StarCount / 100) * 100)
	end
	Lighting:SetAttribute("Night", math.floor(night * 100 + 0.5) / 100)
	Lighting:SetAttribute("Rain", math.floor(rain * 100 + 0.5) / 100)
	Lighting:SetAttribute("Spring", math.floor(spring * 100 + 0.5) / 100)
	Lighting:SetAttribute("Motes", final.Motes)

	local on = night > 0.5
	if on ~= lampsOn then
		lampsOn = on
		for _, instance in CollectionService:GetTagged("NightLight") do
			light(instance, on)
		end
	end
end

RunService:BindToRenderStep("DayCycle", Enum.RenderPriority.Camera.Value + 2, apply)
