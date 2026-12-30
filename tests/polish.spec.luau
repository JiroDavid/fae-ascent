local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local function load(path: string, modules: { [string]: any }): any
	local chunk = luau.load(fs.readFile(path), {
		debugName = path,
		environment = {
			script = { Parent = {
				WaitForChild = function(_, name: string)
					return name
				end,
			} },
			game = {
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
			},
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
local LookBlend = load("src/client/LookBlend.luau", {
	LookZones = LookZones,
	NightSight = require("../src/shared/Rules/NightSight"),
})
local Film = load("src/shared/Rules/Film.luau", {})
local Mist = load("src/shared/Rules/Mist.luau", {})
local Practical = load("src/shared/Rules/Practical.luau", {})
local Wetness = load("src/shared/Rules/Wetness.luau", {})
local Polish = require("../src/shared/Rules/Polish")

local function lum(c): number
	return c.R * 0.3 + c.G * 0.59 + c.B * 0.11
end

local PLACES = { roblox.Vector3.new(0, 20, 0) }
for _, zone in LookZones.ZONES do
	table.insert(PLACES, zone.centre)
end

local function every(run: (before: any, after: any, clock: number, rain: number) -> ())
	for _, place in PLACES do
		for _, rain in { 0, 1 } do
			for step = 0, 95 do
				local clock = step / 4
				local look, _, _, named = LookBlend.compute(clock, place, { rain = rain, spring = 0, flash = 0 })
				local after = table.clone(look)
				Film.apply(after, clock, named, rain)
				run(look, after, clock, rain)
			end
		end
	end
end

return {
	["only old switches the graphics pass off"] = function()
		assert(not Polish.on("old"))
		assert(Polish.on("new") and Polish.on(nil))
	end,
	["the film grade never crushes the shade or piles on contrast"] = function()
		every(function(before, after)
			assert(lum(after.OutdoorAmbient) >= lum(before.OutdoorAmbient) * 0.78)
			assert(lum(after.Ambient) >= lum(before.Ambient) * 0.78)
			assert(after.ExposureCompensation >= before.ExposureCompensation - 0.04)
			assert(after.Contrast <= math.max(before.Contrast, Film.MAX_CONTRAST) + 1e-6)
		end)
	end,
	["noon is hardly more exposed and never bloomier than without the grade"] = function()
		every(function(before, after, clock)
			if clock >= 10 and clock <= 14 then
				assert(after.ExposureCompensation <= before.ExposureCompensation + 0.06)
				assert(after.BloomThreshold >= before.BloomThreshold)
				assert(after.BloomIntensity <= before.BloomIntensity + 0.01)
			end
		end)
	end,
	["night glow is tighter than before"] = function()
		every(function(before, after, clock)
			if clock < 4 or clock > 21 then
				assert(after.BloomThreshold > before.BloomThreshold)
				assert(after.BloomSize < before.BloomSize)
			end
		end)
	end,
	["the atmosphere starts a way off and closes in with rain"] = function()
		every(function(_, after)
			assert(after.AirStart >= 0 and after.AirStart <= 200 and after.AirDensity <= 0.56)
		end)
		local dry, wet = {}, {}
		for _, pair in { { dry, 0 }, { wet, 1 } } do
			local look, _, _, named = LookBlend.compute(12, PLACES[1], { rain = pair[2], spring = 0, flash = 0 })
			Film.apply(look, 12, named, pair[2])
			pair[1].start = look.AirStart
		end
		assert((wet :: any).start < (dry :: any).start)
	end,
	["mist stays under its cap, off the camera and off at Low"] = function()
		local cells = {}
		for i = 1, 60 do
			local kind = ({ "water", "forest", "infected" })[i % 3 + 1]
			table.insert(cells, { key = tostring(i), kind = kind, distance = i * 3 })
		end
		for level, cap in Mist.CAP do
			local used = 0
			for _, cell in Mist.plan(cells, level) do
				used += Mist.KINDS[cell.kind].cards
				assert(cell.distance >= Mist.NEAR and cell.distance <= Mist.REACH)
			end
			assert(used <= cap, level)
		end
		assert(#Mist.plan(cells, "Low") == 0 and #Mist.plan(cells, "High") > 0)
		assert(Mist.amount(6, 0) > Mist.amount(12, 0))
	end,
	["surfaces soak faster than they dry and end dry"] = function()
		local wet = 0
		for _ = 1, Wetness.SOAK_SECONDS do
			wet = Wetness.step(wet, 1, 1)
		end
		assert(wet == 1)
		for _ = 1, Wetness.SOAK_SECONDS do
			wet = Wetness.step(wet, 0, 1)
		end
		assert(wet > 0.5)
		for _ = 1, Wetness.DRY_SECONDS do
			wet = Wetness.step(wet, 0, 1)
		end
		assert(wet == 0 and Wetness.stage(wet) == 0)
	end,
	["wet stone is darker and a dry one is untouched"] = function()
		local c = roblox.Color3.new(0.8, 0.7, 0.6)
		assert(Wetness.colour(c, "Cobblestone", 0) == c)
		assert(lum(Wetness.colour(c, "Cobblestone", 1)) < lum(c) * 0.8)
		assert(Wetness.colour(c, "Neon", 1) == c)
	end,
	["only surfaces without their own variant are dressed"] = function()
		assert(Wetness.dress("Plaster", "", "Plaster", false) == "FA_plaster")
		assert(Wetness.dress("WoodPlanks", "FA_plank", "TimberBeam", false) == "FA_timber")
		assert(Wetness.dress("Cobblestone", "FA_cobble", "Flag", false) == nil)
		assert(Wetness.dress("Ground", "", "Soil", true) == "FA_infected")
		assert(Wetness.wetVariant("FA_cobble") == "FA_cobble_wet" and Wetness.wetVariant("") == nil)
	end,
	["practical lights go to the nearest bare fixtures and never stack"] = function()
		local fixtures = {}
		for i = 0, 40 do
			table.insert(fixtures, { at = roblox.Vector3.new(i * 3, 0, 0), kind = "lamp" })
		end
		local picked = Practical.pick(fixtures, roblox.Vector3.zero, function(at)
			return at.X < 10
		end, 5)
		assert(#picked == 5 and picked[1].at.X >= 10)
		for i = 2, #picked do
			assert(picked[i].at.X - picked[i - 1].at.X >= Practical.RULES.lamp.range * Practical.SPACING)
		end
		assert(Practical.kind("Window", roblox.Vector3.new(20, 4, 1)) == nil)
		assert(Practical.kind("Window", roblox.Vector3.new(2, 3, 0.2)) == "window")
		assert(Practical.COUNT.Low == 0)
		for _, rule in Practical.RULES do
			assert(rule.range <= 20 and rule.bright <= 1)
		end
	end,
}
