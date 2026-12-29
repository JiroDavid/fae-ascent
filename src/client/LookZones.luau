--!strict
-- the world look: a base time-of-day palette for Aster, then a grade per homeland laid over it.
-- DayCycle blends the grades by distance, so walking between islands crossfades instead of popping.
local LookZones = {}

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

export type Key = { [string]: any }

-- clock hour -> full look. Keys must stay sorted by hour; 0 and 24 wrap.
LookZones.KEYS = {
	{
		at = 0,
		Brightness = 2.1, ExposureCompensation = -0.12, ShadowSoftness = 0.35,
		Ambient = rgb(92, 86, 118), OutdoorAmbient = rgb(118, 120, 172),
		ColorShift_Top = rgb(120, 140, 210), ColorShift_Bottom = rgb(0, 0, 0),
		EnvironmentDiffuseScale = 0.75, EnvironmentSpecularScale = 0.6,
		AirDensity = 0.33, AirOffset = 0.45, AirColor = rgb(124, 112, 172), AirDecay = rgb(120, 84, 160), AirGlare = 0, AirHaze = 2.2,
		CloudCover = 0.45, CloudDensity = 0.25, CloudColor = rgb(112, 124, 176),
		BloomIntensity = 0.65, BloomSize = 28, BloomThreshold = 1.05,
		Contrast = 0.14, Saturation = 0.05, Tint = rgb(222, 230, 255),
		RaysIntensity = 0, RaysSpread = 0.5,
	},
	{
		at = 4.6,
		Brightness = 2.1, ExposureCompensation = -0.12, ShadowSoftness = 0.35,
		Ambient = rgb(92, 86, 118), OutdoorAmbient = rgb(118, 120, 172),
		ColorShift_Top = rgb(120, 140, 210), ColorShift_Bottom = rgb(0, 0, 0),
		EnvironmentDiffuseScale = 0.75, EnvironmentSpecularScale = 0.6,
		AirDensity = 0.33, AirOffset = 0.45, AirColor = rgb(124, 112, 172), AirDecay = rgb(120, 84, 160), AirGlare = 0, AirHaze = 2.2,
		CloudCover = 0.45, CloudDensity = 0.25, CloudColor = rgb(112, 124, 176),
		BloomIntensity = 0.65, BloomSize = 28, BloomThreshold = 1.05,
		Contrast = 0.14, Saturation = 0.05, Tint = rgb(222, 230, 255),
		RaysIntensity = 0, RaysSpread = 0.5,
	},
	{
		-- dawn mirrors dusk: a blue hour first, then a clear warm gold, no pink haze over the distant land
		at = 5.6,
		Brightness = 2, ExposureCompensation = -0.1, ShadowSoftness = 0.3,
		Ambient = rgb(76, 76, 104), OutdoorAmbient = rgb(110, 114, 160),
		ColorShift_Top = rgb(220, 170, 180), ColorShift_Bottom = rgb(20, 16, 40),
		EnvironmentDiffuseScale = 0.65, EnvironmentSpecularScale = 0.6,
		AirDensity = 0.3, AirOffset = 0.48, AirColor = rgb(112, 140, 190), AirDecay = rgb(84, 108, 164), AirGlare = 0.1, AirHaze = 1.2,
		CloudCover = 0.5, CloudDensity = 0.28, CloudColor = rgb(176, 186, 222),
		BloomIntensity = 0.5, BloomSize = 24, BloomThreshold = 1.45,
		Contrast = 0.12, Saturation = 0.06, Tint = rgb(246, 238, 252),
		RaysIntensity = 0.06, RaysSpread = 0.7,
	},
	{
		at = 6.4,
		Brightness = 2.5, ExposureCompensation = 0, ShadowSoftness = 0.22,
		Ambient = rgb(104, 90, 88), OutdoorAmbient = rgb(152, 132, 130),
		ColorShift_Top = rgb(255, 172, 112), ColorShift_Bottom = rgb(44, 30, 44),
		EnvironmentDiffuseScale = 0.65, EnvironmentSpecularScale = 0.7,
		AirDensity = 0.28, AirOffset = 0.5, AirColor = rgb(214, 206, 198), AirDecay = rgb(196, 162, 140), AirGlare = 0.3, AirHaze = 1.3,
		CloudCover = 0.52, CloudDensity = 0.3, CloudColor = rgb(255, 222, 190),
		BloomIntensity = 0.42, BloomSize = 24, BloomThreshold = 1.6,
		Contrast = 0.12, Saturation = 0.12, Tint = rgb(255, 240, 226),
		RaysIntensity = 0.2, RaysSpread = 0.8,
	},
	{
		at = 7.8,
		Brightness = 2.6, ExposureCompensation = -0.06, ShadowSoftness = 0.18,
		Ambient = rgb(108, 108, 116), OutdoorAmbient = rgb(144, 150, 166),
		ColorShift_Top = rgb(255, 228, 192), ColorShift_Bottom = rgb(0, 0, 0),
		EnvironmentDiffuseScale = 0.72, EnvironmentSpecularScale = 0.75,
		AirDensity = 0.27, AirOffset = 0.5, AirColor = rgb(200, 212, 232), AirDecay = rgb(150, 172, 208), AirGlare = 0.3, AirHaze = 1.4,
		CloudCover = 0.62, CloudDensity = 0.34, CloudColor = rgb(255, 250, 244),
		BloomIntensity = 0.3, BloomSize = 22, BloomThreshold = 1.9,
		Contrast = 0.12, Saturation = 0.1, Tint = rgb(255, 250, 244),
		RaysIntensity = 0.12, RaysSpread = 0.7,
	},
	{
		at = 12.5,
		Brightness = 2.6, ExposureCompensation = -0.14, ShadowSoftness = 0.16,
		Ambient = rgb(110, 110, 118), OutdoorAmbient = rgb(146, 152, 168),
		ColorShift_Top = rgb(255, 244, 228), ColorShift_Bottom = rgb(0, 0, 0),
		EnvironmentDiffuseScale = 0.72, EnvironmentSpecularScale = 0.75,
		AirDensity = 0.26, AirOffset = 0.5, AirColor = rgb(198, 214, 238), AirDecay = rgb(140, 170, 212), AirGlare = 0.2, AirHaze = 1.2,
		CloudCover = 0.62, CloudDensity = 0.34, CloudColor = rgb(255, 255, 255),
		BloomIntensity = 0.25, BloomSize = 20, BloomThreshold = 2,
		Contrast = 0.12, Saturation = 0.07, Tint = rgb(255, 252, 248),
		RaysIntensity = 0.08, RaysSpread = 0.6,
	},
	{
		at = 15.8,
		Brightness = 2.7, ExposureCompensation = -0.1, ShadowSoftness = 0.17,
		Ambient = rgb(112, 106, 108), OutdoorAmbient = rgb(152, 148, 154),
		ColorShift_Top = rgb(255, 226, 186), ColorShift_Bottom = rgb(0, 0, 0),
		EnvironmentDiffuseScale = 0.72, EnvironmentSpecularScale = 0.75,
		AirDensity = 0.27, AirOffset = 0.5, AirColor = rgb(210, 210, 224), AirDecay = rgb(172, 160, 188), AirGlare = 0.35, AirHaze = 1.4,
		CloudCover = 0.62, CloudDensity = 0.34, CloudColor = rgb(255, 244, 228),
		BloomIntensity = 0.3, BloomSize = 22, BloomThreshold = 1.85,
		Contrast = 0.13, Saturation = 0.11, Tint = rgb(255, 248, 236),
		RaysIntensity = 0.12, RaysSpread = 0.7,
	},
	{
		-- late golden hour: warm but clear, held back on glare, haze and bloom so the low sun never washes the frame
		at = 17.3,
		Brightness = 2.55, ExposureCompensation = -0.06, ShadowSoftness = 0.2,
		Ambient = rgb(112, 100, 98), OutdoorAmbient = rgb(156, 142, 138),
		ColorShift_Top = rgb(255, 196, 136), ColorShift_Bottom = rgb(50, 40, 56),
		EnvironmentDiffuseScale = 0.68, EnvironmentSpecularScale = 0.75,
		AirDensity = 0.26, AirOffset = 0.5, AirColor = rgb(214, 204, 196), AirDecay = rgb(196, 160, 138), AirGlare = 0.22, AirHaze = 1.3,
		CloudCover = 0.55, CloudDensity = 0.32, CloudColor = rgb(255, 222, 190),
		BloomIntensity = 0.28, BloomSize = 22, BloomThreshold = 1.85,
		Contrast = 0.13, Saturation = 0.1, Tint = rgb(255, 244, 228),
		RaysIntensity = 0.08, RaysSpread = 0.7,
	},
	{
		-- blue hour: the sun held low on the horizon (LookBlend.sunClock), a deep blue sky and thin blue air, the last warm
		-- light only on the sun side
		at = 18,
		Brightness = 2.1, ExposureCompensation = -0.04, ShadowSoftness = 0.28,
		Ambient = rgb(86, 94, 124), OutdoorAmbient = rgb(112, 130, 178),
		ColorShift_Top = rgb(236, 184, 150), ColorShift_Bottom = rgb(28, 38, 80),
		EnvironmentDiffuseScale = 0.68, EnvironmentSpecularScale = 0.7,
		AirDensity = 0.24, AirOffset = 0.5, AirColor = rgb(88, 136, 190), AirDecay = rgb(64, 104, 164), AirGlare = 0, AirHaze = 0.5,
		CloudCover = 0.5, CloudDensity = 0.3, CloudColor = rgb(156, 176, 222),
		BloomIntensity = 0.36, BloomSize = 24, BloomThreshold = 1.55,
		Contrast = 0.14, Saturation = 0.1, Tint = rgb(234, 242, 255),
		RaysIntensity = 0.04, RaysSpread = 0.7,
	},
	{
		-- deep blue dusk sliding into the night look
		at = 19,
		Brightness = 1.95, ExposureCompensation = -0.1, ShadowSoftness = 0.32,
		Ambient = rgb(86, 88, 120), OutdoorAmbient = rgb(112, 122, 176),
		ColorShift_Top = rgb(136, 158, 220), ColorShift_Bottom = rgb(0, 0, 0),
		EnvironmentDiffuseScale = 0.72, EnvironmentSpecularScale = 0.62,
		AirDensity = 0.3, AirOffset = 0.47, AirColor = rgb(84, 104, 168), AirDecay = rgb(66, 86, 160), AirGlare = 0, AirHaze = 1.2,
		CloudCover = 0.48, CloudDensity = 0.27, CloudColor = rgb(124, 138, 192),
		BloomIntensity = 0.6, BloomSize = 28, BloomThreshold = 1.12,
		Contrast = 0.14, Saturation = 0.06, Tint = rgb(228, 234, 255),
		RaysIntensity = 0, RaysSpread = 0.5,
	},
	{
		at = 20.3,
		Brightness = 2.1, ExposureCompensation = -0.12, ShadowSoftness = 0.35,
		Ambient = rgb(92, 86, 118), OutdoorAmbient = rgb(118, 120, 172),
		ColorShift_Top = rgb(120, 140, 210), ColorShift_Bottom = rgb(0, 0, 0),
		EnvironmentDiffuseScale = 0.75, EnvironmentSpecularScale = 0.6,
		AirDensity = 0.33, AirOffset = 0.45, AirColor = rgb(124, 112, 172), AirDecay = rgb(120, 84, 160), AirGlare = 0, AirHaze = 2.2,
		CloudCover = 0.45, CloudDensity = 0.25, CloudColor = rgb(112, 124, 176),
		BloomIntensity = 0.65, BloomSize = 28, BloomThreshold = 1.05,
		Contrast = 0.14, Saturation = 0.05, Tint = rgb(222, 230, 255),
		RaysIntensity = 0, RaysSpread = 0.5,
	},
}

