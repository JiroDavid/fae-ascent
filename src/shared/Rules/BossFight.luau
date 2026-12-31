--!strict
-- the rules every boss fight shares, so that a fight is a row of Data/BossFights: which attack comes next, what each
-- strike is and how it can be answered, where the body goes, what a phase changes. No engine types and no Mobs here,
-- because Data/Mobs builds its boss rows out of this
local BossKeep = require("./BossKeep")

local BossFight = {}

export type Shape = {
	kind: string,
	ahead: number?,
	-- a circle that lies to one side
	right: number?,
	radius: number?,
	half: number?,
	length: number?,
	-- a strip that also reaches behind the body
	back: number?,
	inner: number?,
	angles: { number }?,
}
export type Ring = { speed: number, reach: number }
export type Strike = {
	at: number,
	-- only lands on who broke the law of the attack (Rules/BossLaw), wherever he is
	law: boolean?,
	-- P perfect block, B block, D roll, J jump, W walk or run out. p and b: possible but weak. d: possible but tight
	answers: string,
	-- whoever it takes is dragged to this many studs from the boss
	pull: number?,
	shape: Shape?,
	blow: string?,
	damage: number?,
	knock: boolean?,
	ring: Ring?,
}
export type Step = {
	from: number,
	to: number,
	ahead: number,
	right: number,
	-- its length follows how far the target is, never longer than drawn
	reach: boolean?,
	-- degrees it may turn after its target when this step begins
	turn: number?,
	-- when it turns, if before it sets off: its lane has to lie there before it runs
	aim: number?,
	-- jumps to the far side of the target, this many studs past it, and faces it
	blink: number?,
}
export type Deed = "parried" | "healed" | "fled" | "hit"
export type Follow = { id: string, chance: number }
export type Attack = {
	style: string,
	from: number,
	to: number,
	-- degrees off the nose within which it may be started, 180 when left out
	arc: number?,
	-- only for a target at least this many degrees off the nose, for blows behind it
	arcFrom: number?,
	track: number,
	release: number,
	duration: number,
	cooldown: number,
	damage: number,
	blow: string,
	knock: boolean?,
	shape: Shape,
	weight: number,
	strikes: { Strike },
	moves: { Step }?,
	sweep: { from: number, to: number, radius: number, answers: string }?,
	zones: { at: string, radius: number, warn: number, count: number, stay: number?, ground: string }?,
	-- roots break out where its blows land (client/RootLane)
	roots: boolean?,
	armour: boolean?,
	plain: boolean?,
	open: number?,
	call: { kind: string, count: number, most: number }?,
	late: boolean?,
	-- a delayed variant or a feint counts as the attack it pretends to be
	family: string?,
	-- the name of a clip that is not attack_<id>
	plays: string?,
	-- never chosen, only as the follow-up of another one
	onlyAfter: boolean?,
	follow: { [string]: Follow }?,
	-- what is forbidden while it lasts
	law: { kind: string, from: number, to: number }?,
}
export type Change = { clip: string, time: number, knots: { { number } }? }
export type Look = { hide: { string }, show: { string }, glow: { [string]: number } }
export type Phase = {
	from: number,
	attacks: { string },
	breath: { number },
	opens: string?,
	-- the clip and the time of the change into this phase. It cannot be hurt for as long. knots: { seconds since it
	-- began, seconds of the clip }, for a clip that is longer than anybody wants to wait
	change: Change?,
	-- marks of that clip and what they change on the body
	marks: { [string]: Look }?,
	-- how the body looks for as long as the phase lasts
	look: Look?,
	-- clips that have another name in this phase
	swap: { [string]: string }?,
	-- after so many attacks without a rest it does this instead, a long opening
	tire: { after: number, attack: string }?,
	-- between attacks it goes back to its partner and stands there, open
	toPartner: boolean?,
	-- what follows a parry of its guard in this phase, when not the answer of the duel
	answer: string?,
}
export type Row = {
	name: string,
	-- for one player; see strength for more
	health: number,
	-- of an attack with damage 1
	damage: number,
	level: number,
	seconds: number,
	stand: number,
	radius: number,
	height: number,
	walk: number,
	run: number,
	turn: number,
	hold: number,
	kneel: number,
	notice: number,
	wake: number,
	roar: number,
	fall: number,
	-- health and stance for every player after the first
	per: number,
	-- the players it is made for
	party: number,
	-- its own PACE, for one that is let off more or less easily
	pace: number?,
	-- its second wind (BossFight.WIND)
	wind: number?,
	-- he has a seat (client/MobView): he faces one way at home and does not turn to whoever wakes him
	seat: boolean?,
	-- parts unseen while it sleeps and wakes, and while it changes phase: what a clip cannot lay down well
	veil: { wake: { string }, change: { string } }?,
	-- times health and damage for one who fights a party boss alone in the lab (MobService, LabBossScale)
	solo: { health: number, damage: number }?,
	-- how much it throws before it lets up (a light attack counts 1, a heavy one 2), and the pause then
	rhythm: { most: number, rest: { number } },
	-- speeds while it waits, studs a second
	-- arc: it has no steps to the side, so it circles walking forward, its body that many degrees off its target
	waits: { back: number, side: number, arc: number?, hop: number? },
	partner: string?,
	-- it never moves nor turns, and looks toward -z of its field
	fixed: boolean?,
	-- the ground beside and behind it that nobody can enter (Rules/BossKeep)
	closed: BossKeep.Closed?,
	phases: { Phase },
	attacks: { [string]: Attack },
}

