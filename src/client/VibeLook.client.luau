--!strict
-- golden hour beside the dockside sample, moonlit dusk over Moonmere, ember dusk over the Forge;
-- Elderwood keeps the day and night cycle and only takes a forest tint on top of it
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local SAMPLE = Vector3.new(9000, 0, 250)
local MOONMERE = Vector3.new(2358, 0, 4418)
local FORGE = Vector3.new(2358, 0, -4418)
local ELDER = Vector3.new(-5500, 0, 0)

local LIGHT: { [string]: any } = {
	ClockTime = 16.6,
	GeographicLatitude = 55,
	Brightness = 3,
	ExposureCompensation = -0.08,
	Ambient = Color3.fromRGB(122, 130, 152),
	OutdoorAmbient = Color3.fromRGB(154, 166, 188),
	ColorShift_Top = Color3.fromRGB(170, 140, 96),
	EnvironmentDiffuseScale = 0.4,
	EnvironmentSpecularScale = 0.5,
}
local EFFECTS: { [string]: { [string]: any } } = {
	Atmosphere = { Density = 0.26, Offset = 0.1, Color = Color3.fromRGB(196, 200, 214), Decay = Color3.fromRGB(150, 160, 190), Glare = 0.2, Haze = 1 },
	BloomEffect = { Intensity = 0.3, Size = 16, Threshold = 1.5 },
	ColorCorrectionEffect = { Saturation = 0.02, Contrast = 0.1, Brightness = 0.01, TintColor = Color3.fromRGB(255, 248, 238) },
	SunRaysEffect = { Intensity = 0.09, Spread = 0.7 },
	DepthOfFieldEffect = { Enabled = false },
}
local WATER: { [string]: any } = {
	WaterColor = Color3.fromRGB(16, 138, 150),
	WaterTransparency = 0.7,
	WaterReflectance = 0.2,
	WaterWaveSize = 0.1,
	WaterWaveSpeed = 8,
}

local MOON_LIGHT = table.clone(LIGHT)
MOON_LIGHT.ClockTime = 17.3
MOON_LIGHT.Brightness = 2.4
MOON_LIGHT.ExposureCompensation = 0
MOON_LIGHT.Ambient = Color3.fromRGB(112, 108, 168)
MOON_LIGHT.OutdoorAmbient = Color3.fromRGB(136, 134, 200)
MOON_LIGHT.ColorShift_Top = Color3.fromRGB(150, 120, 190)

local MOON_EFFECTS = table.clone(EFFECTS)
MOON_EFFECTS.Atmosphere = { Density = 0.3, Offset = 0.1, Color = Color3.fromRGB(160, 152, 220), Decay = Color3.fromRGB(110, 96, 180), Glare = 0.3, Haze = 1.4 }
MOON_EFFECTS.SunRaysEffect = { Intensity = 0.03, Spread = 0.5 }
MOON_EFFECTS.ColorCorrectionEffect = { Saturation = 0.05, Contrast = 0.08, Brightness = 0, TintColor = Color3.fromRGB(236, 236, 255) }

local MOON_WATER = table.clone(WATER)
MOON_WATER.WaterColor = Color3.fromRGB(22, 74, 122)
MOON_WATER.WaterTransparency = 0.45

local FORGE_LIGHT = table.clone(LIGHT)
FORGE_LIGHT.ClockTime = 17.7
FORGE_LIGHT.GeographicLatitude = 40
FORGE_LIGHT.Brightness = 2.4
FORGE_LIGHT.ExposureCompensation = 0.05
FORGE_LIGHT.Ambient = Color3.fromRGB(128, 100, 96)
FORGE_LIGHT.OutdoorAmbient = Color3.fromRGB(168, 126, 114)
FORGE_LIGHT.ColorShift_Top = Color3.fromRGB(220, 120, 70)

local FORGE_EFFECTS = table.clone(EFFECTS)
FORGE_EFFECTS.Atmosphere = { Density = 0.26, Offset = 0.1, Color = Color3.fromRGB(172, 124, 108), Decay = Color3.fromRGB(98, 60, 62), Glare = 0.3, Haze = 1.1 }
FORGE_EFFECTS.BloomEffect = { Intensity = 0.55, Size = 22, Threshold = 1.2 }
FORGE_EFFECTS.SunRaysEffect = { Intensity = 0.07, Spread = 0.6 }
FORGE_EFFECTS.ColorCorrectionEffect = { Saturation = 0.08, Contrast = 0.12, Brightness = 0, TintColor = Color3.fromRGB(255, 236, 222) }

local FORGE_WATER = table.clone(WATER)
FORGE_WATER.WaterColor = Color3.fromRGB(28, 70, 78)
FORGE_WATER.WaterTransparency = 0.5

local ELDER_LIGHT = table.clone(LIGHT)
ELDER_LIGHT.GeographicLatitude = 38
ELDER_LIGHT.Ambient = Color3.fromRGB(118, 134, 104)
ELDER_LIGHT.OutdoorAmbient = Color3.fromRGB(150, 168, 126)

