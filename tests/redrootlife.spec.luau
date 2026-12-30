local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Life = require("../src/shared/Rules/RedrootLife")

local CFrame, Vector3, Instance = roblox.CFrame, roblox.Vector3, roblox.Instance

local function signal()
	local hooks = {}
	return {
		Connect = function(_, hook)
			table.insert(hooks, hook)
		end,
		Fire = function(_, ...)
			for _, hook in hooks do
				hook(...)
			end
		end,
	}
end

-- a part as the script sees one: plain fields, attributes and a name
local function part(name, position, attributes, model)
	return {
		Name = name,
		Parent = model,
		CFrame = CFrame.new(position),
		Position = position,
		Size = Vector3.new(4, 4, 4),
		Transparency = 0,
		IsA = function()
			return true
		end,
		GetAttribute = function(_, key)
			return (attributes or {})[key]
		end,
	}
end

-- runs the real client script against a stub engine; tagged is tag -> parts
local function run(tagged, level)
	local beat = signal()
	local eye = { CFrame = CFrame.new(0, 5, 0) }
	local player = { Character = nil }
	local mode = { level = level or "High" }
	local made = {}
	local none = signal()
	local services = {
		CollectionService = {
			GetTagged = function(_, tag)
				return tagged[tag] or {}
			end,
			GetInstanceAddedSignal = function()
				return none
			end,
			GetInstanceRemovedSignal = function()
				return none
			end,
		},
		Players = {
			GetPlayers = function()
				return { player }
			end,
		},
		ReplicatedStorage = {
			WaitForChild = function()
				return { Rules = { RedrootLife = "life" } }
			end,
		},
		RunService = { Heartbeat = beat },
	}
	local chunk = luau.load(fs.readFile("src/client/RedrootLife.client.luau"), {
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			script = {
				Parent = {
					WaitForChild = function()
						return "mode"
					end,
				},
			},
			require = function(what)
				return if what == "life" then Life else mode
			end,
			workspace = { CurrentCamera = eye },
			Instance = {
				new = function(class)
					local it = {
						ClassName = class,
						Destroy = function(self)
							self.gone = true
						end,
					}
					table.insert(made, it)
					return it
				end,
			},
			CFrame = CFrame,
			Vector3 = Vector3,
			Vector2 = roblox.Vector2,
			Color3 = roblox.Color3,
			ColorSequence = roblox.ColorSequence,
			NumberSequence = roblox.NumberSequence,
			NumberSequenceKeypoint = roblox.NumberSequenceKeypoint,
			NumberRange = roblox.NumberRange,
			Enum = roblox.Enum,
		},
	})
	chunk()
	return {
		player = player,
		mode = mode,
		made = made,
		step = function(seconds)
			for _ = 1, math.ceil(seconds * 30) do
				beat:Fire(1 / 30)
			end
		end,
		stand = function(position)
			player.Character = {
				FindFirstChild = function()
					return part("HumanoidRootPart", position)
				end,
			}
		end,
	}
end

local function flap()
	return part(
		"Nest_growth_egg0flap0",
		Vector3.new(0, 2, -30),
		{ Hinge = Vector3.new(0, 1, -30), Axis = Vector3.new(1, 0, 0), Opens = 40 }
	)
end

return {
	["the beat stays between rest and a small swell, and repeats"] = function()
		for i = 0, 300 do
			local t = i / 30
			local swell = Life.swell(t)
			assert(swell >= 1 and swell <= 1 + Life.SWELL + 1e-6, swell)
			assert(math.abs(swell - Life.swell(t + Life.BEAT_PERIOD)) < 1e-3)
		end
	end,

	["a sac opens near, holds in between and never passes its limit"] = function()
		assert(Life.wantsOpen(10, false))
		assert(not Life.wantsOpen(19, false))
		assert(Life.wantsOpen(19, true))
		assert(not Life.wantsOpen(30, true))
		assert(Life.step(38, true, 40, 1) == 40)
		assert(Life.step(2, false, 40, 1) == 0)
	end,

	["Low graphics switches it all off"] = function()
		assert(not Life.enabled("Low") and Life.enabled("Medium") and Life.enabled("High"))
		assert(Life.DRIPS.Low == 0 and Life.SPORES.Low == 0)
	end,

	["the script opens a flap for a player and shuts it when he leaves"] = function()
		local it = flap()
		local at = it.CFrame
		local world = run({ RedrootSac = { it } })
		world.stand(Vector3.new(0, 3, -24))
		world.step(2)
		assert((it.CFrame.Position - at.Position).Magnitude > 0.4, "did not open")
		world.stand(Vector3.new(0, 3, 300))
		world.step(4)
		assert((it.CFrame.Position - at.Position).Magnitude < 1e-3, "did not shut")
	end,

	["a web tears when its sac opens"] = function()
		local web = part("Nest_growth_egg0web", Vector3.new(0, 2, -30), { Tears = true })
		local world = run({ RedrootSac = { web } })
		world.stand(Vector3.new(0, 3, -26))
		world.step(2)
		assert(web.Transparency == 1)
	end,

	["the two meshes of a chamber swell together about one point"] = function()
		local model = {}
		local flesh = part("Heart_flesh_beat1", Vector3.new(0, 8, -20), nil, model)
		local veins = part("Heart_growth_beat1", Vector3.new(0, 10, -20), nil, model)
		local world = run({ RedrootBeat = { flesh, veins } })
		world.step(0.45)
		local k = flesh.Size.X / 4
		assert(k > 1.01, k)
		assert(math.abs((veins.CFrame.Position - flesh.CFrame.Position).Magnitude - 2 * k) < 1e-3)
	end,

	["at Low nothing moves and nothing is made, and what moved is put back"] = function()
		local it = part("Heart_flesh_beat1", Vector3.new(0, 8, -20), nil, {})
		local world = run({ RedrootBeat = { it } }, "Low")
		world.step(1)
		assert(it.Size.X == 4 and #world.made == 0)
		world.mode.level = "High"
		world.step(1)
		assert(#world.made > 0)
		world.mode.level = "Low"
		world.step(1)
		assert(it.Size.X == 4)
		for _, made in world.made do
			assert(made.ClassName ~= "PointLight" or made.gone)
		end
	end,

	["far away nothing runs"] = function()
		local it = part("Heart_flesh_beat1", Vector3.new(0, 8, -500), nil, {})
		local world = run({ RedrootBeat = { it } })
		world.step(1)
		assert(it.Size.X == 4 and #world.made == 0)
	end,
}