---------------------------------------------------------------- what comes next

export type Memory = {
	last: string?,
	-- how often the same family came in a row
	same: number,
	pressure: number,
	-- attacks since the last rest
	streak: number,
	restUntil: number,
	side: number,
	sideUntil: number,
	-- until when it is in a quick hop to the side, and when the next true rest is due
	hopUntil: number?,
	nextRest: number?,
}

-- how hard the fights press. The pauses after attacks and the true rests of every row are cut by PACE (Row.pace for one
-- of its own), follow-ups come CHAIN times as often up to CHAINED, and delayed attacks are picked MIXUP times as often
BossFight.PACE, BossFight.CHAIN, BossFight.CHAINED, BossFight.MIXUP = 0.6, 1.4, 0.95, 1.6

function BossFight.pace(row: Row): number
	return row.pace or BossFight.PACE
end

function BossFight.memory(): Memory
	return { last = nil, same = 0, pressure = 0, streak = 0, restUntil = 0, side = 1, sideUntil = 0 }
end

function BossFight.family(row: Row, id: string): string
	return row.attacks[id].family or id
end

function BossFight.cost(attack: Attack): number
	return if attack.blow == "heavy" or #attack.strikes > 2 then 2 else 1
end

export type Seen = {
	now: number,
	distance: number,
	-- degrees between its nose and the target
	off: number,
	phase: number,
	-- when each attack is off cooldown
	ready: { [string]: number },
	-- false while nothing could break its stance, then an attack that bares its heart waits
	breakable: boolean?,
}

local function fits(row: Row, memory: Memory, id: string, seen: Seen, strict: boolean): boolean
	local attack = row.attacks[id]
	if attack.onlyAfter or (attack.open and seen.breakable == false) then
		return false
	end
	if seen.off < (attack.arcFrom or 0) then
		return false
	end
	if seen.off > (attack.arc or 180) or (strict and memory.same >= 2 and BossFight.family(row, id) == memory.last) then
		return false
	end
	return (seen.ready[id] or 0) <= seen.now and seen.distance >= attack.from and seen.distance <= attack.to
end

local function took(row: Row, memory: Memory, id: string)
	local family = BossFight.family(row, id)
	memory.same = if family == memory.last then memory.same + 1 else 1
	memory.last = family
	memory.pressure += BossFight.cost(row.attacks[id])
	memory.streak += 1
end

