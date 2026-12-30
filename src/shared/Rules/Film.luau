--!strict
-- the film grade laid over the finished look of LookBlend: by time of day, then by homeland. The engine has no custom
-- tonemapper or shadow/highlight wheels, so the colour split is done with light: a warm sun on lit faces
-- (ColorShift_Top) against a cool sky fill in the shade (OutdoorAmbient), both kept at their own brightness
local Film = {}

export type Look = { [string]: any }
export type Weights = { [string]: number }

type Key = {
	at: number,
	exposure: number,
	contrast: number,
	saturation: number,
	warm: Color3,
	warmK: number,
	cool: Color3,
	coolK: number,
	bloom: number,
	bloomSize: number,
	threshold: number,
	-- studs of clear air in front of the camera before the atmosphere starts
	start: number,
	density: number,
	-- times the sunlight, times the light in the shade: the gap between the two is what gives a wall its form
	sun: number,
	shade: number,
	haze: number,
	-- how far the air goes to its own light grey blue, and the horizon offset with it
	air: number,
	-- degrees the sun stands lower, so that noon still throws a shadow
	low: number,
}

local rgb = Color3.fromRGB

local NIGHT: Key = {
	at = 0,
	exposure = 0.02,
	contrast = -0.02,
	saturation = -0.12,
	warm = rgb(170, 190, 255),
	warmK = 0.15,
	cool = rgb(120, 140, 220),
	coolK = 0.12,
	bloom = -0.08,
	bloomSize = -8,
	threshold = 0.2,
	start = 60,
	density = 1.04,
	sun = 1,
	shade = 1,
	haze = 0,
	air = 0,
	low = 0,
}

local function key(at: number, from: Key): Key
	local out = table.clone(from)
	out.at = at
	return out
end

-- sorted by hour; 24 wraps to the first
local KEYS: { Key } = {
	NIGHT,
	key(4.6, NIGHT),
	{
		at = 6.4,
		exposure = 0,
		contrast = 0.02,
		saturation = -0.16,
		warm = rgb(255, 196, 146),
		warmK = 0.25,
		cool = rgb(150, 164, 220),
		coolK = 0.22,
		bloom = 0.02,
		bloomSize = -2,
		threshold = 0,
		start = 50,
		density = 1.12,
		sun = 1.1,
		shade = 0.9,
		haze = 0.5,
		air = 0.3,
		low = 0,
	},
	{
		at = 12.5,
		exposure = 0.05,
		contrast = 0.02,
		saturation = -0.21,
		warm = rgb(255, 222, 170),
		warmK = 0.6,
		cool = rgb(150, 172, 220),
		coolK = 0.35,
		bloom = 0,
		bloomSize = -2,
		threshold = 0.08,
		start = 60,
		density = 1.12,
		sun = 1.18,
		shade = 0.8,
		haze = 0.85,
		air = 0.65,
		low = 18,
	},
	{
		at = 16.8,
		exposure = 0.03,
		contrast = 0.02,
		saturation = -0.16,
		warm = rgb(255, 204, 140),
		warmK = 0.45,
		cool = rgb(146, 168, 226),
		coolK = 0.35,
		bloom = 0.03,
		bloomSize = -2,
		threshold = -0.04,
		start = 55,
		density = 1.12,
		sun = 1.14,
		shade = 0.84,
		haze = 0.6,
		air = 0.35,
		low = 4,
	},
	key(19.8, NIGHT),
}

type Zone = {
	warm: Color3?,
	cool: Color3?,
	-- how far the zone pulls the split toward its own hues
	k: number,
	saturation: number,
	start: number,
	density: number,
	-- times the light in the shade, for places that stand under trees or in a crater
	lift: number?,
}

local ZONES: { [string]: Zone } = {
	Aster = { k = 0, saturation = 0, start = 1, density = 1 },
	Forge = {
		warm = rgb(255, 170, 108),
		cool = rgb(150, 132, 170),
		k = 0.5,
		saturation = 0,
		start = 0.8,
		density = 1,
		lift = 1.35,
	},
	Elder = {
		warm = rgb(255, 226, 150),
		cool = rgb(120, 180, 170),
		k = 0.5,
		saturation = 0.01,
		start = 0.6,
		density = 1.08,
		lift = 1.45,
	},
	Moon = {
		warm = rgb(226, 214, 255),
		cool = rgb(140, 140, 230),
		k = 0.5,
		saturation = -0.01,
		start = 0.8,
		density = 1.04,
	},
	-- the approved dockside sample keeps its own colours
	Sample = { k = 0, saturation = -0.02, start = 1, density = 1 },
}

