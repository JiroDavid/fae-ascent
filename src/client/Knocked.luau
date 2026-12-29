--!strict
-- a body that a heavy blow has thrown to the ground, your own or somebody else's: the ground takes his feet away
-- backwards, he falls on his front, pushes himself up and stands. KnockService says who, and where he comes to lie.
-- Your own body is moved by Movement.client
local Players = game:GetService("Players")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clips = require(Shared.Data.Clips.life) :: any
local Clip = require(Shared.Rules.Clip)
local Knock = require(Shared.Rules.Knock)
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))

local Knocked = {}

export type Fall = {
	began: number,
	-- where the root comes to rest, and the way he looks: at whoever struck him
	to: Vector3,
	toward: Vector3,
	-- he pressed roll or jump: up at once
	wish: boolean,
	mine: boolean,
}
local falls: { [Model]: Fall } = {}
local player = Players.LocalPlayer
local fall, rise = Clip.decode(Clips.knocked), Clip.decode(Clips.rise_up)

function Knocked.stop(char: Model)
	local one = falls[char]
	if one then
		falls[char] = nil
		if one.mine then
			player:SetAttribute("Down", nil)
		end
	end
end

function Knocked.begin(char: Model?, to: Vector3, toward: Vector3)
	if not char then
		return
	end
	if not falls[char] then
		char.Destroying:Once(function()
			Knocked.stop(char)
		end)
	end
	local mine = char == player.Character
	falls[char] = { began = os.clock(), to = to, toward = toward, wish = false, mine = mine }
	if mine then
		-- HurtView.staggered asks for it: no blow, no shield and no shot until he stands
		player:SetAttribute("Down", true)
	end
end

function Knocked.of(char: Model): (Fall?, number)
	local one = falls[char]
	if not one then
		return nil, 0
	end
	local t = os.clock() - one.began
	if t >= Knock.LIES + rise.length then
		Knocked.stop(char)
		return nil, 0
	end
	return one, t
end

function Knocked.pose(char: Model, weapon: string?): ClipPlayer.Turns?
	local one, t = Knocked.of(char)
	if not one then
		return nil
	end
	local turns = if t < Knock.LIES then ClipPlayer.sample(fall, t) else ClipPlayer.sample(rise, t - Knock.LIES)
	return if weapon == "lute" then MoveSampler.mirror(turns) else turns
end

return Knocked
