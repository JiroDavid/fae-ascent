--!strict
-- a small warm light for lit lamps, window panes, braziers and crystals that have none (Rules/Practical). The pooled
-- lights are ordinary PointLights in the workspace, so LightShadows gives the nearest ones their shadows like any
-- outdoor lamp
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Rules = ReplicatedStorage:WaitForChild("Shared").Rules
local Practical = require(Rules.Practical)
local Polish = require(Rules.Polish)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local CELL = 48

type Pooled = { at: Attachment, light: PointLight, part: BasePart?, rule: Practical.Rule?, share: number }

local fixtures: { [string]: { [BasePart]: string } } = {}
local others: { [string]: { [Light]: Vector3 } } = {}
local homes: { [Instance]: string } = {}
local pool: { Pooled } = {}
local mine: { [Instance]: boolean } = {}

local function cellOf(p: Vector3): string
	return `{p.X // CELL},{p.Z // CELL}`
end

local function track(d: Instance)
	if homes[d] or mine[d] then
		return
	end
	if d:IsA("Light") then
		local holder = d.Parent
		local p = if holder and holder:IsA("Attachment")
			then holder.WorldPosition
			elseif holder and holder:IsA("BasePart") then holder.Position
			else nil
		if p then
			local key = cellOf(p)
			others[key] = others[key] or {}
			others[key][d] = p
			homes[d] = key
		end
	elseif d:IsA("BasePart") and d.Anchored then
		local kind = Practical.kind(d.Name, d.Size)
		if kind then
			local key = cellOf(d.Position)
			fixtures[key] = fixtures[key] or {}
			fixtures[key][d] = kind
			homes[d] = key
		end
	end
end

local function forget(d: Instance)
	local key = homes[d]
	if not key then
		return
	end
	homes[d] = nil
	if d:IsA("Light") then
		others[key][d] = nil
	else
		fixtures[key][d :: BasePart] = nil
	end
end

local function near(p: Vector3, reach: number): { string }
	local out = {}
	for ix = (p.X - reach) // CELL, (p.X + reach) // CELL do
		for iz = (p.Z - reach) // CELL, (p.Z + reach) // CELL do
			table.insert(out, `{ix},{iz}`)
		end
	end
	return out
end

local function taken(p: Vector3, apart: number): boolean
	for _, key in near(p, apart) do
		for _, at in others[key] or {} do
			if (at - p).Magnitude < apart then
				return true
			end
		end
	end
	return false
end

local open = RaycastParams.new()
open.FilterType = Enum.RaycastFilterType.Exclude

-- just off the pane, on whichever side of its thin axis has more room, so the light falls into the street
local function off(part: BasePart): Vector3
	local size, cf = part.Size, part.CFrame
	local axis, thin = cf.RightVector, size.X
	if size.Y < thin then
		axis, thin = cf.UpVector, size.Y
	end
	if size.Z < thin then
		axis, thin = cf.LookVector, size.Z
	end
	open.FilterDescendantsInstances = { part }
	local function room(dir: Vector3): number
		local hit = workspace:Raycast(part.Position, dir * 12, open)
		return if hit then hit.Distance else 12
	end
	local dir = if room(axis) >= room(-axis) then axis else -axis
	return part.Position + dir * (thin / 2 + 0.8)
end

local function pooled(): Pooled
	local at = Instance.new("Attachment")
	at.Name = "Practical"
	local light = Instance.new("PointLight")
	light.Brightness, light.Shadows, light.Enabled = 0, false, false
	light:SetAttribute("Capped", true)
	mine[light] = true
	light.Parent = at
	at.Parent = workspace.Terrain
	local made: Pooled = { at = at, light = light, part = nil, rule = nil, share = 0 }
	table.insert(pool, made)
	return made
end

local want: { [BasePart]: string } = {}

local function choose()
	table.clear(want)
	local camera = workspace.CurrentCamera
	local night = math.max(
		(Lighting:GetAttribute("Night") or 0) :: number,
		((Lighting:GetAttribute("Rain") or 0) :: number) * 0.45
	)
	local count = Practical.COUNT[GraphicsMode.level] or 0
	if not camera or night < 0.45 or count == 0 or not Polish.on(workspace:GetAttribute(Polish.ATTRIBUTE)) then
		return
	end
	local here = camera.CFrame.Position
	local found: { Practical.Fixture } = {}
	local parts: { [Practical.Fixture]: BasePart } = {}
	for _, key in near(here, Practical.REACH) do
		for part, kind in fixtures[key] or {} do
			-- by day, or before its switch-on point, a window is dark glass
			if part.Material == Enum.Material.Neon and part.Transparency < 0.5 then
				local f = { at = part.Position, kind = kind }
				table.insert(found, f)
				parts[f] = part
			end
		end
	end
	for _, f in Practical.pick(found, here, taken, count) do
		want[parts[f]] = f.kind
	end
end

local function assign()
	local held: { [BasePart]: boolean } = {}
	for _, p in pool do
		if p.part then
			held[p.part] = true
		end
	end
	for part, kind in want do
		if held[part] then
			continue
		end
		local use: Pooled? = nil
		for _, p in pool do
			if p.share <= 0 and (not p.part or not want[p.part]) then
				use = p
				break
			end
		end
		if not use and #pool < (Practical.COUNT[GraphicsMode.level] or 0) then
			use = pooled()
		end
		if use then
			local rule = Practical.RULES[kind]
			use.part, use.rule = part, rule
			use.at.WorldPosition = off(part)
			use.light.Range = rule.range
			use.light.Color = rule.colour or part.Color:Lerp(Color3.new(1, 1, 1), 0.2)
		end
	end
end

workspace.DescendantAdded:Connect(track)
workspace.DescendantRemoving:Connect(forget)
task.spawn(function()
	local seen = 0
	for _, d in workspace:GetDescendants() do
		if d.Parent then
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
	if clock >= 0.4 then
		clock = 0
		choose()
		assign()
	end
	local t = os.clock()
	for i, p in pool do
		local rule, part = p.rule, p.part
		if not rule then
			continue
		end
		local on = part ~= nil and want[part] ~= nil
		local share = math.clamp(p.share + (if on then dt else -dt) * 2.5, 0, 1)
		if share == p.share and (share == 0 or rule.flicker == 0) then
			continue
		end
		p.share = share
		local flicker = 1 + rule.flicker * math.noise(t * 6, i * 7.3)
		p.light.Brightness = rule.bright * share * flicker
		p.light.Enabled = share > 0
		if share == 0 then
			p.part, p.rule = nil, nil
		end
	end
end)
