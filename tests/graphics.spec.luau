local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Graphics = require("../src/shared/Rules/Graphics")
local NightSight = require("../src/shared/Rules/NightSight")

-- LookBlend asks for the shared rule by service, and whether this is Studio
local GAME = {
	GetService = function()
		return {
			WaitForChild = function()
				return { Rules = { NightSight = "NightSight" } }
			end,
			IsStudio = function()
				return false
			end,
		}
	end,
}

-- the client look modules, loaded with Roblox datatypes and a script stub so require(script.Parent...) resolves
local function load(path: string, modules: { [string]: any }): any
	local stub = {
		Parent = {
			WaitForChild = function(_, name: string)
				return name
			end,
		},
	}
	local chunk = luau.load(fs.readFile(path), {
		debugName = path,
		environment = {
			script = stub,
			game = GAME,
			require = function(name: string)
				return modules[name]
			end,
			Color3 = roblox.Color3,
			Vector3 = roblox.Vector3,
		},
	})
	return chunk()
end
local LookZones = load("src/client/LookZones.luau", {})
local LookBlend = load("src/client/LookBlend.luau", { LookZones = LookZones, NightSight = NightSight })

local function targets(): any
	return {
		lighting = { name = "Lighting" },
		air = { name = "Atmosphere" },
		bloom = { name = "Bloom" },
		grade = { name = "ColorCorrection" },
		rays = { name = "SunRays" },
		clouds = { name = "Clouds" },
		terrain = { name = "Terrain" },
		sky = { name = "Sky" },
	}
end

-- every write as "Target.Property" -> value, in the order written
local function record(final: any, clock: number): ({ string }, { [string]: any })
	local order, values = {}, {}
	LookBlend.write(final, clock, targets(), function(target: any, name: string, value: any)
		local key = target.name .. "." .. name
		table.insert(order, key)
		values[key] = value
	end)
	return order, values
end

local SKY = { rain = 0, spring = 0, flash = 0 }
local SPOTS = {
	{ 13, roblox.Vector3.new(0, 20, 0) },
	{ 22, roblox.Vector3.new(0, 20, 0) },
	{ 18.2, roblox.Vector3.new(0, 20, 0) },
	{ 13, roblox.Vector3.new(-1200, 60, 900) },
	{ 2, roblox.Vector3.new(1400, 40, -800) },
}

