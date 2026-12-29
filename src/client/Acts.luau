--!strict
-- your own body outside a fight: drinking, eating, gathering, sitting, swimming, waking at the camp, a new level. This
-- listens for the moments, Rules/Act says what may play, Movement.client asks it for the pose. Only you see it: the
-- others see your body stand
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Clips = require(Shared.Data.Clips.life) :: any
local Drinks = require(Shared.Data.Drinks)
local Act = require(Shared.Rules.Act)
local Clip = require(Shared.Rules.Clip)
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local Traversal = require(script.Parent:WaitForChild("Traversal"))

local Acts = {}

type Playing = { name: string, time: number, rate: number, toward: Vector3?, node: string? }

local player = Players.LocalPlayer
local ARM = { "Shoulder", "Elbow", "Wrist" }
local IN, OUT = 0.14, 0.18

-- played once, going on for as long as the moment lasts, and waiting for a quiet moment
local once: Playing? = nil
local held: Playing? = nil
local waiting: { name: string, till: number }? = nil
local asked: { name: string, till: number }? = nil
local aboard, talkAt, talking = false, -math.huge, false
local bodyOf: Model? = nil

local clips: { [string]: Clip.Clip } = {}
local function clipOf(name: string): Clip.Clip
	local clip = clips[name] or Clip.decode(Clips[name])
	clips[name] = clip
	return clip
end
local function mark(name: string, what: string): number?
	local marks = Clips[name].marks
	return marks and marks[what]
end

---------------------------------------------------------------- what he holds, and the weapon that is out of the way

type Piece = { size: Vector3, at: CFrame, colour: Color3, material: Enum.Material?, shape: Enum.PartType? }
local WOOD, IRON = Color3.fromRGB(110, 78, 52), Color3.fromRGB(112, 116, 124)
-- a cylinder lies along its x, what a hand holds points along -z
local ALONG = CFrame.Angles(0, math.pi / 2, 0)
local PROPS: { [string]: { Piece } } = {
	cup = {
		{
			size = Vector3.new(0.85, 0.62, 0.62),
			at = CFrame.new(0, 0, -0.4) * ALONG,
			colour = WOOD,
			shape = Enum.PartType.Cylinder,
		},
		{
			size = Vector3.new(0.1, 0.68, 0.68),
			at = CFrame.new(0, 0, -0.72) * ALONG,
			colour = IRON,
			shape = Enum.PartType.Cylinder,
		},
	},
	bread = {
		{ size = Vector3.new(0.55, 0.5, 0.95), at = CFrame.new(0, 0, -0.45), colour = Color3.fromRGB(196, 146, 86) },
	},
	pickaxe = {
		{
			size = Vector3.new(3.4, 0.24, 0.24),
			at = CFrame.new(0, 0, -1.2) * ALONG,
			colour = WOOD,
			shape = Enum.PartType.Cylinder,
		},
		{
			size = Vector3.new(0.24, 2, 0.32),
			at = CFrame.new(0, 0, -2.7),
			colour = IRON,
			material = Enum.Material.Metal,
		},
	},
	hammer = {
		{
			size = Vector3.new(1.7, 0.2, 0.2),
			at = CFrame.new(0, 0, -0.5) * ALONG,
			colour = WOOD,
			shape = Enum.PartType.Cylinder,
		},
		{
			size = Vector3.new(0.45, 0.9, 0.45),
			at = CFrame.new(0, 0, -1.25),
			colour = IRON,
			material = Enum.Material.Metal,
		},
	},
	carrot = {
		{ size = Vector3.new(0.32, 0.32, 1.1), at = CFrame.new(0, 0, -0.4), colour = Color3.fromRGB(226, 126, 44) },
	},
	copper_ore = {
		{
			size = Vector3.new(0.8, 0.7, 0.8),
			at = CFrame.new(0, 0, -0.5),
			colour = Color3.fromRGB(184, 115, 51),
			material = Enum.Material.Slate,
		},
	},
	river_fish = {
		{ size = Vector3.new(0.3, 0.5, 1.3), at = CFrame.new(0, 0, -0.5), colour = Color3.fromRGB(120, 160, 176) },
	},
}

local prop: Folder? = nil
local propName: string? = nil
local function hold(char: Model, name: string?, side: string)
	local key = if name then name .. side else nil
	if propName == key then
		return
	end
	propName = key
	if prop then
		prop:Destroy()
		prop = nil
	end
	local hand = char:FindFirstChild(side .. "Hand")
	if not name or not (hand and hand:IsA("BasePart")) then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "ActProp"
	for _, piece in PROPS[name] do
		local part = Instance.new("Part")
		part.Size, part.Color = piece.size, piece.colour
		part.Material = piece.material or Enum.Material.SmoothPlastic
		part.Shape = piece.shape or Enum.PartType.Block
		part.CanCollide, part.CanQuery, part.CanTouch, part.Massless = false, false, false, true
		part.CFrame = hand.CFrame * piece.at
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1, weld.C0 = hand, part, piece.at
		weld.Parent = part
		part.Parent = folder
	end
	folder.Parent = char
	prop = folder
