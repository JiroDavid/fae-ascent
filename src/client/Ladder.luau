--!strict
-- ladders: walk into one to go up
local CollectionService = game:GetService("CollectionService")

local Ladder = {}

local ladders: { [Instance]: boolean } = {}
CollectionService:GetInstanceAddedSignal("Ladder"):Connect(function(ladder)
	ladders[ladder] = true
end)
CollectionService:GetInstanceRemovedSignal("Ladder"):Connect(function(ladder)
	ladders[ladder] = nil
end)
for _, ladder in CollectionService:GetTagged("Ladder") do
	ladders[ladder] = true
end

-- true while a ladder carries the body
function Ladder.step(root: BasePart, hum: Humanoid, dt: number): boolean
	if hum.MoveDirection.Magnitude < 0.1 then
		return false
	end
	local on = false
	for tagged in ladders do
		local ladder = tagged :: BasePart
		local at = ladder.CFrame:PointToObjectSpace(root.Position)
		-- it lets go a little above the top, so you clear the deck edge
		local near = math.abs(at.X) < 2.2 and math.abs(at.Z) < 2.5 and math.abs(at.Y) < ladder.Size.Y / 2 + 3
		local side = if at.Z < 0 then -1 else 1
		if near and hum.MoveDirection:Dot(ladder.CFrame.LookVector * side) > 0.3 then
			-- hold the body against the rungs, or walking carries it straight through
			local held = ladder.CFrame * CFrame.new(at.X, at.Y + 20 * dt, side * 1.3)
			root.CFrame = root.CFrame.Rotation + held.Position
			root.AssemblyLinearVelocity = Vector3.new(0, 20, 0)
			hum:ChangeState(Enum.HumanoidStateType.Climbing)
			on = true
		end
	end
	return on
end

return Ladder
