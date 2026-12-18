--!strict
-- point lights are built with shadows off (thousands of them), so a lamp inside a house lights the street
-- through the wall. Shadows are switched on only for the nearest few, which is where anyone can see a leak.
local RunService = game:GetService("RunService")

local NEAREST = 14
local REACH = 90
local CAP_BELOW = 30
local CAP_SCALE = 0.75

local lights: { [PointLight]: boolean } = {}
local shadowed: { [PointLight]: boolean } = {}

local function track(light: PointLight)
	if lights[light] then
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
		shadowed[d] = nil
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
	local close: { { any } } = {}
	for light in lights do
		local holder = light.Parent
		if holder and holder:IsA("BasePart") then
			local d = (holder.Position - here).Magnitude
			if d < REACH then
				table.insert(close, { d, light })
			end
		end
	end
	table.sort(close, function(a, b)
		return a[1] < b[1]
	end)
	local keep: { [PointLight]: boolean } = {}
	for i = 1, math.min(#close, NEAREST) do
		local light: PointLight = close[i][2]
		keep[light] = true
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
end)
