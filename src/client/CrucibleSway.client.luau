--!strict
-- the Forge's great crucible (ForgeCrucible): the ladle swings gently on its chains and rocks on its trunnions while
-- the pour is re-laid from the moving lip each frame, bright slugs run down it, drops fall and splash rings spread.
-- Only while the camera is within REACH; past that it holds still.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local REACH = 900
local SWING = math.rad(0.45)
local ROCK = math.rad(1.1)
local G = 120

local function attr(rig: Instance, name: string): Vector3
	local v = rig:GetAttribute(name)
	return if typeof(v) == "Vector3" then v else Vector3.zero
end

local function curve(lip: Vector3, impact: Vector3, s: number): Vector3
	local flat = impact - lip
	return Vector3.new(lip.X + flat.X * s, lip.Y + (impact.Y - lip.Y) * s * s, lip.Z + flat.Z * s)
end

local function run(rig: Model)
	local hang = rig:WaitForChild("Hang", 30) :: Model?
	local stream = rig:WaitForChild("Stream", 30) :: Model?
	local splash = rig:WaitForChild("Splash", 30) :: Model?
	if not hang or not stream or not splash then
		return
	end
	local body = hang:WaitForChild("Body", 30) :: Model?
	if not body then
		return
	end
	task.wait(2)
	local pivot, trunnion, axis, lipDir, impact =
		attr(rig, "Pivot"), attr(rig, "Trunnion"), attr(rig, "Axis"), attr(rig, "LipDir"), attr(rig, "Impact")
	local swingParts: { BasePart } = {}
	local swingBase: { CFrame } = {}
	local bodyParts: { BasePart } = {}
	local bodyBase: { CFrame } = {}
	local levelParts: { BasePart } = {}
	local levelBase: { CFrame } = {}
	for _, d in hang:GetDescendants() do
		if d:IsA("BasePart") then
			if d:IsDescendantOf(body) then
				table.insert(bodyParts, d)
				table.insert(bodyBase, d.CFrame)
			elseif string.sub(d.Name, 1, 6) == "Molten" then
				table.insert(levelParts, d)
				table.insert(levelBase, d.CFrame)
			else
				table.insert(swingParts, d)
				table.insert(swingBase, d.CFrame)
			end
		end
	end
	local lipAttach = body:FindFirstChild("Lip", true) :: Attachment?
	if not lipAttach then
		return
	end
	local lipBase = lipAttach.WorldPosition
	local cores: { [number]: BasePart } = {}
	local sheaths: { [number]: BasePart } = {}
	local pulses: { BasePart } = {}
	local drops: { BasePart } = {}
	local segments = 0
	for _, d in stream:GetChildren() do
		if d:IsA("BasePart") then
			local seg = d:GetAttribute("Seg")
			if typeof(seg) == "number" then
				if d.Name == "Pour" then
					cores[seg] = d
				else
					sheaths[seg] = d
				end
				segments = math.max(segments, seg)
			elseif d.Name == "PourPulse" then
				table.insert(pulses, d)
			elseif d.Name == "PourDrop" then
				table.insert(drops, d)
			end
		end
	end
	local widths: { [number]: Vector2 } = {}
	for k = 1, segments do
		if cores[k] and sheaths[k] then
			widths[k] = Vector2.new(cores[k].Size.Y, sheaths[k].Size.Y)
		end
	end
	local rings: { BasePart } = {}
	for _, d in splash:GetChildren() do
		if d:IsA("BasePart") and d.Name == "SplashRing" then
			table.insert(rings, d)
		end
	end
	local dropAge = { 0, 0.33, 0.66 }
	local crusts: { Texture } = {}
	for _, core in cores do
		for _, t in core:GetChildren() do
			if t:IsA("Texture") then
				table.insert(crusts, t)
			end
		end
	end

	local moveParts: { BasePart } = {}
	local moveCfs: { CFrame } = {}
	local clock = 0
	RunService.PreRender:Connect(function(dt)
		local camera = workspace.CurrentCamera
		if not camera or (camera.CFrame.Position - pivot).Magnitude > REACH then
			return
		end
		clock += dt
		local swingA = math.sin(clock * 2 * math.pi / 9) * SWING
		local swingB = math.sin(clock * 2 * math.pi / 13 + 1.3) * SWING * 0.6
		local swing = CFrame.new(pivot)
			* CFrame.fromAxisAngle(axis, swingA)
			* CFrame.fromAxisAngle(lipDir, swingB)
			* CFrame.new(-pivot)
		local q = swing * trunnion
		local rock = CFrame.new(q)
			* CFrame.fromAxisAngle(axis, math.sin(clock * 2 * math.pi / 7) * ROCK)
			* CFrame.new(-q)
		local tilt = rock * swing
		table.clear(moveParts)
		table.clear(moveCfs)
		for i, p in swingParts do
			table.insert(moveParts, p)
			table.insert(moveCfs, swing * swingBase[i])
		end
		for i, p in bodyParts do
			table.insert(moveParts, p)
			table.insert(moveCfs, tilt * bodyBase[i])
		end
		for i, p in levelParts do
			local base = levelBase[i]
			table.insert(moveParts, p)
			table.insert(moveCfs, CFrame.new(tilt * base.Position) * base.Rotation)
		end
		local lip = tilt * lipBase
		local flow = 1 + 0.06 * math.sin(clock * 5.3)
		for k = 1, segments do
			local core, sheath, w = cores[k], sheaths[k], widths[k]
			if core and sheath and w then
				local s0 = ((k - 1) / segments) ^ 1.5
				local s1 = (k / segments) ^ 1.5
				local a = curve(lip, impact, s0)
				local b = curve(lip, impact, s1)
				local wob = axis * math.sin(clock * 3.1 + k * 0.9) * 0.45 * s1
					+ lipDir * math.cos(clock * 2.3 + k * 1.3) * 0.35 * s1
				a += wob
				b += axis * math.sin(clock * 3.1 + (k + 1) * 0.9) * 0.45 * s1 + lipDir * math.cos(
					clock * 2.3 + (k + 1) * 1.3
				) * 0.35 * s1
				local dir = (b - a).Unit
				local len = (b - a).Magnitude + 1.2
				local cf = CFrame.lookAt((a + b + dir * 1.2) / 2, b + dir * 1.2) * CFrame.Angles(0, math.pi / 2, 0)
				local bulge = flow + 0.08 * math.sin(clock * 7 - k * 1.7)
				core.Size = Vector3.new(len, w.X * bulge, w.X * bulge)
				sheath.Size = Vector3.new(len - 1.2, w.Y * bulge, w.Y * bulge)
				table.insert(moveParts, core)
				table.insert(moveCfs, cf)
				table.insert(moveParts, sheath)
				table.insert(moveCfs, CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0))
			end
		end
		for i, p in pulses do
			local u = ((clock * 0.55 + i / #pulses) % 1)
			table.insert(moveParts, p)
			table.insert(moveCfs, CFrame.new(curve(lip, impact, u)))
		end
		for i, p in drops do
			dropAge[i] += dt
			local t = dropAge[i]
			local fall = 0.5 * G * t * t
			if lip.Y - fall < impact.Y then
				dropAge[i] = 0
				t, fall = 0, 0
			end
			local side = axis * (((i * 7) % 5) - 2) * 1.6
			table.insert(moveParts, p)
			table.insert(moveCfs, CFrame.new(lip + side + lipDir * (2 + t * 6) - Vector3.yAxis * (fall + 1.5)))
		end
		workspace:BulkMoveTo(moveParts, moveCfs, Enum.BulkMoveMode.FireCFrameChanged)
		-- a rising U offset carries the texture up the stream (checked in Play), so the crust runs on falling U
		local slide = (clock * 9) % 26
		for _, t in crusts do
			t.OffsetStudsU = 26 - slide
		end
		for i, r in rings do
			local phase = ((clock * 0.6 + (i - 1) / #rings) % 1)
			local d = 10 + phase * 34
			r.Size = Vector3.new(0.4, d, d)
			r.Transparency = 0.3 + 0.7 * phase
		end
	end)
end

-- the heat glow over the crater is seen from the harbour, so it follows the night at any distance
local function haze(rig: Model)
	local glow = rig:WaitForChild("SkyGlow", 30)
	local cloud = glow and glow:FindFirstChild("HeatGlowSmoke", true) :: ParticleEmitter?
	if not cloud then
		return
	end
	while cloud.Parent do
		local night = Lighting:GetAttribute("Night")
		local n = if typeof(night) == "number" then night else 0
		cloud.Enabled = n > 0.3
		task.wait(2)
	end
end

task.spawn(function()
	local root = workspace:WaitForChild("ForgeVibe", 120)
	local rig = root and root:WaitForChild("Crucible", 120)
	if rig and rig:IsA("Model") then
		task.spawn(haze, rig)
		run(rig)
	end
end)
