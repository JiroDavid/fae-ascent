--!strict
-- how any body looks in an act of Rules/Act, your own (Acts) or somebody else's (OtherPlayers): the clip over it, what
-- it holds, and its weapon out of the way
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clips = require(Shared.Data.Clips.life) :: any
local Act = require(Shared.Rules.Act)
local Clip = require(Shared.Rules.Clip)
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))
local Rig = require(script.Parent:WaitForChild("Rig"))

local ActBody = {}

export type Playing = { name: string, time: number, rate: number }
export type Body = {
	char: Model,
	-- the weapon parts that are out of sight, and their lights and glints, to be lit again
	away: { [BasePart]: boolean },
	dimmed: { Instance },
	prop: Folder?,
	propName: string?,
	-- the arm, chest and head of what was shown last, and how much of it
	arm: Playing?,
	much: number,
}

local ARM = { "Shoulder", "Elbow", "Wrist" }
local IN, OUT = 0.14, 0.18

local clips: { [string]: Clip.Clip } = {}
function ActBody.clip(name: string): Clip.Clip
	local clip = clips[name] or Clip.decode(Clips[name])
	clips[name] = clip
	return clip
end
function ActBody.mark(name: string, what: string): number?
	local marks = Clips[name].marks
	return marks and marks[what]
end
local mark = ActBody.mark

function ActBody.new(char: Model): Body
	return { char = char, away = {}, dimmed = {}, prop = nil, propName = nil, arm = nil, much = 0 }
end

-- how fast a loop runs along with the body
function ActBody.rate(name: string, velocity: Vector3): number
	if name == "swim" then
		return math.clamp(velocity.Magnitude / Clips.swim.speed, 0.5, 1.5)
	elseif name == "climb" then
		return math.clamp(math.abs(velocity.Y) * ActBody.clip("climb").length / Clips.climb.climb, 0.4, 2)
	end
	return 1
end

---------------------------------------------------------------- what he holds, and the weapon that is out of the way

-- on: the hand that works, the free one, or the ground in front of him (from the root). Left out it is the free hand of
-- an act of the arm and the working one of the others
type Piece = {
	size: Vector3,
	at: CFrame,
	colour: Color3,
	material: Enum.Material?,
	shape: Enum.PartType?,
	on: ("tool" | "free" | "ground")?,
}
local WOOD, IRON = Color3.fromRGB(110, 78, 52), Color3.fromRGB(112, 116, 124)
local HEMP, HOT = Color3.fromRGB(176, 160, 126), Color3.fromRGB(255, 128, 48)
-- a cylinder lies along its x, what a hand holds points along -z
local ALONG = CFrame.Angles(0, math.pi / 2, 0)
local ROUND = Enum.PartType.Cylinder
local METAL = Enum.Material.Metal
local function piece(x, y, z, at: CFrame, colour: Color3, material: Enum.Material?, on: any): Piece
	return { size = Vector3.new(x, y, z), at = at, colour = colour, material = material, on = on }
end
local function rod(length: number, wide: number, at: CFrame, colour: Color3, on: any): Piece
	return { size = Vector3.new(length, wide, wide), at = at * ALONG, colour = colour, shape = ROUND, on = on }