local function mix(a: any, b: any, t: number): any
	if typeof(a) == "Color3" then
		return a:Lerp(b, t)
	end
	return a + (b - a) * t
end

function Film.at(clock: number): Key
	clock %= 24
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
	local t = math.clamp(into / span, 0, 1)
	t = t * t * (3 - 2 * t)
	local out: any = {}
	for name, value in lo :: any do
		out[name] = mix(value, (hi :: any)[name], t)
	end
	return out
end

local function lum(c: Color3): number
	return c.R * 0.3 + c.G * 0.59 + c.B * 0.11
end

local function toward(c: Color3, hue: Color3, k: number): Color3
	local f = lum(c) / math.max(lum(hue), 0.01)
	return c:Lerp(Color3.new(math.min(1, hue.R * f), math.min(1, hue.G * f), math.min(1, hue.B * f)), k)
end

Film.MAX_CONTRAST = 0.2
Film.MAX_LATITUDE = 60

local AIR_COLOR, AIR_DECAY, AIR_OFFSET = rgb(214, 217, 220), rgb(156, 178, 208), 0.15

local function scaled(c: Color3, k: number): Color3
	return Color3.new(math.min(1, c.R * k), math.min(1, c.G * k), math.min(1, c.B * k))
end

-- changes the look in place and adds AirStart. rain 0..1 takes the split and the extra contrast out again
function Film.apply(look: Look, clock: number, weights: Weights, rain: number)
	local grade = Film.at(clock)
	local warm, cool = grade.warm, grade.cool
	local saturation, start, density, lift = 0, 0, 0, 1
	local total = 0
	for name, w in weights do
		local zone = ZONES[name]
		if zone and w > 0 then
			total += w
			local t = w / total
			warm = warm:Lerp(if zone.warm then grade.warm:Lerp(zone.warm, zone.k) else grade.warm, t)
			cool = cool:Lerp(if zone.cool then grade.cool:Lerp(zone.cool, zone.k) else grade.cool, t)
			saturation = mix(saturation, zone.saturation, t)
			start = mix(start, zone.start, t)
			density = mix(density, zone.density, t)
			lift = mix(lift, zone.lift or 1, t)
		end
	end
	if total == 0 then
		start, density = 1, 1
	end
	local dry = 1 - rain

	look.ColorShift_Top = toward(look.ColorShift_Top, warm, grade.warmK * dry)
	look.OutdoorAmbient = toward(look.OutdoorAmbient, cool, grade.coolK * dry)
	local shade = (1 + (grade.shade - 1) * dry) * lift
	look.OutdoorAmbient = scaled(look.OutdoorAmbient, shade)
	look.Ambient = scaled(look.Ambient, shade)
	look.Brightness *= 1 + (grade.sun - 1) * dry
	if look.GeographicLatitude > 0 then
		look.GeographicLatitude =
			math.max(look.GeographicLatitude, math.min(Film.MAX_LATITUDE, look.GeographicLatitude + grade.low))
	end
	look.AirHaze += grade.haze * dry
	look.AirColor = look.AirColor:Lerp(AIR_COLOR, grade.air * dry)
	look.AirDecay = look.AirDecay:Lerp(AIR_DECAY, grade.air * dry)
	look.AirOffset = mix(look.AirOffset, AIR_OFFSET, grade.air * dry)
	look.ExposureCompensation += grade.exposure * (if grade.exposure > 0 then dry else 1)
	look.Contrast = math.min(look.Contrast + grade.contrast * dry, math.max(look.Contrast, Film.MAX_CONTRAST))
	look.Saturation += grade.saturation * dry + saturation
	look.BloomIntensity = math.max(0, look.BloomIntensity + grade.bloom)
	look.BloomSize = math.max(12, look.BloomSize + grade.bloomSize)
	look.BloomThreshold += grade.threshold
	look.AirDensity = math.clamp(look.AirDensity * density * grade.density, 0, 0.55)
	-- rain closes the view in, so the clear band shrinks with it
	look.AirStart = math.max(0, grade.start * start * (1 - 0.7 * rain))
end

return Film
