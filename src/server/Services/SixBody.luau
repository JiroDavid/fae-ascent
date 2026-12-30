--!strict
-- the six block body, see client/Body6. Everybody has "lock". In the lab the attribute Body6 of a player (LabBody remote)
-- says which he gets:
--   "r6"    a real R6 character. Unseen parts with the names and sizes of the R15 limbs ride on its six blocks, so
--           armour, belts, weapons and effects that ask for a limb still find one
--   "lock"  his R15 character, whose limbs the client holds stiff
-- Both get a grip for each hand, an unseen part on a joint of its own, and the weapon is welded to that.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Features = require(ReplicatedStorage.Shared.Features)

local SixBody = {}

type Ride = { on: string, at: Vector3, size: Vector3 }
-- where the pieces of an R15 body are in a block, the same numbers as put() in client/Body6
local RIDES: { [string]: Ride } = {
	UpperTorso = { on = "Torso", at = Vector3.new(0, 0.2, 0), size = Vector3.new(2, 1.6, 1) },
	LowerTorso = { on = "Torso", at = Vector3.new(0, -0.8, 0), size = Vector3.new(2, 0.4, 1) },
}
for _, side in { "Right", "Left" } do
	local arm, leg = side .. " Arm", side .. " Leg"
	RIDES[side .. "UpperArm"] = { on = arm, at = Vector3.new(0, 0.3687, 0), size = Vector3.new(1, 1.169, 1) }
	RIDES[side .. "LowerArm"] = { on = arm, at = Vector3.new(0, -0.2241, 0), size = Vector3.new(1, 1.052, 1) }
	RIDES[side .. "Hand"] = { on = arm, at = Vector3.new(0, -0.85, 0), size = Vector3.new(1.02, 0.32, 1.02) }
	RIDES[side .. "UpperLeg"] = { on = leg, at = Vector3.new(0, 0.5792, 0), size = Vector3.new(1, 1.217, 1) }
	RIDES[side .. "LowerLeg"] = { on = leg, at = Vector3.new(0, -0.2009, 0), size = Vector3.new(1, 1.193, 1) }
	RIDES[side .. "Foot"] = { on = leg, at = Vector3.new(0, -0.85, 0), size = Vector3.new(1, 0.3, 1) }
end

local function unseen(name: string, size: Vector3): Part
	local part = Instance.new("Part")
	part.Name, part.Size, part.Transparency = name, size, 1
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.Massless, part.CastShadow = true, false
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	return part
end

function SixBody.wanted(player: Player): string?
	if not Features.Lab then
		return "lock"
	end
	local kind = player:GetAttribute("Body6")
	return if kind == "r6" or kind == "lock" then kind else nil
end

local function isSix(char: Model): boolean
	local hum = char:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.RigType == Enum.HumanoidRigType.R6
end

-- the player's body becomes the other kind of rig. True when it did: the new one arrives by CharacterAdded
function SixBody.swap(player: Player, char: Model): boolean
	local six = SixBody.wanted(player) == "r6"
	if isSix(char) == six then
		return false
	end
	local rig = if six then Enum.HumanoidRigType.R6 else Enum.HumanoidRigType.R15
	local ok, made = pcall(function()
		local desc = Players:GetHumanoidDescriptionFromUserIdAsync(math.max(player.UserId, 1))
		return Players:CreateHumanoidModelFromDescriptionAsync(desc, rig)
	end)
	if not ok or player.Character ~= char then
		warn(`SixBody: {made}`)
		return false
	end
	local model = made :: Model
	model.Name = player.Name
	-- an R6 model is held by its head otherwise, and everything here goes by the root
	model.PrimaryPart = model:FindFirstChild("HumanoidRootPart") :: BasePart
	model:PivotTo(char:GetPivot())
	player.Character = model
	model.Parent = workspace
	char:Destroy()
	return true
end

-- the grips, and what rides on the blocks. Before the armour and the weapon are put on
function SixBody.fit(char: Model, kind: string?)
	if not kind then
		return
	end
	local six = isSix(char)
	if six then
		local head = char:FindFirstChild("Head")
		if head then
			-- the block is wider than the head that is seen
			head:SetAttribute("Seen", Vector3.new(1.2, 1.2, 1.2))
		end
		for name, ride in RIDES do
			local block = char:FindFirstChild(ride.on) :: BasePart?
			if block and not char:FindFirstChild(name) then
				local part = unseen(name, ride.size)
				part.CFrame = block.CFrame * CFrame.new(ride.at)
				local weld = Instance.new("Weld")
				weld.Part0, weld.Part1, weld.C0 = block, part, CFrame.new(ride.at)
				weld.Parent = part
				part.Parent = char
			end
		end
	end
	local torso = char:FindFirstChild(if six then "Torso" else "UpperTorso") :: BasePart
	for side, x in { Right = 1.5, Left = -1.5 } do
		if not char:FindFirstChild(side .. "Grip") then
			local grip = unseen(side .. "Grip", Vector3.new(0.2, 0.2, 0.2))
			local joint = Instance.new("Motor6D")
			joint.Name = side .. "GripJoint"
			joint.Part0, joint.Part1 = torso, grip
			joint.C0 = CFrame.new(x, if six then -0.8 else -1, 0)
			grip.CFrame = torso.CFrame * joint.C0
			joint.Parent = grip
			grip.Parent = char
		end
	end
	char:SetAttribute("Body6", kind)
end

return SixBody
