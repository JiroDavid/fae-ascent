--!strict
-- point lights are built with shadows off (thousands of them), so an unshadowed lamp lights the far side of any wall.
-- Shadows go on only for the nearest few outdoor lights. Room lamps (tagged Inside by LightPass) are worse: they would
-- light the street through closed walls, so a room lamp is only switched on when it is among the nearest few and then
-- always casts shadows; from further off the room reads through its glowing windows alone.
local RunService = game:GetService("RunService")

local NEAREST = 12
local REACH = 90
local ROOMS = 8
local ROOM_REACH = 80
local CAP_BELOW = 30
local CAP_SCALE = 0.75

local lights: { [PointLight]: boolean } = {}
local rooms: { [PointLight]: boolean } = {}
local shadowed: { [PointLight]: boolean } = {}
local lit: { [PointLight]: boolean } = {}
-- each room lamp's building box, found on first use
local homes: { [PointLight]: { any } | false } = {}

local function track(light: PointLight)
	if lights[light] or rooms[light] then
		return
	end
	if light:GetAttribute("Inside") then
		rooms[light] = true
		light.Enabled = false
		light.Shadows = false
		-- only the nearest few rooms are ever lit and they cast shadows, so they can be bright enough to fill the room
		if not light:GetAttribute("Boosted") then
			light:SetAttribute("Boosted", true)
			light.Brightness *= 1.7
			light.Range = math.max(light.Range, 17)
		end
		return
	end
	lights[light] = true
	if light.Range <= CAP_BELOW and not light:GetAttribute("Capped") then
		light:SetAttribute("Capped", true)
		light.Range *= CAP_SCALE
	end
end

workspace.DescendantAdded:Connect(function(d)
	if d:IsA("PointLight") then
		track(d)
	end
end)
workspace.DescendantRemoving:Connect(function(d)
	if d:IsA("PointLight") then
		lights[d] = nil
		rooms[d] = nil
		homes[d] = nil
		shadowed[d] = nil
		lit[d] = nil
	end
end)

task.spawn(function()
	local seen = 0
	for _, d in workspace:GetDescendants() do
		if d:IsA("PointLight") then
			track(d)
		end
		seen += 1
		if seen % 4000 == 0 then
			task.wait()
		end
	end
end)

local function where(light: PointLight): Vector3?
	local holder = light.Parent
	if holder and holder:IsA("BasePart") then
		return holder.Position
	elseif holder and holder:IsA("Attachment") then
		return holder.WorldPosition
	end
	return nil
end

-- the room's own building: shadowed lamps in some kit houses are shut in by the merged wall meshes and leave the room
-- black, so while the camera stands inside that building its lamps drop shadows (the leak only shows from outside)
local function home(light: PointLight): { any } | false
	local known = homes[light]
	if known ~= nil then
		return known
	end
	local m = light:FindFirstAncestorWhichIsA("Model")
	while m and m:GetAttribute("Door") == nil do
		m = m:FindFirstAncestorWhichIsA("Model")
	end
	local box: { any } | false = false
	if m then
		local cf, size = m:GetBoundingBox()
		box = { cf, size }
	end
	homes[light] = box
	return box
end

local function within(box: { any } | false, p: Vector3): boolean
	if not box then
		return false
	end
	local q = (box[1] :: CFrame):PointToObjectSpace(p)
	local half = (box[2] :: Vector3) / 2
	return math.abs(q.X) < half.X and math.abs(q.Y) < half.Y and math.abs(q.Z) < half.Z
end

local function nearest(set: { [PointLight]: boolean }, here: Vector3, reach: number, count: number): { [PointLight]: boolean }
	local close: { { any } } = {}
	for light in set do
		local p = where(light)
		if p then
			local d = (p - here).Magnitude
			if d < reach then
				table.insert(close, { d, light })
			end
		end
	end
	table.sort(close, function(a, b)
		return a[1] < b[1]
	end)
	local keep: { [PointLight]: boolean } = {}
	for i = 1, math.min(#close, count) do
		keep[close[i][2]] = true
	end
	return keep
end

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	clock += dt
	if clock < 0.4 then
		return
	end
	clock = 0
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local here = camera.CFrame.Position
	local keep = nearest(lights, here, REACH, NEAREST)
	for light in keep do
		if not light.Shadows then
			light.Shadows = true
		end
	end
	for light in shadowed do
		if not keep[light] then
			light.Shadows = false
		end
	end
	shadowed = keep
	local on = nearest(rooms, here, ROOM_REACH, ROOMS)
	for light in on do
		light.Shadows = not within(home(light), here)
		light.Enabled = true
	end
	for light in lit do
		if not on[light] then
			light.Enabled = false
			light.Shadows = false
		end
	end
	lit = on
end)
