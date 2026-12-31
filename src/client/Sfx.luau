--!strict
-- plays the sound map: Sfx.play("hit_heavy", { at = position, race = "cindren" }). Everything about a sound is in
-- Data/SoundMap. What is not uploaded, not loaded or not known is silent and returns false, it never stops the caller
--
-- three buses run through a limiter into one output. A cue with a place goes through an emitter and is heard by a
-- listener of its own bus, one without a place goes straight to the bus
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local SoundBanks = require(Shared.Data.SoundBanks)
local SoundIds = require(Shared.Data.SoundIds)
local SoundLibrary = require(Shared.Data.SoundLibrary)
local SoundMap = require(Shared.Data.SoundMap)
local SoundOnsets = require(Shared.Data.SoundOnsets)
local SoundRules = require(Shared.Rules.SoundRules)

local player = Players.LocalPlayer

-- players kept for one file on one bus, and how many are made before the first fight
local POOL, WARM = 10, 3

export type How = {
	-- where it comes from; without it, it is your own and has no direction
	at: (Vector3 | BasePart)?,
	race: string?,
	kind: string?,
	ground: string?,
	blunt: boolean?,
	volume: number?,
	pitch: number?,
	-- seconds until the blow, for swings
	contact: number?,
}

type Voice = SoundRules.Voice & { speakers: { Speaker } }
type Speaker = {
	source: AudioPlayer,
	place: Attachment?,
	emitter: AudioEmitter?,
	near: number,
	far: number,
	til: number,
	waiting: number?,
}

local Sfx = {}

local function wire(from: Instance, to: Instance)
	local one = Instance.new("Wire")
	one.SourceInstance, one.TargetInstance, one.Parent = from, to, from
end

local buses: { [string]: AudioFader } = {}
local listeners: { AudioListener } = {}
local ears: AudioEqualizer? = nil
local holder: Folder

local function build()
	holder = Instance.new("Folder")
	holder.Name = "Sfx"
	holder.Parent = SoundService
	local out = Instance.new("AudioDeviceOutput")
	out.Parent = holder
	-- many blows at once must not crack
	local limiter = Instance.new("AudioLimiter")
	limiter.MaxLevel = -1
	limiter.Parent = holder
	wire(limiter, out)
	for name, volume in SoundMap.BUSES do
		local bus = Instance.new("AudioFader")
		bus.Name, bus.Volume, bus.Parent = name, volume, holder
		if name == "World" then
			-- open air until dull() closes it
			local muffle = Instance.new("AudioEqualizer")
			muffle.Parent = holder
			wire(bus, muffle)
			wire(muffle, limiter)
			ears = muffle
		else
			wire(bus, limiter)
		end
		buses[name] = bus
		-- a group of its own: nothing else in the place is heard twice through it, and it works whatever the place says
		-- about its own listener
		local listener = Instance.new("AudioListener")
		listener.Name, listener.AudioInteractionGroup = "Sfx" .. name, "Sfx" .. name
		wire(listener, bus)
		table.insert(listeners, listener)
	end
	local function follow()
		for _, listener in listeners do
			listener.Parent = workspace.CurrentCamera
		end
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(follow)
	follow()
end

local pools: { [string]: { Speaker } } = {}
-- files that have been loaded once: another player of the same file needs no waiting
local loaded: { [string]: boolean } = {}

local function make(file: string, id: number, bus: string, placed: boolean): Speaker
	local source = Instance.new("AudioPlayer")
	source.Name = file
	source.Asset = `rbxassetid://{id}`
	local place: Attachment?, emitter: AudioEmitter? = nil, nil
	if placed then
		local at, ear = Instance.new("Attachment"), Instance.new("AudioEmitter")
		at.Name = "Sfx"
		ear.AudioInteractionGroup = "Sfx" .. bus
		ear.Parent = at
		at.Parent = workspace.Terrain
		wire(source, ear)
		place, emitter = at, ear
	else
		wire(source, buses[bus])
	end
	source.Parent = holder
	return { source = source, place = place, emitter = emitter, near = 0, far = 0, til = 0, waiting = nil }
