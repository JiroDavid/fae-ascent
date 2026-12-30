-- somebody who is beaten keeps his body: it lies where he stood, on the ground, until he comes back
local Clips = require("../src/shared/Data/Clips/life") :: any
local Engine = require("./fake/engine")
local Rest = require("../src/shared/Rules/Rest")

local roblox = require("@lune/roblox")

local V = roblox.Vector3

-- the small engine does not know these
local function ready(char: any): any
	rawset(char, "ChildRemoved", Engine.instance("Folder").Event)
	rawset(char, "WaitForChild", function(_, name)
		return char:FindFirstChild(name)
	end)
	return char
end

-- a server whose world is flat at this height, or has no ground at all, and somebody standing or hanging in it
local function open(floor: number?, height: number?): (any, any)
	local walls = {
		sunk = function()
			return false
		end,
		hit = function(from, to)
			return if floor
					and from.Y >= floor
					and to.Y <= floor
				then { Position = V.new(from.X, floor, from.Z) }
				else nil
		end,
	}
	local server = Engine.server(Engine.world(), { stubs = { Walls = walls } })
	local player = server.join(1)
	local char = ready(player.Character)
	char.Humanoid.HipHeight = 2
	char.HumanoidRootPart.Size = V.new(2, 2, 1)
	char.HumanoidRootPart.CFrame = roblox.CFrame.new(5, height or 3, 7)
	server.service("BeatenService").start()
	return server, player
end

local function kill(player): (any, any)
	local char = player.Character
	char.Humanoid.Health = 0
	char.Humanoid.Died:Fire()
	return char, char.HumanoidRootPart
end

return {
	["a body stays in one piece and is nailed down where it fell"] = function()
		local _, player = open(0)
		local root = player.Character.HumanoidRootPart
		assert(player.Character.Humanoid.props.BreakJointsOnDeath == false and not root.props.Anchored)
		local char = kill(player)
		assert(root.Anchored == true and char:GetAttribute("BeatenAt") ~= nil)
		assert((root.CFrame.Position - V.new(5, 3, 7)).Magnitude < 0.01)
	end,
	["who is beaten in the air comes down and never goes through the floor"] = function()
		local _, player = open(0, 80)
		local _, root = kill(player)
		local last = 80
		for _ = 1, 240 do
			Engine.wait(1 / 60)
			local y = root.CFrame.Position.Y
			assert(y <= last + 1e-3 and y >= 3 - 1e-3, y)
			last = y
		end
		assert(math.abs(last - 3) < 1e-3)
		-- a server that hangs for a second
		assert(Rest.fall(80, 100, 3, 1) == 3)
	end,
	["the block body falls by itself, its root waits on the ground"] = function()
		local _, player = open(0, 80)
		player.Character:SetAttribute("Body6", "lock")
		local _, root = kill(player)
		assert(root.Anchored == true and math.abs(root.CFrame.Position.Y - 3) < 1e-3)
	end,
	["over nothing he goes on falling, the bottom of the world ends it"] = function()
		local _, player = open(nil)
		local _, root = kill(player)
		assert(not root.props.Anchored)
	end,
	["without a root nobody lives on"] = function()
		local _, player = open(0)
		local char = player.Character
		char.ChildRemoved:Fire(char.HumanoidRootPart)
		assert(char.Humanoid.Health == 0)
	end,
	["the old body goes when a new one comes"] = function()
		local server, player = open(0)
		local old = kill(player)
		local gone = false
		rawset(old, "parent", server.workspace)
		rawset(old, "Destroy", function()
			gone = true
		end)
		local new = ready(Engine.instance("Model", "Body"))
		local hum = Engine.instance("Humanoid")
		hum.Parent = new
		player.Character = new
		player.CharacterAdded:Fire(new)
		assert(gone and hum.props.BreakJointsOnDeath == false)
	end,
	["a dropped weapon lies on the floor and not in it"] = function()
		assert(math.abs(Rest.lift({ { x = 0, half = 0.2 }, { x = -0.43, half = 0.44 } }) - 0.87) < 1e-6)
		assert(Rest.dropped(-1, 0.3) == 0 and Rest.dropped(9, 0.3) == 1)
		local marks = Clips.beaten.marks
		assert(marks.drop < marks.knees and marks.ground < Clips.beaten.length)
	end,
}