local ELDER_EFFECTS = table.clone(EFFECTS)
ELDER_EFFECTS.Atmosphere = { Density = 0.27, Offset = 0.1, Color = Color3.fromRGB(200, 214, 170), Decay = Color3.fromRGB(132, 160, 94), Glare = 0.25, Haze = 1.1 }
ELDER_EFFECTS.BloomEffect = { Intensity = 0.45, Size = 24, Threshold = 1.3 }
ELDER_EFFECTS.SunRaysEffect = { Intensity = 0.12, Spread = 0.8 }
ELDER_EFFECTS.ColorCorrectionEffect = { Saturation = 0.1, Contrast = 0.1, Brightness = 0.01, TintColor = Color3.fromRGB(255, 249, 226) }

local ELDER_WATER = table.clone(WATER)
ELDER_WATER.WaterColor = Color3.fromRGB(32, 122, 108)
ELDER_WATER.WaterTransparency = 0.62
ELDER_WATER.WaterReflectance = 0.25

local saved: { { any } } = {}
local clouds = Instance.new("Clouds")
clouds.Cover = 0.56
clouds.Density = 0.42
clouds.Color = Color3.fromRGB(255, 214, 188)
local CLOUD_COLOUR = clouds.Color
local ASH_CLOUDS = Color3.fromRGB(150, 112, 104)
local FOREST_CLOUDS = Color3.fromRGB(255, 236, 200)

-- moves a colour toward a forest hue at its own brightness, so night stays as dark as the day cycle made it
local function tint(c: Color3, hue: Color3, k: number): Color3
	local lum = c.R * 0.3 + c.G * 0.59 + c.B * 0.11
	local h = hue.R * 0.3 + hue.G * 0.59 + hue.B * 0.11
	local f = if h > 0 then lum / h else 0
	return c:Lerp(Color3.new(math.min(1, hue.R * f), math.min(1, hue.G * f), math.min(1, hue.B * f)), k)
end

local function set(target: any, values: { [string]: any })
	for key, value in values do
		if target[key] ~= value then
			table.insert(saved, { target, key, target[key] })
			target[key] = value
		end
	end
end

RunService:BindToRenderStep("VibeLook", Enum.RenderPriority.Camera.Value + 3, function()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	-- undo last frame first so the day cycle and other zones start from their own values
	for i = #saved, 1, -1 do
		local entry = saved[i]
		entry[1][entry[2]] = entry[3]
	end
	table.clear(saved)
	local at = camera.CFrame.Position
	local moon = ((at - MOONMERE) * Vector3.new(1, 0, 1)).Magnitude < 1800
	local forge = not moon and ((at - FORGE) * Vector3.new(1, 0, 1)).Magnitude < 2100
	local elder = not moon and not forge and ((at - ELDER) * Vector3.new(1, 0, 1)).Magnitude < 2300
	if not moon and not forge and not elder and (at - SAMPLE).Magnitude > 900 then
		clouds.Parent = nil
		return
	end
	if not workspace.Terrain:FindFirstChildOfClass("Clouds") then
		clouds.Parent = workspace.Terrain
	end
	if elder then
		set(clouds, { Color = tint(clouds.Color, FOREST_CLOUDS, 0.3) })
		set(Lighting, {
			GeographicLatitude = ELDER_LIGHT.GeographicLatitude,
			Ambient = tint(Lighting.Ambient, ELDER_LIGHT.Ambient, 0.45),
			OutdoorAmbient = tint(Lighting.OutdoorAmbient, ELDER_LIGHT.OutdoorAmbient, 0.4),
		})
		set(workspace.Terrain, ELDER_WATER)
		local air = Lighting:FindFirstChildOfClass("Atmosphere") or workspace.Terrain:FindFirstChildOfClass("Atmosphere")
		if air then
			set(air, { Color = tint(air.Color, ELDER_EFFECTS.Atmosphere.Color, 0.45), Decay = tint(air.Decay, ELDER_EFFECTS.Atmosphere.Decay, 0.45) })
		end
		local grade = Lighting:FindFirstChildOfClass("ColorCorrectionEffect")
		if grade then
			set(grade, { TintColor = grade.TintColor:Lerp(ELDER_EFFECTS.ColorCorrectionEffect.TintColor, 0.4), Saturation = grade.Saturation + 0.06 })
		end
		return
	end
	clouds.Color = if forge then ASH_CLOUDS else CLOUD_COLOUR
	set(Lighting, if moon then MOON_LIGHT elseif forge then FORGE_LIGHT elseif elder then ELDER_LIGHT else LIGHT)
	set(workspace.Terrain, if moon then MOON_WATER elseif forge then FORGE_WATER elseif elder then ELDER_WATER else WATER)
	for _, folder in { Lighting, workspace.Terrain } :: { Instance } do
		for _, child in folder:GetChildren() do
			local values = (if moon then MOON_EFFECTS elseif forge then FORGE_EFFECTS elseif elder then ELDER_EFFECTS else EFFECTS)[child.ClassName]
			if values then
				set(child, values)
			end
		end
	end
end)