end

local function silence(speaker: Speaker)
	if speaker.waiting then
		speaker.source:Cancel(speaker.waiting)
		speaker.waiting = nil
	end
	speaker.source:Stop()
	speaker.til = 0
end

local function free(file: string, id: number, bus: string, placed: boolean, now: number): Speaker
	local key = `{file}/{bus}/{placed}`
	local pool = pools[key]
	if not pool then
		pool = {}
		pools[key] = pool
	end
	local oldest: Speaker? = nil
	for _, speaker in pool do
		if speaker.til <= now then
			return speaker
		elseif not oldest or speaker.til < oldest.til then
			oldest = speaker
		end
	end
	if #pool >= POOL and oldest then
		silence(oldest)
		return oldest
	end
	local speaker = make(file, id, bus, placed)
	table.insert(pool, speaker)
	return speaker
end

local ducks = 0
local function duck(to: number, time: number)
	local bus = buses.World
	ducks += 1
	local mine = ducks
	TweenService:Create(bus, TweenInfo.new(0.06), { Volume = SoundMap.BUSES.World * to }):Play()
	task.delay(time, function()
		if ducks == mine then
			TweenService:Create(bus, TweenInfo.new(0.4), { Volume = SoundMap.BUSES.World }):Play()
		end
	end)
end

-- a moment of quiet: the world holds back to this share of itself
function Sfx.hush(to: number, time: number)
	duck(to, time)
end

-- under water the world loses its high tones. Warnings of enemies and the interface stay clear
function Sfx.dull(on: boolean)
	if ears then
		local goal = if on
			then { HighGain = -32, MidGain = -11, LowGain = 2 }
			else { HighGain = 0, MidGain = 0, LowGain = 0 }
		TweenService:Create(ears, TweenInfo.new(0.18), goal):Play()
	end
end

-- one file, or a part of it. Returns the player and when it is over, nothing while the file is not there
local function start(
	file: string,
	id: number,
	cue: SoundMap.Cue,
	at: Vector3?,
	volume: number,
	pitch: number,
	from: number,
	to: number,
	wait: number,
	now: number
): Speaker?
	local speaker = free(file, id, cue.bus, at ~= nil, now)
	local source = speaker.source
	if source.IsReady then
		loaded[file] = true
	elseif not loaded[file] then
		-- played as soon as it arrives it would be late, and a late sound is worse than none
		return nil
	end
	silence(speaker)
	if at and speaker.place and speaker.emitter then
		speaker.place.WorldPosition = at
		if speaker.near ~= cue.near or speaker.far ~= cue.far then
			speaker.near, speaker.far = cue.near, cue.far
			speaker.emitter:SetDistanceAttenuation(SoundRules.curve(cue.near, cue.far))
		end
	end
	source.Volume, source.PlaybackSpeed = volume, pitch
	source.PlaybackRegion = NumberRange.new(from, to)
	source.TimePosition = from
	if wait > 0.005 then
		speaker.waiting = source:Play(SoundService:GetMixerTime() + wait)
	else
		source:Play()
	end
	speaker.til = now + wait + (if to > from then (to - from) / pitch else 2)
	return speaker
end

local voices: { Voice } = {}
local bags: SoundRules.Bags = {}
local random = Random.new()
local function roll(): number
	return random:NextNumber()
end

