--!strict
-- holds this client's Graphics level (Menu > Settings) and hands the preset to the scripts that read it: LookBlend
-- (bloom, sun rays, shadows, stars, through the day cycle's own write), LightShadows, EmitterCull, NightGlow,
-- NpcMotion and FloraCull. The camera fireflies, which no script switches on or off, are set here. Terrain.Decoration
-- (grass) is not on the list: a LocalScript cannot write it (needs the PluginOrOpenCloud capability). At High nothing
-- is written: the level starts at High and set() only restores what a lower level changed.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Rules = require(ReplicatedStorage:WaitForChild("Shared").Rules.Graphics)
local Net = require(ReplicatedStorage.Shared.Net)
local LookBlend = require(script.Parent:WaitForChild("LookBlend"))

local player = Players.LocalPlayer

local GraphicsMode = {}
GraphicsMode.level = Rules.DEFAULT
GraphicsMode.preset = Rules.PRESETS[Rules.DEFAULT]

local listeners: { (string, Rules.Preset) -> () } = {}
function GraphicsMode.onChanged(callback: (string, Rules.Preset) -> ())
	table.insert(listeners, callback)
end

-- Roblox's own graphics slider (1-10, 0 when automatic). Read only, so the menu can say what the engine is doing
function GraphicsMode.robloxLevel(): number
	local ok, level = pcall(function()
		return UserSettings().GameSettings.SavedQualityLevel.Value
	end)
	return if ok then level else 0
end

local fliesOff: ParticleEmitter? = nil

-- the camera fireflies are the Ambience emitter with Brightness 3 and no light influence; Ambience only sets their Rate
local function fireflies(): ParticleEmitter?
	local volume = workspace:FindFirstChild("Ambience")
	if not volume then
		return nil
	end
	for _, e in volume:GetChildren() do
		if e:IsA("ParticleEmitter") and e.Brightness == 3 and e.LightInfluence == 0 then
			return e
		end
	end
	return nil
end

local function apply(preset: Rules.Preset)
	LookBlend.quality = preset.lighting
	if not preset.fireflies and not fliesOff then
		local flies = fireflies()
		if flies and flies.Enabled then
			flies.Enabled = false
			fliesOff = flies
		end
	elseif preset.fireflies and fliesOff then
		fliesOff.Enabled = true
		fliesOff = nil
	end
end

-- the player attribute is the one switch: the server sets it from the save on join, the menu
-- writes it and sends it to be saved
local function changed()
	local level = Rules.load(player)
	if level == GraphicsMode.level then
		return
	end
	GraphicsMode.level = level
	GraphicsMode.preset = Rules.PRESETS[level]
	apply(GraphicsMode.preset)
	for _, callback in listeners do
		task.spawn(callback, level, GraphicsMode.preset)
	end
end
player:GetAttributeChangedSignal(Rules.ATTRIBUTE):Connect(changed)

-- the server saves the choice but takes at most Rules.PER_SECOND a second, so quick clicks are sent as one, the last
local unsent: string? = nil
local lastSent = -math.huge
local function send()
	local level = unsent
	unsent = nil
	if level then
		lastSent = os.clock()
		Net.event(Rules.REMOTE):FireServer(level)
	end
end

function GraphicsMode.set(level: unknown)
	local waiting = unsent ~= nil
	unsent = Rules.save(player, level)
	changed()
	if not waiting then
		task.delay(math.max(0, lastSent + 1 / Rules.PER_SECOND + 0.05 - os.clock()), send)
	end
end

-- a level chosen earlier this session (the attribute outlives respawns) is put back
changed()

return GraphicsMode