return {
	["High is the default and every High number is what the scripts used before the setting"] = function()
		assert(Graphics.DEFAULT == "High")
		local h = Graphics.PRESETS.High
		assert(h.lighting == nil and h.foliage == nil and h.trees == nil and h.glowReach == nil)
		assert(h.lampShadows == 6 and h.lampReach == 70 and h.rooms == 4 and h.roomsFromOutside)
		assert(h.emitterScale == 1 and h.fireflies)
		assert(h.poseFar == 110 and h.poseMid == 60 and h.townEvery == 10)
	end,
	["each level costs no more than the one above it"] = function()
		local order = { Graphics.PRESETS.High, Graphics.PRESETS.Medium, Graphics.PRESETS.Low }
		for i = 2, 3 do
			local a, b = order[i - 1], order[i]
			assert(b.lampShadows <= a.lampShadows and b.rooms <= a.rooms and b.emitterScale <= a.emitterScale)
			assert(b.poseFar <= a.poseFar and b.poseMid <= a.poseMid and b.townEvery >= a.townEvery)
			assert((b.foliage or math.huge) <= (a.foliage or math.huge))
			assert((b.trees or math.huge) <= (a.trees or math.huge))
			local la, lb = a.lighting, b.lighting :: any
			assert(lb ~= nil and lb.bloom <= (if la then la.bloom else 1))
		end
		local low = Graphics.PRESETS.Low.lighting :: any
		assert(not low.shadows and not low.rays and low.bloom == 0 and not low.stars)
	end,
	["the setting reads back what was saved, and anything unknown is High"] = function()
		local attributes = {}
		local holder = {
			GetAttribute = function(_, name)
				return attributes[name]
			end,
			SetAttribute = function(_, name, value)
				attributes[name] = value
			end,
		}
		assert(Graphics.load(holder) == "High")
		for _, level in Graphics.LEVELS do
			assert(Graphics.save(holder, level) == level)
			assert(Graphics.load(holder) == level)
			assert(#Graphics.ATTRIBUTE <= 50 and #level <= 50)
		end
		assert(Graphics.save(holder, "Ultra") == "High" and Graphics.load(holder) == "High")
		attributes[Graphics.ATTRIBUTE] = 3
		assert(Graphics.load(holder) == "High")
		assert(Graphics.parse(nil) == "High" and Graphics.preset("Low") == Graphics.PRESETS.Low)
	end,
	["at High the write is exactly the day cycle's look: same properties, same values"] = function()
		LookBlend.quality = nil
		for _, spot in SPOTS do
			local final, _, clock = LookBlend.compute(spot[1], spot[2], SKY)
			local order, values = record(final, clock)
			for _, key in order do
				assert(key ~= "Lighting.GlobalShadows" and key ~= "Bloom.Enabled" and key ~= "SunRays.Enabled", key)
			end
			assert(values["Bloom.Intensity"] == final.BloomIntensity)
			assert(values["SunRays.Intensity"] == math.max(0, final.RaysIntensity))
			assert(values["Sky.StarCount"] == math.floor(final.StarCount / 100) * 100)
			assert(values["ColorCorrection.TintColor"] == final.Tint)
			assert(values["Terrain.WaterReflectance"] == final.WaterReflectance)
			assert(values["Lighting.ClockTime"] == clock)
		end
	end,
	["night in a hunting field has more moonlight, and only there"] = function()
		LookBlend.quality = nil
		local light = NightSight.LIGHT
		local function at(clock: number, x: number, z: number, lifted: boolean): any
			local lift = NightSight.lift
			if not lifted then
				(NightSight :: any).lift = function()
					return 0
				end
			end
			local final = LookBlend.compute(clock, roblox.Vector3.new(x, 60, z), SKY);
			(NightSight :: any).lift = lift
			return final
		end
		local function bright(c: any): number
			return c.R * 0.3 + c.G * 0.59 + c.B * 0.11
		end
		for _, field in { { -4716, 923 }, { -5897, -514 }, { -6714, 211 }, { -6208, 368 }, { -5824, 992 } } do
			local with, without = at(0, field[1], field[2], true), at(0, field[1], field[2], false)
			local more = bright(with.Ambient) / bright(without.Ambient)
			assert(more > 1.05 and more <= light.ambient + 0.01, more)
			-- the lift never washes the night out to white
			assert(math.max(with.Ambient.R, with.Ambient.G, with.Ambient.B) < 0.9, tostring(with.Ambient))
			assert(with.Ambient.B > with.Ambient.R and with.Ambient.B > with.Ambient.G)
			-- night stays night: darker outside than noon in the same place
			local noon = at(12.5, field[1], field[2], true)
			assert(bright(with.OutdoorAmbient) < bright(noon.OutdoorAmbient) * 1.25)
			assert(with.Brightness == without.Brightness and with.BloomIntensity == without.BloomIntensity)
			-- by day it is the same picture
			assert(noon.Ambient == at(12.5, field[1], field[2], false).Ambient)
		end
		-- the city, its gates and the meadow, the town of Elderwood, the other islands
		for _, spot in
			{ { 0, 0 }, { -960, -356 }, { -1210, 526 }, { 60, 900 }, { -5500, 0 }, { 2358, -4418 }, { 2358, 4418 } }
		do
			local with, without = at(0, spot[1], spot[2], true), at(0, spot[1], spot[2], false)
			for name, value in with do
				assert(value == without[name], `{name} at {spot[1]}, {spot[2]}`)
			end
		end
	end,
	["the moonlight on bodies takes the colour of the homeland and stays pale"] = function()
		local elder = LookBlend.moon(roblox.Vector3.new(-4716, 27, 923))
		local aster = LookBlend.moon(roblox.Vector3.new(-960, 87, -356))
		assert(elder.G > elder.R and elder.B > elder.R and aster.B > aster.R and elder ~= aster)
	end,
	["Low switches shadows, bloom, sun rays and stars off and leaves the grade and water alone"] = function()
		local final, _, clock = LookBlend.compute(22, roblox.Vector3.new(0, 20, 0), SKY)
		LookBlend.quality = nil
		local _, high = record(final, clock)
		LookBlend.quality = Graphics.PRESETS.Low.lighting
		local _, low = record(final, clock)
		assert(low["Lighting.GlobalShadows"] == false and low["Bloom.Enabled"] == false)
		assert(low["SunRays.Enabled"] == false and low["Sky.StarCount"] == 0)
		for key, value in high do
			if key ~= "Bloom.Intensity" and key ~= "Sky.StarCount" then
				assert(low[key] == value, key)
			end
		end
		-- the first High write afterwards turns the effects back on, then High writes nothing extra again
		LookBlend.quality = nil
		local _, back = record(final, clock)
		assert(back["Lighting.GlobalShadows"] == true and back["Bloom.Enabled"] == true and back["SunRays.Enabled"])
		local _, after = record(final, clock)
		assert(after["Lighting.GlobalShadows"] == nil and after["Bloom.Enabled"] == nil)
	end,
	["Medium keeps every effect on and only softens bloom"] = function()
		local final, _, clock = LookBlend.compute(13, roblox.Vector3.new(0, 20, 0), SKY)
		LookBlend.quality = Graphics.PRESETS.Medium.lighting
		local _, medium = record(final, clock)
		assert(medium["Lighting.GlobalShadows"] == true and medium["Bloom.Enabled"] == true)
		assert(math.abs(medium["Bloom.Intensity"] - final.BloomIntensity * 0.6) < 1e-9)
		LookBlend.quality = nil
		record(final, clock)
	end,
	["the server saves an exact level and ignores anything else"] = function()
		local settings = { graphics = "High" }
		assert(Graphics.request(settings, {}, 0, "Low") == "Low" and settings.graphics == "Low")
		for _, bad in { "low", "LOW", " Low", "Ultra", "", 2, true, {}, nil :: any, string.rep("Low", 40) } do
			assert(Graphics.request(settings, {}, 0, bad) == nil and settings.graphics == "Low")
		end
	end,
	["the server takes one change a second"] = function()
		local settings = { graphics = "High" }
		local times = {}
		assert(Graphics.request(settings, times, 10, "Medium") == "Medium")
		assert(Graphics.request(settings, times, 10.5, "Low") == nil and settings.graphics == "Medium")
		assert(Graphics.request(settings, times, 11, "Low") == "Low" and settings.graphics == "Low")
	end,
	["a rejected value does not use up the second"] = function()
		local settings = { graphics = "High" }
		local times = {}
		assert(Graphics.request(settings, times, 5, "Bogus") == nil)
		assert(Graphics.request(settings, times, 5, "Low") == "Low")
	end,
	["every saved level is a short attribute"] = function()
		for _, level in Graphics.LEVELS do
			assert(#level < 50 and Graphics.parse(level) == level)
		end
	end,
	["the forest and the court never crush their shadows to black"] = function()
		for _, name in { "Redroot", "Warden" } do
			local look = LookZones.PLACES[name].look
			assert(look.Contrast <= 0 and look.Contrast > -0.15, name)
			assert(look.Ambient.R >= 0.54 and look.EnvironmentDiffuseScale >= 0.5, name)
		end
	end,
}