export type Pair = { any }
export type Zone = {
	name: string,
	centre: Vector3,
	near: number,
	far: number,
	clock: number?,
	latitude: number,
	stars: number,
	grade: { [string]: any },
	water: { [string]: any },
	spring: Color3,
	motes: Color3,
}

-- grade fields, each { day, night }:
--   colour fields (Air, Decay, Ambient, Outdoor, Top, Bottom, Cloud, Tint) take a hue and its strength in <Name>K;
--   the hue is laid on at the base colour's own brightness, so a grade never lightens night or darkens noon.
--   number fields: Density, Brightness and Fill (indoor and outdoor ambient) multiply, the rest add.
LookZones.ZONES = {
	{
		name = "Forge",
		centre = Vector3.new(2358, 0, -4418),
		near = 1900,
		far = 2500,
		latitude = 30,
		stars = 900,
		grade = {
			Air = { rgb(222, 196, 170), rgb(150, 84, 70) }, AirK = { 0.4, 0.95 },
			Decay = { rgb(214, 156, 116), rgb(200, 72, 34) }, DecayK = { 0.5, 0.95 },
			Ambient = { rgb(150, 104, 88), rgb(120, 86, 96) }, AmbientK = { 0.5, 0.45 },
			Outdoor = { rgb(190, 132, 106), rgb(122, 94, 118) }, OutdoorK = { 0.5, 0.45 },
			Top = { rgb(255, 172, 112), rgb(255, 120, 70) }, TopK = { 0.5, 0.45 },
			Cloud = { rgb(255, 232, 212), rgb(96, 52, 48) }, CloudK = { 0.35, 0.75 },
			Tint = { rgb(255, 232, 210), rgb(255, 228, 218) }, TintK = { 0.6, 0.45 },
			-- clear by day (no overcast): thin air and few clouds; the volcano keeps its air through Decay and the night grade
			Density = { 0.85, 1 }, Haze = { -0.25, -0.6 }, Glare = { -0.1, 0 }, Offset = { -0.06, -0.1 }, Diffuse = { 0.3, 0.15 },
			Saturation = { 0.03, 0.04 }, Contrast = { 0.03, 0.03 },
			-- night bloom is held back so lava, windows and lamps glow in place instead of hazing into each other
			Bloom = { 0.05, -0.25 }, BloomSize = { 0, -10 }, Threshold = { 0, 0.7 },
			-- the dark stone here drinks the light, at the level of the other islands streets and people went black
			Exposure = { 0, 0.6 }, Brightness = { 1, 1.4 },
			Rays = { -0.04, 0 }, Cover = { -0.14, 0.1 }, Fill = { 1.2, 1.75 },
		},
		water = { WaterColor = rgb(40, 72, 74), WaterTransparency = 0.35, WaterReflectance = 0.35, WaterWaveSize = 0.06, WaterWaveSpeed = 6 },
		spring = rgb(255, 204, 160),
		motes = rgb(255, 140, 60),
	},
	{
		name = "Elder",
		centre = Vector3.new(-5500, 0, 0),
		near = 2000,
		far = 2600,
		latitude = 36,
		stars = 3500,
		grade = {
			Air = { rgb(214, 222, 168), rgb(150, 100, 166) }, AirK = { 0.45, 0.75 },
			Decay = { rgb(172, 192, 110), rgb(150, 74, 140) }, DecayK = { 0.45, 0.75 },
			Ambient = { rgb(120, 138, 104), rgb(56, 84, 88) }, AmbientK = { 0.45, 0.5 },
			Outdoor = { rgb(160, 178, 128), rgb(72, 100, 116) }, OutdoorK = { 0.4, 0.45 },
			Top = { rgb(255, 222, 150), rgb(150, 200, 190) }, TopK = { 0.35, 0.3 },
			Cloud = { rgb(255, 238, 198), rgb(156, 112, 196) }, CloudK = { 0.3, 0.65 },
			Tint = { rgb(255, 248, 222), rgb(238, 228, 255) }, TintK = { 0.5, 0.4 },
			Density = { 1.05, 1 }, Haze = { 0, 0 }, Glare = { 0, 0 },
			Saturation = { 0.02, 0.04 }, Contrast = { 0, 0 },
			Bloom = { 0.03, -0.08 }, BloomSize = { 0, -6 }, Threshold = { 0, 0.3 },
			Exposure = { 0, 0.25 }, Brightness = { 1, 1.15 },
			Rays = { 0.08, 0 }, Cover = { 0, 0 }, Fill = { 1, 1.1 }, Diffuse = { 0.08, 0.05 },
		},
		water = { WaterColor = rgb(26, 128, 110), WaterTransparency = 0.68, WaterReflectance = 0.3, WaterWaveSize = 0.07, WaterWaveSpeed = 6 },
		spring = rgb(240, 234, 168),
		motes = rgb(214, 255, 130),
	},
	{
		name = "Moon",
		centre = Vector3.new(2358, 0, 4418),
		near = 1700,
		far = 2300,
		latitude = 50,
		stars = 6000,
		grade = {
			Air = { rgb(186, 196, 236), rgb(150, 112, 196) }, AirK = { 0.4, 0.75 },
			Decay = { rgb(152, 150, 214), rgb(120, 70, 170) }, DecayK = { 0.35, 0.75 },
			Ambient = { rgb(112, 114, 150), rgb(90, 74, 140) }, AmbientK = { 0.3, 0.6 },
			Outdoor = { rgb(152, 156, 200), rgb(140, 116, 200) }, OutdoorK = { 0.3, 0.55 },
			Top = { rgb(232, 232, 255), rgb(172, 160, 255) }, TopK = { 0.3, 0.5 },
			Cloud = { rgb(236, 232, 255), rgb(144, 122, 204) }, CloudK = { 0.4, 0.7 },
			Tint = { rgb(248, 246, 255), rgb(246, 222, 255) }, TintK = { 0.4, 0.7 },
			Density = { 1, 1 }, Haze = { 0, 0.2 }, Glare = { 0, 0 },
			Saturation = { 0.02, -0.03 }, Contrast = { 0, 0 },
			Bloom = { 0.03, -0.08 }, BloomSize = { 0, -6 }, Threshold = { 0, 0.3 },
			Exposure = { 0, 0.25 }, Brightness = { 0.95, 1.25 },
			Rays = { -0.03, 0 }, Cover = { 0, 0 }, Fill = { 1, 1.3 }, Diffuse = { 0, 0.15 },
		},
		-- a still, dark mirror so the moon, the lanterns and the far shore read in the lake
		water = { WaterColor = rgb(26, 44, 78), WaterTransparency = 0.22, WaterReflectance = 0.85, WaterWaveSize = 0.025, WaterWaveSpeed = 3 },
		spring = rgb(214, 200, 255),
		motes = rgb(170, 200, 255),
	},
	{
		-- the approved dockside showcase stays at its golden hour
		name = "Sample",
		centre = Vector3.new(9000, 0, 250),
		near = 800,
		far = 1000,
		clock = 16.9,
		latitude = 45,
		stars = 3000,
		grade = {},
		water = { WaterColor = rgb(16, 140, 150), WaterTransparency = 0.68, WaterReflectance = 0.25, WaterWaveSize = 0.1, WaterWaveSpeed = 8 },
		spring = rgb(255, 236, 220),
		motes = rgb(255, 220, 140),
	},
} :: { Zone }

