--!strict
-- the first minutes of a new player: eight small things, each learned by doing it once. Which one is shown now, and what
-- of it stays in the save (Account.settings, like the graphics level). The client watches (client/FirstSteps.client)
local RateLimit = require("./RateLimit")

local Lessons = {}

export type Settings = { lessons: boolean, learned: { [string]: boolean } }

-- in the order they are learned. The number of each in this list is its bit in the attribute: add new ones at the end
Lessons.ORDER = { "move", "sprint", "vault", "attack", "roll", "skill", "aim", "finisher", "parry" }
-- when several matter at once the one that cannot wait comes first
Lessons.FIRST = { "roll", "parry", "finisher", "move", "attack", "skill", "aim", "vault", "sprint" }
-- what has to be known before this one is worth a word
Lessons.AFTER = {
	sprint = "move",
	vault = "move",
	roll = "attack",
	skill = "attack",
	aim = "skill",
	finisher = "attack",
	parry = "attack",
} :: { [string]: string }

Lessons.REMOTE = "Lesson"
Lessons.SWITCH, Lessons.LEARNED = "FirstSteps", "Learned"
-- a line stays this long after its moment has passed, a warning on the ground is over before anybody has read about it
Lessons.STAY = 8
local PER_SECOND = 8

function Lessons.new(): { [string]: boolean }
	return {}
end

function Lessons.known(id: unknown): boolean
	return type(id) == "string" and table.find(Lessons.ORDER, id) ~= nil
end

-- a table of names fits no attribute, a number does
function Lessons.pack(learned: { [string]: boolean }): number
	local sum = 0
	for i, id in Lessons.ORDER do
		if learned[id] then
			sum += 2 ^ (i - 1)
		end
	end
	return sum
end

function Lessons.unpack(sum: unknown): { [string]: boolean }
	local learned = {}
	if type(sum) == "number" then
		for i, id in Lessons.ORDER do
			if bit32.btest(sum, 2 ^ (i - 1)) then
				learned[id] = true
			end
		end
	end
	return learned
end

function Lessons.all(): { [string]: boolean }
	local learned = {}
	for _, id in Lessons.ORDER do
		learned[id] = true
	end
	return learned
end

-- anything odd in a save is read as: on, and nothing learned yet
function Lessons.tidy(settings: any)
	settings.lessons = settings.lessons ~= false
	local learned = {}
	if type(settings.learned) == "table" then
		for _, id in Lessons.ORDER do
			learned[id] = if settings.learned[id] == true then true else nil
		end
	end
	settings.learned = learned
end

-- the server's side of the remote: the name of something learned, or true and false for the switch. Returns whether
-- the save changed. Switching it on again when nothing is left starts it over
function Lessons.request(settings: Settings, times: { number }, now: number, value: unknown): boolean
	if type(value) ~= "boolean" and not Lessons.known(value) then
		return false
	elseif not RateLimit.allow(times, now, PER_SECOND, 1) then
		return false
	end
	if type(value) == "string" then
		if settings.learned[value] then
			return false
		end
		settings.learned[value] = true
		return true
	end
	if settings.lessons == value then
		return false
	end
	settings.lessons = value :: boolean
	if value and Lessons.pack(settings.learned) == Lessons.pack(Lessons.all()) then
		settings.learned = {}
	end
	return true
end

-- the one to show. matters: what the moment is about. shown stays until it is done or its moment is long over, so lines
-- do not swap under the eyes; only one that comes earlier in FIRST and cannot wait takes its place
function Lessons.pick(
	learned: { [string]: boolean },
	matters: { [string]: boolean },
	shown: string?,
	since: number
): string?
	for _, id in Lessons.FIRST do
		local before = Lessons.AFTER[id]
		local open = not learned[id] and (before == nil or learned[before] == true)
		if open and (matters[id] or (id == shown and since < Lessons.STAY)) then
			return id
		end
	end
	return nil
end

return Lessons
