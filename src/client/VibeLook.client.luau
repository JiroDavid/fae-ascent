--!strict
-- golden hour for the dockside look sample, only while the camera is beside it
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local CENTRE = Vector3.new(9000, 0, 250)
local REACH = 900

local LIGHT: { [string]: any } = {
	ClockTime = 16.6,
	GeographicLatitude = 55,
	Brightness = 3,
	ExposureCompensation = 0.05,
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
	WaterColor = Color3.fromRGB(4, 112, 110),
	WaterTransparency = 0.05,
	WaterReflectance = 0,
	WaterWaveSize = 0.08,
	WaterWaveSpeed = 7,
}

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
	if (camera.CFrame.Position - CENTRE).Magnitude > REACH then
		clouds.Parent = nil
		return
	end
	if not workspace.Terrain:FindFirstChildOfClass("Clouds") then
		clouds.Parent = workspace.Terrain
	end
	set(Lighting, LIGHT)
	set(workspace.Terrain, WATER)
	for _, folder in { Lighting, workspace.Terrain } :: { Instance } do
		for _, child in folder:GetChildren() do
			local values = EFFECTS[child.ClassName]
			if values then
				set(child, values)
			end
		end
	end
end)
