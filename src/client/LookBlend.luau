--!strict
-- the look maths behind DayCycle, kept free of side effects so the Edit view can be graded with exactly what Play shows:
-- require it from the command bar, call LookBlend.compute(clock, cameraPosition, weather) and LookBlend.write(...).
local NightSight = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Rules.NightSight)
local LookZones = require(script.Parent:WaitForChild("LookZones"))

local LookBlend = {}
local STUDIO = game:GetService("RunService"):IsStudio()

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local STORM_CLOUD, STORM_AIR = rgb(84, 92, 118), rgb(104, 120, 150)

local function mix(a: any, b: any, t: number): any
	if typeof(a) == "Color3" then
		return a:Lerp(b, t)
	end
	return a + (b - a) * t
end
LookBlend.mix = mix

local function ease(t: number): number
	return t * t * (3 - 2 * t)
end

local function nightness(clock: number): number
	local function e(t: number): number
		return ease(math.clamp(t, 0, 1))
	end
	if clock >= 12 then
		return e((clock - 17) / 2)
	end
	return 1 - e((clock - 5) / 2)
end
LookBlend.nightness = nightness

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
	Bottom = "ColorShift_Bottom",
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
	BloomSize = { "BloomSize", false },
	Threshold = { "BloomThreshold", false },
	Exposure = { "ExposureCompensation", false },
	Rays = { "RaysIntensity", false },
	Spread = { "RaysSpread", false },
	Cover = { "CloudCover", false },
	Clouds = { "CloudDensity", false },
	Offset = { "AirOffset", false },
	Diffuse = { "EnvironmentDiffuseScale", false },
	Specular = { "EnvironmentSpecularScale", false },
	Shadow = { "ShadowSoftness", false },
}
-- the "<key>K" strength keys of COLOURS, built once instead of every frame
local STRENGTH: { [string]: string } = {}
for key in COLOURS do
	STRENGTH[key] = key .. "K"
end
local FILLED = { "Ambient", "OutdoorAmbient" }
local FLAT = Vector3.new(1, 0, 1)

-- 0 by day and at full night, 1 through the blue hour (nightness 0.6 to 0.75, clock 18.1 to 18.35). The zone hues
-- step aside there so the base blue-hour sky shows, instead of the day hue sliding through mauve into the night hue
local function blueHour(night: number): number
	if night < 0.6 then
		return ease(math.clamp(night / 0.6, 0, 1))
	end
	return 1 - ease(math.clamp((night - 0.75) / 0.25, 0, 1))
end
LookBlend.blueHour = blueHour

-- stars and fireflies wait for real dark: nothing while the sun is up or just under the horizon (to about clock 18.6),
-- full from clock 19
local function dark(night: number): number
	return ease(math.clamp((night - 0.9) / 0.1, 0, 1))
end
LookBlend.dark = dark

-- the clock the sun and sky are drawn at. The engine sky goes dark within minutes of sunset, so through the evening the
-- sun lingers just above the horizon (17.4 to 18.6 shows 17.4 to 17.86) and the blue hour gets real time, then catches
-- up by 19.4. The look itself still follows the true clock
local function sunClock(clock: number): number
	if clock >= 17.4 and clock < 18.6 then
		return 17.4 + (clock - 17.4) * (0.46 / 1.2)
	elseif clock >= 18.6 and clock < 19.4 then
		return 17.86 + (clock - 18.6) * ((19.4 - 17.86) / 0.8)
	end
	return clock
end
LookBlend.sunClock = sunClock

local function graded(look: { [string]: any }, zone: LookZones.Zone, night: number): { [string]: any }
	local out = table.clone(look)
	local g = zone.grade
	local hold = 1 - blueHour(night)
	for key, field in COLOURS do
		local pair = g[key]
		if pair then
			local strength = g[STRENGTH[key]]
			local k = mix(strength[1], strength[2], night) * hold
			local h = pair[1]:Lerp(pair[2], night)
			-- a black base (the night shift) has no brightness to keep, so the hue is laid on as given
			out[field] = if lum(out[field]) < 0.01 then out[field]:Lerp(h, k) else hue(out[field], h, k)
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
		for _, field in FILLED do
			local c = out[field]
			out[field] = Color3.new(math.min(1, c.R * f), math.min(1, c.G * f), math.min(1, c.B * f))
		end
	end
	-- an extra lift that peaks halfway between day and night, when the sun is just under the horizon
	local tw = g.Twilight
	if tw then
		local k = 4 * night * (1 - night)
		out.ExposureCompensation += (tw.Exposure or 0) * k
		out.Saturation += (tw.Saturation or 0) * k
		local f = 1 + ((tw.Fill or 1) - 1) * k
		for _, field in FILLED do
			local c = out[field]
			out[field] = Color3.new(math.min(1, c.R * f), math.min(1, c.G * f), math.min(1, c.B * f))
		end
	end
	out.GeographicLatitude = zone.latitude
	out.StarCount = zone.stars * dark(night)
	for name, value in zone.water do
		out[name] = value
	end
	out.Spring = zone.spring
	out.Motes = zone.motes
	return out