LookZones.ASTER = {
	name = "Aster",
	centre = Vector3.zero,
	near = 0,
	far = 0,
	latitude = 38,
	stars = 3000,
	-- from the city palette. Day: a strong golden sun with real shadows, a warm cream fill instead of the blue sky bounce,
	-- a clear golden haze toward the sea and richer colour on the limestone and roofs. Night: clear deep navy air (no
	-- purple fog), a cool blue moon fill bright enough that no wall or paving goes black, and a soft bloom. Twilight lifts the half
	-- hour after sunset, when the sun is under the horizon and the base cycle goes muddy brown
	grade = {
		Air = { rgb(240, 212, 172), rgb(46, 78, 132) }, AirK = { 0.55, 0.55 },
		Decay = { rgb(228, 192, 146), rgb(40, 64, 120) }, DecayK = { 0.5, 0.45 },
		Cloud = { rgb(255, 238, 214), rgb(58, 80, 132) }, CloudK = { 0.45, 0.5 },
		Ambient = { rgb(200, 150, 92), rgb(168, 180, 224) }, AmbientK = { 0.4, 0.6 },
		Outdoor = { rgb(255, 230, 196), rgb(168, 178, 214) }, OutdoorK = { 0.38, 0.4 },
		Top = { rgb(255, 212, 156), rgb(206, 220, 255) }, TopK = { 0.35, 0.25 },
		Bottom = { rgb(46, 34, 24), rgb(30, 38, 58) }, BottomK = { 1, 1 },
		Tint = { rgb(255, 242, 220), rgb(246, 240, 232) }, TintK = { 0.35, 0.35 },
		Fill = { 0.86, 1.26 }, Brightness = { 1.12, 1.34 }, Exposure = { 0.02, 0.42 },
		Contrast = { 0.08, 0.07 }, Saturation = { 0.06, 0.06 },
		Bloom = { 0.06, -0.18 }, BloomSize = { 0, -6 }, Threshold = { -0.12, 0.12 },
		Density = { 1, 1 }, Haze = { -0.35, -0.7 }, Glare = { 0.1, 0 }, Offset = { 0, 0.05 },
		Rays = { 0.07, 0 }, Spread = { 0.05, 0 }, Cover = { -0.1, -0.05 },
		Diffuse = { -0.16, -0.1 }, Specular = { 0.1, 0.1 }, Shadow = { -0.04, -0.05 },
		Twilight = { Exposure = 0.34, Fill = 1.38, Saturation = 0.04 },
	},
	water = { WaterColor = rgb(22, 146, 160), WaterTransparency = 0.62, WaterReflectance = 0.42, WaterWaveSize = 0.08, WaterWaveSpeed = 7 },
	spring = rgb(255, 236, 226),
	motes = rgb(255, 226, 150),
} :: Zone

return LookZones
