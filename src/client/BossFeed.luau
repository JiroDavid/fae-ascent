--!strict
-- what a health bar of a boss needs to know, for the HUD to draw. The server keeps it in attributes of the model
-- (MobService.feed); this turns them into one record.
--   local info = BossFeed.current()  -- nil when there is no fight close by
--   BossFeed.changed:Connect(function(info) end)  -- the fight begins, ends, or a phase begins
local Players = game:GetService("Players")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Mobs = require(Shared.Data.Mobs)

export type Info = {
	model: Model,
	kind: string,
	name: string,
	-- 0 to 1
	health: number,
	-- shares of health at which a new phase begins, for the marks on the bar
	marks: { number },
	phase: number,
	-- perfect guards this player has in a row against it, three bring it down
	parries: number,
	-- how many it is as strong as now
	players: number,
	inside: boolean,
}

local BossFeed = {}
-- the bar stays this far outside of the arena
local SLACK = 20
local signal = Instance.new("BindableEvent")
BossFeed.changed = signal.Event

local function read(model: Instance, eye: Vector3): Info?
	local kind, middle = model:GetAttribute("Kind"), model:GetAttribute("BossMiddle")
	local hum = model:FindFirstChildOfClass("Humanoid")
	if not model:IsA("Model") or typeof(middle) ~= "Vector3" or not hum or hum.Health <= 0 then
		return nil
	elseif type(kind) ~= "string" or not Mobs[kind] or model:GetAttribute("BossStage") ~= "on" then
		return nil
	end
	local arena = (model:GetAttribute("BossArena") or 0) :: number
	local far = ((eye - middle) * Vector3.new(1, 0, 1)).Magnitude
	if far > arena + SLACK then
		return nil
	end
	local marks = {}
	for _, mark in string.split((model:GetAttribute("BossMarks") or "") :: string, ",") do
		local share = tonumber(mark)
		if share then
			table.insert(marks, share)
		end
	end
	return {
		model = model,
		kind = kind,
		name = Mobs[kind].name,
		health = hum.Health / hum.MaxHealth,
		marks = marks,
		phase = (model:GetAttribute("BossPhase") or 1) :: number,
		parries = (model:GetAttribute("Parry" .. Players.LocalPlayer.UserId) or 0) :: number,
		players = (model:GetAttribute("BossPlayers") or 1) :: number,
		inside = far <= arena,
	}
end

function BossFeed.current(): Info?
	local char = Players.LocalPlayer.Character
	local mobs = workspace:FindFirstChild("Mobs")
	if not char or not mobs then
		return nil
	end
	local eye = char:GetPivot().Position
	for _, model in mobs:GetChildren() do
		local info = read(model, eye)
		if info then
			return info
		end
	end
	return nil
end

task.spawn(function()
	local model, phase = nil :: Model?, 0
	while true do
		task.wait(0.25)
		local info = BossFeed.current()
		local now, at = if info then info.model else nil, if info then info.phase else 0
		if now ~= model or at ~= phase then
			model, phase = now, at
			signal:Fire(info)
		end
	end
end)

return BossFeed
