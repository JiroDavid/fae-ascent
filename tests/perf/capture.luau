--!nocheck
-- Perf capture harness (docs/PERF.md). In Play, paste this whole file once through execute_luau with datamodel_type
-- Client; it installs shared.Perf in the client VM. Then one execute_luau per call:
--   return shared.Perf.go({cam = {x,y,z}, look = {x,y,z}, clock = 13})  -- teleport, pin camera, pin time and sunny sky
--   (first teleport into a homeland: wait 50-60 s for streaming and textures; nearby spots: 4-6 s)
--   return shared.Perf.step("forge_01", cam, look, 13, 4)               -- go + wait + measure, one summary line
--   screen_capture with datamodel_type Client                           -- the pinned view
--   return shared.Perf.dump()                                           -- JSON of every measure this session
--   return shared.Perf.scripts()                                        -- top 20 client Luau heaps
--   return shared.Perf.profile(10)                                      -- per-script client CPU, ms per second
--   return shared.Perf.reset()                                          -- ALWAYS before stopping Play
-- Never call player.CharacterAdded:Wait() here: the character already exists and the chunk hangs until timeout.
-- The game camera (KairoCamera at Camera+1) and DayCycle (Camera+2) run every render step and Studio's assistant
-- resets a Scriptable camera after each execute_luau, so the view is re-pinned every frame at Camera+60.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local HttpService = game:GetService("HttpService")

local Perf = shared.Perf or {}
shared.Perf = Perf
local player = Players.LocalPlayer
local waited = os.clock()
while not player.Character and os.clock() - waited < 20 do
	task.wait(0.2)
end

local function v3(t)
	return Vector3.new(t[1], t[2], t[3])
end

local hiddenGuis = {}
local function hideUi(on)
	local pg = player:FindFirstChildOfClass("PlayerGui")
	if on then
		if pg then
			for _, g in pg:GetChildren() do
				if g:IsA("ScreenGui") and g.Enabled then
					g.Enabled = false
					table.insert(hiddenGuis, g)
				end
			end
		end
	else
		for _, g in hiddenGuis do
			if g.Parent then
				g.Enabled = true
			end
		end
		table.clear(hiddenGuis)
	end
end

function Perf.go(spot)
	shared.camGuardOff = true
	local cam, look = v3(spot.cam), v3(spot.look)
	local cf = CFrame.lookAt(cam, look)
	Perf.cf = cf
	workspace:SetAttribute("ClockOverride", spot.clock or 13)
	workspace:SetAttribute("WeatherOverride", "sunny")
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = 70
	if not Perf.bound then
		Perf.bound = true
		RunService:BindToRenderStep("PerfPin", Enum.RenderPriority.Camera.Value + 60, function()
			local c = workspace.CurrentCamera
			if Perf.cf and c then
				if c.CameraType ~= Enum.CameraType.Scriptable then
					c.CameraType = Enum.CameraType.Scriptable
				end
				c.CFrame = Perf.cf
			end
		end)
	end
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if root then
		-- behind and below the camera, out of frame
		root.Anchored = true
		root.CFrame = CFrame.new(cam - cf.LookVector * 12 - Vector3.new(0, 4, 0))
	end
	task.spawn(function()
		pcall(function()
			player:RequestStreamAroundAsync(cam, 10)
		end)
	end)
	hideUi(true)
	return "ok"
end

