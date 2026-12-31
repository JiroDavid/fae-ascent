--!strict
-- paired finishers as they are seen: the prompt over an enemy that can be finished, your own body on its way to the
-- mark, both bodies on one clock (yours, and those of everybody close by), the blade kept in the chest, sparks and the
-- camera. The server decides (FinisherService); your own body starts at once and waits for it just before the contact.
--
-- hooks for others:
--   Movement.client  asks pose(char, rig) for the joints of your body
--   OtherPlayers     asks pose(char, rig, true) for everybody else's
--   MobView          asks victim(model, body, foot, pose) for the enemy
--   Combat.client    try() on the attack key, busy() before any move
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local FinisherMoves = require(Shared.Data.FinisherMoves)
local MobRigIndex = require(Shared.Data.MobRigIndex)
local Mobs = require(Shared.Data.Mobs)
local Features = require(Shared.Features)
local Net = require(Shared.Net)
local BladePath = require(Shared.Rules.BladePath)
local BodyOwner = require(Shared.Rules.BodyOwner)
local CameraRules = require(Shared.Rules.CameraRules)
local Clip = require(Shared.Rules.Clip)
local Enemy = require(Shared.Rules.Enemy)
local Finisher = require(Shared.Rules.Finisher)
local FinisherForce = require(Shared.Rules.FinisherForce)
local FinisherMeet = require(Shared.Rules.FinisherMeet)
local FinisherShot = require(Shared.Rules.FinisherShot)
local Imbue = require(Shared.Rules.Imbue)
local MobClipIndex = require(Shared.Data.MobClipIndex)
local MobClip = require(Shared.Rules.MobClip)
local Remote = require(Shared.Rules.Remote)
local Traverse = require(Shared.Rules.Traverse)
local BladeTrail = require(script.Parent:WaitForChild("BladeTrail"))
local Body6 = require(script.Parent:WaitForChild("Body6"))
local CameraClear = require(script.Parent:WaitForChild("CameraClear"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local FinisherFx = require(script.Parent:WaitForChild("FinisherFx"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local MobView = require(script.Parent:WaitForChild("MobView"))
local PadKeys = require(script.Parent:WaitForChild("PadKeys"))
local Probe = require(script.Parent:WaitForChild("Probe"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local SlashFx = require(script.Parent:WaitForChild("SlashFx"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local Traversal = require(script.Parent:WaitForChild("Traversal"))
local Warp = require(script.Parent:WaitForChild("Warp"))

local Finishers = {}

local player = Players.LocalPlayer
local FLAT, UP = Vector3.new(1, 0, 1), Vector3.yAxis
local State = Enum.HumanoidStateType
-- the picture of the attacker stands still this long at the exit cut
local STOP = 0.09
-- an answer that takes longer than this does not come any more
local PATIENCE = 1
-- a press shortly before it is possible is kept
local KEEP = 0.2
-- the blade is led to the chest at most this far
local LEAD = 1.6
local EASE = 0.2
-- what an enemy leaves behind comes out so long after the last blow
local LOOT = 0.5
-- so many others close by, and the view stays behind him if it can
local CROWD = 2

type Clips = { attacker: Clip.Clip?, victim: MobClip.Clip? }
type Pair = {
	char: Model,
	model: Model,
	mine: boolean,
	race: string,
	entry: FinisherMoves.Entry,
	clips: Clips,
	data: Mobs.Mob,
	-- the ground under the victim, looking at the attacker
	frame: CFrame,
	start: number,
	-- seconds of the clip that have been shown
	clock: number,
	raw: number,
	short: boolean,
	speed: number,
	confirmed: boolean,
	pressed: number,
	-- the attacker: where he came from, how much his ground is higher than the victim's
	from: CFrame,
	lift: number,
	-- the victim: how far it may fly, where its chest was drawn last
	throw: number,
	chest: Vector3?,
	next: number,
	motes: number,
	filmed: boolean,
	-- broken off or over: both fade back into what they were doing
	ended: number?,
	-- since when the enemy has its body back
	let: number?,
	-- since when a dead boss falls in its own way
	hands: number?,
	-- since when somebody who fights like a person flies from the last blow
	fell: number?,
	-- the clip of an attacker with six blocks, and what tells one of these from the next
	six: string?,
	-- the same clip without its race before it
	named: string?,
	key: string,
	-- the ribbon of his blade while it is open, up to when it is drawn and where he was then
	ribbons: { BladeTrail.Ribbon },
	fed: number,
	was: CFrame?,
	-- when the two blows are seen (Rules/FinisherMeet)
	hits: { number },
	-- what was drawn last: his weapons and the body of the enemy, and of which moment of the clip
	held: { [string]: CFrame },
	heldAt: number,
	body: MobBody.Body?,
	seenAt: number,
	-- where the last blow met the body, seen from the part it is on
	wound: { part: BasePart, at: Vector3 }?,
	-- the numbers that were drawn ahead of the server's, and how many of those have come
	health: number,
	weak: boolean,
	told: number,
	-- what he has let go of
	dropped: { any },
	-- its loot has been shown
	paid: boolean,
	-- where each of his weapons was a moment ago, which way it went since, and which of them struck
	tips: { [number]: Vector3 },
	swings: { [number]: Vector3 },
	struck: number?,
	-- when the body comes down after the last blow, false when it does not
	lands: number | false | nil,
	-- a finisher by weapon kit (entry.kit): where the boss is put and where he stands, the part the weapon is in and the
	-- place on it, the foot the boss was drawn at, how many of the clip's beats have been seen
	plan: FinisherShot.Plan?,
	part: BasePart?,
	spot: Vector3?,
	foot: CFrame?,
	beat: number,
}
local own: Pair? = nil
local byChar: { [Model]: Pair } = {}
local byModel: { [Model]: Pair } = {}
local pressedAt = -math.huge

local remote: RemoteEvent? = nil

local function serverNow(): number
	return workspace:GetServerTimeNow()
end

local function rootOf(model: Model?): BasePart?
	local root = model and model:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

local loaded: { [string]: Clips } = {}
local function clipsOf(race: string, class: string, kind: string): Clips
	local key = `{race} {class} {kind}`
	local found = loaded[key]
	if found then
		return found
	end
	local out: Clips = { attacker = nil, victim = nil }
	local folder = Shared.Data:FindFirstChild("FinisherClips")
	local module = folder and folder:FindFirstChild(race)
	if module then
		local ok, all = pcall(require, module)
		local set = ok and (all :: any)[class]
		if not ok then
			warn(`Finishers: FinisherClips/{race} does not load: {all}`)
		elseif set then
			-- a body of another build can have an attacker of its own
			local attacker = set.attackers and set.attackers[kind] or set.attacker
			out.attacker = attacker and Clip.decode(attacker)
			local victims = set.victims or {}
			local data = Mobs[kind]
			-- everybody with six blocks can do what the bandit does
			local victim = victims[kind] or (data and data.duel and victims.bandit)
			out.victim = victim and MobClip.decode(victim)
		end
	end
	loaded[key] = out
	return out
end

-- an attacker with six blocks has clips of his own (Data/Clips6<Race>Finish), for a race where they are drawn: one for
-- this enemy, one for people, or the one for the size
local function sixOf(
	char: Model,
	race: string,
	class: string,
	kind: string,
	entry: FinisherMoves.Entry
): (string?, string?)
	if entry.kit then
		return entry.kit.clip, entry.kit.clip
	end
	local data = Mobs[kind]
	for _, name in { `finish_{class}_{kind}`, `finish_{class}_bandit`, `finish_{class}` } do
		local fits = name ~= `finish_{class}_bandit` or (data and data.duel)
		local clip = fits and Body6.clip(char, race, name)
		if clip then
			return clip, name
		end
	end
	return nil, nil
end

---------------------------------------------------------------- where the attacker is

-- the finisher of this weapon on this boss: by the kit where one is drawn for it, else the race's
local function entryOf(
	who: Player,
	char: Model,
	race: string,
	model: Model,
	data: Mobs.Mob
): (FinisherMoves.Entry?, string)
	local hum = model:FindFirstChildOfClass("Humanoid")
	if hum and char:GetAttribute("Body6") ~= nil then
		local weapon = who:GetAttribute("WeaponType") :: string?
		local entry = FinisherMoves.pick(weapon, data.height, hum.Health)
		if entry and Body6.has(entry.kit.clip) then
			return entry, Finisher.class(data.height, data.boss)
		end
	end
	return FinisherMoves.get(race, data.height, data.boss)
end

local function mark(pair: Pair, t: number): Vector3
	local p = FinisherShot.mark(pair.entry, pair.data, Mobs[pair.entry.made], t)
	return Vector3.new(p[1], p[2], p[3])
end

local function stood(pair: Pair): number
	local root, hum = rootOf(pair.char), pair.char:FindFirstChildOfClass("Humanoid")
	return if root and hum then Probe.stand(root, hum) else 3
end

local function path(pair: Pair, t: number): CFrame
	local plan = pair.plan
	local place = if plan then Vector3.new(plan.mark[1], 0, plan.mark[3]) else mark(pair, t)
	local at = pair.frame * place + UP * (pair.lift + stood(pair))
	local goal = pair.frame.Rotation * CFrame.Angles(0, math.pi, 0) + at
	local x = Traverse.ease(t, 0, pair.entry.beats.meet)
	return if x >= 1 then goal else pair.from:Lerp(goal, x)
end

---------------------------------------------------------------- the clock

local function tick(pair: Pair, dt: number)
	local raw = (serverNow() - pair.start) * pair.speed
	if pair.mine and not pair.confirmed then
		raw = math.min(raw, pair.entry.beats.contact - 0.02)
	end
	-- after a late answer it catches up instead of jumping, and it never runs back
	pair.raw = math.clamp(raw, pair.raw, pair.raw + dt * pair.speed * 2.5)
	pair.clock = Finisher.clock(pair.entry.beats, pair.raw, pair.short)
end

-- both bodies stand still for a moment at the exit cut, but only for the one who does it
local function shown(pair: Pair): number
	return if pair.mine then Finisher.stop(pair.clock, pair.hits[2], STOP) else pair.clock
end

---------------------------------------------------------------- poses

local function ended(pair: Pair)
	if byChar[pair.char] == pair then
		byChar[pair.char] = nil
	end
	pair.ended = pair.ended or os.clock()
	for _, ribbon in pair.ribbons do
		BladeTrail.shut(ribbon)
	end
	table.clear(pair.ribbons)
end

local casts: any = nil
local function Casts(): any
	casts = casts or require(script.Parent:WaitForChild("Casts") :: any)
	return casts
end

-- how far the blade may be turned out of the clip to stay in the chest
local TURN = math.rad(30)

-- the six block body plays its own clip as it is drawn, the weapon with it. All that is left to do is what is different
-- from the drawing: a chest that is not quite there, and a root that comes late (at is where it belongs)
local function six(pair: Pair, rig: any, name: string, t: number, root: CFrame, at: CFrame)
	local b = pair.entry.beats
	local pose = Body6.sample(name, t)
	-- the lute is held by its neck in the left fist, the right one plays
	local left = pair.race == "melodin"
	local chest, held = pair.chest, Body6.weapon(pose, if left then "LW" else "RW")
	local weight = math.min(Traverse.ease(t, b.contact - 0.02, b.contact), 1 - Traverse.ease(t, b.hold, b.cut))
	if chest and held and weight > 0 and not pair.entry.kit then
		local to = at:PointToObjectSpace(chest) - held.Position
		local rest = pair.clips.victim and pair.clips.victim.marks.rest
		if rest then
			local look, up = held.LookVector, held.UpVector
			local by = Finisher.lead({ to.X, to.Y, to.Z }, { look.X, look.Y, look.Z }, { up.X, up.Y, up.Z }, rest, LEAD)
			Body6.wield(pose, held + Vector3.new(by[1], by[2], by[3]) * weight, left)
		elseif to.Magnitude > 1 then
			-- the fist stays and the blade turns round it
			local axis = held.LookVector:Cross(to.Unit)
			local angle = math.min(math.atan2(axis.Magnitude, held.LookVector:Dot(to.Unit)), TURN) * weight
			if axis.Magnitude > 1e-4 then
				Body6.wield(pose, CFrame.fromAxisAngle(axis.Unit, angle) * held.Rotation + held.Position, left)
			end
		end
	end
	for _, which in { "RW", "LW" } do
		local weapon = Body6.weapon(pose, which)
		pair.held[which] = if weapon then at * weapon else nil :: any
	end
	for i, piece in FinisherMeet.WEAPON[pair.race] or {} do
		local grip = pair.held[piece.which]
		if grip then
			local tip = grip * Vector3.new(unpack(piece.to))
			local before = pair.tips[i]
			-- told by the way and not by the picture: while both stand still at the blow the way into it counts
			if not before or (tip - before).Magnitude > 0.25 then
				pair.swings[i] = if before then tip - before else nil :: any
				pair.tips[i] = tip
			end
		end
	end
	pair.heldAt = t
	local move = root:ToObjectSpace(at)
	pose.cf.Torso = move * pose.cf.Torso
	for which, who in pose.hold do
		if who == "N" and pose.cf[which] then
			pose.cf[which] = move * pose.cf[which]
		end
	end
	Body6.pair(rig, pair.key, pose)
	if pair.clips.attacker and t > pair.fed then
		for _, ribbon in pair.ribbons do
			BladeTrail.feed(ribbon, {
				rig = rig,
				clip = pair.clips.attacker,
				race = pair.race,
				name = pair.named,
				under = nil,
				share = 0,
				from = pair.fed,
				to = t,
				before = pair.was or at,
				now = at,
				pace = pair.speed,
				step = if pair.mine then BladePath.STEP else BladePath.FAR_STEP,
				held = false,
			})
		end
	end
	pair.fed, pair.was = t, at
end

-- six blocks leave the ribbon of the moves, along the way the blade is drawn; other bodies the plain strip
local function trail(pair: Pair, on: boolean)
	for _, ribbon in pair.ribbons do
		BladeTrail.shut(ribbon)
	end
	table.clear(pair.ribbons)
	if not pair.six then
		Casts().trail(pair.char, on)
	elseif on then
		for _, blade in pair.char:GetChildren() do
			if blade.Name == "Blade" and blade:IsA("BasePart") then
				table.insert(pair.ribbons, BladeTrail.open(blade, pair.race, pair.mine, true))
			end
		end
	end
end

-- the joints of an attacker, nothing when he is not in a finisher. far: his root comes over the network a little late,
-- so the body is drawn where it belongs instead of where the root is
function Finishers.pose(char: Model, rig: Rig.Rig, far: boolean?): ClipPlayer.Turns?
	local pair = byChar[char]
	local root = rootOf(char)
	if not pair or not root then
		return nil
	end
	local t, b = shown(pair), pair.entry.beats
	if pair.six and Body6.is(rig) then
		local at = root.CFrame
		if far then
			local goal = path(pair, t)
			at = at:Lerp(goal, Remote.lead(os.clock() - pair.pressed, (goal.Position - at.Position).Magnitude))
		end
		six(pair, rig, pair.six, t, root.CFrame, at)
		return {}
	end
	local clip = pair.clips.attacker
	local turns: ClipPlayer.Turns
	if clip then
		turns = ClipPlayer.sample(clip, t)
	else
		local stand = pair.entry.attacker
		turns = Rig.solve(rig, Rig.sample(rig, stand, t, Rig.pose(rig, stand.keys[1])))
	end
	local at = root.CFrame
	if far then
		-- word of it comes late: from where his body is seen to where it belongs, without a jump
		local goal = path(pair, t)
		at = at:Lerp(goal, Remote.lead(os.clock() - pair.pressed, (goal.Position - at.Position).Magnitude))
	end
	local chest = pair.chest
	if chest then
		local weight = math.min(Traverse.ease(t, b.contact - 0.04, b.contact), 1 - Traverse.ease(t, b.hold, b.cut))
		if weight > 0 then
			local hand = Warp.hand(rig, turns, "Right")
			local to = at:PointToObjectSpace(chest) - hand.Position
			local look, up = hand.LookVector, hand.UpVector
			local victim = pair.clips.victim
			local by = Finisher.lead(
				{ to.X, to.Y, to.Z },
				{ look.X, look.Y, look.Z },
				{ up.X, up.Y, up.Z },
				victim and victim.marks.rest,
				LEAD
			)
			local off = Vector3.new(by[1], by[2], by[3])
			Warp.shift(rig, turns, "Right", off * weight)
			if pair.entry.both then
				Warp.shift(rig, turns, "Left", off * weight)
			end
		end
	end
	if far then
		local move = root.CFrame:ToObjectSpace(at)
		local c0 = rig.joints.Root.c0
		turns.Root = c0:Inverse() * move * c0 * turns.Root
	end
	return turns
end

local CHEST = FinisherShot.CHEST

local function spin(turn: { number }): CFrame
	return CFrame.Angles(0, math.rad(turn[2]), 0) * CFrame.Angles(math.rad(turn[1]), 0, math.rad(turn[3]))
end

local function mixed(a: { number }, b: { number }, x: number): { number }
	return { a[1] + (b[1] - a[1]) * x, a[2] + (b[2] - a[2]) * x, a[3] + (b[3] - a[3]) * x }
end
local NONE = { 0, 0, 0 }
local WHOLE = { 1, 1, 1 }

-- own: what the body does by itself. Somebody with limbs keeps them as they are when the keys say nothing about joints, and
-- a person is never squashed
local function standIn(pair: Pair, t: number, own: MobBody.Pose): MobBody.Pose
	local keys: { any } = pair.entry.victim
	local a, b = keys[1], keys[#keys]
	for i = 1, #keys - 1 do
		if t < keys[i + 1].t then
			a, b = keys[i], keys[i + 1]
			break
		end
	end
	local x = if a == b then 1 else math.clamp((t - a.t) / math.max(b.t - a.t, 1e-3), 0, 1)
	x = x * x * (3 - 2 * x)
	local turns: { [string]: CFrame } = if b.joints then {} else own.turns
	for name, goal in b.joints or {} do
		local turn = mixed(a.joints and a.joints[name] or NONE, goal, x)
		turns[name] = CFrame.Angles(math.rad(turn[1]), math.rad(turn[2]), math.rad(turn[3]))
	end
	local at, squash = mixed(a.at, b.at, x), mixed(a.squash or WHOLE, b.squash or WHOLE, x)
	local middle = CFrame.new(0, pair.data.stand, 0)
	return {
		turns = turns,
		-- what flies stops at a wall
		root = CFrame.new(at[1], at[2], math.min(at[3], pair.throw))
			* middle
			* spin(mixed(a.turn, b.turn, x))
			* middle:Inverse(),
		squash = if pair.data.duel then Vector3.one else Vector3.new(squash[1], squash[2], squash[3]),
	}
end

-- his weapon falls out of his hand, or it crosses the picture for the whole move
local function letGo(pair: Pair)
	local body = pair.body
	if not body or not pair.data.duel or pair.data.boss or #pair.dropped > 0 then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "Dropped"
	local falling: { { part: BasePart, from: CFrame, clear: number } } = {}
	local function away(piece: any)
		if piece.faded >= 1 then
			return
		end
		local part = piece.part :: BasePart
		local copy = part:Clone()
		copy.Anchored, copy.CanCollide, copy.CanQuery, copy.CanTouch = true, false, false, false
		copy.Parent = folder
		table.insert(falling, { part = copy, from = part.CFrame, clear = part.Transparency })
		table.insert(pair.dropped, { piece = piece, faded = piece.faded })
		piece.faded, part.Transparency = 1, 1
	end
	for _, name in FinisherMeet.DROPPED do
		local piece = body.pieces[name]
		if piece then
			away(piece)
		end
		for _, one in body.worn do
			if one.on == name then
				away(one.piece)
			end
		end
	end
	local first = falling[1]
	if not first then
		folder:Destroy()
		return
	end
	folder.Parent = workspace
	-- to the side the lens is not on
	local side = pair.frame.RightVector
	local lens = workspace.CurrentCamera.CFrame.Position - pair.frame.Position
	side = if lens:Dot(side) > 0 then -side else side
	local start, floor = first.from, pair.frame.Y + 0.15
	local lying = CFrame.lookAlong(start.Position, (start.LookVector * FLAT + side * 0.01).Unit)
	local passed = 0
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt: number)
		passed += dt * pair.speed
		local down = 0
		local fall = math.max((start.Y - floor) * 2 / 60, 0.01) ^ 0.5
		local x = math.min(passed / fall, 1)
		down = (start.Y - floor) * x * x
		local now = start:Lerp(lying, x).Rotation + start.Position + side * 1.6 * x - UP * down
		local gone = math.clamp((passed - 0.9) / 0.3, 0, 1)
		for _, one in falling do
			one.part.CFrame = now * start:ToObjectSpace(one.from)
			one.part.Transparency = one.clear + (1 - one.clear) * gone
		end
		if gone >= 1 then
			link:Disconnect()
			folder:Destroy()
		end
	end)
end

-- who lives has it in his hand again
local function takeUp(pair: Pair)
	for _, one in pair.dropped do
		one.piece.faded, one.piece.part.Transparency = one.faded, one.faded
	end
	table.clear(pair.dropped)
end

---------------------------------------------------------------- the boss under a weapon kit

local function frameOf(cf: CFrame): { number }
	local axis, angle = cf:ToAxisAngle()
	local v = axis * math.sin(angle / 2)
	return { cf.X, cf.Y, cf.Z, v.X, v.Y, v.Z, math.cos(angle / 2) }
end

-- which part of the boss the weapon goes into, from how it is drawn now, and with it where the attacker stands
local function aim(pair: Pair, body: MobBody.Body, foot: CFrame)
	local parts: { [string]: { cf: { number }, size: { number } } } = {}
	for name, piece in body.pieces do
		local part = piece.part
		if not FinisherMeet.CARRIED[name] and piece.faded < 1 then
			local size = part.Size
			parts[name] = { cf = frameOf(foot:ToObjectSpace(part.CFrame)), size = { size.X, size.Y, size.Z } }
		end
	end
	local name, point, plan = FinisherShot.wound(pair.entry.kit, parts, pair.data.height)
	if name and point and plan then
		local part = body.pieces[name].part
		pair.part, pair.plan = part, plan
		pair.spot = part.CFrame:PointToObjectSpace(foot * Vector3.new(point[1], point[2], point[3]))
		pair.foot = foot
	end
end

-- the joints that answer a blow, by the part they carry
local TRUNKS = { UpperTorso = true, Torso = true, Chest = true, Top = true }

-- where the boss stands and how it holds itself, so that its wound is where the blade is. nil while nothing of it is drawn
local function struck(
	pair: Pair,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose,
	t: number
): (CFrame?, MobBody.Pose)
	if not pair.plan then
		aim(pair, body, foot)
	end
	local plan, part, spot, last = pair.plan, pair.part, pair.spot, pair.foot
	if not plan or not part or not spot or not last then
		return nil, pose
	end
	local b = pair.entry.beats
	-- told by how it was drawn a moment ago, so a pose that moves on its own does not slip off the blade
	local now = last:PointToObjectSpace(part.CFrame * spot)
	local frame, head, chest = FinisherShot.struck(pair.entry.kit, plan, b, { now.X, now.Y, now.Z }, t)
	local target = pair.frame * CFrame.new(unpack(frame))
	-- both stand still at the blow and shake with it
	if t > b.contact and t < b.contact + 0.13 then
		target += pair.frame.LookVector * math.sin((t - b.contact) * 380) * 0.05
	end
	local turns = table.clone(pose.turns)
	for _, joint in body.joints do
		local by = if joint.to == "Head" then head elseif TRUNKS[joint.to] then chest else 0
		if by ~= 0 then
			turns[joint.name] = (turns[joint.name] or CFrame.identity) * CFrame.Angles(math.rad(by), 0, 0)
		end
	end
	return target, { turns = turns, root = pose.root, squash = pose.squash }
end

-- the wound as the blade has it now, in the world
local function pierced(pair: Pair, t: number): Vector3
	local plan, root = pair.plan, pair.from
	if not plan then
		return root.Position
	end
	local kit, b = pair.entry.kit, pair.entry.beats
	local at = math.clamp(t, b.contact, b.hold)
	local lock = kit.lock
	local a, z = lock[1], lock[1]
	for i = 1, #lock do
		a, z = lock[i], lock[i + 1] or lock[i]
		if at < z.t then
			break
		end
	end
	local x = if z.t > a.t then math.clamp((at - a.t) / (z.t - a.t), 0, 1) else 0
	local p = {
		kit.wound[1] + a.x + (z.x - a.x) * x,
		kit.wound[2] + a.y + (z.y - a.y) * x,
		kit.wound[3] + a.z + (z.z - a.z) * x,
	}
	local q = FinisherShot.from(plan, p)
	return pair.frame * Vector3.new(q[1], q[2], q[3]) + UP * pair.lift
end

-- the place and pose of an enemy that is being finished; what it would do otherwise goes in and comes out for others
-- the third: how much of its body is its own in this clip, so that the dress of its phase has to stay off it (marks.own)
-- the fourth: for a dead boss, whether its own death may begin
function Finishers.victim(
	model: Model,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose
): (CFrame, MobBody.Pose, number, boolean?)
	local pair = byModel[model]
	if not pair then
		return foot, pose, 0, nil
	end
	local t, b = shown(pair), pair.entry.beats
	local clip = if body.jointed then pair.clips.victim else nil
	local goal: MobBody.Pose
	local target: CFrame? = nil
	local kit = pair.entry.kit ~= nil and body.jointed
	if kit then
		target, goal = struck(pair, body, foot, pose, t)
	elseif clip then
		goal = MobBody.sample(body, clip, t)
		if goal.root.Z > pair.throw then
			goal.root += Vector3.new(0, 0, pair.throw - goal.root.Z)
		end
	else
		goal = standIn(pair, t, pose)
		-- a person does not roll like a ball: he stays as he kneels until the last blow and is thrown on his back by it
		local thrown = pair.data.duel and MobClipIndex.get(body.kind, "launched")
		if thrown then
			goal = pose
			if t >= b.cut then
				pair.fell = pair.fell or os.clock()
				local fallen = os.clock() - (pair.fell :: number)
				local root =
					CFrame.new(0, 0, math.min(pair.throw, 4) * (1 - (1 - math.min(fallen / thrown.length, 1)) ^ 2))
				goal = MobBody.sample(body, thrown, math.min(fallen, thrown.length))
				goal.root = root * goal.root
			end
		end
	end
	local turned = Traverse.ease(t, 0, b.meet)
	local share = if clip or kit then turned else Traverse.ease(t, b.contact - 0.02, b.contact + 0.04)
	local hum = model:FindFirstChildOfClass("Humanoid")
	-- who lives gets up when the other one is free, even if that one stands there and touches no key: the server has let
	-- go of him long before the last frame, and his next attack must not be drawn as somebody lying down
	if not pair.let and pair.clock >= b.free and hum and hum.Health > 0 then
		pair.let = os.clock()
	end
	local last = pair.ended or pair.let
	-- the dead stay as they lie until they are gone
	if last and (hum == nil or hum.Health > 0) then
		local left = 1 - Traverse.ease(os.clock() - last, 0, EASE)
		turned *= left
		share *= left
		takeUp(pair)
		if left <= 0 then
			byModel[model] = nil
		end
	end
	local falls: boolean? = nil
	if pair.data.boss and body.jointed and (MobView :: any).state(model) == "dead" then
		if not pair.hands and (pair.ended or pair.clock >= b.free) then
			pair.hands = pair.let or os.clock()
		end
		local hands = pair.hands
		falls = hands ~= nil
		if hands then
			local left = Finisher.leaves(os.clock() - hands)
			share *= left
			local fight = (pair.data :: any).fight
			-- under a kit it may stand leaned or sunk, and its death begins upright
			if kit or fight and fight.fixed then
				-- its seat is part of it
				turned *= left
			end
		end
	end
	pair.body, pair.seenAt = body, t
	local at = foot:Lerp(target or pair.frame, turned)
	if kit then
		pair.foot = at
		pair.chest = pierced(pair, t)
	end
	for _, name in if kit then {} else CHEST do
		local piece = body.pieces[name]
		if piece then
			pair.chest = piece.part.Position
			break
		end
	end
	if falls and share <= 0 then
		return at, pose, 0, true
	end
	return at, MobBody.blend(pose, goal, share), if clip and clip.marks.own then share else 0, falls
end

---------------------------------------------------------------- what it looks and sounds like

-- the other enemies close by, in the space of the pair
type Foe = { at: { number }, radius: number, half: number }
local function crowd(pair: Pair): { Foe }
	local out: { Foe } = {}
	local mobs = workspace:FindFirstChild("Mobs")
	for _, model in if mobs then mobs:GetChildren() else {} do
		local other = rootOf(model :: Model)
		local hum = model:FindFirstChildOfClass("Humanoid")
		if
			other
			and model ~= pair.model
			and (not hum or hum.Health > 0)
			and (other.Position - pair.frame.Position).Magnitude < 24
		then
			local p = pair.frame:PointToObjectSpace(other.Position)
			local data = Mobs[model:GetAttribute("Kind") :: string]
			table.insert(out, {
				at = { p.X, p.Y, p.Z },
				radius = if data then data.radius else 2,
				half = if data then data.height / 2 else 2.5,
			})
		end
	end
	return out
end

-- a place from which both are seen (Rules/FinisherShot), without a wall in between and, if there is one, without
-- another enemy in between and with a free way for the camera. Nowhere free: the camera stays where it is
local function film(pair: Pair)
	local b, data = pair.entry.beats, pair.data
	local foes = crowd(pair)
	local camera = workspace.CurrentCamera
	local eye = pair.frame:PointToObjectSpace(camera.CFrame.Position)
	local now = { eye.X, eye.Y, eye.Z }
	local up = pair.lift + stood(pair)
	local scene = FinisherShot.scene(b, if pair.six then Body6.raw(pair.six) else pair.clips.attacker, function(t)
		local p = mark(pair, t)
		return { p.X, p.Y + up, p.Z }
	end, {
		stand = data.stand,
		radius = data.radius,
		height = data.height,
		throw = pair.throw,
		rig = MobRigIndex[pair.model:GetAttribute("Kind") :: string],
		clip = pair.clips.victim,
		keys = pair.entry.victim,
	}, pair.race)
	local view = camera.ViewportSize
	-- never across the line between the two when both sides are as good. His right is -x
	local way = if eye.X > 0 then -1 else 1
	local shots = FinisherShot.list(scene, view.X / math.max(view.Y, 1), way, #foes >= CROWD)
	local function world(p: { number }): Vector3
		return pair.frame * Vector3.new(p[1], p[2], p[3])
	end
	local points = {}
	for _, moment in scene.marks do
		table.insert(points, world(moment.heart))
		table.insert(points, world(moment.chest))
	end
	local last = Finisher.when(b, b.free, pair.short)
	local time = (last - pair.raw) / pair.speed + FinisherShot.EASE
	for round = 1, 3 do
		for _, shot in shots do
			local free = round > 1 or not FinisherShot.crosses(scene, now, shot.from)
			for _, foe in if round < 3 then foes else {} do
				for _, moment in scene.marks do
					free = free
						and CameraRules.between(shot.from, moment.heart, foe.at, foe.radius, foe.half) > 0
						and CameraRules.between(shot.from, moment.chest, foe.at, foe.radius, foe.half) > 0
				end
			end
			if free and ShoulderCamera.film(world(shot.from), world(shot.look), points, time) then
				return
			end
		end
	end
end

-- what is seen during a finisher: numbers, other enemies' warnings, and what lies over the whole picture
local STAY = { DamageNumbers = true, MobWarnings = true, ScreenEffects = true, HurtWash = true, TouchGui = true }

-- where the weapon and the body meet as they were drawn last, else the chest
local function meeting(pair: Pair): Vector3
	if pair.plan and pair.part then
		local at = pierced(pair, pair.clock)
		pair.wound = { part = pair.part, at = pair.part.CFrame:PointToObjectSpace(at) }
		return at
	end
	local body = pair.body
	local least, at, on = math.huge, nil :: Vector3?, nil :: BasePart?
	for name, piece in if body then body.pieces else {} do
		local part = piece.part
		if FinisherMeet.CARRIED[name] or piece.faded >= 1 then
			continue
		end
		local half = part.Size / 2
		for index, weapon in FinisherMeet.WEAPON[pair.race] or {} do
			local held = pair.held[weapon.which]
			if not held then
				continue
			end
			local from = part.CFrame:PointToObjectSpace(held * Vector3.new(unpack(weapon.from)))
			local to = part.CFrame:PointToObjectSpace(held * Vector3.new(unpack(weapon.to)))
			local far, spot = FinisherMeet.box(
				{ from.X, from.Y, from.Z },
				{ to.X, to.Y, to.Z },
				{ half.X, half.Y, half.Z }
			)
			far = math.max(0, far - weapon.r) + (if FinisherMeet.TRUNK[name] then 0 else FinisherMeet.LIMB)
			if far < least then
				least, at, on = far, part.CFrame * Vector3.new(spot[1], spot[2], spot[3]), part
				pair.struck = index
			end
		end
	end
	-- a body that is not where it should be (it flew against a wall) is not hit in the air
	if at and on and least < 3 then
		pair.wound = { part = on, at = on.CFrame:PointToObjectSpace(at) }
		return at
	end
	return pair.chest or pair.frame * Vector3.new(0, pair.data.stand, 0)
end

-- a hammer and a shield always go on into the ground
local HEAVY: { [string]: boolean } = { forgekin = true, terran = true }

local function wound(pair: Pair): Vector3
	local one = pair.wound
	return if one and one.part.Parent
		then one.part.CFrame * one.at
		else pair.chest or pair.frame * Vector3.new(0, pair.data.stand, 0)
end

local function numbers(): any
	return require(script.Parent:WaitForChild("DamageNumbers") :: any) :: any
end

-- your own number comes with the blow, the server's word only corrects it
local function number(pair: Pair, index: number)
	local blows = pair.entry.beats.blows
	local last = index == 2
	local hum = pair.model:FindFirstChildOfClass("Humanoid")
	if not pair.mine or not hum or pair.told >= index then
		return
	end
	local row = blows[if last then #blows else 1]
	local damage = Finisher.damage(last, row.part, pair.health, hum.MaxHealth, pair.weak, pair.data.boss)
	pair.health -= damage
	local one, kind = pair.wound, FinisherForce.RACES[pair.race]
	local part = if one then one.part else rootOf(pair.model)
	if damage > 0 and part and kind then
		local shown = FinisherForce.number(last, row.part, hum.MaxHealth, pair.weak, pair.data.boss)
		-- over the body, not over the wound
		numbers().finisher(pair.model, part, shown, kind.number, last, if last then 2.6 else 1.6)
		if pair.told >= index then
			numbers().answered(pair.model)
		end
	end
end

local function blow(pair: Pair, index: number, root: BasePart)
	local at, heavy = meeting(pair), index == 2
	local floor = Vector3.new(at.X, pair.frame.Y, at.Z)
	local height = pair.data.height
	local swing = pair.swings[pair.struck or 1]
	local along = if swing then swing.Unit else (at - root.Position).Unit
	if not FinisherFx.blow(pair.race, at, root.Position, along, floor, height, heavy) then
		Casts().impact(pair.race, at, root.Position, heavy)
	end
	if heavy and pair.race == "umbral" then
		FinisherFx.after(pair.char)
	end
	-- a blow that goes down, or into somebody who lies on the ground, goes on into it
	local down = along.Y < -0.5 or at.Y - floor.Y < 2.2 or HEAVY[pair.race]
	if down then
		local size = FinisherForce.across(pair.race, height, heavy, false)
		FinisherFx.ground(pair.race, floor, size, heavy)
	end
	Sfx.play(if heavy then "hit_finisher" else "hit_light", { at = at, race = pair.race })
	number(pair, index)
	if pair.mine then
		local share = if heavy then 1 else FinisherForce.FIRST
		ShoulderCamera.thump(along, share)
		-- for whoever has no filmed picture (a wall on every side)
		ShoulderCamera.trauma(0.65 * share)
		if heavy and not ShoulderCamera.steady() then
			FinisherFx.frame()
		end
	end
end

-- the body comes down: a beat of its own, well after the blow (Rules/FinisherForce.lands)
local function land(pair: Pair)
	local clip, data = pair.clips.victim, pair.data
	if pair.lands == nil then
		local rig = MobRigIndex[pair.model:GetAttribute("Kind") :: string]
		pair.lands = false
		if clip and rig then
			local enemy = {
				stand = data.stand,
				radius = data.radius,
				height = data.height,
				throw = pair.throw,
				rig = rig,
				clip = clip,
				keys = pair.entry.victim,
			}
			pair.lands = FinisherForce.lands(pair.hits[2], pair.entry.beats.length, function(t: number): number
				return FinisherShot.trunk(enemy, t)
			end) or false
		end
	end
	local when = pair.lands
	if not when or pair.clock < when then
		return
	end
	pair.lands = false
	local at = pair.chest or pair.frame.Position
	local floor = Vector3.new(at.X, pair.frame.Y, at.Z)
	FinisherFx.ground(pair.race, floor, FinisherForce.across(pair.race, data.height, true, false) * 0.7, false)
	Sfx.play("slam", { at = floor, volume = 0.9 })
	if pair.mine and not pair.ended then
		ShoulderCamera.thump(-UP, 0.35)
	end
end

-- an enemy that fell here in your own finisher: gives a function that waits for the moment its loot comes out and says
-- where. Nothing for every other death
function Finishers.loot(position: Vector3): (() -> Vector3)?
	for _, pair in byModel do
		local cut = Finisher.when(pair.entry.beats, pair.hits[2], pair.short)
		local now = pair.ended == nil or os.clock() - pair.ended < 0.3
		local near = ((pair.frame.Position - position) * FLAT).Magnitude < 14
		if pair.mine and now and near and not pair.paid and pair.raw > cut - 0.3 then
			pair.paid = true
			return function(): Vector3
				task.wait(math.max(0, (cut - pair.raw) / pair.speed + LOOT))
				return wound(pair)
			end
		end
	end
	return nil
end

-- the ribbon of the rip: along the way the point went
local function ripped(pair: Pair, root: BasePart)
	local b, name = pair.entry.beats, pair.six :: string
	local places, out = {}, {}
	for i = 0, 8 do
		local weapon = Body6.weapon(Body6.sample(name, b.hold + (b.cut - b.hold) * i / 8), "RW")
		if weapon then
			local at = root.CFrame * weapon
			-- the outer part of the blade draws it
			table.insert(places, at * Vector3.new(0, 0, -6))
			table.insert(out, at.LookVector)
		end
	end
	local plain = Imbue.plain(pair.char:GetAttribute("Make"))
	SlashFx.path(places, out, 3, { race = pair.race, plain = plain, weight = 1.55 })
end

-- the beats of a kit's clip as they come
local function beats(pair: Pair, root: BasePart)
	local list = pair.entry.kit.events
	while pair.plan and list[pair.beat] and pair.clock >= list[pair.beat].t do
		local what = list[pair.beat].what
		pair.beat += 1
		local at = pierced(pair, pair.clock)
		local weapon = pair.held.RW
		FinisherFx.beat(what, {
			char = pair.char,
			model = pair.model,
			race = pair.race,
			plain = Imbue.plain(pair.char:GetAttribute("Make")),
			mine = pair.mine,
			wound = at,
			floor = Vector3.new(at.X, pair.frame.Y, at.Z),
			along = if weapon then weapon.LookVector else -pair.frame.LookVector,
			size = pair.data.height,
		})
		if what == "rip" then
			ripped(pair, root)
		elseif what == "slam" and pair.mine then
			ShoulderCamera.thump(-UP, 1)
			Sfx.play("slam", { at = at })
		elseif what == "twist" then
			Sfx.play("hit_light", { at = at, race = pair.race })
		end
	end
end

-- the drawn lens of a kit's clip, on whichever side of him there is room
local function filmKit(pair: Pair)
	local kit, plan, b = pair.entry.kit, pair.plan :: FinisherShot.Plan, pair.entry.beats
	local wide = FinisherShot.wide(pair.data.height)
	local function lens(side: number, t: number): (Vector3, Vector3)
		local shot = FinisherShot.lens(kit, plan, t, side, wide)
		local up = UP * pair.lift
		return pair.frame * Vector3.new(unpack(shot.from)) + up, pair.frame * Vector3.new(unpack(shot.look)) + up
	end
	local time = (Finisher.when(b, b.free, pair.short) - pair.raw) / pair.speed + FinisherShot.EASE
	local points = { pierced(pair, b.contact), path(pair, b.contact).Position }
	for _, side in { 1, -1 } do
		local from, look = lens(side, pair.clock)
		local filmed = ShoulderCamera.film(from, look, points, time, nil, function(_: number): CFrame
			return CFrame.lookAt(lens(side, pair.clock))
		end)
		if filmed then
			return
		end
	end
end

local function effects(pair: Pair, dt: number)
	local root = rootOf(pair.char)
	if not root then
		return
	end
	local b, t = pair.entry.beats, pair.clock
	if pair.entry.kit then
		beats(pair, root)
	end
	-- a kit's lens is placed from the wound, which is known once the boss has been drawn
	if pair.mine and not pair.filmed and (not pair.entry.kit or pair.plan) then
		-- at once, so the camera is in its place before the blade goes in
		pair.filmed = true
		if pair.plan then
			filmKit(pair)
		else
			film(pair)
		end
		if player:GetAttribute("UIOpen") ~= true then
			ScreenClear.hide("finisher", STAY)
		end
	end
	-- 1 the blade starts, 2 it is in, 3 it goes out, 4 the cut has landed, 5 its trail ends
	local first, cut = pair.hits[1], pair.hits[2]
	local moments = { if pair.six then first - 0.07 else b.meet * 0.6, first, math.min(b.hold, cut), cut, cut + 0.16 }
	while moments[pair.next] and t >= moments[pair.next] do
		local step = pair.next
		-- a blow waits until both bodies have been drawn in it. Who is not drawn at all is not waited for
		local drawn = math.min(pair.seenAt, if pair.six then pair.heldAt else math.huge)
		if (step == 2 or step == 4) and drawn < moments[step] - 1e-3 and t < moments[step] + 0.06 then
			break
		end
		pair.next += 1
		if step == 1 or step == 3 then
			trail(pair, true)
			Casts().sound("whoosh", 0.5, if step == 1 then 1.2 else 0.95, root.Position)
		elseif step == 2 then
			trail(pair, false)
			blow(pair, 1, root)
			letGo(pair)
		elseif step == 4 then
			blow(pair, 2, root)
		else
			trail(pair, false)
		end
	end
	-- a little of it stays at the wound while the weapon is in
	if t > first and t < b.hold then
		pair.motes -= dt
		if pair.motes <= 0 then
			pair.motes = 0.14
			FinisherFx.hold(pair.race, wound(pair))
		end
	end
end

---------------------------------------------------------------- your own body

local function giveBack(pair: Pair, broken: boolean)
	own = nil
	ended(pair)
	ShoulderCamera.release()
	ScreenClear.show("finisher")
	Traversal.face(nil)
	pcall(function()
		trail(pair, false)
	end)
	pair.char:SetAttribute("Finisher", nil)
	local root, hum = rootOf(pair.char), pair.char:FindFirstChildOfClass("Humanoid")
	if root and hum and hum.Health > 0 then
		local high = pair.entry.travel ~= nil and broken
		hum:ChangeState(if high then State.Freefall else State.Running)
		root.AssemblyLinearVelocity = hum.MoveDirection * hum.WalkSpeed * pair.speed
	end
end

local function drive(pair: Pair, dt: number)
	local root, hum = rootOf(pair.char), pair.char:FindFirstChildOfClass("Humanoid")
	if player.Character ~= pair.char or not root or not hum or hum.Health <= 0 then
		giveBack(pair, true)
		return
	end
	if not pair.confirmed and os.clock() - pair.pressed > PATIENCE then
		giveBack(pair, true)
		return
	end
	local before = path(pair, shown(pair))
	tick(pair, dt)
	local after = path(pair, shown(pair))
	root.CFrame = before
	root.AssemblyLinearVelocity = (after.Position - before.Position) / dt + UP * workspace.Gravity * dt / 2
	root.AssemblyAngularVelocity = Vector3.zero
	local b = pair.entry.beats
	local wants = pair.clock >= b.free and (hum.MoveDirection.Magnitude > 0.1 or Traversal.wants())
	if wants or pair.raw >= Finisher.length(b, pair.short) then
		giveBack(pair, false)
	end
end

-- true while one runs. Past its exit it makes room for whoever asks, so an attack can follow at once
function Finishers.busy(): boolean
	local pair = own
	if pair and pair.clock >= pair.entry.beats.free then
		giveBack(pair, false)
		return false
	end
	return pair ~= nil
end

---------------------------------------------------------------- choosing

local function stateOf(model: Model): string?
	local ask = (MobView :: any).state
	return if ask then ask(model) else nil
end

-- enemies the key is let through for a moment: no side had room, or the server said no
local shut: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
local SHUT = 2

-- has he the finisher of this one? The server says who took part and who is first (MobService)
local function due(model: Model): boolean
	if model:GetAttribute("FinishAnyone") ~= true and model:GetAttribute("Part" .. player.UserId) ~= true then
		return false
	end
	local first = model:GetAttribute("FinishFirst")
	local till = (model:GetAttribute("FinishFirstTill") or 0) :: number
	return first == nil or first == player.UserId or workspace:GetServerTimeNow() >= till
end

local function finishable(model: Model, data: Mobs.Mob): boolean
	if (shut[model] or 0) > os.clock() or not due(model) then
		return false
	end
	local hum = model:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 or byModel[model] then
		return false
	end
	local state = stateOf(model)
	if state == "pinned" or state == "launched" or state == "leash" or state == "dead" then
		return false
	end
	return data.boss == true and state == "kneel"
end

local function raceNow(): string
	return (player:GetAttribute("Race") or "") :: string
end

-- the enemy that is meant: in reach, before the lens (the shoulder camera also shows one that kneels behind his
-- shoulder, with its golden edge), the nearest to the middle of the view
local function pick(): (Model?, FinisherMoves.Entry?, Mobs.Mob?)
	local root = rootOf(player.Character)
	local folder = workspace:FindFirstChild("Mobs")
	if not root or not folder or player:GetAttribute("Armed") ~= true then
		return nil, nil, nil
	end
	local lens = workspace.CurrentCamera.CFrame
	local look = lens.LookVector * FLAT
	look = if look.Magnitude > 0.01 then look.Unit else root.CFrame.LookVector
	local best: Model?, bestEntry: FinisherMoves.Entry?, bestData: Mobs.Mob?, most = nil, nil, nil, -math.huge
	for _, child in folder:GetChildren() do
		local model = child :: Model
		local data, target = Mobs[model:GetAttribute("Kind") :: any], rootOf(model)
		if not data or not target then
			continue
		end
		local line = target.Position - root.Position
		local far = (line * FLAT).Magnitude
		if far > Finisher.REACH + data.radius or math.abs(line.Y) > Finisher.HEIGHT + data.stand then
			continue
		end
		local ahead = if far > 0.5 then look:Dot((line * FLAT).Unit) else 1
		local score = ahead + 1 - far / 20
		local seen = lens:PointToObjectSpace(target.Position).Z < -1
		if seen and score > most and finishable(model, data) then
			local entry = entryOf(player, player.Character :: Model, raceNow(), model, data)
			if entry then
				best, bestEntry, bestData, most = model, entry, data, score
			end
		end
	end
	return best, bestEntry, bestData
end

local function newPair(
	char: Model,
	model: Model,
	race: string,
	entry: FinisherMoves.Entry,
	class: string,
	data: Mobs.Mob,
	frame: CFrame,
	from: CFrame
): Pair
	local floor = Probe.floor(char, frame * Vector3.new(0, 0, -(data.radius + entry.gap)))
	local back = -frame.LookVector
	local middle = frame.Position + UP * math.min(data.stand, 2.5)
	local clip, named = sixOf(char, race, class, model:GetAttribute("Kind") :: string, entry)
	local hum = model:FindFirstChildOfClass("Humanoid")
	local health, most = if hum then hum.Health else 0, if hum then hum.MaxHealth else 1
	local contact, cut = FinisherMeet.when(race, class, entry.beats.contact, entry.beats.cut)
	-- a clip by kit lands where its own beats say
	if entry.kit then
		contact, cut = entry.beats.contact, entry.beats.cut
	end
	return {
		char = char,
		model = model,
		mine = false,
		race = race,
		entry = entry,
		clips = if entry.kit
			then { attacker = nil, victim = nil }
			else clipsOf(race, class, model:GetAttribute("Kind") :: string),
		six = clip,
		named = named,
		ribbons = {},
		fed = 0,
		was = nil,
		key = `finisher {serverNow()}`,
		data = data,
		frame = frame,
		start = serverNow(),
		clock = 0,
		raw = 0,
		short = false,
		speed = 1,
		confirmed = true,
		pressed = os.clock(),
		from = from,
		lift = if floor then math.clamp(floor - frame.Y, -Finisher.SLOPE, Finisher.SLOPE) else 0,
		throw = math.max(0, Probe.room(char, middle, back * (12 + data.radius)) - data.radius),
		chest = nil,
		next = 1,
		motes = 0,
		filmed = false,
		ended = nil,
		hits = { contact, cut },
		held = {},
		heldAt = -1,
		body = nil,
		seenAt = -1,
		wound = nil,
		health = health,
		weak = health / most <= Enemy.FINISH,
		told = 0,
		dropped = {},
		paid = false,
		tips = {},
		swings = {},
		struck = nil,
		lands = nil,
		plan = nil,
		part = nil,
		spot = nil,
		foot = nil,
		beat = 1,
	}
end

local function begin(): boolean
	local model, entry, data = pick()
	local char = player.Character
	local root, hum = rootOf(char), char and char:FindFirstChildOfClass("Humanoid")
	if not model or not entry or not data or not char or not root or not hum or hum.Health <= 0 or not remote then
		return false
	end
	local fight = BodyOwner.fight(char:GetAttribute("Attacking"), char:GetAttribute("Burden"))
	if own or fight == "attack" or Traversal.busy() or Traversal.blocked() then
		return false
	end
	local target = rootOf(model) :: BasePart
	local foot = target.Position - UP * data.stand
	local line = (root.Position - foot) * FLAT
	local toward = if line.Magnitude > 0.1 then line else -root.CFrame.LookVector * FLAT
	local face = target.CFrame.LookVector
	local stand = Probe.stand(root, hum)
	local way: number? = nil
	-- the first side on which there is a floor and nothing in the way
	for _, yaw in Finisher.ways(math.atan2(-face.X, -face.Z), math.atan2(-toward.X, -toward.Z)) do
		local at = foot + CFrame.Angles(0, yaw, 0).LookVector * (data.radius + entry.gap)
		local floor = Probe.floor(char, at)
		if floor and math.abs(floor - foot.Y) <= Finisher.SLOPE then
			local goal = Vector3.new(at.X, floor + stand + 0.2, at.Z)
			local lifted = root.Position + UP * 0.2
			if Probe.free(char, lifted, goal) and Probe.room(char, goal, target.Position - goal) > data.radius then
				way = yaw
				break
			end
		end
	end
	if not way then
		-- no room anywhere: the prompt goes and the key is the ability again
		shut[model] = os.clock() + SHUT
		return false
	end
	local class = Finisher.class(data.height, data.boss)
	local frame = CFrame.new(foot) * CFrame.Angles(0, way, 0)
	local pair = newPair(char, model, raceNow(), entry, class, data, frame, root.CFrame)
	pair.mine, pair.confirmed = true, false
	pair.speed = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	own, byChar[char], byModel[model] = pair, pair, pair
	pressedAt = -math.huge
	-- what is left of a swing is not picked up again
	char:SetAttribute("MoveCut", os.clock())
	char:SetAttribute("Finisher", true)
	hum:ChangeState(State.Physics)
	Traversal.face(-frame.LookVector)
	remote:FireServer(model, pair.start, way)
	return true
end

-- E: starts one, or keeps the wish for a moment. True whenever the prompt is up, so the key does nothing else then.
-- False when there is nobody to finish
function Finishers.try(): boolean
	if Finishers.busy() then
		return true
	elseif begin() then
		return true
	end
	if pick() then
		pressedAt = os.clock()
		return true
	end
	return false
end

---------------------------------------------------------------- what the server says

local function onStart(
	char: Model,
	model: Model,
	foot: Vector3,
	yaw: number,
	start: number,
	short: boolean,
	speed: number
)
	local mine = own
	if mine and mine.char == char and mine.model == model then
		mine.confirmed, mine.start, mine.short, mine.speed = true, start, short, speed
		return
	end
	local owner = Players:GetPlayerFromCharacter(char)
	local root = rootOf(char)
	local data = Mobs[model:GetAttribute("Kind") :: any]
	-- an answer to something that was given up already
	if not owner or owner == player or not root or not data then
		return
	end
	local race = (owner:GetAttribute("Race") or "") :: string
	local entry, class = entryOf(owner, char, race, model, data)
	if not entry then
		return
	end
	local frame = CFrame.new(foot) * CFrame.Angles(0, yaw, 0)
	local pair = newPair(char, model, race, entry, class, data, frame, root.CFrame)
	pair.start, pair.short, pair.speed = start, short, speed
	-- it began a moment ago, the way to the mark is short enough to be skipped
	pair.raw = math.max(0, (serverNow() - start) * speed - 0.05)
	byChar[char], byModel[model] = pair, pair
	if own and (own :: Pair).model == model then
		-- somebody was faster
		giveBack(own :: Pair, true)
	end
end

local function onStop(char: Model, model: Model?)
	local pair = byChar[char]
	if not pair or (model and pair.model ~= model) then
		return
	end
	if pair == own then
		numbers().refuse(pair.model)
		giveBack(pair, true)
	else
		ended(pair)
	end
end

local function onBlow(char: Model, model: Model, damage: number)
	local pair = byModel[model]
	if pair then
		pair.told += 1
	end
	if pair and pair.mine then
		-- his own is drawn already, or comes with the blow
		numbers().answered(model)
		return
	end
	local kind = pair and FinisherForce.RACES[pair.race]
	numbers().show(
		if pair then wound(pair) else model:GetPivot().Position,
		damage,
		kind and kind.number,
		model,
		char == player.Character
	)
end

---------------------------------------------------------------- the prompt

local function prompt(key: InputAction)
	local gui = Instance.new("BillboardGui")
	gui.Name, gui.ResetOnSpawn, gui.Active = "FinisherPrompt", false, true
	gui.Size, gui.AlwaysOnTop, gui.LightInfluence = UDim2.fromOffset(52, 52), true, 0
	gui.Enabled = false
	local button = Instance.new("TextButton")
	button.Size, button.BackgroundTransparency, button.Text = UDim2.fromScale(1, 1), 1, ""
	button.Parent = gui
	local diamond = Instance.new("Frame")
	diamond.AnchorPoint, diamond.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	diamond.Size, diamond.Rotation = UDim2.fromOffset(28, 28), 45
	diamond.BackgroundColor3, diamond.BorderSizePixel = Color3.fromRGB(176, 40, 48), 0
	diamond.Parent = button
	local edge = Instance.new("UIStroke")
	edge.Color, edge.Thickness = Color3.fromRGB(246, 243, 232), 1.5
	edge.Parent = diamond
	local label = Instance.new("TextLabel")
	label.Size, label.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	label.Font, label.TextSize, label.TextColor3 = Enum.Font.GothamBold, 15, Color3.fromRGB(246, 243, 232)
	label.ZIndex = 2
	label.Parent = button
	local binding = Instance.new("InputBinding")
	binding.UIButton = button
	binding.Parent = key
	local function name()
		local device = UserInputService.PreferredInput
		label.Text = if device == Enum.PreferredInput.Gamepad
			then "Y"
			elseif device == Enum.PreferredInput.Touch then ""
			else "E"
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(name)
	name()
	gui.Parent = player:WaitForChild("PlayerGui")
	local looked = 0
	RunService.PreRender:Connect(function(dt: number)
		looked += dt
		if looked < 0.1 then
			return
		end
		looked = 0
		local model, _, data = nil, nil, nil
		if not own and not Traversal.blocked() then
			model, _, data = pick()
		end
		local target = rootOf(model)
		if gui.Adornee ~= target then
			gui.Adornee = target
		end
		gui.Enabled = target ~= nil
		if data then
			gui.StudsOffsetWorldSpace = Vector3.new(0, data.height * 0.28 + 1.2, 0)
		end
	end)
end

local started = false
function Finishers.start()
	if started or not Features.Combat then
		return
	end
	started = true
	-- the enemies are drawn by MobView, which asks here for the ones that are held
	(MobView :: any).pair = Finishers.victim
	CameraClear.spare = function(model: Model): boolean
		local pair = byModel[model]
		return pair ~= nil and pair.ended == nil
	end
	local context = Instance.new("InputContext")
	context.Parent = script
	local key = Instance.new("InputAction")
	key.Name = "Finisher"
	-- the same keys as the E ability, which stands back while the prompt is up (Combat.client)
	for _, code in { Enum.KeyCode.E, Enum.KeyCode.ButtonY } do
		local binding = Instance.new("InputBinding")
		binding.KeyCode = code
		binding.Parent = key
	end
	key.Parent = context
	key.Pressed:Connect(function()
		if not Traversal.blocked() and not PadKeys.taken(Enum.KeyCode.ButtonY) then
			Finishers.try()
		end
	end)
	task.spawn(function()
		local event = Net.event("Finisher")
		event.OnClientEvent:Connect(function(what: string, char: Model?, model: Model?, ...: any)
			-- a body that is not streamed in arrives as nothing
			if not char then
				return
			end
			if what == "refused" then
				if own and not (own :: Pair).confirmed then
					shut[(own :: Pair).model] = os.clock() + SHUT
					giveBack(own :: Pair, true)
				end
			elseif what == "stop" then
				onStop(char, model)
			elseif model and what == "start" then
				onStart(char, model, ...)
			elseif model and what == "blow" then
				onBlow(char, model, ...)
			end
		end)
		remote = event
		prompt(key)
	end)
	RunService.PreSimulation:Connect(function(dt: number)
		if own then
			drive(own, dt)
		elseif os.clock() - pressedAt < KEEP then
			begin()
		end
		for _, pair in byModel do
			if not pair.mine and not pair.ended then
				tick(pair, dt)
				if pair.raw >= Finisher.length(pair.entry.beats, pair.short) or not pair.char.Parent then
					ended(pair)
				end
			end
			if not pair.ended then
				effects(pair, dt)
			end
			-- he has walked on, and the dead still has to come down
			local hum = pair.model:FindFirstChildOfClass("Humanoid")
			local falls = pair.mine and pair.ended and pair.clock >= pair.entry.beats.free
			if falls and (not hum or hum.Health <= 0) and pair.raw < Finisher.length(pair.entry.beats, false) then
				tick(pair, dt)
			end
			if pair.next > 4 then
				land(pair)
			end
			-- its body is gone, or nobody asks for it because the hook in MobView is missing. A dead one is kept for as
			-- long as there is a body, or that would jump back to where it stood
			local dead = hum ~= nil and hum.Health <= 0
			if not pair.model.Parent or (pair.ended and not dead and os.clock() - pair.ended > 4) then
				byModel[pair.model] = nil
			end
		end
	end)
end

return Finishers