function Sfx.play(name: string, how: How?): boolean
	local cue = SoundMap.CUES[name]
	if not cue or player:GetAttribute("Sfx") == false then
		return false
	end
	local given: How = how or {}
	local at: Vector3? = if typeof(given.at) == "Instance" then given.at.Position else given.at :: Vector3?
	local volume = math.clamp(given.volume or 1, 0, 1.5)
	local gain = volume
	if at then
		gain *= SoundRules.gain((at - workspace.CurrentCamera.CFrame.Position).Magnitude, cue.near, cue.far)
	end
	if gain <= 0.01 then
		return false
	end
	local race = SoundLibrary[given.race or ""]
	local floor = SoundLibrary["ground_" .. (given.ground or "stone")] or SoundLibrary.ground_stone
	local library = (race and race[name]) or floor[name] or SoundLibrary.common[name] or {}
	local layers: { SoundMap.Layer } = {}
	for _, one in if #library > 0 then {} else SoundRules.layers(cue, given) do
		if (SoundIds.banks[SoundBanks[one.sound].bank] or 0) > 0 then
			table.insert(layers, one)
		end
	end
	local old = cue.stand
	if #layers == 0 and #library == 0 and not old then
		return false
	end
	local now = os.clock()
	local allowed, stopped = SoundRules.admit(voices :: any, name, cue, math.max(#layers, #library, 1), gain, now)
	if not allowed then
		return false
	end
	for _, voice in stopped do
		for _, speaker in (voice :: Voice).speakers do
			silence(speaker)
		end
	end
	local pitch = math.clamp((given.pitch or 1) * (1 + (roll() * 2 - 1) * cue.vary), 0.12, 3)
	local speakers: { Speaker } = {}
	for i, one in library do
		local key = `{given.race or given.ground}/{name}/{i}`
		local take = one.takes[SoundRules.take(bags, key, #one.takes, roll)]
		local tuned = math.clamp(pitch * (one.pitch or 1), 0.12, 3)
		local wait, skip = 0, 0
		if given.contact and take.peak then
			wait, skip = SoundRules.align(take.peak / tuned, given.contact)
		end
		local loud = math.min(one.volume * take.gain * volume, 3)
		local speaker =
			start(tostring(take.id), take.id, cue, at, loud, tuned, take.from + skip * tuned, take.to, wait, now)
		if speaker then
			table.insert(speakers, speaker)
		end
	end
	for _, one in layers do
		local sound = SoundBanks[one.sound]
		local index = SoundRules.take(bags, one.sound, #sound.takes, roll)
		local take = sound.takes[index]
		local wait, skip = 0, 0
		if given.contact and sound.peak then
			wait, skip = SoundRules.align(sound.peak[index] / pitch, given.contact)
		end
		local id = SoundIds.banks[sound.bank]
		local speaker =
			start(sound.bank, id, cue, at, one.volume * volume, pitch, take[1] + skip * pitch, take[2], wait, now)
		if speaker then
			table.insert(speakers, speaker)
		end
	end
	if #speakers == 0 and old then
		local speed = old.pitch * pitch
		local speaker =
			start(old.sound, SoundIds.stand[old.sound] or 0, cue, at, old.volume * volume, speed, 0, 0, 0, now)
		if speaker then
			table.insert(speakers, speaker)
		end
	end
	if #speakers == 0 then
		return false
	end
	local til = now
	for _, speaker in speakers do
		til = math.max(til, speaker.til)
	end
	table.insert(
		voices,
		{
			cue = name,
			rank = cue.rank,
			gain = gain,
			layers = #speakers,
			start = now,
			til = til,
			speakers = speakers,
		} :: Voice
	)
	if cue.duck and gain > 0.3 then
		duck(cue.duck.to, cue.duck.time)
	end
	return true
end

-- what the timeline of a kit asks for. hit is the blow the event belongs to or 0, contact the seconds until the next one,
-- voice a plain weapon's own sound (Rules/Imbue) instead of the element of the race
function Sfx.beat(
	event: any,
	rule: any,
	hit: number,
	contact: number?,
	speed: number,
	at: Vector3?,
	voice: string?
): boolean
	if voice and event.sound == "chime" then
		-- a chime is magic gathering
		return false
	end
	local beat = SoundRules.beat(event.sound, event.pitch or 1, event.volume or 0.6, hit, rule.react, rule.ultimate)
	return beat ~= nil
		and Sfx.play(beat.cue, {
			at = at,
			race = voice or rule.race or rule.kit,
			volume = beat.volume,
			pitch = beat.pitch * math.sqrt(speed),
			contact = if string.sub(beat.cue, 1, 5) == "swing" then contact else nil,
		})
end

-- a roll, a hop, a ledge and so on, by its name in Rules/MoveWire
function Sfx.move(id: string, at: Vector3?): boolean
	local name = SoundMap.MOVES[id]
	return name ~= nil and Sfx.play(name, { at = at })
end

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true
-- what somebody stands on, nothing when there is no ground within reach
function Sfx.ground(char: Model, from: Vector3, reach: number): string?
	params.FilterDescendantsInstances = { char }
	local hit = workspace:Raycast(from, Vector3.new(0, -reach, 0), params)
	return if hit then SoundRules.ground(hit.Material.Name) else nil
end

-- the next three are for sounds that are not in the sound map (client/BossVoice). load makes one player ahead
function Sfx.load(id: number, bus: string)
	local key = `{id}/{bus}/true`
	if not pools[key] then
		pools[key] = { make(tostring(id), id, bus, true) }
	end
end

export type Raw = {
	bus: string,
	at: Vector3,
	volume: number,
	pitch: number,
	-- how much of the file is played, from where it is first heard
	seconds: number,
	wait: number,
	near: number,
	far: number,
	duck: { to: number, time: number }?,
}

local turn = 0
local turns: { [Speaker]: number } = {}
-- one file at a place. Returns what stops it, nothing when it is not there or nobody would hear it
function Sfx.raw(id: number, how: Raw): (() -> ())?
	local distance = (how.at - workspace.CurrentCamera.CFrame.Position).Magnitude
	if player:GetAttribute("Sfx") == false or SoundRules.gain(distance, how.near, how.far) <= 0.01 then
		return nil
	end
	local cue: any = { bus = how.bus, near = how.near, far = how.far }
	local pitch = math.clamp(how.pitch, 0.12, 3)
	local from = SoundOnsets[id] or 0
	local til = if how.seconds > 0 then from + how.seconds else 0
	local speaker = start(tostring(id), id, cue, how.at, how.volume, pitch, from, til, how.wait, os.clock())
	if not speaker then
		return nil
	end
	turn += 1
	local mine = turn
	turns[speaker] = mine
	if how.duck then
		duck(how.duck.to, how.duck.time)
	end
	return function()
		-- the pool may have given the player to a later sound
		if turns[speaker] == mine then
			silence(speaker)
		end
	end
end

-- a player that goes round, silent and stopped: whoever asks sets its volume and starts it
function Sfx.loop(id: number, bus: string, pitch: number): AudioPlayer
	local speaker = make(tostring(id), id, bus, false)
	speaker.source.Looping, speaker.source.Volume, speaker.source.PlaybackSpeed = true, 0, pitch
	return speaker.source
end

-- the first blow must not wait for its file: a few players of everything are made at the start
local function warm(file: string, id: number, bus: string)
	for _, placed in if bus == "UI" then { false } else { false, true } do
		local key = `{file}/{bus}/{placed}`
		if id > 0 and not pools[key] then
			local pool = {}
			for i = 1, WARM do
				pool[i] = make(file, id, bus, placed)
			end
			pools[key] = pool
		end
	end
end

build()
for _, cue in SoundMap.CUES do
	local there = false
	-- a name with a gap in it lies in the same file whoever fills it in
	for _, one in SoundRules.layers(cue, { race = "cindren", kind = "slime", ground = "stone" }) do
		local file = SoundBanks[one.sound].bank
		local id = SoundIds.banks[file] or 0
		there = there or id > 0
		warm(file, id, cue.bus)
	end
	if cue.stand and not there then
		warm(cue.stand.sound, SoundIds.stand[cue.stand.sound] or 0, cue.bus)
	end
end
local function warmLibrary(race: string)
	for name, layers in SoundLibrary[race] or {} do
		for _, one in layers do
			for _, take in one.takes do
				warm(tostring(take.id), take.id, SoundMap.CUES[name].bus)
			end
		end
	end
end
for name in SoundLibrary do
	if name == "common" or string.sub(name, 1, 7) == "ground_" or string.sub(name, 1, 6) == "plain_" then
		warmLibrary(name)
	end
end
local function warmMine()
	warmLibrary((player:GetAttribute("Race") :: string?) or "")
end
player:GetAttributeChangedSignal("Race"):Connect(warmMine)
warmMine()

return Sfx
