--!strict
-- the last word on the joints of your own body. Combat.client, Explore.client and the Animator write them as before;
-- after all of them this asks Rules/BodyOwner whose turn it is, puts the pose of the movement on when it is ours, and
-- blends every change of owner from the pose that was on screen.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local BodyPose = {}

local player = Players.LocalPlayer

-- the engine does not promise in which order the handlers of an event run. One is connected before every other script
-- and one after them, and whichever of the two turned out to run last does the work, so nobody writes after it
local run: ((number) -> ())? = nil
-- makes six blocks out of the fifteen joints of bodies that have only six
local settle: (number) -> () = function() end
local last, seen = 1, 1
local function call(which: number, dt: number)
	seen = which
	if which == last and run then
		run(dt)
		settle(dt)
	end
end
RunService.PreSimulation:Connect(function(dt: number)
	call(1, dt)
end)
local late: RBXScriptConnection? = nil
local function connectLate()
	if late then
		late:Disconnect()
	end
	late = RunService.PreSimulation:Connect(function(dt: number)
		call(2, dt)
	end)
end
-- scripts on a slow machine may still be loading, so it moves to the back of the row a few times
for _, wait in { 0, 3, 10, 30 } do
	task.delay(wait, connectLate)
end

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local BodyOwner = require(Shared.Rules.BodyOwner)
local Clip = require(Shared.Rules.Clip)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local Rig = require(script.Parent:WaitForChild("Rig"))

local rig: Rig.Rig? = nil
local rigOf: Model? = nil
local watch: RBXScriptConnection? = nil
local retry = 0
-- what the joints were set to when the last frame was drawn
local drawn: ClipPlayer.Turns = {}
local from: ClipPlayer.Turns = {}
local age, length = 0, 0

BodyPose.owner = "ground" :: BodyOwner.Owner

-- the attack and the ground may have clips of their own for a six block body, all others are worked out
local OWN = { attack = true, recover = true, ground = true }
settle = function(dt: number)
	local mine = rig
	if mine then
		Body6.finish(mine, dt, not OWN[BodyPose.owner], BodyPose.owner == "roll")
	end
	Body6.others(rigOf, dt)
end

function BodyPose.rig(): Rig.Rig?
	return rig
end

-- the owner stays but its pose jumps: a mantle out of a hang, one roll after another
function BodyPose.cut(time: number)
	from, age, length = table.clone(drawn), 0, time
end

RunService.PostSimulation:Connect(function()
	last = seen
	local now = rig
	if now then
		for _, name in Clip.JOINTS do
			drawn[name] = now.joints[name].instance.Transform
		end
	end
end)

local function find(char: Model, dt: number)
	if rigOf ~= char then
		rig, rigOf, retry = nil, char, 0
		table.clear(drawn)
		table.clear(from)
		if watch then
			watch:Disconnect()
		end
		-- a new race or outfit swaps the joints for new ones
		watch = char.DescendantAdded:Connect(function(d)
			if d:IsA("Attachment") or d:IsA("AnimationConstraint") or d:IsA("Motor6D") then
				rig, retry = nil, 0
			end
		end)
	end
	if not rig then
		retry -= dt
		if retry <= 0 then
			rig, retry = Rig.new(char), 0.25
		end
	end
end

-- claims says who wants the body now, draw gives the pose of an owner that belongs to the movement: every joint, some
-- of them, or nothing when others draw it
function BodyPose.start(claims: () -> BodyOwner.Claims, draw: (BodyOwner.Owner, Rig.Rig, number) -> ClipPlayer.Turns?)
	run = function(dt: number)
		local char = player.Character
		if not char then
			return
		end
		find(char, dt)
		local body = rig
		if not body then
			return
		end
		local owner = BodyOwner.pick(claims())
		if owner ~= BodyPose.owner then
			BodyPose.owner = owner
			BodyPose.cut(BodyOwner.blend(owner))
		end
		local goal = draw(owner, body, dt)
		age += dt
		local x = if length > 0 then math.clamp(age / length, 0, 1) else 1
		if x >= 1 and not goal then
			return
		end
		x = x * x * (3 - 2 * x)
		for _, name in Clip.JOINTS do
			local joint = body.joints[name].instance
			local before = from[name]
			local want = goal and goal[name]
			if x < 1 and before then
				joint.Transform = before:Lerp(want or joint.Transform, x)
			elseif want then
				joint.Transform = want
			end
		end
	end
end

return BodyPose
