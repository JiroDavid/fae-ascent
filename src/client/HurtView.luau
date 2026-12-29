--!strict
-- your own body being hit: a thin wash along the edges of the screen, a jolt from the side it came from and the stagger.
-- The lost piece of the health bar is Hud.client's. MobView sets HurtFrom, HurtBlow, HurtStagger and HurtAt on
-- the player when the server says so; Combat.client asks for the pose. No red picture, no blood.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Flinch = require(Shared.Rules.Flinch)
local Rig = require(script.Parent:WaitForChild("Rig"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local HurtView = {}

local player = Players.LocalPlayer
local make = Theme.make

export type Blow = { side: Flinch.Side, at: number, length: number, heavy: boolean, way: Vector3 }
local blow: Blow? = nil
local told: { (Blow) -> () } = {}

-- calls back for every blow of an enemy that reached you
function HurtView.onHit(run: (Blow) -> ())
	table.insert(told, run)
end

-- true while the blow still holds the body: nothing new may start
function HurtView.staggered(): boolean
	if player:GetAttribute("Down") then
		return true
	end
	local at = player:GetAttribute("HurtAt") :: number?
	return at ~= nil and os.clock() - at < ((player:GetAttribute("HurtStagger") or 0) :: number)
end

-- the blow that shows on the body right now, and how much of it
local function showing(): (Blow?, number)
	local b = blow
	if not b then
		return nil, 0
	end
	-- the curve is made for a flinch, a stagger runs through it slower
	return b, Flinch.lean((os.clock() - b.at) * Flinch.LENGTH / b.length)
end

function HurtView.shows(): boolean
	local _, e = showing()
	return e > 0
end

local function add(hand: { any }, x: number, y: number, z: number): { any }
	local at = hand[1]
	return { { at[1] + x, at[2] + y, at[3] + z }, hand[2], hand[3] }
end

-- the whole body giving way, made out of the stance it was in. The feet are planted again by Rig, a heavy blow takes one
-- foot back
function HurtView.pose(rig: Rig.Rig, guard: any): Rig.Pose?
	local b, e = showing()
	if not b or e <= 0 then
		return nil
	end
	local big = if b.heavy then 1 else 0.55
	-- away from the blow, as the body sees it
	local x, z = b.way.X * e * big, b.way.Z * e * big
	local key = table.clone(guard)
	local body, chest = table.clone(guard.body), table.clone(guard.chest)
	body[1] += x * 0.7
	body[2] -= 0.35 * e * big
	body[3] += z * 0.7
	body[4] += z * 14
	body[6] -= x * 14
	chest[1] += z * 24
	chest[2] += x * 22
	chest[3] -= x * 18
	key.body, key.chest = body, chest
	key.right = add(guard.right, 0.35 * e * big + x * 0.5, 0.3 * e * big, z * 0.6)
	key.left = add(guard.left, -0.35 * e * big + x * 0.5, 0.35 * e * big, z * 0.6)
	if b.heavy then
		-- the foot on the far side catches the weight
		local name = if x > 0 or (math.abs(x) < 0.3 and z > 0) then "rightFoot" else "leftFoot"
		local foot = table.clone(guard[name])
		foot[1] += x * 1.1
		foot[2] += z * 1.1
		foot[3] = (foot[3] or 0) + 0.25 * math.sin(math.pi * e) * e
		key[name] = foot
	end
	return Rig.pose(rig, key)
end

-- the same over a swing that goes on: only the upper body is pushed, after the joints were written
function HurtView.bend(rig: Rig.Rig)
	local b, e = showing()
	if not b or e <= 0 then
		return
	end
	local big = if b.heavy then 1 else 0.6
	local x, z = b.way.X * e * big, b.way.Z * e * big
	local waist, neck = rig.joints.Waist.instance, rig.joints.Neck.instance
	waist.Transform *= CFrame.Angles(math.rad(z * 20), 0, math.rad(-x * 18))
	neck.Transform *= CFrame.Angles(math.rad(-z * 14), 0, math.rad(x * 10))
end

-- when the server could not say from where: the nearest enemy that is close enough to have done it
local function guess(root: BasePart): Vector3
	local best, near = root.Position + root.CFrame.LookVector, 26
	local folder = workspace:FindFirstChild("Mobs")
	for _, model in if folder then folder:GetChildren() else {} do
		local other = model:FindFirstChild("HumanoidRootPart")
		if other and other:IsA("BasePart") and (other.Position - root.Position).Magnitude < near then
			best, near = other.Position, (other.Position - root.Position).Magnitude
		end
	end
	return best
end

local washed, washPower = -math.huge, 0
local JOLT: { [string]: { number } } =
	{ front = { 1.5, 0, 0.3 }, back = { -1.5, 0, -0.3 }, left = { 0.3, -1.3, 1 }, right = { 0.3, 1.3, -1 } }

local function hit()
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	local from = player:GetAttribute("HurtFrom")
	local place = if typeof(from) == "Vector3" then from else guess(root)
	local rel = root.CFrame:PointToObjectSpace(place) * Vector3.new(1, 0, 1)
	rel = if rel.Magnitude > 0.1 then rel.Unit else -Vector3.zAxis
	local heavy = player:GetAttribute("HurtBlow") == "heavy"
	local side = Flinch.side(rel.X, rel.Z)
	local stagger = (player:GetAttribute("HurtStagger") or 0) :: number
	local new: Blow = {
		side = side,
		at = os.clock(),
		length = math.max(Flinch.LENGTH, stagger),
		heavy = heavy,
		way = -rel,
	}
	blow = new
	local jolt, size = JOLT[side], if heavy then 1.6 else 1
	ShoulderCamera.punch(jolt[1] * size, jolt[2] * size, jolt[3] * size)
	ShoulderCamera.trauma(if heavy then 0.6 else 0.45)
	washed, washPower = os.clock(), math.max(washPower, if heavy then 0.9 else 0.6)
	for _, run in told do
		task.spawn(run, new)
	end
end

function HurtView.start()
	local gui = make("ScreenGui", {
		Name = "HurtWash",
		ResetOnSpawn = false,
		DisplayOrder = 1,
		ScreenInsets = Enum.ScreenInsets.None,
		Enabled = false,
	}, player:WaitForChild("PlayerGui"))
	local edges: { Frame } = {}
	-- thin bands, the middle of the picture stays clean
	for _, band in { { 0, 0, 1, 0.09, 90 }, { 0, 0.91, 1, 0.09, 270 }, { 0, 0, 0.06, 1, 0 }, { 0.94, 0, 0.06, 1, 180 } } do
		local edge = make("Frame", {
			Position = UDim2.fromScale(band[1], band[2]),
			Size = UDim2.fromScale(band[3], band[4]),
			BorderSizePixel = 0,
			BackgroundColor3 = Theme.danger,
			BackgroundTransparency = 1,
			Active = false,
		}, gui)
		make("UIGradient", {
			Rotation = band[5],
			Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.1),
				NumberSequenceKeypoint.new(0.4, 0.7),
				NumberSequenceKeypoint.new(1, 1),
			}),
		}, edge)
		table.insert(edges, edge)
	end

	local last = 1

	player:GetAttributeChangedSignal("HurtAt"):Connect(hit)
	RunService.PreRender:Connect(function()
		local now = os.clock()
		local char = player.Character
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		local share = if hum then math.clamp(hum.Health / math.max(hum.MaxHealth, 1), 0, 1) else 0
		-- fire and poison hurt without a blow
		if share < last - 0.004 and now - washed > 0.15 then
			washed, washPower = now, math.max(washPower, Flinch.strength(last - share) * 0.6)
		end
		last = share

		local wash = Flinch.wash(now - washed)
		if wash <= 0 and now - washed > Flinch.PEAK then
			washPower = 0
		end
		local on = wash > 0 and player:GetAttribute("Effects") ~= false
		if gui.Enabled ~= on then
			gui.Enabled = on
		end
		if on then
			for _, edge in edges do
				edge.BackgroundTransparency = 1 - wash * washPower
			end
		end
	end)
end

return HurtView