end

-- each zone's share of the look at a point; Aster takes whatever is left
function LookBlend.weights(at: Vector3): ({ { any } }, { [string]: number })
	local list = {}
	local named = {}
	local left = 1
	for _, zone in LookZones.ZONES do
		local d = ((at - zone.centre) * FLAT).Magnitude
		local w = ease(math.clamp((zone.far - d) / (zone.far - zone.near), 0, 1))
		w = math.min(w, left)
		if w > 0 then
			table.insert(list, { zone, w })
			left -= w
		end
		named[zone.name] = w
	end
	named.Aster = left
	if left > 0 then
		table.insert(list, { LookZones.ASTER, left })
	end
	return list, named
end

-- the colour of the moonlight at a point: the light of the homeland's night with half of the open sky in it
function LookBlend.moon(at: Vector3): Color3
	local sky: Color3 = KEYS[1].ColorShift_Top
	local out = sky
	local total = 0
	for _, entry in LookBlend.weights(at) do
		local top = entry[1].grade.Top
		total += entry[2]
		out = out:Lerp(if top then sky:Lerp(top[2], 0.5) else sky, entry[2] / total)
	end
	return out
end

-- more moonlight in the hunting fields at night, see Rules/NightSight. k: 0 none, 1 all of it
local MORE = NightSight.LIGHT
local MOON = rgb(MORE.color[1], MORE.color[2], MORE.color[3])
local function moonlit(final: { [string]: any }, k: number)
	local fields: { [string]: number } = { Ambient = MORE.ambient, OutdoorAmbient = MORE.outdoor }
	for field, times in fields do
		local c = final[field]
		local f = 1 + (times - 1) * k
		local brighter = Color3.new(math.min(1, c.R * f), math.min(1, c.G * f), math.min(1, c.B * f))
		final[field] = hue(brighter, MOON, MORE.tint * k)
	end
	final.ExposureCompensation += MORE.exposure * k
	final.BloomThreshold += MORE.threshold * k
end

export type Weather = { rain: number, spring: number, flash: number }

-- the full look at this clock and point; returns the look, nightness, the clock the sun is drawn at and the zone weights
function LookBlend.compute(
	clock: number,
	at: Vector3,
	sky: Weather
): ({ [string]: any }, number, number, { [string]: number })
	local list, named = LookBlend.weights(at)
	-- a pinned zone only takes over the clock once the camera is mostly inside it
	for _, entry in list do
		local zone: LookZones.Zone = entry[1]
		if zone.clock and entry[2] > 0.5 then
			clock = zone.clock
		end
	end
	local night = nightness(clock)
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

	-- Studio only: the workspace attribute NightFieldK makes it more or less, to compare pictures
	local tune = if STUDIO then workspace:GetAttribute("NightFieldK") else nil
	local moon = NightSight.lift(at.X, at.Z) * night * (if type(tune) == "number" then tune else 1)
	if moon > 0 then
		moonlit(final, moon)
	end

	-- a small soft sun near the horizon instead of a big bloomed oval
	local low = if clock >= 12 then math.clamp((clock - 16.4) / 1.4, 0, 1) else math.clamp((7.6 - clock) / 1.4, 0, 1)
	final.SunAngularSize = 7 - 2.5 * ease(low)

	local rain, spring, flash = sky.rain, sky.spring, sky.flash
	if rain > 0 then
		final.Brightness *= 1 - 0.28 * rain * (1 - night * 0.4)
		-- a wet afternoon stays brighter than the night
		final.ExposureCompensation -= 0.05 * rain * (1 - night)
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
		-- the Forge is paved in near black stone: a rainy day there would lose the ground and everybody on it
		local soot = (named.Forge or 0) * rain * (1 - night)
		final.ExposureCompensation += 0.3 * soot
		final.Contrast -= 0.1 * soot
		final.EnvironmentDiffuseScale += 0.12 * soot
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
	return final, night, sunClock(clock), named