end

-- the lights and glints of a weapon that is put away, to be lit again
local dimmed: { Instance } = {}
local away: { [BasePart]: boolean } = {}
local function putAway(char: Model, which: string?, free: string)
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
	for _, part in char:GetChildren() do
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

---------------------------------------------------------------- playing

function Acts.play(name: string, rate: number?, node: BasePart?)
	waiting = nil
	once = { name = name, time = 0, rate = rate or 1, node = node and node.Name }
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if node and once and root and root:IsA("BasePart") then
		local way = (node.Position - root.Position) * Vector3.new(1, 0, 1)
		if way.Magnitude > 0.5 then
			once.toward = way.Unit
			Traversal.face(way.Unit)
		end
	end
end

local function stop()
	if once and once.toward then
		Traversal.face(nil)
	end
	once = nil
end

-- as soon as there is a quiet moment
local function soon(name: string)
	waiting = { name = name, till = os.clock() + (Act.SPECS[name].waits or 0.3) }
end

-- the server was asked for something and does not say when it said no: it shows once the profile changes
function Acts.ask(name: string)
	asked = { name = name, till = os.clock() + 1.5 }
end

export type At = { char: Model, root: BasePart, hum: Humanoid, move: Vector3, grounded: boolean }

-- once a step of the simulation. True while something other than his feet carries him, so no fall is counted
function Acts.step(at: At, busy: boolean, climbing: boolean, dt: number): boolean
	if bodyOf ~= at.char then
		bodyOf = at.char
		table.clear(away)
		table.clear(dimmed)
		stop()
		held, prop, propName, aboard = nil, nil, nil, false
	end
	local now: Act.Now = {
		alive = at.hum.Health > 0,
		grounded = at.grounded,
		moving = at.move.Magnitude > 0.1,
		busy = busy,
		seated = at.hum.Sit,
		aboard = aboard,
		swimming = at.hum:GetState() == Enum.HumanoidStateType.Swimming,
		climbing = climbing,
		talking = talking,
		window = player:GetAttribute("UIOpen") == true,
	}
	local speed = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local wants = waiting
	if wants then
		if Act.may(wants.name, now) then
			Acts.play(wants.name)
		elseif os.clock() > wants.till then
			waiting = nil
		end
	end
	local mine = once
	if mine then
		mine.time += dt * speed * mine.rate
		local length = clipOf(mine.name).length
		if Act.over(mine.name, mine.time, length, mark(mine.name, "open") or length, now) then
			stop()
		end
	end
	local name = Act.held(now)
	local on = held
	if not name then
		held = nil
	elseif not on or on.name ~= name then
		held = { name = name, time = 0, rate = 1 }
	else
		local pace = at.root.AssemblyLinearVelocity
		local rate = if name == "swim"
			then math.clamp(pace.Magnitude / Clips.swim.speed, 0.5, 1.5)
			elseif name == "climb" then math.clamp(
				math.abs(pace.Y) * clipOf("climb").length / Clips.climb.climb,
				0.4,
				2
			)
			else 1
		on.time += dt * speed * rate
	end

	local left = player:GetAttribute("WeaponType") == "lute"
	local free, other = if left then "Right" else "Left", if left then "Left" else "Right"
	local shown = once or held
	local spec = if shown then Act.SPECS[shown.name] else nil
	putAway(at.char, spec and spec.hides, free .. "Hand")
	local thing, side = nil, free
	if shown and spec then
		local t = shown.time
		if
			spec.prop
			and t >= (mark(shown.name, "show") or 0)
			and t < (mark(shown.name, "hide") or mark(shown.name, "done") or math.huge)
		then
			thing, side = spec.prop, if spec.part == "arm" then free else other
		elseif shown.node and PROPS[shown.node] and t >= (mark(shown.name, "done") or math.huge) then
			thing, side = shown.node, other
		end
	end
	hold(at.char, thing, side)
	return name ~= nil and Act.SPECS[name].carried == true
end

local function body(): Playing?
	local mine = once
	if mine and Act.SPECS[mine.name].part == "body" then
		return mine
	end
	local on = held
	return if on and Act.SPECS[on.name].part == "body" then on else nil
end

-- does something play that needs the whole body
function Acts.whole(): boolean
	return body() ~= nil
end

-- he has to stay where he is
function Acts.still(): boolean
	local mine = once
	return mine ~= nil and Act.SPECS[mine.name].still == true and mine.time < (mark(mine.name, "open") or 0)