local function pct(sorted, p)
	if #sorted == 0 then
		return 0
	end
	return sorted[math.clamp(math.ceil(#sorted * p), 1, #sorted)]
end

function Perf.measure(id, frames)
	frames = frames or 120
	local dts, done = {}, false
	local conn
	conn = RunService.PreRender:Connect(function(dt)
		table.insert(dts, dt * 1000)
		if #dts >= frames then
			done = true
			conn:Disconnect()
		end
	end)
	local t0 = os.clock()
	while not done and os.clock() - t0 < 30 do
		task.wait()
	end
	local sum = 0
	for _, d in dts do
		sum += d
	end
	local sorted = table.clone(dts)
	table.sort(sorted)
	local tri = {}
	local ok, res = pcall(function()
		return game:GetService("SceneAnalysisService"):GetTriangleCompositionAsync()
	end)
	if ok and res then
		tri.total = res.Sizes
		tri.passes = {}
		for _, c in res.Children or {} do
			tri.passes[c.Name] = c.Sizes
		end
	end
	local st = {}
	for _, k in { "RenderCPUFrameTime", "RenderGPUFrameTime", "InstanceCount", "HeartbeatTimeMs" } do
		local ok2, v = pcall(function()
			return Stats[k]
		end)
		if ok2 then
			st[k] = v
		end
	end
	local nParts = 0
	for _, d in workspace:GetDescendants() do
		if d:IsA("BasePart") then
			nParts += 1
		end
	end
	return {
		id = id,
		clock = workspace:GetAttribute("ClockOverride"),
		viewport = tostring(workspace.CurrentCamera.ViewportSize),
		avgMs = sum / math.max(#dts, 1),
		p99Ms = pct(sorted, 0.99),
		stats = st,
		clientBaseParts = nParts,
		tri = tri,
		memMb = Stats:GetTotalMemoryUsageMb(),
	}
end

function Perf.step(id, cam, look, clock, w)
	Perf.go({ cam = cam, look = look, clock = clock })
	task.wait(w or 6)
	local t = Perf.measure(id, 120)
	Perf.log = Perf.log or {}
	table.insert(Perf.log, t)
	local function g(p, k)
		return t.tri.passes and t.tri.passes[p] and t.tri.passes[p][k] or 0
	end
	return string.format(
		"%s c%d avg=%.2f p99=%.2f tris=%d draws=%d opaque=%d/%d terrain=%d/%d transp=%d/%d shadow=%d/%d particles=%d cpu=%.1f gpu=%.1f parts=%d vp=%s",
		t.id, clock, t.avgMs, t.p99Ms,
		t.tri.total and t.tri.total.Triangles or -1, t.tri.total and t.tri.total.Drawcalls or -1,
		g("Opaque", "Triangles"), g("Opaque", "Drawcalls"), g("Terrain", "Triangles"), g("Terrain", "Drawcalls"),
		g("Transparent", "Triangles"), g("Transparent", "Drawcalls"), g("Shadows", "Triangles"), g("Shadows", "Drawcalls"),
		g("Particles", "Drawcalls"), (t.stats.RenderCPUFrameTime or 0) * 1000, (t.stats.RenderGPUFrameTime or 0) * 1000,
		t.clientBaseParts, t.viewport
	)
end

function Perf.dump()
	return HttpService:JSONEncode(Perf.log or {})
end

function Perf.scripts()
	local res = game:GetService("SceneAnalysisService"):GetScriptMemoryAsync()
	local all = {}
	local function walk(n)
		for _, c in n.Children or {} do
			if c.Children then
				walk(c)
			else
				table.insert(all, c)
			end
		end
	end
	walk(res)
	table.sort(all, function(a, b)
		return a.Size > b.Size
	end)
	local out = { "total " .. tostring(res.Size) }
	for i = 1, math.min(20, #all) do
		table.insert(out, string.format("%d KB %s", all[i].Size // 1024, all[i].Name))
	end
	return table.concat(out, "\n")
end

function Perf.profile(seconds)
	seconds = seconds or 8
	local sps = game:GetService("ScriptProfilerService")
	local got
	local c = sps.OnNewData:Connect(function(_, json)
		got = json
	end)
	sps:ClientStart(player, 1000)
	task.wait(seconds)
	sps:ClientRequestData(player)
	local t0 = os.clock()
	while not got and os.clock() - t0 < 10 do
		task.wait(0.1)
	end
	sps:ClientStop(player)
	c:Disconnect()
	if not got then
		return "no data"
	end
	-- raw JSON durations are microseconds; categories are the RunService signals, their children each script's handler
	local d = HttpService:JSONDecode(got)
	local per = {}
	for _, cat in d.Categories do
		local node = d.Nodes[cat.NodeId]
		for i, fid in node.FunctionIds or {} do
			local key = cat.Name .. "|" .. tostring(d.Functions[fid].Name)
			per[key] = (per[key] or 0) + d.Nodes[node.NodeIds[i]].TotalDuration
		end
	end
	local l = {}
	for k, v in per do
		table.insert(l, { k = k, v = v })
	end
	table.sort(l, function(a, b)
		return a.v > b.v
	end)
	local out = {}
	for i = 1, math.min(16, #l) do
		table.insert(out, string.format("%.2f ms/s %s", l[i].v / 1000 / seconds, l[i].k))
	end
	return table.concat(out, "\n")
end

function Perf.reset()
	Perf.cf = nil
	if Perf.bound then
		RunService:UnbindFromRenderStep("PerfPin")
		Perf.bound = false
	end
	workspace:SetAttribute("ClockOverride", nil)
	workspace:SetAttribute("WeatherOverride", nil)
	game:GetService("Lighting"):SetAttribute("ClockOverride", nil)
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Custom
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if root then
		root.Anchored = false
	end
	hideUi(false)
	shared.camGuardOff = nil
	return string.format(
		"reset: clock=%s weather=%s cam=%s",
		tostring(workspace:GetAttribute("ClockOverride")),
		tostring(workspace:GetAttribute("WeatherOverride")),
		tostring(camera.CameraType)
	)
end

return "Perf harness installed"
