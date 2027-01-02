--!strict
-- the one place that shows "somebody does move X": the animation, the timeline of the kit (effects, sound, trail, shake,
-- view, hit stop, body movement) and the way out. Combat.client runs it for you, OtherPlayers.client for everyone else
-- (told by the server's Cast remote). It draws only: damage is the server's, from the same times.
--
-- two clocks: time runs with the server and decides when the next move may start, shown is the pose on screen.
-- Hit stop holds shown, afterwards it runs a little faster until it has caught up.
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local ClipIndex = require(Shared.Data.ClipIndex)
local HeldWeapons = require(Shared.Data.HeldWeapons)
local KitIndex = require(Shared.Data.KitIndex)
local Moves = require(Shared.Data.Moves)
local Races = require(Shared.Data.Races)
local Attacks = require(Shared.Data.Attacks)
local WeaponStandIns = require(Shared.Data.WeaponStandIns)
local Swings = require(Shared.Data.Swings)
local Stance = require(Shared.Rules.Stance)
local Clip = require(Shared.Rules.Clip)
local Combat = require(Shared.Rules.Combat)
local BladePath = require(Shared.Rules.BladePath)
local Imbue = require(Shared.Rules.Imbue)
local Impact = require(Shared.Rules.Impact)
local Remote = require(Shared.Rules.Remote)
local Net = require(Shared.Net)
local Client = script.Parent
local BladeTrail = require(Client:WaitForChild("BladeTrail"))
local Bolts = require(Client:WaitForChild("Bolts"))
local Body6 = require(Client:WaitForChild("Body6"))
local ClipPlayer = require(Client:WaitForChild("ClipPlayer"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
local Rig = require(Client:WaitForChild("Rig"))
local Sfx = require(Client:WaitForChild("Sfx"))
local ShoulderCamera = require(Client:WaitForChild("ShoulderCamera"))
local SkillForms = require(Client:WaitForChild("SkillForms"))
local StepFx = require(Client:WaitForChild("StepFx"))
local SwingFx = require(Client:WaitForChild("SwingFx"))
local KitFx = Client:WaitForChild("KitFx")
local AnimKit = Client:WaitForChild("AnimKit")
local KitSwing = (require :: any)(AnimKit:WaitForChild("KitSwing"))
local SlashFx = require(script.Parent:WaitForChild("SlashFx"))
local SlashBurst = (require :: any)(AnimKit:WaitForChild("SlashBurst"))
local KitImpact = (require :: any)(AnimKit:WaitForChild("Impact"))

local player = Players.LocalPlayer

local BLEND_IN, BLEND_OUT = 0.05, 0.14
-- how much faster the pose runs while it catches up after hit stop, and how much it still creeps during it
local CATCH_UP, CREEP = 0.25, 0.04
local EARSHOT = 140
local SOUNDS: { [string]: number } = { whoosh = 7118966167, impact = 128314503038887, chime = 8454586330 }
local VIOLET = Color3.fromRGB(150, 70, 255)
-- in the plain combo of these the blade itself is the main shape, so the cut of KitFx stands back behind its ribbon.
-- The others draw something a blade does not (ink that hangs, claw marks, water, a ghost scythe, notes) and keep it
local TRACED: { [string]: boolean } = { cindren = true, zephyrin = true, terran = true, forgekin = true }

-- a stretch of the clip in which the blade leaves its ribbon
type Cut = { ribbons: { BladeTrail.Ribbon }, from: number, to: number? }
-- index is its place in the timeline of the kit
type Beat = { at: number, event: Moves.TimelineEvent, hit: number, index: number }
export type Cast = {
	-- the marks of a move of the anim-kit, the next one of them, and their colour
	looks: { any },
	drawn: boolean,
	look: number,
	hue: Color3,
	id: string,
	rule: Moves.Move,
	char: Model,
	root: BasePart,
	mine: boolean,
	clip: Clip.Clip?,
	-- what the ribbons ask for the arms. A move only the block body has a clip of borrows one, its blade is looked up there
	path: Clip.Clip?,
	parts: { { swing: string, at: number, speed: number } },
	part: number,
	from: Rig.Pose?,
	guard: any,
	snapshot: ClipPlayer.Turns?,
	pace: number,
	speed: number,
	time: number,
	shown: number,
	hold: number,
	age: number,
	beats: { Beat },
	next: number,
	struck: number,
	strikes: { number },
	count: number,
	touched: boolean,
	cuts: { Cut },
	-- where the body stood in the last frame
	was: CFrame,
	reach: number,
	colour: Color3,
	-- how a weapon without magic sounds. With it the move shows nothing of the element (Rules/Imbue)
	voice: string?,
	dash: { left: number, velocity: Vector3, through: boolean }?,
	-- somebody else's: where the server says its dashes end, who draws the body there, how far beside its root it is
	-- drawn, and how long the clip has stood in front of a dash nobody has told of yet
	ways: { [number]: Vector3 },
	onDash: ((Vector3, number, boolean?) -> ())?,
	aside: { number }?,
	waited: number,
	-- the root travel drawn into the block clip and how much of it has been walked, see Rules/Clip.travel
	travel: { number }?,
	gone: { number },
	-- 0 while he still runs in and his legs with him, 1 when the legs belong to the move
	stands: number,
	hang: number,
	drop: number?,
	ends: { () -> () },
	over: boolean,
	onStrike: Strike?,
}
-- your own weapon landing: which hit, who is inside its area right now, how strong it is and how long it stands still
export type Strike = (number, { Model }, Impact.Strength, number) -> ()
export type Options = {
	mine: boolean?,
	-- how fast the move runs: haste times the lab's slow motion
	pace: number?,
	-- seconds of the move that are already over
	late: number?,
	reach: number?,
	-- the pose the old swings start from
	from: Rig.Pose?,
	worn: ClipPlayer.Worn?,
	onStrike: Strike?,
	-- for the body of another player: carries it to a point within some seconds, and is told of it by Casts.way
	onDash: ((Vector3, number, boolean?) -> ())?,
	aside: { number }?,
}

local Casts = {}

-- the lab's slow motion, 1 everywhere else
function Casts.speed(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

local output: AudioDeviceOutput? = nil
function Casts.sound(what: string | number, volume: number, pitch: number, from: Vector3?)
	local id = if type(what) == "number" then what else SOUNDS[what]
	if not id then
		warn(`Casts: no sound is called {what}`)
		return
	end
	if player:GetAttribute("Sfx") == false then
		return
	end
	if from then
		volume *= math.clamp(1 - (from - workspace.CurrentCamera.CFrame.Position).Magnitude / EARSHOT, 0, 1)
		if volume <= 0.01 then
			return
		end
	end
	local out = output or Instance.new("AudioDeviceOutput")
	output, out.Parent = out, script
	local source, wire = Instance.new("AudioPlayer"), Instance.new("Wire")
	source.Asset, source.Volume, source.PlaybackSpeed = `rbxassetid://{id}`, volume, pitch
	wire.SourceInstance, wire.TargetInstance, wire.Parent = source, out, source
	source.Parent = script
	source:Play()
	Debris:AddItem(source, 6)
end

-- the tip of the weapon while it points ahead of him, that is where a thrown thing leaves it
function Casts.muzzle(char: Model, from: CFrame): Vector3?
	for _, blade in char:GetChildren() do
		if blade.Name == "Blade" and blade:IsA("BasePart") then
			local tip = (blade.CFrame * CFrame.new(0, 0, -blade.Size.Z / 2)).Position
			local at = from:PointToObjectSpace(tip)
			if at.Z < -2 and at.Magnitude < 10 then
				return tip
			end
		end
	end
	return nil
end

-- the strip along the blade in one hand, or in any
local function bladeIn(char: Model, side: string?): BasePart?
	for _, blade in char:GetChildren() do
		if blade.Name == "Blade" and blade:IsA("BasePart") then
			local weld = blade:FindFirstChildOfClass("Weld")
			local hand = weld and weld.Part0
			if not side or (hand and string.lower(string.sub(hand.Name, 1, #side)) == side) then
				return blade
			end
		end
	end
	return nil
end

-- on: true and false for every blade, "right" or "left" for only the one in that hand
function Casts.trail(char: Model, on: boolean | string)
	local only = if type(on) == "string" then bladeIn(char, on) else nil
	for _, blade in char:GetChildren() do
		local trail = blade.Name == "Blade" and blade:FindFirstChild("BladeTrail")
		if trail and trail:IsA("Trail") then
			trail.Enabled = if type(on) == "string" then blade == only else on
		end
	end
end

-- how much wider the trail of the left click is than the strip of its blade
local TRAIL = 1.45
-- the ribbon of a clip: opened and closed by the same marks as the old strip, fed in step
local function ribbon(cast: Cast, on: boolean | string, at: number)
	for _, cut in cast.cuts do
		cut.to = cut.to or at
	end
	if on == false then
		return
	end
	local cut: Cut = { ribbons = {}, from = at }
	local only = if type(on) == "string" then bladeIn(cast.char, on) else nil
	for _, blade in cast.char:GetChildren() do
		if blade.Name == "Blade" and blade:IsA("BasePart") and (type(on) ~= "string" or blade == only) then
			table.insert(
				cut.ribbons,
				BladeTrail.open(
					blade,
					(cast.rule :: any).race or cast.rule.kit,
					cast.mine,
					cast.voice ~= nil,
					cast.rule.kit == "felyn",
					if cast.drawn then TRAIL else 1
				)
			)
		end
	end
	table.insert(cast.cuts, cut)
end

local effects: { [string]: any } = {}
local function effectsOf(race: string): any
	if effects[race] == nil then
		local module = KitFx:FindFirstChild(race)
		local ok, found = pcall(require, module)
		if not ok then
			warn(`Casts: KitFx/{race} does not load: {found}`)
		end
		effects[race] = if ok then found else false
	end
	return effects[race]
end

local function colourOf(rule: Moves.Move, race: string?): Color3
	local kin = Races[race or ""]
	local glow = kin and kin.glow
	if glow then
		return Color3.fromRGB(glow[1], glow[2], glow[3])
	end
	local element = SkillForms.ELEMENTS[rule.element or ""]
	return if element then element.main else VIOLET
end

local function floorUnder(root: BasePart, char: Model): Vector3
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -60, 0), Fx.groundOnly(char))
	return if hit then hit.Position else root.Position - Vector3.new(0, 3, 0)
end

-- the trail strip knows how long the blade is
local function tipOf(char: Model, hand: CFrame, weapon: string?, side: string?): Vector3
	local blade = bladeIn(char, side)
	if blade then
		return (blade.CFrame * CFrame.new(0, 0, -blade.Size.Z / 2)).Position
	end
	local set = HeldWeapons.types[WeaponStandIns.meshes[weapon or ""] or weapon or ""]
	local mesh = set and set.wood and set.wood[1]
	local far = if mesh then mesh.at[3] - mesh.size[3] / 2 else -3
	return (hand * CFrame.new(0, 0, far)).Position
end

local ahead: (root: BasePart) -> number

-- where the body is drawn, which for somebody else is not always where its root is
local function placed(root: BasePart, aside: { number }?): CFrame
	return if aside then root.CFrame + Vector3.new(aside[1], aside[2], aside[3]) else root.CFrame
end

local function context(cast: Cast, index: number): FxContext.Context
	local char, root = cast.char, cast.root
	local kit = KitIndex.get(cast.rule.kit)
	local weapon = kit and kit.weapon
	local function hand(side: string?): CFrame
		local part = char:FindFirstChild(if side == "left" then "LeftHand" else "RightHand") :: BasePart?
		return if part then part.CFrame else root.CFrame
	end
	return {
		cf = placed(root, cast.aside),
		floor = floorUnder(root, char),
		char = char,
		root = root,
		id = cast.id,
		move = cast.rule,
		index = index,
		count = cast.count,
		reach = cast.reach,
		colour = cast.colour,
		mine = cast.mine,
		speed = cast.speed,
		hand = hand,
		tip = function(side: string?)
			return tipOf(char, hand(side), weapon, side)
		end,
		cleanup = function(run: () -> ())
			if cast.over then
				run()
			else
				table.insert(cast.ends, run)
			end
		end,
	}
end

local function afterImage(char: Model, colour: Color3)
	-- soft puffs where the body was: a copy of the six blocks in Neon reads as boxes
	local root = char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		for i, up in { 1.4, 0, -1.7 } do
			Fx.smokeAt(root.Position + Vector3.new(0, up, 0), colour, if i == 2 then 3 else 2.2, 0.32)
		end
	end
end

Casts.afterImage = afterImage

-- how close a dash or a step in brings you to somebody's middle: arm's length
local ARM = 4

-- through: he runs past whoever is in the way, otherwise the dash ends at arm's length in front of them
local function dash(cast: Cast, distance: number, over: number, through: boolean, index: number)
	local root = cast.root
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.RespectCanCollide = true
	params.FilterDescendantsInstances =
		{ cast.char, workspace:FindFirstChild("Dummies") :: any, workspace:FindFirstChild("Mobs") :: any }
	local look = root.CFrame.LookVector
	local hit = workspace:Raycast(root.Position, look * distance, params)
	if hit then
		distance = math.max(hit.Distance - 2, 0)
	end
	if distance > 0 and not through then
		distance = math.clamp(ahead(root) - ARM, 0, distance)
	end
	Net.event("Lunge"):FireServer(index, root.Position + look * distance)
	if over <= 0 then
		root.CFrame += look * distance
	else
		cast.dash = { left = over / cast.speed, velocity = look * distance / over * cast.speed, through = through }
	end
end

-- everybody whose middle is inside the area of a move right now, the same test the server makes
function Casts.touching(id: string, cf: CFrame, reach: number): { Model }
	local out = {}
	for _, folder in { workspace:FindFirstChild("Mobs"), workspace:FindFirstChild("Dummies") } :: { any } do
		for _, model in folder:GetChildren() do
			local target = model:FindFirstChild("HumanoidRootPart")
			local hum = model:FindFirstChildOfClass("Humanoid")
			if target and hum and hum.Health > 0 then
				local rel = cf:PointToObjectSpace(target.Position)
				if Combat.hits(id, rel.X, rel.Y, rel.Z, reach) then
					table.insert(out, model)
				end
			end
		end
	end
	return out
end

-- what a blow leaves on the body it touches. A kit may draw its own: impact(at, from, heavy) in KitFx/<race>.luau,
-- others get a small star and a few sparks in the colour of the race
function Casts.impact(race: string?, at: Vector3, from: Vector3, heavy: boolean)
	local own = race and KitIndex.kits[race] and effectsOf(race)
	if own and own.impact then
		task.spawn(own.impact, at, from, heavy)
		return
	end
	local kin = Races[race or ""]
	local glow = kin and kin.glow
	local colour = if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else Fx.PALE
	Fx.sparks(at, colour, if heavy then 16 else 9, if heavy then 30 else 22)
	Fx.hitStar(at, colour, heavy)
end

-- something thrown has landed: the thrower feels it a moment, whatever he is doing by then
function Casts.bite(cast: Cast, stop: number)
	if not cast.over then
		cast.hold = math.max(cast.hold, stop)
	end
end

-- studs to the nearest body in the lane ahead, huge when it is free
function ahead(root: BasePart): number
	local near = math.huge
	for _, folder in { workspace:FindFirstChild("Mobs"), workspace:FindFirstChild("Dummies") } :: { any } do
		for _, model in folder:GetChildren() do
			local target = model:FindFirstChild("HumanoidRootPart")
			local hum = model:FindFirstChildOfClass("Humanoid")
			if target and hum and hum.Health > 0 then
				local rel = root.CFrame:PointToObjectSpace(target.Position)
				if rel.Z < 0 and math.abs(rel.X) < 3 and math.abs(rel.Y) < 5 then
					near = math.min(near, -rel.Z)
				end
			end
		end
	end
	return near
end

-- 1 with nobody close ahead, 0 when somebody already stands at arm's length: a step in must not end inside him
local function room(root: BasePart): number
	return math.clamp((ahead(root) - ARM) / 2.5, 0, 1)
end

-- the camera knocked along a cut, in degrees as ShoulderCamera.punch: there in one frame and gone in eight, which its
-- spring is too slow for. Put on after every camera script and taken off before them
local knock: { at: number, turn: Vector3 }? = nil
local unknocked: CFrame? = nil
local bound = false
function Casts.jolt(pitch: number, yaw: number, roll: number)
	if ShoulderCamera.steady() then
		return
	end
	knock = { at = os.clock(), turn = Vector3.new(math.rad(pitch), math.rad(yaw), math.rad(roll)) }
	if bound then
		return
	end
	bound = true
	local run = game:GetService("RunService")
	run:BindToRenderStep("KairoJoltBack", Enum.RenderPriority.Camera.Value - 2, function()
		if unknocked then
			workspace.CurrentCamera.CFrame, unknocked = unknocked, nil
		end
	end)
	run:BindToRenderStep("KairoJolt", Enum.RenderPriority.Camera.Value + 4, function()
		local now = knock
		if not now then
			return
		end
		local age = os.clock() - now.at
		local share = Impact.jolt(age)
		if share <= 0 then
			if age > 0.1 then
				knock = nil
			end
			return
		end
		local camera = workspace.CurrentCamera
		local turn = now.turn * share
		unknocked = camera.CFrame
		camera.CFrame *= CFrame.Angles(turn.X, turn.Y, turn.Z)
	end)
end

local function fire(cast: Cast, beat: Beat)
	local event, root = beat.event, cast.root
	if event.trail ~= nil then
		if cast.path then
			ribbon(cast, event.trail, beat.at)
		else
			Casts.trail(cast.char, event.trail)
		end
	end
	-- a swing of your combo that meets only air is felt and heard less than one that lands
	local missed = cast.mine
		and not cast.rule.mana
		and not cast.rule.bolt
		and not cast.touched
		and not event.always
		and beat.hit > 0
		and beat.hit <= cast.struck
	if event.sound then
		local strike = cast.strikes[cast.struck + 1]
		local left = if strike then (strike - cast.shown) / cast.pace else nil
		local at = if cast.mine then nil else root.Position
		Sfx.beat(event, cast.rule, beat.hit, left, cast.speed, at, cast.voice)
	end
	-- before the effect, so a dash is drawn from where it ends and an after image from where it began
	if event.dash then
		if event.ghost ~= false and not cast.voice then
			afterImage(cast.char, cast.colour)
		end
		if cast.mine then
			-- a move the server measures from where it began (dash in the kit) is meant to cross its foes
			local through = if event.through ~= nil then event.through else cast.rule.dash ~= nil
			dash(cast, event.dash, event.over or 0, through, beat.index)
		elseif cast.onDash and cast.ways[beat.index] then
			cast.onDash(cast.ways[beat.index], (event.over or 0) / cast.speed)
		end
	end
	if event.push and not event.leap and not cast.travel and cast.onDash then
		-- everybody can work out a step in by himself, so nothing is sent for it
		local at = placed(root, cast.aside)
		local share = if event.push > 0 then room(root) else 1
		cast.onDash(at.Position + at.LookVector * Remote.stepped(event.push * share), Remote.FADE / cast.speed, true)
	end
	if event.fx and not cast.voice then
		local race = cast.rule.kit :: string
		local run = effectsOf(race) and effectsOf(race)[event.fx]
		if run then
			local c = context(cast, beat.hit)
			local behind = cast.path ~= nil and not cast.rule.mana and TRACED[race] == true
			-- its own thread, so a broken effect cannot stop the fight
			task.spawn(function()
				if behind then
					Fx.traced[coroutine.running()] = true
				end
				run(c)
			end)
		else
			warn(`Casts: KitFx/{race} has no {event.fx}`)
		end
	end
	if not cast.mine then
		return
	end
	local felt = if missed then Impact.MISS else 1
	if event.shake then
		ShoulderCamera.kick(event.shake * felt)
	end
	if event.fov then
		ShoulderCamera.fov(event.fov)
	end
	if event.punch then
		ShoulderCamera.punch((event.punch[1] or 0) * felt, (event.punch[2] or 0) * felt, (event.punch[3] or 0) * felt)
	end
	-- what stops for a blow that landed is decided in strikes(), by how strong it was
	if event.stop and (event.always or (cast.touched and beat.hit == 0)) then
		cast.hold = math.max(cast.hold, event.stop)
	end
	local speed, look = cast.speed, root.CFrame.LookVector
	-- a clip with root travel of its own makes its own step, the push of the kit would add a second one
	local push = if cast.travel then nil else event.push
	if event.leap then
		local forward = look * (push or 0) * speed
		root.AssemblyLinearVelocity = Vector3.new(forward.X, event.leap * speed, forward.Z)
	elseif push then
		local share = if push > 0 then room(root) else 1
		root.AssemblyLinearVelocity += look * push * speed * share
	end
	if event.hang then
		cast.hang, cast.drop = event.hang / speed, event.drop
	elseif event.drop then
		local v = root.AssemblyLinearVelocity
		root.AssemblyLinearVelocity = Vector3.new(v.X, -event.drop * speed, v.Z)
	end
end

-- moves from before the kits have no timeline, they are drawn the way Combat.client draws your own
local function oldStrike(cast: Cast, index: number)
	local rule, cf = cast.rule, cast.root.CFrame
	local swing = Swings.moves[cast.id]
	if cast.voice then
		return
	elseif rule.form then
		SkillForms.play(cf, rule, 1 + cast.reach, index, cast.count)
	elseif swing and swing.fx and (SwingFx :: any)[swing.fx] then
		(SwingFx :: any)[swing.fx](cf, swing, cast.colour, index)
	elseif Fx.skills[string.upper(string.sub(cast.id, 1, 1)) .. string.sub(cast.id, 2)] then
		Fx.skills[string.upper(string.sub(cast.id, 1, 1)) .. string.sub(cast.id, 2)](cast.root, 1 + cast.reach)
	end
	Casts.sound("impact", 0.5, 0.9, cast.root.Position)
end

function Casts.dashes(id: string): boolean
	for _, event in (Moves[id] and Moves[id].timeline) or {} do
		if event.dash then
			return true
		end
	end
	return false
end

-- the server says where a dash of this move ends
function Casts.way(cast: Cast, index: number, to: Vector3)
	cast.ways[index] = to
end

function Casts.start(char: Model, id: string, weapon: string?, race: string?, options: Options): Cast?
	local rule = KitIndex.tint(Moves[id], race, Attacks.elements[race or ""])
	local root = char:FindFirstChild("HumanoidRootPart")
	if not rule or not root or not root:IsA("BasePart") then
		return nil
	end
	local swing = if char:GetAttribute("Body6") ~= nil then KitSwing.of(id) else nil
	local clip = ClipIndex.get(rule.kit, rule.clip)
	local drawn = Body6.clip(char, rule.kit, rule.clip)
	-- the clip that is seen says when: the effects of a move that was drawn anew came at the moments of the old one
	local marks = if drawn then Body6.raw(drawn).marks else clip and clip.marks
	local hits = Combat.hitTimes(id)
	local beats: { Beat } = {}
	for index, event in rule.timeline or {} do
		if swing then
			-- effects, dashes and the trail of the older drawing do not fit this one
			event = table.clone(event)
			event.fx, event.dash, event.trail = nil, nil, nil
		end
		local at = Clip.moment(event.at, hits, marks, rule)
		if at then
			local hit = if type(event.at) == "string" then tonumber(string.match(event.at, "^hit(%d+)$")) else nil
			table.insert(
				beats,
				{ at = math.max(0, at + (event.offset or 0)), event = event, hit = hit or 0, index = index }
			)
		else
			warn(`Casts: {id} has nothing called {event.at}`)
		end
	end
	for _, cut in if swing then swing.cuts else {} do
		table.insert(beats, { at = cut[1], event = { at = cut[1], trail = true }, hit = 0, index = 0 })
		table.insert(beats, { at = cut[2], event = { at = cut[2], trail = false }, hit = 0, index = 0 })
	end
	table.sort(beats, function(a, b)
		return a.at < b.at
	end)
	local travel: { number }? = drawn and Body6.raw(drawn).travel
	local make = char:GetAttribute("Make")
	local parts = rule.parts or (if Swings.moves[id] then { { swing = id, at = 0, speed = 1 } } else {})
	local late = options.late or 0
	if options.onDash and Casts.dashes(id) then
		-- word of the dash is as late as word of the move was, so the clip must not run ahead of it
		late = 0
	end
	return {
		id = id,
		rule = rule,
		char = char,
		root = root,
		mine = options.mine == true,
		clip = clip,
		path = clip
			or if Body6.draws(char, rule.kit, rule.clip)
				then ClipIndex.get(rule.kit, "m1_1") or ClipIndex.get("cindren", "m1_1")
				else nil,
		looks = if swing then swing.looks else {},
		look = 1,
		drawn = swing ~= nil,
		hue = SlashFx.hue(race),
		parts = parts,
		part = 1,
		from = options.from,
		guard = Stance.guard(weapon),
		snapshot = options.worn and ClipPlayer.snapshot(options.worn),
		pace = options.pace or 1,
		speed = Casts.speed(),
		time = late,
		shown = late,
		hold = 0,
		age = 0,
		beats = beats,
		next = 1,
		struck = 0,
		strikes = Combat.strikes(id),
		count = #hits,
		touched = false,
		cuts = {},
		was = placed(root, options.aside),
		reach = options.reach or 0,
		colour = colourOf(rule, (rule :: any).race or rule.kit or race),
		voice = if Imbue.plain(make, rule) then Imbue.voice(make, weapon) else nil,
		hang = 0,
		travel = travel,
		gone = {
			if travel then Clip.travel(travel, late) else 0,
			if travel then select(2, Clip.travel(travel, late)) else 0,
		},
		ways = {},
		onDash = options.onDash,
		aside = options.aside,
		waited = 0,
		stands = 1,
		ends = {},
		over = false,
		onStrike = options.onStrike,
	}
end

-- ends a move, at its end or in the middle
function Casts.stop(cast: Cast)
	if cast.over then
		return
	end
	cast.over = true
	for _, cut in cast.cuts do
		for _, one in cut.ribbons do
			BladeTrail.shut(one)
		end
	end
	table.clear(cast.cuts)
	Casts.trail(cast.char, false)
	for _, run in cast.ends do
		task.spawn(run)
	end
	if cast.dash then
		cast.dash = nil
		if cast.mine then
			cast.root.AssemblyLinearVelocity *= Vector3.new(0.25, 1, 0.25)
		end
	end
end

-- the hit stop a kit asks for on one of its hits
local function asked(cast: Cast, index: number): number?
	for _, beat in cast.beats do
		if beat.hit == index and beat.event.stop then
			return beat.event.stop
		end
	end
	return nil
end

-- how much standing still the last second had, over all your moves
local stopped: Impact.Spent = {}

-- a plain weapon that comes down on the ground throws up what lies there
local BLOWN =
	{ hard = false, force = 0.5, volume = 0, pitch = 1, puffs = 6, size = 1.1, bits = 8, thick = 0.5, trauma = 0 }
local function ground(cast: Cast)
	for _, blade in cast.char:GetChildren() do
		if blade.Name == "Blade" and blade:IsA("BasePart") then
			local tip = (blade.CFrame * CFrame.new(0, 0, -blade.Size.Z / 2)).Position
			local floor = StepFx.floor(tip + Vector3.new(0, 2.5, 0), 4)
			if floor then
				StepFx.land(floor, Vector3.zero, BLOWN)
				return
			end
		end
	end
end

local function strikes(cast: Cast)
	while cast.struck < #cast.strikes and cast.shown >= cast.strikes[cast.struck + 1] do
		cast.struck += 1
		local index = cast.struck
		local bolt = cast.rule.bolt
		cast.touched = false
		if cast.mine then
			local touched = if bolt then {} else Casts.touching(cast.id, cast.root.CFrame, cast.reach)
			cast.touched = #touched > 0
			local strength = Impact.strength(cast.rule.react, cast.rule.finisher, index, #cast.strikes)
			local stop = Impact.stop(strength, asked(cast, index))
			if cast.touched then
				local feel = Impact.FEEL[strength]
				local allowed = Impact.allow(stopped, os.clock(), stop)
				cast.hold = math.max(cast.hold, allowed)
				if allowed > 0 and not cast.drawn then
					-- the picture stands on the frame of the blow, not on whatever a slow frame had reached past it
					cast.shown = math.min(cast.shown, cast.strikes[index])
				end
				ShoulderCamera.trauma(feel.trauma)
				if feel.fov ~= 0 then
					ShoulderCamera.fov(feel.fov)
				end
			end
			if cast.onStrike then
				cast.onStrike(index, touched, strength, stop)
			end
		elseif bolt then
			local from = cast.root.CFrame
			Bolts.fire(bolt, from, nil, bolt.reach * (1 + cast.reach), Casts.muzzle(cast.char, from), cast.voice ~= nil)
		end
		if cast.voice then
			ground(cast)
		end
		if not cast.rule.kit then
			oldStrike(cast, index)
		end
	end
end

-- the root goes as far as the clip says since the last frame: not into a wall, and no nearer than arm's length to
-- somebody ahead. Others see it because the root of its owner moves
local function walk(cast: Cast)
	local travel = cast.travel
	if not travel then
		return
	end
	local x, z = Clip.travel(travel, cast.shown)
	local dx, dz = x - cast.gone[1], z - cast.gone[2]
	cast.gone[1], cast.gone[2] = x, z
	if cast.dash then
		return
	end
	local root = cast.root
	if dz < 0 then
		dz = -math.min(-dz, math.max(ahead(root) - ARM, 0))
	end
	local step = root.CFrame:VectorToWorldSpace(Vector3.new(dx, 0, dz)) * Vector3.new(1, 0, 1)
	if step.Magnitude < 1e-3 then
		return
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.RespectCanCollide = true
	params.FilterDescendantsInstances =
		{ cast.char, workspace:FindFirstChild("Dummies") :: any, workspace:FindFirstChild("Mobs") :: any }
	if not workspace:Raycast(root.Position, step + step.Unit * 1.5, params) then
		root.CFrame += step
	end
end

local function movement(cast: Cast, dt: number)
	if not cast.mine then
		return
	end
	walk(cast)
	local root = cast.root
	local now = cast.dash
	if now and now.through then
		-- bodies are solid and would stop a push, so he is carried past them
		root.CFrame += now.velocity * math.min(dt, now.left)
		root.AssemblyLinearVelocity *= Vector3.yAxis
		now.left -= dt
		if now.left <= 0 then
			cast.dash = nil
		end
	elseif now then
		now.left -= dt
		if now.left <= 0 then
			cast.dash = nil
			root.AssemblyLinearVelocity *= Vector3.new(0.2, 1, 0.2)
		else
			root.AssemblyLinearVelocity = Vector3.new(now.velocity.X, root.AssemblyLinearVelocity.Y, now.velocity.Z)
		end
	end
	if cast.hang > 0 then
		cast.hang -= dt
		local v = root.AssemblyLinearVelocity
		local drop = cast.drop
		root.AssemblyLinearVelocity =
			Vector3.new(v.X * 0.9, if cast.hang <= 0 and drop then -drop * cast.speed else 0, v.Z * 0.9)
	end
end

-- the old swings, for moves without a clip
local function swung(cast: Cast, rig: Rig.Rig, base: Rig.Pose?, own: number): ClipPlayer.Turns?
	local parts = cast.parts
	if #parts == 0 then
		return nil
	end
	local coming = parts[cast.part + 1]
	if coming and cast.shown >= coming.at then
		cast.from = Rig.settle(
			Rig.sample(
				rig,
				Swings.moves[parts[cast.part].swing],
				(coming.at - parts[cast.part].at) * parts[cast.part].speed,
				cast.from or Rig.still(rig, cast.guard)
			)
		)
		cast.part += 1
	end
	local part = parts[cast.part]
	local swing = Swings.moves[part.swing]
	local pose = Rig.sample(
		rig,
		swing,
		math.min((cast.shown - part.at) * part.speed, swing.duration),
		cast.from or Rig.still(rig, cast.guard)
	)
	if base and own < 1 then
		pose = table.clone(pose)
		pose.rightFoot = Rig.mix(base.rightFoot, pose.rightFoot, own)
		pose.leftFoot = Rig.mix(base.leftFoot, pose.leftFoot, own)
	end
	return Rig.solve(rig, pose)
end

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- the ribbons get the way the blade went since shown, when the body stood at before
local function feed(
	cast: Cast,
	rig: Rig.Rig,
	under: ClipPlayer.Turns?,
	share: number,
	shown: number,
	held: boolean,
	before: CFrame
)
	local clip = cast.path
	for i = #cast.cuts, 1, -1 do
		local cut = cast.cuts[i]
		for _, one in cut.ribbons do
			if clip then
				BladeTrail.feed(one, {
					rig = rig,
					clip = clip,
					race = cast.rule.kit,
					name = cast.rule.clip,
					under = under,
					share = share,
					from = math.max(shown, cut.from),
					to = math.min(cast.shown, cut.to or math.huge),
					before = before,
					now = cast.was,
					pace = cast.pace,
					step = if cast.mine then BladePath.STEP else BladePath.FAR_STEP,
					held = held,
				})
			end
			if cut.to then
				BladeTrail.shut(one)
			end
		end
		if cut.to then
			table.remove(cast.cuts, i)
		end
	end
end

-- what a blow of the anim-kit leaves in the air where the enemy stands: cuts for a blade, rings for a blunt weapon
local FRONT = 4.5
-- how much larger than in the kit (owner: bigger slashes)
local MARK, RING = 1.6, 1.3
local function leave(cast: Cast)
	local look = cast.looks[cast.look]
	while look and cast.shown >= look.at do
		cast.look += 1
		local spot = placed(cast.root, cast.aside) * CFrame.new(0, 0.2, -FRONT)
		if look.impact then
			local at = if look.name == "swing" then spot else spot * CFrame.new(0, -3.15, 0)
			KitImpact.play(look.name, at, { color = cast.hue, scale = look.scale * RING })
		else
			SlashBurst.play(look.name, spot, {
				color = cast.hue,
				scale = look.scale * MARK,
				mirror = look.mirror,
				turn = look.turn,
			})
		end
		look = cast.looks[cast.look]
	end
end

-- one frame. base is the walking or standing pose under the move, planted is 1 standing and 0 walking.
-- false when the move is over
function Casts.step(
	cast: Cast,
	rig: Rig.Rig?,
	worn: ClipPlayer.Worn,
	base: Rig.Pose?,
	planted: number,
	dt: number
): boolean
	if cast.over then
		return false
	end
	local run = dt * cast.pace
	local coming = cast.beats[cast.next]
	if cast.onDash and coming and coming.event.dash and not cast.ways[coming.index] then
		run, cast.waited = Remote.hold(run, coming.at - 1e-4 - cast.shown, cast.waited, dt)
	end
	local shown, held = cast.shown, cast.hold > 0
	cast.age += run
	if cast.drawn then
		-- a blow holds the whole move for a moment and nothing has to be caught up, so every click is seen to its end
		-- before the next one begins
		local go = if cast.hold > 0 then run * CREEP else run
		cast.hold -= run
		cast.time += go
		cast.shown = cast.time
	elseif cast.hold > 0 then
		cast.time += run
		cast.hold -= run
		cast.shown += run * CREEP
	else
		cast.time += run
		cast.shown += run
		if cast.shown < cast.time then
			cast.shown = math.min(cast.time, cast.shown + run * CATCH_UP)
		end
	end
	-- a slow frame may jump over several beats, each still happens once and in order
	repeat
		local beat = cast.beats[cast.next]
		local strike = cast.strikes[cast.struck + 1]
		-- the blow decides who was touched before its own beat asks for hit stop
		if strike and cast.shown >= strike and (not beat or strike <= beat.at + 1e-6) then
			strikes(cast)
			continue
		end
		if beat and cast.shown >= beat.at then
			cast.next += 1
			fire(cast, beat)
			continue
		end
		break
	until false
	movement(cast, dt)
	leave(cast)
	local before = cast.was
	cast.was = placed(cast.root, cast.aside)

	local length = cast.rule.duration
	if cast.shown >= length then
		Casts.stop(cast)
		return false
	end
	if not rig then
		return true
	end
	local own = if cast.rule.legs == "walk" then Clip.legs(planted, cast.shown, cast.strikes) else cast.stands
	local under = base and Rig.solve(rig, base)
	local out: ClipPlayer.Turns?
	if cast.clip then
		out = ClipPlayer.sample(cast.clip, cast.shown)
		Body6.cast(rig, cast.rule.kit, cast.rule.clip, cast.shown, own, under)
		if under then
			ClipPlayer.walk(out, under, 1 - own)
		end
	else
		out = swung(cast, rig, base, own)
		Body6.cast(rig, cast.rule.kit, cast.rule.clip, cast.shown, own, under)
	end
	if not out then
		return true
	end
	feed(cast, rig, under, 1 - own, shown, held, before)
	if under then
		out = ClipPlayer.blend(under, out, smooth((length - cast.shown) / BLEND_OUT))
	end
	if cast.snapshot and cast.age < BLEND_IN then
		out = ClipPlayer.blend(cast.snapshot, out, smooth(cast.age / BLEND_IN))
	end
	ClipPlayer.write(rig, worn, out)
	return true
end

return Casts
