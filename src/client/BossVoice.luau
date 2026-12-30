--!strict
-- the voices of the new bosses and boars and the loops of their places. MobBeats calls step once a frame for everybody
-- MobView has drawn; what sounds when is in Rules/BossVoice, what it is made of in Data/BossSounds. Off without
-- LabMode or the BoolValue BossSoundMode in ReplicatedStorage
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BossSounds = require(Shared.Data.BossSounds)
local Features = require(Shared.Features)
local Net = require(Shared.Net)
local Rules = require(Shared.Rules.BossVoice)
local SoundRules = require(Shared.Rules.SoundRules)
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local player = Players.LocalPlayer

-- studs around a creature in which its place is heard, and seconds a loop takes to come and go
local AROUND, FADE = 110, 1.6

type Playing = Rules.Voice & { stops: { () -> () } }
type Body = {
	kind: string,
	spec: BossSounds.Creature,
	clip: string,
	t: number,
	at: Vector3,
	breath: number,
	seen: number,
	voices: { Playing },
}

local BossVoice = {}
local bodies: { [number]: Body } = {}
local loops: { [string]: { { player: AudioPlayer, volume: number } } } = {}
local levels: { [string]: number } = {}
local bags: SoundRules.Bags = {}
local random = Random.new()
local loaded: { [string]: boolean } = {}

local switch = ReplicatedStorage:FindFirstChild("BossSoundMode")
local on = Rules.on(Features.Lab, switch ~= nil and switch:IsA("BoolValue") and switch.Value)

local function roll(): number
	return random:NextNumber()
end

function BossVoice.covers(kind: string): boolean
	return on and BossSounds.CREATURES[kind] ~= nil
end

local function load(kind: string, spec: BossSounds.Creature)
	if loaded[kind] then
		return
	end
	loaded[kind] = true
	local function all(layers: { BossSounds.Layer }, bus: string)
		for _, layer in layers do
			for _, id in layer.ids do
				Sfx.load(id, bus)
			end
			if layer.spare then
				Sfx.load(layer.spare, bus)
			end
		end
	end
	for _, layers in spec.cues do
		all(layers, "World")
	end
	for _, warn in spec.warns do
		all(warn.layers, "Warn")
	end
	for _, layers in BossSounds.ANSWERS do
		all(layers, "Warn")
	end
end

local function hush(voices: { Rules.Voice })
	for _, voice in voices do
		for _, stop in (voice :: Playing).stops do
			stop()
		end
	end
end

type Extra = { delay: number, layers: { BossSounds.Layer } }