end

-- studs outside a place's box over which its look fades out
local EDGE = 24

export type Place = { name: string, cframe: CFrame, size: Vector3 }

-- lays the look of a place (LookZones.PLACES) over a computed one, in the measure the point is inside its box. Returns
-- the clock the sun is drawn at
function LookBlend.place(final: { [string]: any }, clock: number, at: Vector3, places: { Place }): number
	for _, place in places do
		local own = LookZones.PLACES[place.name]
		if not own then
			continue
		end
		local p, half = place.cframe:PointToObjectSpace(at), place.size / 2
		local out = math.max(math.abs(p.X) - half.X, math.abs(p.Y) - half.Y, math.abs(p.Z) - half.Z, 0)
		local w = ease(math.clamp(1 - out / EDGE, 0, 1))
		if w > 0 then
			for name, value in own.look :: { [string]: any } do
				final[name] = mix(final[name], value, w)
			end
			clock = mix(clock, own.clock, w)
		end
	end
	return clock
end

export type Targets = {
	lighting: Lighting,
	air: Atmosphere,
	bloom: BloomEffect,
	grade: ColorCorrectionEffect,
	rays: SunRaysEffect,
	clouds: Clouds,
	terrain: Terrain,
	sky: Sky?,
}

local function plain(target: any, name: string, value: any)
	target[name] = value
end

-- performance mode: GraphicsMode sets this to the Medium or Low lighting preset (Rules.Graphics). It stays nil at High,
-- the default, and then write() puts the computed look exactly as before. lowered remembers that a preset switched
-- effects off, so the one write after going back to High turns them on again.
LookBlend.quality = nil :: { bloom: number, rays: boolean, shadows: boolean, stars: boolean }?
local lowered = false

local LIGHTING_FIELDS = {
	"Brightness",
	"ExposureCompensation",
	"ShadowSoftness",
	"Ambient",
	"OutdoorAmbient",
	"ColorShift_Top",
	"ColorShift_Bottom",
	"EnvironmentDiffuseScale",
	"EnvironmentSpecularScale",
}
local WATER_FIELDS = { "WaterColor", "WaterTransparency", "WaterReflectance", "WaterWaveSize", "WaterWaveSpeed" }

-- writes a computed look onto the instances; put defaults to a plain assignment
function LookBlend.write(final: { [string]: any }, clock: number, t: Targets, put: ((any, string, any) -> ())?)
	local set = put or plain
	local L = t.lighting
	set(L, "ClockTime", clock)
	set(L, "GeographicLatitude", final.GeographicLatitude)
	for _, name in LIGHTING_FIELDS do
		set(L, name, final[name])
	end
	set(t.air, "Density", math.clamp(final.AirDensity, 0, 1))
	set(t.air, "Offset", final.AirOffset)
	set(t.air, "Color", final.AirColor)
	set(t.air, "Decay", final.AirDecay)
	set(t.air, "Glare", math.max(0, final.AirGlare))
	set(t.air, "Haze", math.max(0, final.AirHaze))
	set(t.clouds, "Cover", math.clamp(final.CloudCover, 0, 1))
	set(t.clouds, "Density", math.clamp(final.CloudDensity, 0, 1))
	set(t.clouds, "Color", final.CloudColor)
	local q = LookBlend.quality
	set(t.bloom, "Intensity", if q then final.BloomIntensity * q.bloom else final.BloomIntensity)
	set(t.bloom, "Size", final.BloomSize)
	set(t.bloom, "Threshold", final.BloomThreshold)
	set(t.grade, "Brightness", 0)
	set(t.grade, "Contrast", final.Contrast)
	set(t.grade, "Saturation", final.Saturation)
	set(t.grade, "TintColor", final.Tint)
	set(t.rays, "Intensity", math.max(0, final.RaysIntensity))
	set(t.rays, "Spread", final.RaysSpread)
	for _, name in WATER_FIELDS do
		set(t.terrain, name, final[name])
	end
	if t.sky then
		set(t.sky, "StarCount", if q and not q.stars then 0 else math.floor(final.StarCount / 100) * 100)
		set(t.sky, "SunAngularSize", math.floor(final.SunAngularSize * 4 + 0.5) / 4)
	end
	if q or lowered then
		lowered = q ~= nil
		set(L, "GlobalShadows", if q then q.shadows else true)
		set(t.bloom, "Enabled", if q then q.bloom > 0 else true)
		set(t.rays, "Enabled", if q then q.rays else true)
	end
end

return LookBlend