end
-- the hoop of the net hangs off the end of its haft
local HOOP = -3.9
local PROPS: { [string]: { Piece } } = {
	cup = {
		rod(0.8, 0.56, CFrame.new(0, 0, -0.4), WOOD),
		rod(0.1, 0.62, CFrame.new(0, 0, -0.7), IRON),
	},
	bread = { piece(0.38, 0.34, 0.62, CFrame.new(0, 0, -0.4), Color3.fromRGB(196, 146, 86)) },
	pickaxe = {
		rod(3.4, 0.24, CFrame.new(0, 0, -1.2), WOOD),
		piece(0.24, 2, 0.32, CFrame.new(0, 0, -2.7), IRON, METAL),
	},
	hammer = {
		rod(1.7, 0.2, CFrame.new(0, 0, -0.5), WOOD),
		piece(0.4, 0.8, 0.4, CFrame.new(0, 0, -1.25), IRON, METAL),
		-- the piece he works on, hot at the end
		piece(0.16, 0.16, 0.9, CFrame.new(0, 0, -0.55), IRON, METAL, "free"),
		piece(0.2, 0.18, 0.5, CFrame.new(0, 0, -1.2), HOT, Enum.Material.Neon, "free"),
		piece(0.9, 1.35, 0.9, CFrame.new(0.05, -2.32, -2.5), WOOD, Enum.Material.Wood, "ground"),
		piece(0.55, 0.4, 0.55, CFrame.new(0.05, -1.45, -2.5), IRON, METAL, "ground"),
		piece(1.5, 0.35, 0.65, CFrame.new(0.05, -1.08, -2.5), IRON, METAL, "ground"),
	},
	net = {
		rod(3.6, 0.17, CFrame.new(0, 0, -1.3), WOOD),
		piece(0.12, 0.12, 1.5, CFrame.new(0.7, 0, HOOP), WOOD),
		piece(0.12, 0.12, 1.5, CFrame.new(-0.7, 0, HOOP), WOOD),
		piece(1.5, 0.12, 0.12, CFrame.new(0, 0, HOOP + 0.75), WOOD),
		piece(1.5, 0.12, 0.12, CFrame.new(0, 0, HOOP - 0.75), WOOD),
		{
			size = Vector3.new(1.3, 0.55, 1.3),
			at = CFrame.new(0, -0.3, HOOP),
			colour = HEMP,
			material = Enum.Material.Fabric,
		},
	},
	carrot = { piece(0.28, 0.28, 0.95, CFrame.new(0, 0, -0.4), Color3.fromRGB(226, 126, 44)) },
	copper_ore = {
		piece(0.65, 0.55, 0.65, CFrame.new(0, 0, -0.45), Color3.fromRGB(184, 115, 51), Enum.Material.Slate),
	},
	-- in the net
	river_fish = {
		piece(0.28, 0.42, 1, CFrame.new(0, 0.12, HOOP) * CFrame.Angles(0, 0.7, 0), Color3.fromRGB(120, 160, 176)),
	},
}
-- what comes out of it, in the hand once it is done
local CATCH: { [string]: string } = {}
for item, name in Act.GATHER do
	CATCH[name] = item
end

local near = RaycastParams.new()
near.FilterType = Enum.RaycastFilterType.Exclude
near.RespectCanCollide = true

local function hold(body: Body, names: { string }, free: string, other: string, armed: boolean)
	local key = if #names > 0 then table.concat(names, " ") .. free else nil
	if body.propName == key then
		return
	end
	body.propName = key
	if body.prop then
		body.prop:Destroy()
		body.prop = nil
	end
	if not key then
		return
	end
	local char = body.char
	local hands: { [string]: Instance? } = {
		free = char:FindFirstChild(free .. "Hand"),
		tool = char:FindFirstChild(other .. "Hand"),
		ground = char:FindFirstChild("HumanoidRootPart"),
	}
	-- the block does not stand in a counter or a wall
	local root = hands.ground
	if root and root:IsA("BasePart") then
		near.FilterDescendantsInstances = { char }
		if workspace:Raycast(root.Position - Vector3.new(0, 1, 0), root.CFrame.LookVector * 3.2, near) then
			hands.ground = nil
		end
	end
	local folder = Instance.new("Folder")
	folder.Name = "ActProp"
	for _, name in names do
		for _, one in PROPS[name] do
			local hand = hands[one.on or (if armed then "free" else "tool")]
			if not (hand and hand:IsA("BasePart")) then
				continue
			end
			local part = Instance.new("Part")
			part.Size, part.Color = one.size, one.colour
			part.Material = one.material or Enum.Material.SmoothPlastic
			part.Shape = one.shape or Enum.PartType.Block
			part.CanCollide, part.CanQuery, part.CanTouch, part.Massless = false, false, false, true
			part.CFrame = hand.CFrame * one.at
			local weld = Instance.new("Weld")
			weld.Part0, weld.Part1, weld.C0 = hand, part, one.at
			weld.Parent = part
			part.Parent = folder
		end
	end
	folder.Parent = char
	body.prop = folder
