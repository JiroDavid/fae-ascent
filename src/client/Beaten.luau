--!strict
-- a body that is beaten, your own or somebody else's: it goes to its knees and falls, and the weapon drops out of the
-- hand and lies beside it. Everybody works this out from the moment it happened (BeatenAt, see BeatenService).
-- The six block body falls by itself instead, see Ragdoll6
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clips = require(Shared.Data.Clips.life) :: any
local Clip = require(Shared.Rules.Clip)
local Rest = require(Shared.Rules.Rest)
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))
local Ragdoll6 = require(script.Parent:WaitForChild("Ragdoll6"))

local Beaten = {}

type Piece = { weld: Weld, from: CFrame, to: CFrame }
type Fallen = { began: number, pieces: { Piece }?, still: boolean }
local fallen: { [Model]: Fallen } = {}

local clip = Clip.decode(Clips.beaten)
local DROP: number = Clips.beaten.marks.drop
-- seconds from the hand to the ground
local FALL = 0.32
-- where it comes to rest, as seen from the root: beside him and turned a little outwards
local SIDE, AHEAD, TURN = 2.3, -0.6, math.rad(14)
-- the ground under a root, the clips are drawn with it there
local FLOOR = -3
-- the joints of a body that shows a pose of its own
local NONE: ClipPlayer.Turns = {}

-- the weapon leaves the hand and hangs on the root from here on
local function release(char: Model, root: BasePart): { Piece }
	local byHand: { [BasePart]: { BasePart } } = {}
	for _, part in char:GetChildren() do
		local weld = part:FindFirstChildOfClass("Weld")
		local hand = weld and weld.Part0
		if part:IsA("BasePart") and (part.Name == "Weapon" or part.Name == "Blade") and hand then
			byHand[hand] = byHand[hand] or {}
			table.insert(byHand[hand], part)
		end
	end
	local out: { Piece } = {}
	for hand, parts in byHand do
		local boxes: { Rest.Box } = {}
		for _, part in parts do
			if part.Name == "Weapon" then
				local at, half = (part:FindFirstChildOfClass("Weld") :: Weld).C0, part.Size / 2
				table.insert(boxes, {
					x = at.X,
					half = math.abs(at.XVector.X) * half.X
						+ math.abs(at.YVector.X) * half.Y
						+ math.abs(at.ZVector.X) * half.Z,
				})
			end
		end
		local side = if hand.Name == "LeftHand" then -1 else 1
		-- the x of the hand points up
		local rest = CFrame.new(SIDE * side, FLOOR + Rest.lift(boxes), AHEAD)
			* CFrame.Angles(0, -TURN * side, 0)
			* CFrame.Angles(0, 0, math.pi / 2)
		for _, part in parts do
			local weld = part:FindFirstChildOfClass("Weld") :: Weld
			local offset = weld.C0
			local from = root.CFrame:ToObjectSpace(hand.CFrame) * offset
			weld.Part0, weld.C0 = root, from
			table.insert(out, { weld = weld, from = from, to = rest * offset })
		end
	end
	return out
end

-- the pose of a body that is beaten, once a step
function Beaten.pose(char: Model, root: BasePart, weapon: string?): ClipPlayer.Turns
	local known = fallen[char]
	if not known then
		-- who comes by later finds him lying
		local at = char:GetAttribute("BeatenAt") :: number?
		local late = if at then workspace:GetServerTimeNow() - at else 0
		known = { began = os.clock() - (if late > 0.5 then late else 0), pieces = nil, still = false }
		fallen[char] = known :: Fallen
		char.Destroying:Once(function()
			fallen[char] = nil
		end)
	end
	local one = known :: Fallen
	local t = os.clock() - one.began
	if Ragdoll6.player(char, root, weapon, t) then
		return NONE
	end
	-- claws are strapped to the hands
	if t >= DROP and not one.pieces then
		one.pieces = if weapon == "claws" then {} else release(char, root)
	end
	if one.pieces and not one.still then
		local x = Rest.dropped(t - DROP, FALL)
		for _, piece in one.pieces do
			piece.weld.C0 = piece.from:Lerp(piece.to, x)
		end
		one.still = x >= 1
	end
	local turns = ClipPlayer.sample(clip, math.min(t, clip.length))
	return if weapon == "lute" then MoveSampler.mirror(turns) else turns
end

return Beaten
