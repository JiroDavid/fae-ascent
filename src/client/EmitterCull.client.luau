--!strict
-- the homelands hold about 2,000 always-on emitters (hearth fires, chimney smoke, slag glow, vents). Far ones are a few
-- pixels across but still cost render time, so an emitter only runs while the camera is within reach of it.
local RunService = game:GetService("RunService")

-- the Graphics setting shortens every reach (x1 at High) and, at Low, keeps the Elderwood glade fireflies off
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local ROOTS = {
	"ForgeVibe",
	"ElderVibe",
	"MoonVibe",
	"MoonHarbour",
	"ElderHarbour",
	"ForgeCity",
	"ForgeDock",
	"AsterLife",
	"LandFalls",
}
local REACH = 140
-- smoke columns read from across a town, so they get a longer reach
local SMOKE_REACH = 260
local PER_TICK = 600

type Entry = { at: Vector3, reach: number, on: boolean, motes: boolean }
local entries: { [ParticleEmitter]: Entry } = {}
local list: { ParticleEmitter } = {}

local function track(d: Instance)
	if not d:IsA("ParticleEmitter") or entries[d] or not d.Enabled then
		return
	end
	local holder = d.Parent
	local at: Vector3? = nil
	if holder and holder:IsA("Attachment") then
		at = holder.WorldPosition
		holder = holder.Parent
	elseif holder and holder:IsA("BasePart") then
		at = holder.Position
	end
	if not at or not holder or not holder:IsA("BasePart") or not holder.Anchored then
		return
	end
	local smoke = holder.Name == "Chimney" or string.find(d.Name, "Smoke") ~= nil
	-- landmark emitters (the crucible pour and its plume) carry their own reach
	local own = d:GetAttribute("CullReach")
	entries[d] = {
		at = at,
		reach = if typeof(own) == "number" then own elseif smoke then SMOKE_REACH else REACH,
		on = true,
		motes = d.Parent ~= nil and d.Parent.Name == "Motes",
	}
	table.insert(list, d)
end

for _, name in ROOTS do
	task.spawn(function()
		local root = workspace:WaitForChild(name, 30)
		if not root then
			return
		end
		root.DescendantAdded:Connect(track)
		local seen = 0
		for _, d in root:GetDescendants() do
			track(d)
			seen += 1
			if seen % 5000 == 0 then
				task.wait()
			end
		end
	end)
end

local cursor = 1
RunService.Heartbeat:Connect(function()
	local camera = workspace.CurrentCamera
	if not camera or #list == 0 then
		return
	end
	local here = camera.CFrame.Position
	local preset = GraphicsMode.preset
	local scale, motes = preset.emitterScale, preset.fireflies
	for _ = 1, math.min(PER_TICK, #list) do
		if cursor > #list then
			cursor = 1
		end
		local e = list[cursor]
		local entry = entries[e]
		if entry and e.Parent then
			local want = (entry.at - here).Magnitude < entry.reach * scale and (motes or not entry.motes)
			if want ~= entry.on then
				entry.on = want
				e.Enabled = want
			end
			cursor += 1
		else
			entries[e] = nil
			list[cursor] = list[#list]
			list[#list] = nil
		end
	end
end)