end

local function putAway(body: Body, which: string?, free: string)
	local away, dimmed = body.away, body.dimmed
	for part in away do
		local weld = part:FindFirstChildOfClass("Weld")
		local hand = weld and weld.Part0
		if not which or (which == "free" and hand and hand.Name ~= free) then
			part.LocalTransparencyModifier = 0
			away[part] = nil
		else
			-- the camera script of Roblox shows a body again whenever something is added to it, a tool in the hand for one
			part.LocalTransparencyModifier = 1
		end
	end
	if not next(away) then
		for _, light in dimmed do
			(light :: any).Enabled = true
		end
		table.clear(dimmed)
	end
	if not which then
		return
	end
	for _, part in body.char:GetChildren() do
		if (part.Name == "Weapon" or part.Name == "Blade") and part:IsA("BasePart") and not away[part] then
			local weld = part:FindFirstChildOfClass("Weld")
			local hand = weld and weld.Part0
			if which == "all" or (hand and hand.Name == free) then
				away[part] = true
				part.LocalTransparencyModifier = 1
				for _, d in part:GetChildren() do
					if (d:IsA("Light") or d:IsA("ParticleEmitter")) and d.Enabled then
						d.Enabled = false
						table.insert(dimmed, d)
					end
				end
			end
		end
	end
end

-- his hands: what he holds for it, and the weapon away. Nothing brings everything back
function ActBody.hands(body: Body, it: Playing?, weapon: string?)
	local left = weapon == "lute"
	local free, other = if left then "Right" else "Left", if left then "Left" else "Right"
	local spec = if it then Act.SPECS[it.name] else nil
	putAway(body, spec and spec.hides, free .. "Hand")
	local names: { string } = {}
	if it and spec then
		local t, done = it.time, mark(it.name, "done") or math.huge
		if spec.prop and t >= (mark(it.name, "show") or 0) and t < (mark(it.name, "hide") or done) then
			table.insert(names, spec.prop)
		end
		if CATCH[it.name] and t >= done then
			table.insert(names, CATCH[it.name])
		end
	end
	hold(body, names, free, other, spec ~= nil and spec.part == "arm")
end

function ActBody.sample(it: Playing, weapon: string?): ClipPlayer.Turns
	local clip = ActBody.clip(it.name)
	local t = if Clips[it.name].loop then it.time % clip.length else math.min(it.time, clip.length)
	local turns = ClipPlayer.sample(clip, t)
	return if weapon == "lute" then MoveSampler.mirror(turns) else turns
end

-- the free arm of what plays, laid over the pose the joints have now, or the pose given
function ActBody.over(
	body: Body,
	rig: Rig.Rig,
	on: Playing?,
	base: ClipPlayer.Turns?,
	weapon: string?,
	dt: number
): ClipPlayer.Turns?
	local want = if on and Act.SPECS[on.name].part == "arm" then on else nil
	if want then
		body.arm = want
	end
	body.much = math.clamp(body.much + (if want then dt / IN else -dt / OUT), 0, 1)
	local it, much = body.arm, body.much
	if much <= 0 or not it then
		body.arm = nil
		return base
	end
	local x = much * much * (3 - 2 * much)
	local turns = ActBody.sample(it, weapon)
	local out: ClipPlayer.Turns = if base then table.clone(base) else {}
	local function before(name: string): CFrame
		return (base and base[name]) or rig.joints[name].instance.Transform
	end
	for _, joint in ARM do
		local name = (if weapon == "lute" then "Right" else "Left") .. joint
		out[name] = before(name):Lerp(turns[name], x)
	end
	for _, name in { "Waist", "Neck" } do
		out[name] = before(name) * CFrame.new():Lerp(turns[name], x)
	end
	return out
end

return ActBody
