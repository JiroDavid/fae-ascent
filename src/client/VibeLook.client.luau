--!strict
-- golden hour beside the dockside sample, moonlit dusk over Moonmere
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local SAMPLE = Vector3.new(9000, 0, 250)
local MOONMERE = Vector3.new(2358, 0, 4418)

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

local saved: { { any } } = {}
local clouds = Instance.new("Clouds")
clouds.Cover = 0.56
clouds.Density = 0.42
clouds.Color = Color3.fromRGB(255, 214, 188)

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
	if not moon and (at - SAMPLE).Magnitude > 900 then
		clouds.Parent = nil
		return
	end
	if not workspace.Terrain:FindFirstChildOfClass("Clouds") then
		clouds.Parent = workspace.Terrain
	end
	set(Lighting, if moon then MOON_LIGHT else LIGHT)
	set(workspace.Terrain, if moon then MOON_WATER else WATER)
	for _, folder in { Lighting, workspace.Terrain } :: { Instance } do
		for _, child in folder:GetChildren() do
			local values = (if moon then MOON_EFFECTS else EFFECTS)[child.ClassName]
			if values then
				set(child, values)
			end
		end
	end
end)
