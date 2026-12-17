--!strict
-- Elderwood turns golden-green and Moonmere turns glowing blue-violet when the camera is near
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

type Zone = {
	centre: Vector3,
	near: number,
	far: number,
	air: Color3,
	decay: Color3,
	ambient: Color3,
	tint: Color3,
	haze: number,
	bloom: number,
	saturation: number,
}

local ZONES: { Zone } = {
	{
		centre = Vector3.new(-4690, 0, 0),
		near = 900,
		far = 1900,
		air = Color3.fromRGB(150, 188, 120),
		decay = Color3.fromRGB(200, 220, 90),
		ambient = Color3.fromRGB(120, 160, 100),
		tint = Color3.fromRGB(235, 255, 210),
		haze = 0.5,
		bloom = 0.25,
		saturation = 0.1,
	},
	{
		centre = Vector3.new(2060, 0, 3900),
		near = 900,
		far = 1900,
		air = Color3.fromRGB(96, 116, 200),
		decay = Color3.fromRGB(60, 200, 230),
		ambient = Color3.fromRGB(90, 110, 190),
		tint = Color3.fromRGB(214, 226, 255),
		haze = 0.45,
		bloom = 0.6,
		saturation = 0.08,
	},
}

local function find(class: string): any
	return Lighting:FindFirstChildOfClass(class) or workspace.Terrain:FindFirstChildOfClass(class)
end

RunService:BindToRenderStep("HomelandLook", Enum.RenderPriority.Camera.Value + 2, function()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local p = camera.CFrame.Position
	for _, zone in ZONES do
		local flat = Vector3.new(p.X - zone.centre.X, 0, p.Z - zone.centre.Z).Magnitude
		local t = math.clamp((zone.far - flat) / (zone.far - zone.near), 0, 1)
		local w = t * t * (3 - 2 * t)
		if w > 0 then
			local air = find("Atmosphere")
			if air then
				air.Haze *= 1 - zone.haze * w
				air.Color = air.Color:Lerp(zone.air, 0.5 * w)
				air.Decay = air.Decay:Lerp(zone.decay, 0.5 * w)
			end
			Lighting.Ambient = Lighting.Ambient:Lerp(zone.ambient, 0.3 * w)
			Lighting.OutdoorAmbient = Lighting.OutdoorAmbient:Lerp(zone.ambient, 0.3 * w)
			local bloom = find("BloomEffect")
			if bloom then
				bloom.Intensity += zone.bloom * w
			end
			local grade = find("ColorCorrectionEffect")
			if grade then
				grade.TintColor = grade.TintColor:Lerp(zone.tint, 0.5 * w)
				grade.Saturation += zone.saturation * w
			end
		end
	end
end)
