-- the blows of the finishers are run with every race against a SkillFx that only writes down what is asked of it: none breaks
-- off, and none draws a ring, a crescent or a flat filled shape
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local FinisherForce = require("../src/shared/Rules/FinisherForce")
local Torn = require("../src/shared/Rules/Torn")

local CFrame, Vector3, Color3 = roblox.CFrame, roblox.Vector3, roblox.Color3

-- shapes that are drawn into the air. What is left is thrown, torn or burnt
local DRAWN = { "crescent", "arc", "halo", "slash", "wave", "shock", "shockDecal", "blast", "surge", "neon", "hitStar" }

local effects = {}
for name in string.gmatch(fs.readFile("src/client/SkillFx.luau"), "\nfunction Fx%.(%w+)%(") do
	effects[name] = true
end

local asked = {}
local fake = setmetatable({}, {
	__index = function(_, name)
		assert(effects[name], `SkillFx has no {name}`)
		return function(...)
			table.insert(asked, { name = name, args = table.pack(...) })
			return if name == "thin" then (...) else nil
		end
	end,
})

local function load(effectsOn)
	local shared = { Rules = { FinisherForce = FinisherForce, Torn = Torn } }
	local services = {
		Players = {
			LocalPlayer = {
				GetAttribute = function()
					return effectsOn
				end,
			},
		},
		ReplicatedStorage = {
			WaitForChild = function()
				return shared
			end,
		},
	}
	local lens = CFrame.new(0, 4, 12)
	return luau.load(fs.readFile("src/client/FinisherFx.luau"), {
		debugName = "FinisherFx",
		environment = {
			game = {
				GetService = function(_, name)
					return services[name] or {}
				end,
			},
			workspace = {
				CurrentCamera = { CFrame = lens },
				GetAttribute = function() end,
			},
			script = {
				Parent = {
					WaitForChild = function()
						return fake
					end,
				},
			},
			require = function(what)
				return what
			end,
			task = {
				delay = function(_, run)
					run()
				end,
			},
			CFrame = CFrame,
			Vector3 = Vector3,
			Color3 = Color3,
			Enum = roblox.Enum,
		},
	})()
end

local WAYS = { Vector3.new(1, 0, 0), Vector3.new(0, -1, 0), Vector3.new(0.6, 0.8, 0), Vector3.new(0, 0, -1) }
local function each(check)
	for _, on in { true, false } do
		local FinisherFx = load(on)
		for race in FinisherForce.RACES do
			for _, heavy in { true, false } do
				for _, way in WAYS do
					table.clear(asked)
					local at = Vector3.new(0, 3, 0)
					FinisherFx.blow(race, at, Vector3.new(-3, 3, 0), way, Vector3.zero, 5.5, heavy)
					FinisherFx.ground(race, Vector3.zero, 6, heavy)
					FinisherFx.hold(race, at)
					check(`{race} {if heavy then "last" else "first"} blow`, race, heavy, on)
				end
			end
		end
	end
end

return {
	["every blow runs to its end and throws something"] = function()
		each(function(name)
			assert(#asked >= 3, `{name}: {#asked}`)
		end)
	end,
	["no ring, no crescent, nothing drawn"] = function()
		each(function(name)
			for _, one in asked do
				assert(not table.find(DRAWN, one.name), `{name}: Fx.{one.name}`)
			end
		end)
		-- nor a Beam of its own beside SkillFx: one without a picture is a flat fill
		local text = fs.readFile("src/client/FinisherFx.luau")
		for _, class in { "Beam", "Trail", "Part", "MeshPart" } do
			assert(not string.find(text, `Instance.new("{class}")`, 1, true), class)
		end
		assert(not string.find(text, "TEX.ring", 1, true))
	end,
	["a tear is a bundle of hairs, thin and gone at both ends, with the brush on every one"] = function()
		local tears = 0
		each(function(name, _, heavy)
			for _, one in asked do
				if one.name ~= "tear" then
					continue
				end
				tears += 1
				local at, t = one.args[1], one.args[2]
				assert(#t.hairs >= 2, name)
				local long = 0
				for i = 1, 20 do
					long += (at(i / 20) - at((i - 1) / 20)).Magnitude
				end
				for _, hair in t.hairs do
					assert(hair.wide <= long * 0.36, `{name}: {hair.wide} wide, {long} long`)
					local joints = Torn.joints(hair, t.rough or 0.25, math.random)
					for _, k in { 1, #joints } do
						assert(joints[k].clear > 0.99 and joints[k].wide < 0.01, name)
					end
				end
				assert(not heavy or (t.draw or 0.035) + (t.stay or 0.08) + (t.gone or 0.14) <= 0.5, name)
			end
		end)
		assert(tears > 0)
		local text = fs.readFile("src/client/SkillFx.luau")
		local from = string.find(text, "function Fx.tear", 1, true)
		local body = string.sub(text, from, string.find(text, "\nend\n", from, true))
		assert(string.find(body, "Fx.TEX.brush", 1, true))
	end,
	["the claws of Felyn are gone after 0.12 s, the ink of Umbral hangs"] = function()
		each(function(name, race, heavy)
			for _, one in asked do
				local t = one.args[2]
				if one.name == "tear" and race == "felyn" then
					assert(t.draw + t.stay + t.gone <= 0.1201, name)
				elseif one.name == "tear" and race == "umbral" and heavy then
					assert(t.stay >= 0.17, name)
				end
			end
		end)
	end,
	["the crescent of SkillFx is torn: every beam has the brush, and its lit side is no outline"] = function()
		local beams, frames = {}, {}
		local nothing = function() end
		local services = {
			RunService = {
				PreRender = {
					Connect = function(_, run)
						table.insert(frames, run)
						return { Disconnect = nothing }
					end,
				},
			},
			Debris = { AddItem = nothing },
			Players = { LocalPlayer = { GetAttribute = nothing } },
			ReplicatedStorage = {
				WaitForChild = function()
					return {
						FxMesh = {},
						Data = { BossFx = require("../src/shared/Data/BossFx") },
						Rules = { Torn = Torn },
					}
				end,
			},
		}
		local env = {
			game = {
				GetService = function(_, name)
					return services[name] or {}
				end,
			},
			workspace = { GetAttribute = nothing },
			require = function(what)
				return what
			end,
			Instance = {
				new = function(class)
					local made = { Emit = nothing, Destroy = nothing }
					if class == "Beam" then
						table.insert(beams, made)
					end
					return made
				end,
			},
		}
		for _, name in
			{ "CFrame", "Vector3", "Vector2", "Color3", "ColorSequence", "NumberRange", "NumberSequence", "Enum" }
		do
			env[name] = roblox[name]
		end
		env.NumberSequenceKeypoint = roblox.NumberSequenceKeypoint
		local Fx = luau.load(fs.readFile("src/client/SkillFx.luau"), { debugName = "SkillFx", environment = env })()
		local edge = Color3.new(1, 0, 1)
		local arc = { radius = 4, thick = 2.5, from = -110, to = 110, body = Color3.new(), edge = edge, stay = 0.1 }
		Fx.crescent(CFrame.new(0, 3, 0), arc)
		for _ = 1, 30 do
			for _, run in frames do
				run(1 / 60)
			end
		end
		assert(#beams > 40, #beams)
		for _, beam in beams do
			assert(beam.Texture == Fx.TEX.brush)
		end
		for _ = 1, 50 do
			for _, hair in Torn.bundle(2, 5, Color3.new(), edge, 0, math.random) do
				assert(hair.colour ~= edge or (hair.to or 1) - (hair.from or 0) < 0.5, "one lit line along all of it")
			end
		end
	end,
}
