--!strict
-- the six block body, see client/Body6. Every player has a real R6 character, "r6", from his first spawn on: start()
-- puts one in StarterPlayer, and swap() replaces the body of anybody who was quicker than that. The people of the isles
-- and the dummies are built the same way. Nobody is ever R15, tests/onlysix.spec watches over that.
--   "r6"    a real R6 character. Unseen parts with the names and sizes of the R15 limbs ride on its six blocks, so
--           armour, belts, weapons and effects that ask for a limb still find one
-- It gets a grip for each hand, an unseen part on a joint of its own, and the weapon is welded to that.
local Players = game:GetService("Players")
local StarterPlayer = game:GetService("StarterPlayer")

local SixBody = {}

type Ride = { on: string, at: Vector3, size: Vector3 }
-- where the pieces of an R15 body are in a block, the same numbers as ON in MobWear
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

function SixBody.wanted(_player: Player): string
	return "r6"
end

function SixBody.start()
	local ok, made = pcall(function()
		return Players:CreateHumanoidModelFromDescriptionAsync(
			Instance.new("HumanoidDescription"),
			Enum.HumanoidRigType.R6
		)
	end)
	if not ok then
		warn(`SixBody: {made}`)
		return
	end
	local model = made :: Model
	model.Name = "StarterCharacter"
	model.PrimaryPart = model:FindFirstChild("HumanoidRootPart") :: BasePart
	model.Parent = StarterPlayer
end

local function isSix(char: Model): boolean
	local hum = char:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.RigType == Enum.HumanoidRigType.R6
end

-- an R15 character becomes an R6 one. True when it did: the new one arrives by CharacterAdded
function SixBody.swap(player: Player, char: Model): boolean
	if isSix(char) then
		return false
	end
	local ok, made = pcall(function()
		local desc = Players:GetHumanoidDescriptionFromUserIdAsync(math.max(player.UserId, 1))
		return Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R6)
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

-- a body made here for somebody who is no player, standing at the origin and held by its root
function SixBody.make(desc: HumanoidDescription): Model
	local model = Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R6)
	model.PrimaryPart = model:FindFirstChild("HumanoidRootPart") :: BasePart
	SixBody.fit(model, "r6")
	return model
end

-- what rides on the blocks can be seen where a colour of its own is wanted: hands of skin, or the top of the trousers
function SixBody.show(char: Model, name: string, colour: Color3)
	local part = char:FindFirstChild(name)
	if part and part:IsA("BasePart") then
		part.Color, part.Transparency, part.CastShadow = colour, 0, true
		part.Material = Enum.Material.SmoothPlastic
		-- a hair wider than the block, or the two flicker
		part.Size = RIDES[name].size + Vector3.new(0.02, 0.02, 0.02)
	end
end

-- the grips, and what rides on the blocks. Before the armour and the weapon are put on
function SixBody.fit(char: Model, kind: string?)
	if not kind then
		return
	end
	if not isSix(char) then
		warn(`SixBody: {char.Name} is not R6`)
		return
	end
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
	local torso = char:FindFirstChild("Torso") :: BasePart
	for side, x in { Right = 1.5, Left = -1.5 } do
		if not char:FindFirstChild(side .. "Grip") then
			local grip = unseen(side .. "Grip", Vector3.new(0.2, 0.2, 0.2))
			local joint = Instance.new("Motor6D")
			joint.Name = side .. "GripJoint"
			joint.Part0, joint.Part1 = torso, grip
			joint.C0 = CFrame.new(x, -0.8, 0)
			grip.CFrame = torso.CFrame * joint.C0
			joint.Parent = grip
			grip.Parent = char
		end
	end
	char:SetAttribute("Body6", kind)
end

return SixBody
