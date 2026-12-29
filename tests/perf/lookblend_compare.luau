-- one-off check that a refactor of LookBlend writes exactly what an earlier commit wrote:
--   lune run tests/perf/lookblend_compare <git-rev>
-- runs compute + write over a grid of clocks, camera spots and weather, at High and at each lower preset, and compares
-- every write (order, target, property, value) and every zone weight with ==
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Graphics = require("../../src/shared/Rules/Graphics")
local NightSight = require("../../src/shared/Rules/NightSight")

local rev = process.args[1] or "HEAD"
local shown = process.exec("git", { "show", rev .. ":src/client/LookBlend.luau" })
assert(shown.ok, shown.stderr)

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

local function load(source: string, name: string, modules: { [string]: any }): any
	local stub = {
		Parent = {
			WaitForChild = function(_, child: string)
				return child
			end,
		},
	}
	return luau.load(source, {
		debugName = name,
		environment = {
			script = stub,
			game = GAME,
			require = function(child: string)
				return modules[child]
			end,
			Color3 = roblox.Color3,
			Vector3 = roblox.Vector3,
		},
	})()
end
local LookZones = load(fs.readFile("src/client/LookZones.luau"), "LookZones", {})
local old = load(shown.stdout, "LookBlend@" .. rev, { LookZones = LookZones, NightSight = NightSight })
local new =
	load(fs.readFile("src/client/LookBlend.luau"), "LookBlend", { LookZones = LookZones, NightSight = NightSight })

local function targets(): any
	local t = {}
	for _, name in { "lighting", "air", "bloom", "grade", "rays", "clouds", "terrain", "sky" } do
		t[name] = { name = name }
	end
	return t
end

local function run(LookBlend: any, clock: number, at: any, sky: any): ({ string }, { [string]: number })
	local log = {}
	local final, _, sunClock, named = LookBlend.compute(clock, at, sky)
	LookBlend.write(final, sunClock, targets(), function(target: any, name: string, value: any)
		table.insert(log, target.name .. "." .. name)
		table.insert(log, value)
	end)
	return log, named
end

local spots = { roblox.Vector3.new(0, 20, 0) }
for _, zone in LookZones.ZONES do
	local c = zone.centre
	table.insert(spots, c)
	for _, f in { 0.5, 1, 1.2 } do
		local d = zone.near + (zone.far - zone.near) * f
		table.insert(spots, c + roblox.Vector3.new(d * 0.7, 30, d * 0.7))
		table.insert(spots, c - roblox.Vector3.new(d, -10, 0))
	end
end
local skies = {
	{ rain = 0, spring = 0, flash = 0 },
	{ rain = 0.6, spring = 0, flash = 0 },
	{ rain = 1, spring = 0, flash = 0.8 },
	{ rain = 0, spring = 0.7, flash = 0 },
}
local qualities = { false, Graphics.PRESETS.Medium.lighting, Graphics.PRESETS.Low.lighting, false }

local compared, writes = 0, 0
for _, q in qualities do
	old.quality = if q then q else nil
	new.quality = if q then q else nil
	for clock = 0, 23.95, 0.05 do
		for _, at in spots do
			for _, sky in skies do
				local a, wa = run(old, clock, at, sky)
				local b, wb = run(new, clock, at, sky)
				assert(#a == #b, `write count differs at clock {clock}`)
				for i = 1, #a do
					if a[i] ~= b[i] then
						error(`clock {clock} at {at}: write {i} was {a[i]}, now {b[i]}`)
					end
				end
				for name, w in wa do
					assert(wb[name] == w, `weight {name} differs at clock {clock}`)
				end
				for name in wb do
					assert(wa[name] ~= nil, `new weight {name}`)
				end
				compared += 1
				writes += #a // 2
			end
		end
	end
end
print(`identical: {compared} looks, {writes} writes compared with {rev}`)
