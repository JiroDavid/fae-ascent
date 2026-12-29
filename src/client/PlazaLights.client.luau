--!strict
-- the lamps of Aster's great plaza at night. The rest of the city shares AsterLife's small pool of lights that follows
-- the camera; the plaza is one open room seen all at once, so its lights are fixed: many, dim and wide, which gives soft
-- pools without a hot spot under each lamp. Brightest is the fountain, then gates and arcade, then the street lamps.
-- None of them casts a shadow. AsterLife leaves the ground inside REACH of the middle to this script.
local Lighting = game:GetService("Lighting")

local MIDDLE = Vector3.new(300, 173.5, -25)
-- the lights burn while the camera is this close to the middle
local SEEN = 420
local WARM = Color3.fromRGB(255, 200, 146)
local AMBER = Color3.fromRGB(255, 184, 118)
local COLD = Color3.fromRGB(112, 206, 214)
local WATER = Color3.fromRGB(178, 216, 255)

local folder = Instance.new("Folder")
folder.Name = "PlazaLights"
folder.Parent = workspace

type Lamp = { light: Light, bright: number, spare: boolean }
local lamps: { Lamp } = {}

-- spare ones stay off on weak devices
local function add(at: Vector3, range: number, bright: number, colour: Color3, spare: boolean?, aim: Vector3?)
	local p = Instance.new("Part")
	p.Name = "PlazaLamp"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.one * 0.2
	p.CFrame = if aim then CFrame.lookAt(at, aim) else CFrame.new(at)
	local light: Light
	if aim then
		local spot = Instance.new("SpotLight")
		spot.Face, spot.Angle, spot.Range = Enum.NormalId.Front, 64, range
		light = spot
	else
		local point = Instance.new("PointLight")
		point.Range = range
		light = point
	end
	light.Color, light.Brightness, light.Shadows, light.Enabled = colour, 0, false, false
	-- LightShadows would cut the range and switch shadows on
	light:SetAttribute("Plain", true)
	light.Parent = p
	p.Parent = folder
	table.insert(lamps, { light = light, bright = bright, spare = spare == true })
end

local function around(count: number, radius: number, height: number, turn: number): { Vector3 }
	local out = {}
	for i = 0, count - 1 do
		local t = turn + math.pi * 2 * i / count
		table.insert(out, MIDDLE + Vector3.new(math.cos(t) * radius, height, math.sin(t) * radius))
	end
	return out
end

-- the fountain: cool light in the basin, one on the bowls and one on the star
for _, at in around(8, 23, 7, 0) do
	add(at, 28, 1.05, WATER)
end
add(MIDDLE + Vector3.new(0, 26, 0), 34, 1.1, WATER)
add(MIDDLE + Vector3.new(0, 50, 7), 26, 1.6, WARM)
add(MIDDLE + Vector3.new(0, 50, -7), 26, 1.6, WARM)
-- the lamp posts that are part of the floor mesh
for _, at in around(4, 25.8, 7.6, math.pi / 8) do
	add(at, 26, 0.6, WARM)
end
for _, at in around(8, 63.75, 8.3, math.pi / 8) do
	add(at, 34, 0.7, WARM)
end
-- the banner lamps in rows along the four ways (AsterUnity.PlazaLamps), and the gate towers at their ends
for side = 0, 3 do
	local way = CFrame.Angles(0, side * math.pi / 2, 0)
	for _, along in { 82, 112, 136 } do
		for _, out in { -1, 1 } do
			-- the Welcome Arch stands there
			if not (side == 1 and along == 136) then
				add(MIDDLE + way * Vector3.new(out * 11.5, 11, -along), 32, 0.6, WARM, along == 112)
			end
		end
	end
	for _, out in { -1, 1 } do
		local foot = MIDDLE + way * Vector3.new(out * 17, 1, -146)
		add(foot, 52, 2.2, AMBER, false, MIDDLE + way * Vector3.new(out * 21, 44, -161))
	end
end
-- under the arches, so that they glow from inside
for i, at in around(20, 148, 9, math.pi / 20) do
	add(at, 30, 0.95, AMBER, i % 2 == 0)
end

-- the tower gate in the city wall below the north steps: cold light up the tower, one lamp on each side of the way
local GATE = Vector3.new(311, 143.2, -327)
add(GATE + Vector3.new(-13, 1, 13), 48, 1.9, COLD, false, GATE + Vector3.new(-3, 26, -4))
add(GATE + Vector3.new(13, 1, 13), 48, 1.9, COLD, false, GATE + Vector3.new(3, 26, -4))
add(GATE + Vector3.new(0, 7, 8), 20, 0.7, COLD)
for _, out in { -1, 1 } do
	add(GATE + Vector3.new(out * 10, 11, 28), 30, 0.7, WARM)
end

local function weak(): boolean
	local ok, level = pcall(function()
		return UserSettings().GameSettings.SavedQualityLevel.Value
	end)
	return ok and level > 0 and level < 4
end

local level = 0
while true do
	task.wait(0.4)
	local camera = workspace.CurrentCamera
	local night = (Lighting:GetAttribute("Night") or 0) :: number
	local rain = (Lighting:GetAttribute("Rain") or 0) :: number
	local near = camera ~= nil and (camera.CFrame.Position - MIDDLE).Magnitude < SEEN
	-- the same dusk switch as the lamps of the city
	local want = if near then math.clamp((math.max(night, rain * 0.45) - 0.3) / 0.35, 0, 1) else 0
	if math.abs(want - level) < 0.005 and want == level then
		continue
	end
	level = if math.abs(want - level) < 0.02 then want else level + (want - level) * 0.5
	local save = weak()
	for _, lamp in lamps do
		local on = level > 0.02 and not (save and lamp.spare)
		lamp.light.Enabled = on
		lamp.light.Brightness = if on then lamp.bright * level else 0
	end
end