end

local function sample(it: Playing, weapon: string?): ClipPlayer.Turns
	local clip = clipOf(it.name)
	local t = if Clips[it.name].loop then it.time % clip.length else math.min(it.time, clip.length)
	local turns = ClipPlayer.sample(clip, t)
	return if weapon == "lute" then MoveSampler.mirror(turns) else turns
end

-- the arm, chest and head of what is shown last, and how much of it
local arm: Playing? = nil
local much = 0

-- laid over the pose the joints have now, or the pose given
local function over(rig: Rig.Rig, base: ClipPlayer.Turns?, weapon: string?, dt: number): ClipPlayer.Turns?
	local on = once or held
	local want = if on and Act.SPECS[on.name].part == "arm" then on else nil
	if want then
		arm = want
	end
	much = math.clamp(much + (if want then dt / IN else -dt / OUT), 0, 1)
	local it = arm
	if much <= 0 or not it then
		arm = nil
		return base
	end
	local x = much * much * (3 - 2 * much)
	local turns = sample(it, weapon)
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

-- the pose of the whole body; who sits or sails can still lift a cup
function Acts.pose(rig: Rig.Rig, weapon: string?, dt: number): ClipPlayer.Turns?
	local it = body()
	return if it then over(rig, sample(it, weapon), weapon, dt) else nil
end

-- what goes over standing and walking
function Acts.over(rig: Rig.Rig, weapon: string?, dt: number): ClipPlayer.Turns?
	return over(rig, nil, weapon, dt)
end

---------------------------------------------------------------- the moments

local KIND: { [string]: string } = {}
for _, row in Drinks :: any do
	KIND[row.name] = row.kind
end

-- a place without shops, camps or a ferry never makes their remotes: waiting for one must not hold up the bodies
local function hear(name: string, react: (...any) -> ())
	task.spawn(function()
		local remotes = ReplicatedStorage:WaitForChild("Remotes")
		local remote = remotes:FindFirstChild(name)
		while not remote do
			local made = remotes.ChildAdded:Wait()
			remote = if made.Name == name then made else nil
		end
		(remote :: RemoteEvent).OnClientEvent:Connect(react)
	end)
end

function Acts.start()
	-- the lab shows one on demand
	workspace:GetAttributeChangedSignal("LabAct"):Connect(function()
		local name = workspace:GetAttribute("LabAct")
		if type(name) == "string" and Act.SPECS[name] then
			Acts.play(name)
		end
	end)
	hear("DrinkResult", function(got: any)
		if type(got) == "table" and got.ok == true then
			soon(if KIND[got.name] == "food" then "eat" else "drink")
		end
	end)
	hear("ShopResult", function(ok: unknown)
		if ok == true then
			soon("take")
		end
	end)
	hear("WokeAtCamp", function()
		soon("rise_up")
	end)
	hear("Ferry", function(what: unknown)
		if what == "sail" then
			aboard = true
		elseif what == "done" then
			aboard = false
		end
	end)
	hear("Dialogue", function()
		talkAt = os.clock()
		talking = talking or player:GetAttribute("UIOpen") == true
	end)

	local level: number? = nil
	hear("ProfileChanged", function(snapshot: any)
		local character = snapshot and snapshot.character
		if not character then
			return
		end
		local request = asked
		asked = nil
		if request and os.clock() < request.till then
			soon(request.name)
		end
		if level and character.level > level then
			soon("level_up")
		end
		level = character.level
	end)

	player:GetAttributeChangedSignal("UIOpen"):Connect(function()
		talking = player:GetAttribute("UIOpen") == true and os.clock() - talkAt < 0.6
	end)

	ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt, who: Player)
		if who == player and prompt:GetAttribute("NpcId") ~= nil then
			talkAt = os.clock()
			talking = talking or player:GetAttribute("UIOpen") == true
		end
	end)
	ProximityPromptService.PromptButtonHoldBegan:Connect(function(prompt: ProximityPrompt, who: Player)
		local node = prompt.Parent
		if who ~= player or prompt.HoldDuration <= 0 or not (node and node:IsA("BasePart")) then
			return
		end
		local folder = node.Parent
		local name = if folder and folder.Name == "GatherNodes" then Act.GATHER[node.Name] else nil
		if name then
			Acts.play(name, (mark(name, "done") or 1) / prompt.HoldDuration, node)
		end
	end)
	ProximityPromptService.PromptButtonHoldEnded:Connect(function(_: ProximityPrompt, who: Player)
		local mine = once
		if who == player and mine and mine.node and mine.time < (mark(mine.name, "done") or 0) - 0.15 then
			stop()
		end
	end)
end

return Acts
