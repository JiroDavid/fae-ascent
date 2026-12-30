--!strict
-- your own body outside a fight: drinking, eating, gathering, sitting, swimming, waking at the camp, a new level. This
-- listens for the moments, Rules/Act says what may play, Movement.client asks it for the pose. The
-- others are told its name and draw it themselves (OtherPlayers)
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Drinks = require(Shared.Data.Drinks)
local Act = require(Shared.Rules.Act)
local ActBody = require(script.Parent:WaitForChild("ActBody"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local Ladder = require(script.Parent:WaitForChild("Ladder"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local Traversal = require(script.Parent:WaitForChild("Traversal"))
local WaterFx = require(script.Parent:WaitForChild("WaterFx"))

local Acts = {}

type Playing = { name: string, time: number, rate: number, toward: Vector3?, node: boolean? }

local player = Players.LocalPlayer
-- seconds between two words to the others, and after how many they hear again that something still goes on
local SAY, AGAIN = 0.3, 4

-- played once, going on for as long as the moment lasts, and waiting for a quiet moment
local once: Playing? = nil
local held: Playing? = nil
local waiting: { name: string, till: number }? = nil
local asked: { name: string, till: number }? = nil
local aboard, talkAt, talking = false, -math.huge, false
local bodyOf: Model? = nil
-- under water, and when that was last looked at
local under, dived = false, 0

local mark = ActBody.mark
local looks: ActBody.Body? = nil
-- what the others were last told, and when
local told: string? = nil
local toldAt = 0

---------------------------------------------------------------- playing

local function stop()
	if once and once.toward then
		Traversal.face(nil)
	end
	once = nil
end

function Acts.play(name: string, rate: number?, node: BasePart?)
	-- the last one may have turned him to a node
	stop()
	waiting = nil
	once = { name = name, time = 0, rate = rate or 1, node = node ~= nil }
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

-- as soon as there is a quiet moment
local function soon(name: string)
	waiting = { name = name, till = os.clock() + (Act.SPECS[name].waits or 0.3) }
end

-- the server was asked for something and does not say when it said no: it shows once the profile changes
function Acts.ask(name: string)
	asked = { name = name, till = os.clock() + 1.5 }
end

-- only the name goes out, everybody works out the rest
local function tell(shown: Playing?)
	local name, clock = if shown then shown.name else nil, os.clock()
	local again = name ~= nil and shown == held and clock - toldAt > AGAIN
	if (name ~= told or again) and clock - toldAt > SAY then
		told, toldAt = name, clock
		Traversal.send(if name then "act_" .. name else "act_stop")
	end
end

-- he is beaten: nothing goes on, and the weapon is there to fall
function Acts.drop()
	if not (once or held or told) and bodyOf == player.Character then
		return
	end
	waiting, asked = nil, nil
	stop()
	held, told = nil, nil
	if looks then
		ActBody.hands(looks, nil, player:GetAttribute("WeaponType") :: string?)
	end
end

export type At = { char: Model, root: BasePart, hum: Humanoid, move: Vector3, grounded: boolean }

-- once a step of the simulation. True while something other than his feet carries him, so no fall is counted
function Acts.step(at: At, busy: boolean, climbing: boolean, dt: number): boolean
	if bodyOf ~= at.char then
		bodyOf = at.char
		looks = ActBody.new(at.char)
		stop()
		held, aboard = nil, false
	end
	local swimming = at.hum:GetState() == Enum.HumanoidStateType.Swimming
	if not swimming then
		under = false
	elseif os.clock() - dived > 0.12 then
		dived, under = os.clock(), WaterFx.under(at.root.Position, under)
	end
	local now: Act.Now = {
		alive = at.hum.Health > 0,
		grounded = at.grounded,
		-- in the water also straight up and down
		moving = at.move.Magnitude > 0.1 or (swimming and at.hum.MoveDirection.Magnitude > 0.1),
		busy = busy,
		seated = at.hum.Sit,
		aboard = aboard,
		swimming = swimming,
		under = under,
		climbing = climbing,
		over = Ladder.over(),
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
		local length = ActBody.clip(mine.name).length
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
		on.time += dt * speed * ActBody.rate(name, at.root.AssemblyLinearVelocity)
	end

	local shown = once or held
	if looks then
		ActBody.hands(looks, shown, player:GetAttribute("WeaponType") :: string?)
	end
	tell(shown)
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

-- the pose of the whole body; who sits or sails can still lift a cup
function Acts.pose(rig: Rig.Rig, weapon: string?, dt: number): ClipPlayer.Turns?
	local it, own = body(), looks
	return if it and own then ActBody.over(own, rig, once or held, ActBody.sample(it, weapon), weapon, dt) else nil
end

-- what goes over standing and walking
function Acts.over(rig: Rig.Rig, weapon: string?, dt: number): ClipPlayer.Turns?
	local own = looks
	return if own then ActBody.over(own, rig, once or held, nil, weapon, dt) else nil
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
			-- looked up again: with deferred signals one wait stands for all that were added together
			remotes.ChildAdded:Wait()
			remote = remotes:FindFirstChild(name)
		end
		(remote :: RemoteEvent).OnClientEvent:Connect(react)
	end)
end

Acts.hear = hear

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
			soon(Act.meal(got.name, KIND[got.name]))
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