local function play(body: Body, cue: string, layers: { BossSounds.Layer }, pitch: number, extra: Extra?)
	local spec = body.spec
	local warn = string.sub(cue, 1, 5) == "warn_"
	local now = os.clock()
	local count = #layers + (if extra then #extra.layers else 0)
	local allowed, stopped = Rules.admit(body.voices :: any, cue, count, now)
	hush(stopped)
	if not allowed then
		return
	end
	local voice: Playing = { cue = cue, rank = Rules.rank(cue), layers = count, start = now, til = now, stops = {} }
	local function add(list: { BossSounds.Layer }, delay: number)
		for i, layer in list do
			local pick = SoundRules.take(bags, `{body.kind}/{cue}/{i}`, #layer.ids, roll)
			local speed = layer.pitch * pitch * (1 + (roll() * 2 - 1) * layer.spread)
			local wait = delay + layer.offset
			local how = {
				bus = if warn then "Warn" else "World",
				at = body.at,
				volume = layer.volume,
				pitch = speed,
				seconds = layer.seconds,
				wait = wait,
				-- a warning carries further than the creature itself
				near = if warn then spec.near * 1.5 else spec.near,
				far = if warn then spec.far * 1.3 else spec.far,
				duck = if warn and spec.boss and i == 1 then { to = 0.7, time = 0.5 } else nil,
			}
			local stop = Sfx.raw(layer.ids[pick], how)
			-- a picked file that is not there leaves its stand-in
			if not stop and layer.spare then
				stop = Sfx.raw(layer.spare, how)
			end
			if stop then
				table.insert(voice.stops, stop)
				voice.til = math.max(voice.til, now + wait + layer.seconds / speed)
			end
		end
	end
	add(layers, 0)
	if extra then
		add(extra.layers, extra.delay)
	end
	table.insert(body.voices, voice)
end

local function fire(body: Body, event: Rules.Event)
	local spec = body.spec
	if event.cue == "warn" then
		local attack = event.attack :: string
		local warn = Rules.warn(spec, attack)
		if warn then
			local answer = BossSounds.ANSWERS[warn.answer]
			play(body, `warn_{attack}`, warn.layers, 1, { delay = event.answerAt or 0, layers = answer })
		else
			-- an attack nobody has written down still says get out
			play(body, `warn_{attack}`, BossSounds.ANSWERS.out, 1)
		end
		return
	end
	local layers = Rules.layers(spec, event.cue, event.attack)
	if layers then
		play(body, event.cue, layers, if event.cue == "mark_stroke" then Rules.ladder(event.index) else 1)
	end
end

local function where(m: any): Vector3?
	local pieces = m.body.pieces
	local piece = pieces.UpperTorso or pieces.LowerTorso or pieces.Bell or pieces.Root
	if not piece then
		local _, first = next(pieces)
		piece = first
	end
	return if piece then piece.part.Position else nil
end

-- m is a MobBeats.Moment
function BossVoice.step(m: any, now: number)
	local kind = m.body.kind
	if not BossVoice.covers(kind) then
		return
	end
	local at = where(m)
	if not at then
		return
	end
	local body = bodies[m.id]
	if not body or body.kind ~= kind then
		local spec = BossSounds.CREATURES[kind]
		load(kind, spec)
		body = { kind = kind, spec = spec, clip = "", t = 0, at = at, breath = now + roll() * 2, seen = 0, voices = {} }
		bodies[m.id] = body
	end
	local b = body :: Body
	b.at, b.seen = at, os.clock()
	local fresh = b.clip ~= m.clip or m.t < b.t - 0.1
	local from = b.t
	-- a warning of an attack that was broken off must not ring on into what broke it
	if fresh and (m.clip == "kneel" or m.clip == "stagger" or m.clip == "death" or m.clip == "death_full") then
		local broken = false
		for i = #b.voices, 1, -1 do
			if string.sub(b.voices[i].cue, 1, 5) == "warn_" and b.voices[i].til > os.clock() then
				hush({ table.remove(b.voices, i) :: any })
				broken = true
			end
		end
		-- what was gathering goes out
		if broken then
			fire(b, { cue = "fizzle" })
		end
	end
	b.clip, b.t = m.clip, m.t
	if m.held then
		return
	end
	for _, event in Rules.events(b.spec, m.clip, m.marks, m.length, from, m.t, fresh) do
		fire(b, event)
	end
	if Rules.breathes(m.clip) and now >= b.breath then
		b.breath = now + random:NextNumber(b.spec.breath[1], b.spec.breath[2])
		fire(b, { cue = "idle" })
	end
end

function BossVoice.forget(id: number)
	-- what already sounds runs out by itself, the death of a creature outlasts its body
	bodies[id] = nil
end

local function parried(from: Vector3)
	local best: Body?, least = nil, Rules.REACH
	for _, body in bodies do
		local distance = (body.at - from).Magnitude
		if distance < least then
			best, least = body, distance
		end
	end
	if best then
		fire(best, { cue = "parried" })
	end
end

local function places(dt: number)
	local camera = workspace.CurrentCamera
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local me = if root then root.Position else camera.CFrame.Position
	local near: { { place: string, distance: number, radius: number } } = {}
	for _, body in bodies do
		if os.clock() - body.seen < 1 then
			table.insert(near, { place = body.spec.place, distance = (body.at - me).Magnitude, radius = AROUND })
		end
	end
	if Features.Lab then
		for _, zone in BossSounds.ZONES do
			local distance = ((Vector3.new(zone.x, me.Y, zone.z)) - me).Magnitude
			table.insert(near, { place = zone.place, distance = distance, radius = zone.radius })
		end
	end
	local best, level = Rules.place(near)
	if player:GetAttribute("Sfx") == false then
		best = nil
	end
	if best and not loops[best] then
		local set = {}
		for _, layer in BossSounds.PLACES[best].layers do
			table.insert(set, { player = Sfx.loop(layer.id, "World", layer.pitch), volume = layer.volume })
		end
		loops[best] = set
	end
	for name, set in loops do
		local goal = if name == best then level else 0
		local now = levels[name] or 0
		now += math.clamp(goal - now, -dt / FADE, dt / FADE)
		levels[name] = now
		for _, one in set do
			one.player.Volume = one.volume * now
			if now > 0 and not one.player.IsPlaying and one.player.IsReady then
				one.player:Play()
			elseif now <= 0 and one.player.IsPlaying then
				one.player:Stop()
			end
		end
	end
end

if on then
	RunService.Heartbeat:Connect(places)
	task.spawn(function()
		Net.event("Blocked").OnClientEvent:Connect(function(from: Vector3, perfect: boolean)
			if perfect then
				parried(from)
			end
		end)
	end)
end

return BossVoice
