--!strict
-- the player's Graphics setting (Menu > Settings): High is the game as designed, Medium and Low trade detail for frame
-- time. Only the client applies it; the server keeps the choice in the save (settings.graphics). Every High value equals the constant the scripts used before the setting existed,
-- so High changes nothing, except treeDetail: far Elderwood leaves at lower mesh detail, checked to look the same.
local RateLimit = require("./RateLimit")

local Graphics = {}

Graphics.LEVELS = { "High", "Medium", "Low" }
Graphics.DEFAULT = "High"
-- the player attribute that holds the choice: the server sets it from the save on join, the menu changes it
Graphics.ATTRIBUTE = "Graphics"
-- the remote the menu sends a new choice on, and how many the server takes per second
Graphics.REMOTE = "SetGraphics"
Graphics.PER_SECOND = 1

-- what LookBlend.write changes on top of the day cycle; nil at High
export type Lighting = {
	-- BloomEffect.Intensity multiplier, 0 switches the effect off
	bloom: number,
	rays: boolean,
	shadows: boolean,
	stars: boolean,
}

export type Preset = {
	lighting: Lighting?,
	-- LightShadows: nearest outdoor lamps that cast shadows and how far it looks
	lampShadows: number,
	lampReach: number,
	-- room lamps: how many may burn, and whether they burn from outside their own building (then with shadows)
	rooms: number,
	roomsFromOutside: boolean,
	-- EmitterCull reach multiplier (140 / 260 studs at 1)
	emitterScale: number,
	-- camera fireflies and the Elderwood glade motes
	fireflies: boolean,
	-- NightGlow: street lamp PointLights beyond this many studs stay off; nil keeps all
	glowReach: number?,
	-- FloraCull: small foliage and trees hidden beyond these distances; nil keeps them
	foliage: number?,
	trees: number?,
	-- TreeLod: Elderwood leaf meshes beyond this many studs from the camera draw at RenderFidelity Performance; nil
	-- keeps every tree at Automatic. High 1000 is the nearest that passed the same-session captures (docs/PERF.md,
	-- "Far tree detail"); set it to nil to switch the feature off at High
	treeDetail: number?,
	-- TreeSway: the leaf layers of the nearest Elderwood trees lean in the wind (docs/PERF.md, "Tree sway prototype").
	-- Off at every level: moving the leaf meshes measured +6 to +11 ms GPU, far over the 1 ms budget
	sway: boolean,
	-- NpcMotion pose distances and how often far townsfolk are stepped
	poseFar: number,
	poseMid: number,
	townEvery: number,
}

Graphics.PRESETS = {
	High = {
		lighting = nil,
		lampShadows = 6,
		lampReach = 70,
		rooms = 4,
		roomsFromOutside = true,
		emitterScale = 1,
		fireflies = true,
		glowReach = nil,
		foliage = nil,
		trees = nil,
		treeDetail = 1000,
		sway = false,
		poseFar = 110,
		poseMid = 60,
		townEvery = 10,
	} :: Preset,
	Medium = {
		lighting = { bloom = 0.6, rays = true, shadows = true, stars = true },
		lampShadows = 3,
		lampReach = 45,
		rooms = 4,
		roomsFromOutside = true,
		emitterScale = 0.75,
		fireflies = true,
		glowReach = nil,
		foliage = 160,
		trees = nil,
		treeDetail = 500,
		sway = false,
		poseFar = 110,
		poseMid = 60,
		townEvery = 10,
	} :: Preset,
	Low = {
		lighting = { bloom = 0, rays = false, shadows = false, stars = false },
		lampShadows = 0,
		lampReach = 0,
		rooms = 2,
		roomsFromOutside = false,
		emitterScale = 0.5,
		fireflies = false,
		glowReach = 120,
		foliage = 80,
		trees = 260,
		treeDetail = 150,
		sway = false,
		poseFar = 70,
		poseMid = 30,
		townEvery = 20,
	} :: Preset,
}

-- folders under each homeland root that FloraCull treats as foliage or trees
Graphics.FOLIAGE = { Flora = true, LeafDensity = true, Greenery = true, Meadow = true }
Graphics.TREES = { Trees = true }

-- a saved or remote value turned into a level; anything unknown falls back to High
function Graphics.parse(value: unknown): string
	if type(value) == "string" and Graphics.PRESETS[value] then
		return value
	end
	return Graphics.DEFAULT
end

function Graphics.preset(level: unknown): Preset
	return Graphics.PRESETS[Graphics.parse(level)]
end

-- the choice is kept as a player attribute; anything with Get/SetAttribute works (tests pass a plain table)
function Graphics.load(holder: any): string
	return Graphics.parse(holder:GetAttribute(Graphics.ATTRIBUTE))
end

function Graphics.save(holder: any, level: unknown): string
	local parsed = Graphics.parse(level)
	holder:SetAttribute(Graphics.ATTRIBUTE, parsed)
	return parsed
end

-- the server side of the remote: only an exact level name is kept, at most PER_SECOND a second, anything else is
-- ignored. times is that player's own list for RateLimit. Returns the level that was saved, or nil
function Graphics.request(settings: { graphics: string }, times: { number }, now: number, value: unknown): string?
	if type(value) ~= "string" or Graphics.PRESETS[value] == nil then
		return nil
	end
	if not RateLimit.allow(times, now, Graphics.PER_SECOND, 1) then
		return nil
	end
	settings.graphics = value
	return value
end

return Graphics