-- the next attack, or nil when nothing fits or it is letting up
function BossFight.choose(row: Row, memory: Memory, seen: Seen, roll: () -> number): string?
	if seen.now < memory.restUntil then
		return nil
	end
	local phase = row.phases[seen.phase]
	local tire = phase.tire
	if tire and memory.streak >= tire.after then
		memory.streak, memory.pressure = 0, 0
		return tire.attack
	end
	local ids, weights, total = {}, {}, 0
	for _, id in phase.attacks do
		if fits(row, memory, id, seen, true) then
			local attack = row.attacks[id]
			local weight = attack.weight * (if attack.late then BossFight.MIXUP else 1)
			if BossFight.family(row, id) == memory.last then
				weight *= 0.4
			end
			-- one that only just reaches is picked less than one made for this distance
			local edge = math.min(seen.distance - attack.from, attack.to - seen.distance)
			if edge < 2 and attack.from > 0 then
				weight *= 0.6
			end
			table.insert(ids, id)
			table.insert(weights, weight)
			total += weight
		end
	end
	local at, picked = roll() * total, ids[#ids]
	for i, id in ids do
		at -= weights[i]
		if at <= 0 then
			picked = id
			break
		end
	end
	if picked then
		took(row, memory, picked)
	end
	return picked
end

-- the pause on top of the breath after an attack ends, more than 0 when it has thrown enough for now
function BossFight.pause(row: Row, memory: Memory, phase: number, now: number, roll: () -> number): number
	-- a phase that tires has its own long opening instead
	if row.phases[phase].tire or memory.pressure < row.rhythm.most then
		return 0
	end
	local rest = row.rhythm.rest[1] + row.rhythm.rest[2] * roll()
	rest *= BossFight.pace(row)
	memory.pressure, memory.streak, memory.restUntil = 0, 0, now + rest
	return rest
end

-- the whole pause after an attack in the game: the phase's own breath, which it circles through, and every 12 to 18 s
-- one true rest of rhythm.rest on top that the players can use (docs/combat/study/HUMANOID.md, rule 14)
function BossFight.breathe(row: Row, memory: Memory, phase: number, now: number, roll: () -> number): number
	local own = row.phases[phase].breath
	-- with the rest a chain that has pressed long enough earns
	local breath = (own[1] + own[2] * roll()) * BossFight.pace(row) + BossFight.pause(row, memory, phase, now, roll)
	-- a phase that tires has its own long opening instead
	if row.phases[phase].tire then
		return breath
	end
	local due = memory.nextRest
	if not due then
		memory.nextRest = now + 12 + 6 * roll()
		return breath
	end
	if now < due then
		return breath
	end
	local rest = math.max(breath, (row.rhythm.rest[1] + row.rhythm.rest[2] * roll()) * BossFight.pace(row))
	memory.pressure, memory.streak, memory.restUntil = 0, 0, now + rest
	memory.nextRest = now + rest + 12 + 6 * roll()
	return rest
end

-- the chain: what the player did during or after an attack may bring the next one straight away
function BossFight.follow(
	row: Row,
	memory: Memory,
	last: string,
	deed: Deed,
	phase: number,
	roll: () -> number
): string?
	local follow = row.attacks[last].follow
	local next = follow and follow[deed]
	if not next or roll() >= math.min(next.chance * BossFight.CHAIN, BossFight.CHAINED) then
		return nil
	end
	local attack = row.attacks[next.id]
	if not attack.onlyAfter and not table.find(row.phases[phase].attacks, next.id) then
		return nil
	end
	if memory.same >= 2 and BossFight.family(row, next.id) == memory.last then
		return nil
	end
	took(row, memory, next.id)
	return next.id
end

-- while it waits: "in", "back", "left", "right" or "stand", and the speed
function BossFight.waiting(
	row: Row,
	memory: Memory,
	distance: number,
	now: number,
	roll: () -> number
): (string, number)
	if distance > row.hold + 2 then
		return "in", if distance > row.hold + 14 then row.run else row.walk
	end
	if distance < row.hold * 0.45 and row.waits.back > 0 then
		return "back", row.waits.back
	end
	-- only what is rooted to its place stands
	if row.waits.side <= 0 then
		return "stand", 0
	end
	local hop = row.waits.hop
	if now >= memory.sideUntil then
		memory.sideUntil = now + 1.2 + 1.6 * roll()
		memory.side = if roll() < 0.4 then -memory.side else memory.side
		memory.hopUntil = if hop and roll() < 0.25 then now + 0.35 else 0
	end
	local speed = if hop and now < (memory.hopUntil or 0) then hop else row.waits.side
	return if memory.side > 0 then "right" else "left", speed
end

-- what it answers a flood of blows with (Rules/Enemy.wards): its riposte when it has one, else the quickest blow it has
-- for somebody next to it
function BossFight.counter(row: Row, phase: number): string?
	local spec = row.phases[phase]
	if spec.answer then
		return spec.answer
	elseif row.attacks.riposte and phase == 1 then
		return "riposte"
	end
	local best: string?, soonest = nil, math.huge
	for _, id in spec.attacks do
		local attack = row.attacks[id]
		local first = attack.strikes[1]
		if first and attack.from <= 0 and not attack.arcFrom and not attack.law and first.at < soonest then
			best, soonest = id, first.at
		end
	end
	return best
end

---------------------------------------------------------------- what is shown before a blow

-- no perfect guard answers it. answers: the letters of a row, guard: of a Mobs attack
function BossFight.unparryable(answers: string?, guard: string?): boolean
	if answers then
		return not string.find(string.upper(answers), "P", 1, true)
	end
	return guard == "ignore"
end

-- does this blow get its shape on the ground? Only the big ones, the areas and those no guard throws back. The others are
-- read off the body
function BossFight.marked(attack: any, blow: { shape: any, answers: string?, ring: boolean? }): boolean
	if BossFight.unparryable(blow.answers, attack.guard) or attack.zones or blow.ring then
		return true
	end
	local shape = blow.shape
	if shape.kind == "ring" then
		return true
	elseif shape.kind == "circle" then
		return shape.radius >= 7
	elseif shape.kind == "cone" then
		return shape.radius >= 14 or shape.half >= 120
	end
	return shape.length >= 24 or shape.half >= 5 or (shape.angles ~= nil and #shape.angles >= 3)
end

---------------------------------------------------------------- where the body goes

local function ease(x: number): number
	return x * x * (3 - 2 * x)
end

-- studs ahead and to the right of where the attack began, t seconds in. scale shortens the steps marked reach
function BossFight.offset(moves: { Step }, t: number, scale: number): (number, number)
	local ahead, right = 0, 0
	for _, step in moves do
		if not step.blink then
			local x = ease(math.clamp((t - step.from) / (step.to - step.from), 0, 1))
			local k = if step.reach then scale else 1
			ahead += step.ahead * x * k
			right += step.right * x * k
		end
	end
	return ahead, right
end

-- the scale for the steps marked reach, so that it ends gap studs short of a target this far off
function BossFight.scale(moves: { Step }, distance: number, gap: number): number
	local whole = 0
	for _, step in moves do
		whole += if step.reach then step.ahead else 0
	end
	return if whole > 0 then math.clamp((distance - gap) / whole, 0, 1) else 1
end

-- where a blink puts it: past the target on the line from the body, and the way it then looks
function BossFight.blink(x: number, z: number, tx: number, tz: number, past: number): (number, number, number, number)
	local dx, dz = tx - x, tz - z
	local far = math.sqrt(dx * dx + dz * dz)
	if far < 0.01 then
		return x, z, 0, -1
	end
	dx, dz = dx / far, dz / far
	return tx + dx * past, tz + dz * past, -dx, -dz
end

-- until when in its clip a body that blinks is unseen. moved: the new place is known here. It is never shown in the
-- old one, and always this long before its blow
BossFight.SEEN = 0.45
function BossFight.unseen(vanish: number, appear: number, hit: number, moved: boolean): number
	local last = math.max(hit - BossFight.SEEN - 0.05, vanish)
	return if moved then math.min(appear + 0.1, last) else last
end

---------------------------------------------------------------- a strike against a player

-- what is left of a guard's answer: Rules/Guard says "perfect" or "blocked" and the share that gets through
-- with two or three hits to a life, a blocked blow of a boss costs this share of what the weapon lets through
-- (MobService.raised)
BossFight.CHIP = 0.5
-- share of his health that comes back every second while somebody is in a boss fight
BossFight.MEND = 0.005
-- a second wind: when the boss changes phase, everybody still standing gets back this share of his health. A row of
-- Data/BossFights or Data/Bosses says its own, none without one
BossFight.WIND = 0

function BossFight.guarded(
	answers: string,
	outcome: string?,
	through: number,
	held: number,
	perfect: number
): (string?, number)
	if outcome == "perfect" then
		if string.find(answers, "P") or (string.find(answers, "p") and held < perfect / 2) then
			return "perfect", 0
		end
		outcome = "blocked"
	end
	if outcome == "blocked" then
		if string.find(answers, "B") then
			return "blocked", through
		elseif string.find(answers, "b") then
			return "blocked", 1 - (1 - through) / 2
		end
	end
	return nil, 1
end

-- a strike along the ground passes under somebody this high off it (Rules/Hazard.OVER)
function BossFight.over(answers: string, height: number): boolean
	return string.find(answers, "J") ~= nil and height > 1
end

-- with a partner: may these strikes start now without landing within gap of one of the partner's?
function BossFight.apart(mine: { number }, theirs: { number }, gap: number): boolean
	for _, a in mine do
		for _, b in theirs do
			if math.abs(a - b) < gap then
				return false
			end
		end
	end
	return true
end

---------------------------------------------------------------- phases, party, and the rows of the old tables

-- where in its clip a change is, t seconds after it began
function BossFight.changing(change: Change, t: number): number
	local knots = change.knots
	if not knots then
		return t
	end
	for i = 2, #knots do
		local a, b = knots[i - 1], knots[i]
		if t < b[1] or i == #knots then
			return a[2] + (b[2] - a[2]) * math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
		end
	end
	return t
end

-- the look of a body in a phase. since: seconds into the change into it, nil when that is over or was not seen
function BossFight.look(row: Row, phase: number, since: number?, markAt: { [string]: number }?): Look
	local out: Look = { hide = {}, show = {}, glow = {} }
	local now = row.phases[phase]
	local changing = since ~= nil and now.change ~= nil and since < now.change.time
	local function add(look: Look)
		for _, name in look.hide do
			table.insert(out.hide, name)
		end
		for _, name in look.show do
			table.insert(out.show, name)
		end
		for name, glow in look.glow do
			out.glow[name] = glow
		end
	end
	if not changing then
		if now.look then
			add(now.look)
		end
		return out
	end
	local before = row.phases[phase - 1]
	if before and before.look then
		add(before.look)
	end
	local marks = {}
	local played = BossFight.changing(now.change :: Change, since :: number)
	for mark, look in now.marks or {} do
		local at = markAt and markAt[mark]
		if at and played >= at then
			table.insert(marks, { at = at, look = look })
		end
	end
	table.sort(marks, function(a, b)
		return (a.at :: number) < (b.at :: number)
	end)
	for _, one in marks do
		for _, name in one.look.show do
			local i = table.find(out.hide, name)
			if i then
				table.remove(out.hide, i)
			end
		end
		add(one.look)
	end
	return out
end

function BossFight.clip(row: Row, phase: number, name: string): string
	local swap = row.phases[phase].swap
	return swap and swap[name] or name
end

-- times health and times stance with this many players
-- the line under its name when it wakes: a boss that is made for more than one says so
local WORDS = { [2] = "two", [3] = "three", [4] = "four" }
function BossFight.billing(row: Row?, epithet: string?): string?
	local many = if row then WORDS[row.party] else nil
	if not many then
		return epithet
	end
	return if epithet then `{epithet}, a fight for {many}` else `A fight for {many}`
end

function BossFight.strength(row: Row, count: number): (number, number)
	local more = math.clamp(count, 1, 8) - 1
	return 1 + row.per * more, 1 + row.per * 0.7 * more
end

-- an attack in the shape Data/Mobs has, with everything else kept on it
function BossFight.attack(attack: Attack): any
	local out: any = table.clone(attack :: any)
	local hits = {}
	for i, strike in attack.strikes do
		hits[i] = strike.at
		if strike.ring and not out.wave then
			out.wave = strike.ring
		end
	end
	out.hits = hits
	local moves = attack.moves
	if moves then
		local distance = 0
		for _, step in moves do
			distance += math.abs(step.ahead) + math.abs(step.right)
		end
		out.travel = { from = moves[1].from, to = moves[#moves].to, distance = distance }
	end
	if attack.strikes[1] and attack.strikes[1].shape then
		out.shape = attack.strikes[1].shape
	end
	return out
end

-- the fight part of a Mobs row. rest: what only that table knows (coins, drop, sight and so on)
function BossFight.mob(row: Row, rest: { [string]: any }): any
	local attacks = {}
	for id, attack in row.attacks do
		attacks[id] = BossFight.attack(attack)
	end
	local out: any = {
		name = row.name,
		health = row.health,
		damage = row.damage,
		boss = true,
		stand = row.stand,
		radius = row.radius,
		height = row.height,
		walk = row.walk,
		run = row.run,
		turn = row.turn,
		hold = row.hold,
		tough = { poise = 240, guard = 8, breaks = "kneel", kneel = row.kneel, pull = 1, stun = 1 },
		attacks = attacks,
		fight = row,
	}
	for key, value in rest do
		out[key] = value
	end
	return out
end

-- the row of Data/Bosses
function BossFight.boss(row: Row, asks: { [string]: string }?): any
	local phases = {}
	for i, phase in row.phases do
		phases[i] = {
			from = phase.from,
			attacks = phase.attacks,
			breath = phase.breath,
			opens = phase.opens,
		}
	end
	return {
		notice = row.notice,
		wake = row.wake,
		roar = row.roar,
		wind = row.wind,
		fall = row.fall,
		phases = phases,
		asks = asks or {},
		fight = row,
	}
end

return BossFight
