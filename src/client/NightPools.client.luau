--!strict
-- small soft pools of light after dark in Elderwood, where something already glows but casts nothing: lit windows,
-- glow caps and spirit blooms. A few lights of this client's own move to the nearest such sources, so the server
-- streams nothing for them and their number never grows with the town
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local NightPools = require(ReplicatedStorage.Shared.Rules.NightPools)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local ROOTS = { "ElderVibe", "ElderHarbour", "ElderwoodVillage", "ElderwoodDock", "ElderwoodDockRoute" }
local WINDOW = Color3.fromRGB(255, 178, 104)
-- lights, how far from the camera they are handed out, and the least distance between two pools
local MOST, FEW, REACH, SPACE = 36, 12, 120, 9

type Source = { at: Vector3, colour: Color3, range: number, bright: number, part: BasePart }
type Pool = { at: Attachment, light: PointLight, source: Source?, want: number }

local sources: { Source } = {}
local known: { [BasePart]: boolean } = {}
local lamps: { [PointLight]: Vector3 } = {}

local function flora(part: BasePart): boolean
	if part.Name == "Spirit" then
		return true
	end
	local model = part.Parent
	return model ~= nil and string.find(model.Name, "Glow") ~= nil and part.Material == Enum.Material.Neon
end

local function read(part: BasePart): Source?
	local size = part.Size
	if flora(part) then
		local c = part.Color
		return { at = part.Position + Vector3.new(0, 0.6, 0), colour = c, range = 8, bright = 0.55, part = part }
	elseif part.Name == "Paper" then
		-- just outside the pane: houses face their own -z
		return { at = part.CFrame * Vector3.new(0, -0.4, -1.3), colour = WINDOW, range = 10, bright = 0.6, part = part }
	elseif part.Name == "Glow" then
		-- a house's windows are one mesh, so its pool goes before its front, never inside the walls
		local at = if math.max(size.X, size.Y, size.Z) <= 6
			then part.Position
			else part.CFrame * Vector3.new(0, math.min(0, 3 - size.Y / 2), -size.Z / 2 - 1.2)
		return { at = at, colour = WINDOW, range = 11, bright = 0.6, part = part }
	end
	return nil
end

local function track(d: Instance)
	if d:IsA("PointLight") then
		local holder = d.Parent
		if holder and holder:IsA("Attachment") then
			lamps[d] = holder.WorldPosition
		elseif holder and holder:IsA("BasePart") then
			lamps[d] = holder.Position
		end
	elseif d:IsA("BasePart") and not known[d] and not CollectionService:HasTag(d, "NightLight") then
		local source = read(d)
		if source then
			known[d] = true
			table.insert(sources, source)
		end
	end
end

local function watch(root: Instance)
	root.DescendantAdded:Connect(track)
	root.DescendantRemoving:Connect(function(d)
		if d:IsA("PointLight") then
			lamps[d] = nil
		elseif d:IsA("BasePart") and known[d] then
			known[d] = nil
			for i, source in sources do
				if source.part == d then
					sources[i] = sources[#sources]
					table.remove(sources)
					break
				end
			end
		end
	end)
	for i, d in root:GetDescendants() do
		track(d)
		if i % 5000 == 0 then
			task.wait()
		end
	end
end

for _, name in ROOTS do
	task.spawn(function()
		local root = workspace:WaitForChild(name, 30)
		if root then
			watch(root)
		end
	end)
end

local pools: { Pool } = {}
for i = 1, MOST do
	local at = Instance.new("Attachment")
	at.Name = "NightPool"
	local light = Instance.new("PointLight")
	light.Shadows, light.Enabled, light.Brightness, light.Parent = false, false, 0, at
	-- its range and shadows are ours: LightShadows leaves it alone
	light:SetAttribute("Plain", true)
	at.Parent = workspace.Terrain
	pools[i] = { at = at, light = light, source = nil, want = 0 }
end

local function assign()
	local camera = workspace.CurrentCamera
	local night = (Lighting:GetAttribute("Night") or 0) :: number
	local chosen: { [Source]: boolean } = {}
	if camera and night > 0.5 then
		local lit = {}
		for _, at in lamps do
			table.insert(lit, at)
		end
		local most = if GraphicsMode.preset.glowReach then FEW else MOST
		for _, i in NightPools.pick(sources, lit, camera.CFrame.Position, most, REACH, SPACE) do
			chosen[sources[i]] = true
		end
	end
	-- a light stays with its source while that is still chosen; the others fade and are handed on once dark
	for _, pool in pools do
		local source = pool.source
		if source and chosen[source] then
			chosen[source] = nil
			pool.want = source.bright
		else
			pool.want = 0
		end
	end
	for source in chosen do
		for _, pool in pools do
			if pool.want == 0 and pool.light.Brightness < 0.02 then
				pool.source, pool.want = source, source.bright
				pool.at.WorldPosition = source.at
				pool.light.Color, pool.light.Range = source.colour, source.range
				break
			end
		end
	end
end

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	clock += dt
	if clock >= 0.5 then
		clock = 0
		assign()
	end
	for _, pool in pools do
		local now = pool.light.Brightness
		if now ~= pool.want then
			local step = dt * 1.2
			now = if now < pool.want then math.min(pool.want, now + step) else math.max(pool.want, now - step)
			pool.light.Brightness = now
			pool.light.Enabled = now > 0
		end
	end
end)
