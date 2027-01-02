--!strict
-- how one enemy thinks: a state machine without engine types. MobService feeds it what the enemy senses and does what
-- it answers, the clients draw the clip that belongs to the state. Times are the server clock in seconds, x and z are
-- studs, a yaw of 0 looks along -z
local BossFight = require("./BossFight")
local Combat = require("./Combat")
local Mobs = require("../Data/Mobs")
local NewMobs = require("../Data/NewMobs")

export type State =
	"idle"
	| "chase"
	| "telegraph"
	| "strike"
	| "recover"
	| "stagger"
	| "kneel"
	| "launched"
	| "downed"
	| "rise"
	| "pinned"
	| "leash"
	| "roar"
	| "dead"
	-- at home (Rules/Den): at something with the name in react, the start-up when it notices somebody, a jump into its
	-- place or out of it
	| "busy"
	| "alert"
	| "leap"
	-- only one with a duel (Mobs.Duel): he has seen somebody and draws, he stands behind his blade, he throws a blow back
	| "wary"
	| "guard"
	| "parry"

export type Brain = {
	id: number,
	kind: string,
	data: Mobs.Mob,
	state: State,
	-- when the clip of the state began; telegraph, strike and recover share one clip
	start: number,
	-- when a state with an end is over
	till: number,
	-- goes up with every change the clients have to hear about
	version: number,
	x: number,
	z: number,
	yaw: number,
	speed: number,
	homeX: number,
	homeZ: number,
	-- a player has hit it, so it no longer waits until somebody comes close
	hurt: boolean,

	attack: string?,
	fired: number,
	locked: boolean,
	-- where the attack started to travel and how far it goes
	fromX: number,
	fromZ: number,
	reach: number,
	last: number,
	ready: { [string]: number },
	rest: number,
	denied: number,

	poise: number,
	poisedAt: number,
	guardTill: number,
	stunLeft: number,
	stunnedAt: number,
	slide: { x: number, z: number, left: number }?,
	-- the last blow: what kind, which way it pushed (yaw) and from which side it came
	react: string?,
	push: number,
	side: string?,
	holder: any?,

	-- the rest only changes for bosses (Rules/Boss). Which attacks it may use, all of them without this
	allowed: { [string]: boolean }?,
	-- only fights that are rows (Data/BossFights): the phase it is in and what it remembers
	phase: number?,
	memory: BossFight.Memory?,
	-- the attack that comes next whatever else would fit
	next: string?,
	-- the least pause after an attack and how much chance adds
	breath: { number },
	-- times the impact its stance takes, more with more players
	firm: number,
	falls: number,
	-- from when on an aimed shot can bring it down again
	pierced: number,
	-- it never gets further from home than this
	bound: number?,
	planted: number,
	-- since when water, a drop or a wall keeps it from the one it is after
	cut: number?,
	-- when he may stand behind his blade again
	raise: number,
	-- when the last blow of a combo can throw it down again
	floored: number,

	-- bosses only: perfect guards in a row by each player, and his blows that came without a break
	parries: { [any]: number },
	pressed: { [any]: { count: number, at: number } },
	-- until when it turns his blows aside
	warded: { [any]: number },
	-- no health left: on its knee until somebody finishes it (MobService lets it fall after BEATEN)
	beaten: boolean?,
	-- who has thrown a blow of his back, who has the finisher first and until when, and the lab's: anybody may
	took: { [any]: boolean },
	first: { who: any, till: number }?,
	anyone: boolean?,
}

export type Sense = {
	-- the player it is after; seen is false with a wall in between
	target: { x: number, z: number, seen: boolean }?,
	-- the next corner when the straight way is blocked
	corner: { x: number, z: number }?,
	-- may this attack start, its first blow landing then?
	ask: (blowAt: number, attack: Mobs.Attack) -> boolean,
	-- how far the body can go along a direction before a wall, at most distance
	room: (x: number, z: number, distance: number) -> number,
	-- 0 to 1
	roll: () -> number,
	slow: number,
	-- away from the others that stand too close, studs a second
	pushX: number,
	pushZ: number,
}

-- state: tell the clients. hit: the blow with this index lands now. sweep: the body hurts what it touches now.
-- shoot: let go of the shot. heal: it is home again and well. plant: mark the patches that burst with this blow.
-- burst: they do, by themselves. wave: it starts to run out now. call: help comes
export type Event = {
	type: "hit" | "sweep" | "shoot" | "heal" | "plant" | "burst" | "wave" | "call",
	index: number,
	-- of a hit: where the body was at that very moment, seen from where it is at the end of this step, and how it looked
	dx: number?,
	dz: number?,
	yaw: number?,
}

local Enemy = {}

Enemy.IMPACT = { light = 10, heavy = 30, launch = 45, slam = 45 } :: { [string]: number }
-- how long each part of a reaction takes, the clips are as long
Enemy.TIMES = { light = 0.35, heavy = 0.8, launched = 0.62, slammed = 0.14, downed = 0.7, rise = 0.6 }
-- studs a blow drives it back when the move does not say
Enemy.KNOCK = { light = 2, heavy = 4.5, launch = 8, slam = 0.6 } :: { [string]: number }
-- a blow that takes all of its health shoves this much further, and one that breaks nothing still nudges it
Enemy.WEIGHT, Enemy.NUDGE = 1.6, 0.45
-- a charge runs on this far behind the one it was aimed at
Enemy.PAST = 11
-- air between a body and the player next to it
Enemy.AIR = 1.4
-- how much firmer an ordinary enemy that kneels stands after each time (damage never brings a boss down)
Enemy.LEARN = 0.35
-- a boss goes down after this many perfect guards in a row by one player, and lies this long at least
Enemy.PARRIES, Enemy.DOWN_LEAST = 3, 5
-- the one whose guards brought it down has this long to himself for the finisher
Enemy.FIRST = 2
-- so much of its health in his own blows is a part in the fight, as one perfect guard is. Without either no finisher
Enemy.PART = 0.02
-- so long a boss without health waits on its knee for the finisher before it falls by itself
Enemy.BEATEN = 12
-- against blows thrown without a break: the SPAM th one is turned aside, and every one for WARD seconds after. A gap of
-- SPAM_GAP starts the count again, blows closer than SPAM_SAME are one. It gives STEP studs of ground and answers
Enemy.SPAM, Enemy.SPAM_GAP, Enemy.SPAM_SAME, Enemy.WARD, Enemy.STEP = 5, 1.4, 0.2, 1.2, 6
-- the gap is never shorter than the rhythm of the weapon (Rules/Combat.rhythm) and this breath on top
Enemy.SPAM_BREATH = 0.6
-- aimed shots: seconds until one can bring the same ordinary enemy to its knee again, and how long it kneels
Enemy.PIERCED, Enemy.KNEEL = 18, 2
-- seconds of stun it takes in all before it is used to it, and how long it takes to forget
Enemy.STUN, Enemy.STUN_REST = 3, 8
-- impact fades when nothing hits it for this long
Enemy.CALM = 4
-- no taller than this is the size of a player: a heavy blow always slides it, and the last blow of a combo throws it down,
-- once it has been on its feet for FLOORED seconds again
Enemy.SMALL, Enemy.FLOORED = 6, 4.5
-- the share of health at which an ordinary enemy can be finished
Enemy.FINISH = 0.2
-- it stays held this long after the one who held it is gone
Enemy.LET_GO = 0.5
-- seconds it waits at the shore or at an edge for somebody it cannot reach, and after how many of them his blows count
-- for nothing
Enemy.SHORE, Enemy.SEVERED = 2.5, 0.5
-- the strike is over this long after the last blow
local AFTER = 0.12
local TURN = 9
-- out of an attack nothing comes round faster than this, or its feet could not keep up
local CALM_TURN = 6
-- those who come at somebody from different sides
local PACK = NewMobs.dress({ wolf = true, ridge_wolf = true } :: { [string]: boolean })
-- so long before its pause is over a stalking one squares up to its target
local SQUARE = 0.6
-- a boss starts what goes one way only when the target is this far off its nose at most, in radians
local AHEAD = math.rad(35)
local SLIDE = 0.25

local CONTROLLED = { stagger = true, kneel = true, launched = true, downed = true, rise = true, pinned = true }
local ATTACKING = { telegraph = true, strike = true, recover = true }

function Enemy.new(kind: string, id: number, x: number, z: number, now: number, data: Mobs.Mob?): Brain
	local own = data or Mobs[kind]
	return {
		id = id,
		kind = kind,
		data = own,
		state = "idle",
		start = now,
		till = math.huge,
		version = 1,
		x = x,
		z = z,
		yaw = 0,
		speed = 0,
		homeX = x,
		homeZ = z,
		hurt = false,
		attack = nil,
		fired = 0,
		locked = false,
		fromX = x,
		fromZ = z,
		reach = 0,
		last = 0,
		ready = {},
		rest = 0,
		denied = 0,
		poise = 0,
		poisedAt = 0,
		guardTill = 0,
		stunLeft = Enemy.STUN,
		stunnedAt = -math.huge,
		slide = nil,
		react = nil,
		push = 0,
		side = nil,
		holder = nil,
		allowed = nil,
		next = nil,
		breath = if own.duel then own.duel.breath else { 0.2, 0.5 },
		firm = 1,
		falls = 0,
		pierced = 0,
		bound = nil,
		planted = 0,
		cut = nil,
		raise = now + 4,
		floored = 0,
		parries = {},
		pressed = {},
		warded = {},
		beaten = nil,
		took = {},
		first = nil,
		anyone = nil,
	}
end

function Enemy.small(data: Mobs.Mob): boolean
	return not data.boss and data.height <= Enemy.SMALL
end

function Enemy.look(yaw: number): (number, number)
	return -math.sin(yaw), -math.cos(yaw)
end

function Enemy.facing(x: number, z: number): number
	return math.atan2(-x, -z)
end

local function turned(yaw: number, goal: number, most: number): number
	local way = (goal - yaw + math.pi) % (2 * math.pi) - math.pi
	return yaw + math.clamp(way, -most, most)
end

function Enemy.controlled(b: Brain): boolean
	return (CONTROLLED :: any)[b.state] == true
end

-- nothing a player does reaches it now: it runs home, or it wakes up or changes its phase
function Enemy.immune(b: Brain): boolean
	return b.state == "leash" or b.state == "roar" or b.state == "dead"
end

function Enemy.attacking(b: Brain): boolean
	return (ATTACKING :: any)[b.state] == true
end

-- from which side a blow came, seen by the one it hits: dx, dz point from it to the attacker
function Enemy.sideOf(yaw: number, dx: number, dz: number): string
	local fx, fz = Enemy.look(yaw)
	local ahead, right = dx * fx + dz * fz, dx * -fz + dz * fx
	if math.abs(ahead) >= math.abs(right) then
		return if ahead >= 0 then "front" else "back"
	end
	return if right > 0 then "right" else "left"
end

---------------------------------------------------------------- attacks

-- when the first blow of an attack can land
function Enemy.firstBlow(attack: Mobs.Attack): number
	return attack.hits[1] or (attack.sweep and attack.sweep.from) or attack.release
end

function Enemy.lastBlow(attack: Mobs.Attack): number
	return math.max(attack.hits[#attack.hits] or 0, if attack.sweep then attack.sweep.to else 0, attack.release)
end

function Enemy.phase(attack: Mobs.Attack, t: number): State
	return if t < attack.release then "telegraph" elseif t < Enemy.lastBlow(attack) + AFTER then "strike" else "recover"
end

-- the share of its way a travelling body has done
function Enemy.travelled(attack: Mobs.Attack, t: number): number
	local travel = attack.travel
	if not travel then
		return 0
	end
	if travel.steps then
		local done = 0
		for _, one in travel.steps do
			local x = math.clamp((t - one.from) / (one.to - one.from), 0, 1)
			done += x * x * (3 - 2 * x) * one.share
		end
		return done
	end
	local x = math.clamp((t - travel.from) / (travel.to - travel.from), 0, 1)
	return if attack.style == "charge" then x else x * x * (3 - 2 * x)
end

-- studs ahead and to the right of where the attack began, t seconds in. reach: how much of its way it takes
function Enemy.moved(attack: Mobs.Attack, t: number, reach: number): (number, number)
	local moves = (attack :: any).moves
	if moves then
		return BossFight.offset(moves, t, reach)
	end
	return reach * Enemy.travelled(attack, t), 0
end

export type Blow = {
	-- it lands from at to til, one moment unless the body itself runs into people
	at: number,
	til: number,
	-- when its place on the ground is settled: before that it still turns or jumps to the far side of its target
	settled: number,
	shape: Mobs.Shape,
	-- only lands on who broke the law of the attack
	law: boolean?,
	ring: boolean?,
	-- the letters of Rules/BossFight
	answers: string?,
}

-- every blow of an attack in order: its hits, or the runs of a body that hurts by itself. What the server strikes with
-- and what the client draws both come from here
local blowsOf: { [any]: { Blow } } = setmetatable({}, { __mode = "k" }) :: any
function Enemy.blows(attack: Mobs.Attack): { Blow }
	local known = blowsOf[attack]
	if known then
		return known
	end
	local out: { Blow } = {}
	local moves = (attack :: any).moves
	local function settled(at: number): number
		local last = 0
		for _, step in moves or {} do
			local when = step.aim or step.from
			if (step.turn or step.blink) and when < at then
				last = math.max(last, when)
			end
		end
		return last
	end
	local sweep = attack.sweep
	if sweep then
		local runs = moves or { { from = sweep.from, to = sweep.to, ahead = 1 } }
		for _, step in runs do
			local from, til = math.max(step.from, sweep.from), math.min(step.to, sweep.to)
			if step.ahead ~= 0 and til > from then
				table.insert(out, {
					at = from,
					til = til,
					settled = settled(from),
					shape = attack.shape,
					answers = (sweep :: any).answers,
				})
			end
		end
	else
		for i, at in attack.hits do
			local one = (attack :: any).strikes and (attack :: any).strikes[i]
			table.insert(out, {
				at = at,
				til = at,
				settled = settled(at),
				shape = one and one.shape or attack.shape,
				law = one and one.law,
				ring = if one then one.ring ~= nil else i == 1 and attack.wave ~= nil,
				answers = one and one.answers,
			})
		end
	end
	blowsOf[attack] = out
	return out
end

-- which blow comes next, t seconds in. The last one once all have landed, nil for an attack without any
function Enemy.nextBlow(attack: Mobs.Attack, t: number): number?
	local blows = Enemy.blows(attack)
	for i, blow in blows do
		if t <= blow.til then
			return i
		end
	end
	return if #blows > 0 then #blows else nil
end

-- where a blow lands: studs ahead and to the right of where the attack began, and how far the body runs on from there
function Enemy.landing(attack: Mobs.Attack, index: number, reach: number): (number, number, number)
	local blow = Enemy.blows(attack)[index]
	local ahead, right = Enemy.moved(attack, blow.at, reach)
	return ahead, right, (Enemy.moved(attack, blow.til, reach)) - ahead
end

-- how far a blow is turned from the way the body looks, to the left. A strip that hits again lies in its own gaps
function Enemy.turnOf(shape: Mobs.Shape, index: number): number
	return if shape.kind == "strip" then math.rad((shape.turn or 0) * (index - 1)) else 0
end

-- where it would have begun this attack, looking the way it does. The clients count its way from there, so whatever
-- held it back or pushed it aside moves this place and with it the mark on the ground
function Enemy.origin(b: Brain): (number, number)
	local attack = b.attack and b.data.attacks[b.attack]
	if not attack or not b.locked then
		return b.x, b.z
	end
	local ahead, right = Enemy.moved(attack, b.last, b.reach)
	local fx, fz = Enemy.look(b.yaw)
	return b.x - (fx * ahead - fz * right), b.z - (fz * ahead + fx * right)
end

-- dx, dz: from the enemy to somebody. extra is the width of that body
function Enemy.inShape(shape: Mobs.Shape, yaw: number, dx: number, dz: number, extra: number?): boolean
	local fx, fz = Enemy.look(yaw)
	local more = extra or 0
	if shape.kind == "circle" then
		local right = (shape :: any).right or 0
		local x, z = dx - fx * shape.ahead + fz * right, dz - fz * shape.ahead - fx * right
		return x * x + z * z <= (shape.radius + more) ^ 2
	end
	if shape.kind == "strip" then
		if dx * dx + dz * dz < 2.25 and shape.angles and #shape.angles > 3 then
			-- lanes all round it: its middle is no way out
			return true
		end
		for _, angle in shape.angles or { 0 } do
			local lx, lz = Enemy.look(yaw + math.rad(angle))
			local along, across = dx * lx + dz * lz, dx * -lz + dz * lx
			if
				along >= -more - ((shape :: any).back or 0)
				and along <= shape.length + more
				and math.abs(across) <= shape.half + more
			then
				return true
			end
		end
		return false
	end
	local far = math.sqrt(dx * dx + dz * dz)
	if far > shape.radius + more then
		return false
	end
	if shape.kind == "ring" then
		return far > shape.inner
	end
	-- nobody is safe by standing inside it
	return far < 1.5 or (dx * fx + dz * fz) / far >= math.cos(math.rad(shape.half))
end

-- true when a shot that went from a to b came within reach of p, all as { x, y, z }
function Enemy.passes(a: { number }, b: { number }, p: { number }, reach: number): boolean
	local x, y, z = b[1] - a[1], b[2] - a[2], b[3] - a[3]
	local long = x * x + y * y + z * z
	local t = if long > 0
		then math.clamp(((p[1] - a[1]) * x + (p[2] - a[2]) * y + (p[3] - a[3]) * z) / long, 0, 1)
		else 0
	return (a[1] + x * t - p[1]) ^ 2 + (a[2] + y * t - p[2]) ^ 2 + (a[3] + z * t - p[3]) ^ 2 <= reach * reach
end

---------------------------------------------------------------- changing state

local function become(b: Brain, state: State, now: number, seconds: number?)
	b.state, b.start, b.till = state, now, if seconds then now + seconds else math.huge
	b.version += 1
	if not (ATTACKING :: any)[state] then
		b.attack = nil
	end
end

Enemy.become = become

local function begin(b: Brain, id: string, now: number)
	local attack = b.data.attacks[id]
	become(b, "telegraph", now)
	b.attack, b.fired, b.locked, b.reach, b.last, b.planted = id, 0, false, 0, 0, 0
	if (attack :: any).moves then
		b.reach = 1
	end
	b.fromX, b.fromZ = b.x, b.z
	b.ready[id] = now + attack.duration + attack.cooldown
	b.speed = 0
end

function Enemy.die(b: Brain, now: number)
	b.holder, b.slide = nil, nil
	become(b, "dead", now)
end

-- a boss wakes up (why is "wake") or changes its phase. Whatever it was doing is over
function Enemy.roar(b: Brain, seconds: number, now: number, why: string?)
	if b.state == "dead" or b.holder ~= nil or b.beaten then
		return
	end
	b.slide, b.poise, b.speed, b.react = nil, 0, 0, why
	become(b, "roar", now, seconds)
	b.guardTill = now + seconds + 1
end

function Enemy.goHome(b: Brain, now: number)
	if b.state ~= "dead" and b.state ~= "leash" and not b.beaten then
		b.holder, b.slide, b.next = nil, nil, nil
		become(b, "leash", now)
	end
end

-- it breaks: the reaction of the blow plays, or it goes to one knee
local function crumble(b: Brain, react: string, now: number)
	local tough, times = b.data.tough, Enemy.TIMES
	b.poise = 0
	b.react = react
	local over: number
	if tough.breaks == "kneel" then
		over = tough.kneel
		if b.data.boss then
			-- every fall teaches it to stand firmer, so the last part of a fight is not one long kneel
			b.falls += 1
		end
		become(b, "kneel", now, over)
	elseif react == "launch" or react == "slam" then
		local fall = if react == "launch" then times.launched else times.slammed
		over = fall + times.downed + times.rise
		become(b, "launched", now, fall)
	else
		over = if react == "light" then times.light else times.heavy
		become(b, "stagger", now, over)
	end
	b.guardTill = now + over + tough.guard
end

-- how much harder its stance is to break by now
function Enemy.firmness(b: Brain): number
	return b.firm * (1 + Enemy.LEARN * math.min(b.falls, 5))
end

local function ahead(b: Brain, fromX: number, fromZ: number): boolean
	return Enemy.sideOf(b.yaw, fromX - b.x, fromZ - b.z) == "front"
end

-- does he throw this blow back? A light one from ahead on his raised blade, and what follows while he is at it
function Enemy.parries(b: Brain, react: string?, fromX: number, fromZ: number, now: number): boolean
	local duel = b.data.duel
	if not duel or react ~= "light" or (b.state ~= "guard" and b.state ~= "parry") or not ahead(b, fromX, fromZ) then
		return false
	end
	b.hurt = true
	if b.state == "guard" then
		local row = (b.data :: any).fight
		local phase = row and row.phases[(b :: any).phase or 1]
		b.next = phase and phase.answer or duel.guard.answer
		become(b, "parry", now, duel.guard.parry)
	end
	return true
end

-- one blow of a player. "break" when its stance gives way, "flinch" when it only jerks, nil when it does not feel it.
-- share: how much of its whole health the blow took. last: it was the last blow of a combo
function Enemy.hit(
	b: Brain,
	react: string?,
	fromX: number,
	fromZ: number,
	now: number,
	share: number?,
	last: boolean?
): string?
	if b.state == "dead" or b.state == "roar" or b.beaten then
		return nil
	end
	local kind = if react and Enemy.IMPACT[react] then react else "light"
	local dx, dz = fromX - b.x, fromZ - b.z
	b.hurt = true
	if b.state == "pinned" or b.state == "leash" then
		return "flinch"
	end
	local duel = b.data.duel
	if duel and not b.data.boss and b.state == "guard" and kind ~= "light" and ahead(b, fromX, fromZ) then
		-- too heavy for the blade
		b.push, b.side, b.react, b.poise, b.next = Enemy.facing(-dx, -dz), "front", kind, 0, nil
		become(b, "kneel", now, duel.guard.broken)
		b.guardTill = b.till + b.data.tough.guard
		Enemy.pull(b, fromX, fromZ, -Enemy.KNOCK.heavy)
		return "break"
	end
	local heft = 1 + Enemy.WEIGHT * math.clamp(share or 0, 0, 1)
	local shove = Enemy.KNOCK[kind] * heft
	local small = Enemy.small(b.data)
	local winding = b.attack and b.data.attacks[b.attack]
	if
		small
		and last
		and now >= b.floored
		and (b.state == "stagger" or not (CONTROLLED :: any)[b.state])
		and not (winding and winding.armour and b.state ~= "recover")
	then
		b.floored = now + Enemy.FLOORED
		b.push = Enemy.facing(-dx, -dz)
		b.side = Enemy.sideOf(b.yaw, dx, dz)
		crumble(b, if kind == "slam" then "slam" else "launch", now)
		Enemy.pull(b, fromX, fromZ, -Enemy.KNOCK.heavy * heft)
		return "break"
	end
	local function nudge(): string
		-- it keeps its feet but not its place. A body in the middle of a leap or a charge is not turned aside
		if not (b.locked and b.attack) then
			Enemy.pull(b, fromX, fromZ, -shove * (if small and kind == "heavy" then 1 else Enemy.NUDGE))
		end
		return "flinch"
	end
	-- what goes on keeps the direction it began with. A boss only ever goes down to perfect guards (Enemy.parried)
	if b.data.boss or (CONTROLLED :: any)[b.state] or now < b.guardTill then
		return nudge()
	end
	if now - b.poisedAt > Enemy.CALM then
		b.poise = 0
	end
	b.poisedAt = now
	local impact = Enemy.IMPACT[kind]
	local attack = b.attack and b.data.attacks[b.attack]
	if attack and b.state ~= "recover" then
		-- hitting it while it winds up is worth more, unless the attack is an armoured one
		impact *= attack.open or (if attack.armour then 0.5 else 1.5)
	end
	b.poise += impact / Enemy.firmness(b)
	if b.poise < b.data.tough.poise then
		return nudge()
	end
	b.push = Enemy.facing(-dx, -dz)
	b.side = Enemy.sideOf(b.yaw, dx, dz)
	crumble(b, kind, now)
	Enemy.pull(b, fromX, fromZ, -shove)
	return "break"
end

-- slides it towards a point, away from it when the number is less than zero. This never touches a stun
function Enemy.pull(b: Brain, fromX: number, fromZ: number, studs: number)
	if b.state == "pinned" or b.beaten or Enemy.immune(b) then
		return
	end
	local x, z = fromX - b.x, fromZ - b.z
	local far = math.sqrt(x * x + z * z)
	local way = Combat.slide(studs, far) * (1 - b.data.tough.pull)
	if far < 0.1 or math.abs(way) < 0.05 then
		return
	end
	b.slide = { x = x / far * way / SLIDE, z = z / far * way / SLIDE, left = SLIDE }
end

-- holds it still. A stun only ever makes the one that runs longer, and after a few seconds in all it is used to them
function Enemy.stun(b: Brain, seconds: number, now: number)
	if seconds <= 0 or b.state == "pinned" or Enemy.immune(b) then
		return
	end
	local tough = b.data.tough
	if b.data.boss then
		return
	end
	if tough.stun >= 1 then
		-- too big to be held: it counts as a push against its stance
		if now >= b.guardTill and not (CONTROLLED :: any)[b.state] then
			b.poise += seconds * 20 / Enemy.firmness(b)
			b.poisedAt = now
			if b.poise >= tough.poise then
				crumble(b, "heavy", now)
			end
		end
		return
	end
	if b.state == "launched" or b.state == "rise" then
		return
	end
	if now - b.stunnedAt > Enemy.STUN_REST then
		b.stunLeft = Enemy.STUN
	end
	local runs = if (CONTROLLED :: any)[b.state] then b.till else now
	local more = math.min(now + seconds * (1 - tough.stun) - runs, b.stunLeft)
	if more <= 0.05 then
		return
	end
	b.stunLeft -= more
	b.stunnedAt = runs + more
	if b.state == "stagger" or b.state == "kneel" or b.state == "downed" then
		b.till = runs + more
	else
		b.react, b.side = nil, nil
		become(b, "stagger", now, more)
	end
end

-- a perfect block throws the blow back: an ordinary enemy goes to one knee. A boss counts them (Enemy.parried)
function Enemy.daze(b: Brain, seconds: number, now: number)
	if b.state == "pinned" or b.data.boss or Enemy.immune(b) then
		return
	end
	local tough = b.data.tough
	b.poise = 0
	b.react, b.side = "heavy", "front"
	become(b, "kneel", now, seconds)
	b.guardTill = now + seconds + tough.guard
end

local DOWNED = { kneel = true, pinned = true, launched = true, downed = true, rise = true }

-- one perfect guard of this player against a boss. Returns how many he has in a row now, PARRIES when this one brought it
-- down, 0 when it does not count. Everybody starts again after a fall
function Enemy.parried(b: Brain, who: any, now: number): number
	if not b.data.boss or b.beaten or b.holder ~= nil or Enemy.immune(b) or (DOWNED :: any)[b.state] then
		return 0
	end
	b.pressed[who], b.warded[who] = nil, nil
	b.took[who] = true
	local count = (b.parries[who] or 0) + 1
	if count < Enemy.PARRIES then
		b.parries[who] = count
		return count
	end
	table.clear(b.parries)
	b.poise, b.slide, b.speed, b.next = 0, nil, 0, nil
	b.react, b.side = "heavy", "front"
	local over = math.max(b.data.tough.kneel, Enemy.DOWN_LEAST)
	become(b, "kneel", now, over)
	b.guardTill = now + over
	b.first, b.anyone = { who = who, till = now + Enemy.FIRST }, nil
	return Enemy.PARRIES
end

-- a blow got through to him: his count starts again. True when there was one
function Enemy.unstreak(b: Brain, who: any): boolean
	local had = b.parries[who] ~= nil
	b.parries[who] = nil
	return had
end

-- the attack it answers a flood of blows with: the quickest it has for somebody next to it
local function counter(b: Brain): string?
	local row = (b.data :: any).fight
	if row then
		return BossFight.counter(row, b.phase or 1)
	end
	local best: string?, soonest = nil, math.huge
	for id, attack in b.data.attacks do
		local at = attack.hits[1]
		if at and at < soonest and attack.from == 0 and not (b.allowed and not b.allowed[id]) then
			best, soonest = id, at
		end
	end
	return best
end

-- may a phase change or the like take it now? A knockdown runs to its end first, with the finisher in it
function Enemy.mayChange(b: Brain): boolean
	return not Enemy.controlled(b) and b.state ~= "roar"
end

-- a blow of this player on a boss, before it counts. True: it is turned aside. A boss does not stand and take blow after
-- blow: it gives ground and answers. x, z: where he stands. rhythm: the longest his weapon takes from one blow to the
-- next, so a slow one is counted as well as a quick one
function Enemy.wards(b: Brain, who: any, x: number, z: number, now: number, rhythm: number?): boolean
	local gap = math.max(Enemy.SPAM_GAP, (rhythm or 0) + Enemy.SPAM_BREATH)
	local attack = b.attack and b.data.attacks[b.attack]
	-- what is down, held or bares itself takes all of it
	if not b.data.boss or b.beaten or Enemy.immune(b) or (DOWNED :: any)[b.state] or (attack and attack.open) then
		b.pressed[who], b.warded[who] = nil, nil
		return false
	end
	if now < (b.warded[who] or 0) then
		b.pressed[who] = { count = 0, at = now }
		return true
	end
	local run = b.pressed[who]
	if not run or now - run.at > gap then
		b.pressed[who] = { count = 1, at = now }
		return false
	elseif now - run.at < Enemy.SPAM_SAME then
		return false
	end
	run.count, run.at = run.count + 1, now
	if run.count < Enemy.SPAM then
		return false
	end
	run.count = 0
	b.warded[who] = now + Enemy.WARD * gap / Enemy.SPAM_GAP
	b.next = counter(b) or b.next
	local row = (b.data :: any).fight
	if not b.attack then
		b.rest, b.denied = math.min(b.rest, now + 0.1), 0
		local dx, dz = b.x - x, b.z - z
		local far = math.sqrt(dx * dx + dz * dz)
		if far > 0.1 and b.data.walk > 0 and not (row and row.fixed) then
			b.slide = { x = dx / far * Enemy.STEP / SLIDE, z = dz / far * Enemy.STEP / SLIDE, left = SLIDE }
		end
	end
	return true
end

-- its health is gone: it kneels, beaten, and waits to be finished. Nothing else reaches it
function Enemy.beat(b: Brain, now: number)
	if b.state == "dead" or b.beaten then
		return
	end
	b.holder, b.slide, b.speed, b.next, b.poise = nil, nil, 0, nil, 0
	b.react, b.side = "heavy", "front"
	table.clear(b.parries)
	b.beaten, b.first = true, nil
	if b.state ~= "kneel" then
		become(b, "kneel", now)
	end
	b.till = math.huge
end

-- for the lab: to its knee whatever it was doing, for so long
function Enemy.kneel(b: Brain, seconds: number, now: number): boolean
	if b.state == "dead" or b.holder ~= nil or b.beaten then
		return false
	end
	b.poise, b.slide, b.speed, b.next = 0, nil, 0, nil
	b.react, b.side = "heavy", "front"
	become(b, "kneel", now, seconds)
	b.guardTill = now + seconds + b.data.tough.guard
	b.first, b.anyone = nil, true
	return true
end

-- a shot out of aim mode finds the weak spot of an ordinary enemy: to one knee, once in a while. True when it worked
function Enemy.pierce(b: Brain, now: number): boolean
	if b.state == "pinned" or b.data.boss or Enemy.immune(b) or now < b.pierced then
		return false
	elseif (CONTROLLED :: any)[b.state] then
		return false
	end
	b.pierced = now + Enemy.PIERCED
	Enemy.daze(b, Enemy.KNEEL, now)
	return true
end

---------------------------------------------------------------- finishers

-- finishers are for bosses that are down, and for nothing else. dealt: the share of its health he has taken himself.
-- now: while the first right of another runs he has to wait
function Enemy.canFinish(b: Brain, by: any, now: number?, dealt: number?): boolean
	if Enemy.immune(b) or (b.holder ~= nil and b.holder ~= by) then
		return false
	elseif not b.data.boss or b.state ~= "kneel" then
		return false
	elseif not (b.anyone or b.took[by] or (dealt or 0) >= Enemy.PART) then
		return false
	end
	local first = b.first
	return not (first and now and first.who ~= by and now < first.till)
end

-- holds it for one player, so nobody else can finish it
function Enemy.reserve(b: Brain, by: any, seconds: number, now: number): boolean
	if Enemy.immune(b) or b.holder ~= nil then
		return false
	end
	b.holder, b.slide = by, nil
	become(b, "pinned", now, seconds)
	return true
end

-- lets go: it lands on its back and gets up. Never back on its knee, or a boss could be held for ever. One without health
-- goes back to its knee and waits (MobService ends it anyway)
function Enemy.release(b: Brain, by: any, now: number): boolean
	if b.holder == nil or b.holder ~= by then
		return false
	end
	b.holder = nil
	if b.beaten then
		become(b, "kneel", now)
		return true
	end
	become(b, "downed", now, Enemy.TIMES.downed)
	b.guardTill = b.till + Enemy.TIMES.rise + b.data.tough.guard
	return true
end

-- the one who held it has left or fallen
function Enemy.abandon(b: Brain, by: any, now: number)
	if b.holder ~= nil and b.holder == by then
		b.till = math.min(b.till, now + Enemy.LET_GO)
	end
end

---------------------------------------------------------------- one step

-- how far it can go along a direction before it would leave its arena, at most distance
function Enemy.roomInside(b: Brain, x: number, z: number, distance: number): number
	local bound = b.bound
	if not bound then
		return distance
	end
	local px, pz = b.x - b.homeX, b.z - b.homeZ
	local along = px * x + pz * z
	local left = along * along - (px * px + pz * pz) + bound * bound
	return if left <= 0 then 0 else math.clamp(math.sqrt(left) - along, 0, distance)
end

function Enemy.keepIn(b: Brain)
	local bound = b.bound
	if not bound then
		return
	end
	local dx, dz = b.x - b.homeX, b.z - b.homeZ
	local far = math.sqrt(dx * dx + dz * dz)
	if far > bound then
		b.x, b.z = b.homeX + dx / far * bound, b.homeZ + dz / far * bound
	end
end

-- a blow from where it would never answer counts for nothing: further away than it follows, high above it, or beyond the
-- end of its leash and out of reach of its own blows. x, z: where he stands, up: how far above its feet.
-- a boss has its arena instead
-- wet: he stands in water, where it never follows
local HIGH, BEYOND = 30, 6
function Enemy.unfair(b: Brain, x: number, up: number, z: number, wet: boolean?): boolean
	if b.data.boss then
		return false
	end
	local far = math.sqrt((x - b.x) ^ 2 + (z - b.z) ^ 2)
	if not (far <= b.data.keep and math.abs(up) <= HIGH) then
		return true
	end
	if wet and not (far <= Enemy.arm(b.data)) then
		return true
	end
	local arm = 0
	for _, attack in b.data.attacks do
		arm = math.max(arm, attack.to)
	end
	return far > arm and (x - b.homeX) ^ 2 + (z - b.homeZ) ^ 2 > (b.data.leash + BEYOND) ^ 2
end

-- how far its blows land without a step: a lunge or a charge ends at the shore
function Enemy.arm(data: Mobs.Mob): number
	local arm = 0
	for _, attack in data.attacks do
		local shape = attack.shape
		local far = attack.to
		if attack.travel then
			far = if shape.kind == "circle"
				then shape.ahead + shape.radius
				elseif shape.kind == "strip" then shape.length
				else shape.radius
		end
		arm = math.max(arm, far)
	end
	return arm
end

-- can none of its blows land on somebody from here? far: studs over the ground, up: how much higher he stands. A shot
-- climbs as steeply as it flies far
local HIP = 3
function Enemy.outOfReach(data: Mobs.Mob, far: number, up: number): boolean
	if not (far <= Enemy.arm(data)) then
		return true
	end
	local high = data.height / 2 + 4
	for _, attack in data.attacks do
		if attack.shot then
			high += far
			break
		end
	end
	return not (math.abs(up + HIP - data.stand) < high)
end

-- it stands at an edge and cannot get to the one it is after
function Enemy.severed(b: Brain, now: number): boolean
	return b.cut ~= nil and now - b.cut >= Enemy.SEVERED
end

-- water, a drop or a wall is all there is between it and its target: it waits a moment and then goes home. True when it does
function Enemy.waits(b: Brain, cut: boolean, now: number): boolean
	if not cut or b.state == "leash" or b.state == "dead" then
		b.cut = nil
		return false
	end
	local since = b.cut or now
	b.cut = since
	-- a blow that has begun is not taken back
	if now - since < Enemy.SHORE or b.state ~= "chase" then
		return false
	end
	b.cut = nil
	Enemy.goHome(b, now)
	return true
end

-- how close the middle of a player may be to the middle of its body
-- how far somebody with a string turns between two of its blows
Enemy.REAIM = math.rad(50)

function Enemy.gap(data: Mobs.Mob): number
	return if data.duel then data.duel.room else data.radius + Enemy.AIR
end

-- makes room when somebody stands inside its body. Not while it lunges, or lies there
function Enemy.apart(b: Brain, x: number, z: number, dt: number)
	local attack = b.attack and b.data.attacks[b.attack]
	local travel = attack and attack.travel
	if
		(CONTROLLED :: any)[b.state]
		or b.state == "dead"
		or (travel and b.locked and b.last >= travel.from and b.last < travel.to)
	then
		return
	end
	local dx, dz = b.x - x, b.z - z
	local far = math.sqrt(dx * dx + dz * dz)
	local short = Enemy.gap(b.data) - far
	-- asked this way round, somebody at a place that is no number moves nothing either
	if not (short > 0) then
		return
	end
	if far < 0.05 then
		-- exactly on top: backwards
		local fx, fz = Enemy.look(b.yaw)
		dx, dz, far = -fx, -fz, 1
	end
	local step = math.min(short, 12 * dt)
	b.x += dx / far * step
	b.z += dz / far * step
	-- an attack that has picked its place counts from there
	b.fromX += dx / far * step
	b.fromZ += dz / far * step
end

-- two of them do not stand in one another. Only one that walks gives way: a blow keeps the place it was shown at
Enemy.ELBOW = 9
function Enemy.elbow(b: Brain, other: Brain, dt: number)
	if b.state ~= "chase" or b.attack or b.data.boss or other.state == "dead" or other == b then
		return
	end
	local dx, dz = b.x - other.x, b.z - other.z
	local far = math.sqrt(dx * dx + dz * dz)
	local short = (b.data.radius + other.data.radius) * 1.2 - far
	if not (short > 0) then
		return
	end
	if far < 0.05 then
		-- exactly on top of each other: apart by their numbers, so they never choose the same way
		local angle = b.id * 2.4
		dx, dz, far = math.cos(angle), math.sin(angle), 1
	end
	-- both make half of the room when both can
	local share = if other.state == "chase" and not other.attack and not other.data.boss then 0.5 else 1
	local step = math.min(short * share, Enemy.ELBOW * dt)
	b.x += dx / far * step
	b.z += dz / far * step
end

local function away(b: Brain): number
	return math.sqrt((b.x - b.homeX) ^ 2 + (b.z - b.homeZ) ^ 2)
end

-- walks along a direction, face is where it looks meanwhile (along the way when not given)
local function go(b: Brain, x: number, z: number, speed: number, s: Sense, dt: number, face: number?)
	local far = math.sqrt(x * x + z * z)
	local quick = speed * (1 - s.slow)
	if far > 0.01 then
		b.x += x / far * quick * dt
		b.z += z / far * quick * dt
		b.speed = quick
	end
	b.x += s.pushX * dt
	b.z += s.pushZ * dt
	b.yaw = turned(b.yaw, face or Enemy.facing(x, z), math.min(b.data.turn or TURN, CALM_TURN) * dt)
end

Enemy.go = go

-- circles the one it fights without ever stepping sideways: it walks the way its body points, offset (degrees) from the
-- target, wider when it is close. Shortly before its pause ends it comes round to face him
local function stalk(
	b: Brain,
	s: Sense,
	dx: number,
	dz: number,
	way: number,
	offset: number,
	speed: number,
	now: number,
	dt: number
)
	local toward = Enemy.facing(dx, dz)
	local distance = math.sqrt(dx * dx + dz * dz)
	if math.abs(now - b.rest) < SQUARE then
		if distance > b.data.radius + 3 then
			go(b, dx, dz, speed * 0.5, s, dt, toward)
		else
			go(b, -dz * way, dx * way, speed * 0.5, s, dt, toward)
		end
		return
	end
	local close = if distance < b.data.hold * 0.7 then 1.5 else 1
	local heading = toward - way * math.rad(math.min(offset * close, 110))
	local fx, fz = Enemy.look(b.yaw)
	go(b, fx, fz, speed, s, dt, heading)
end

function Enemy.turn(b: Brain, yaw: number, dt: number)
	b.yaw = turned(b.yaw, yaw, (b.data.turn or TURN) * dt)
end

-- off: how far the target is from where it looks, in radians
local function choose(b: Brain, distance: number, off: number, seen: boolean, s: Sense, now: number): string?
	local coming = b.next
	if coming and b.data.attacks[coming] then
		return coming
	end
	local row = (b.data :: any).fight
	if row then
		b.memory = b.memory or BossFight.memory()
		return if seen
			then BossFight.choose(row, b.memory :: BossFight.Memory, {
				now = now,
				distance = distance,
				off = math.deg(off),
				phase = b.phase or 1,
				ready = b.ready,
				breakable = now >= b.guardTill,
			}, s.roll)
			else nil
	end
	local fits: { string }, total = {}, 0
	for id, attack in b.data.attacks do
		local kind = attack.shape.kind
		local aims = kind == "cone" or kind == "strip" or attack.travel ~= nil or attack.shot ~= nil
		if
			(b.ready[id] or 0) <= now
			and distance >= attack.from
			and distance <= attack.to
			and seen
			and not (b.allowed and not b.allowed[id])
			-- breaking it is the point, so not while nothing can break it
			and not (attack.open and now < b.guardTill)
			and not (b.data.boss and aims and off > AHEAD)
		then
			table.insert(fits, id)
			total += attack.weight
		end
	end
	-- a table with names has no order of its own
	table.sort(fits)
	local at = s.roll() * total
	for _, id in fits do
		at -= b.data.attacks[id].weight
		if at <= 0 then
			return id
		end
	end
	return fits[#fits]
end

-- how close it wants to be: next to the player with a blow ready, else out of the way of the others
local function spacing(b: Brain, now: number): number
	local close = nil
	for _, attack in b.data.attacks do
		if attack.style == "ranged" then
			return b.data.hold
		end
	end
	if now >= b.denied and now >= b.rest then
		for id, attack in b.data.attacks do
			if attack.from == 0 and (b.ready[id] or 0) <= now + 0.4 then
				close = math.max(close or 0, attack.to * 0.8)
			end
		end
	end
	return close or b.data.hold
end

local function hunt(b: Brain, s: Sense, now: number, dt: number)
	local target = s.target
	if not target then
		b.speed = 0
		-- a boss waits where it is, whether the fight is over is up to Rules/Boss
		if not b.data.boss then
			become(b, if away(b) > 12 then "leash" else "idle", now)
		end
		return
	end
	if not b.bound and away(b) > b.data.leash then
		become(b, "leash", now)
		return
	end
	local dx, dz = target.x - b.x, target.z - b.z
	local distance = math.sqrt(dx * dx + dz * dz)
	local toward = Enemy.facing(dx, dz)
	if now >= b.rest and now >= b.denied then
		local off = math.abs((toward - b.yaw + math.pi) % (2 * math.pi) - math.pi)
		local id = choose(b, distance, off, target.seen, s, now)
		if id then
			local attack = b.data.attacks[id]
			if s.ask(now + Enemy.firstBlow(attack), attack) then
				b.yaw = turned(b.yaw, toward, (b.data.turn or TURN) * dt)
				begin(b, id, now)
				if b.next == id then
					b.next = nil
				end
				return
			end
			-- somebody else's turn
			b.denied = now + 0.35 + 0.25 * s.roll()
		end
	end
	b.speed = 0
	local corner = s.corner
	if corner then
		go(b, corner.x - b.x, corner.z - b.z, b.data.run, s, dt)
		return
	end
	local duel = b.data.duel
	if
		duel
		and now >= b.raise
		and now < b.rest
		and now - b.start > 0.8
		and distance <= duel.guard.near
		and target.seen
	then
		b.raise = now + duel.guard.up + duel.guard.every * (0.6 + 0.8 * s.roll())
		become(b, "guard", now, duel.guard.up)
		return
	end
	local keeps = b.data.keeps
	if b.data.boss and keeps then
		-- afloat: she drifts round the player the whole time, out when he comes near, in when he leaves
		local way = if (b.id + now // 5) % 2 == 0 then 1 else -1
		local far = math.max(distance, 0.01)
		local ring = (keeps + b.data.hold) / 2 + 1
		local out = math.clamp((distance - ring) / 3, -1.4, 1.4)
		local vx, vz = (-dz * way + dx * out) / far, (dx * way + dz * out) / far
		go(b, vx, vz, b.data.walk * (if distance < keeps then 1.4 else 1), s, dt, toward)
		return
	end
	local row = (b.data :: any).fight
	if row then
		b.memory = b.memory or BossFight.memory()
		local way, speed = BossFight.waiting(row, b.memory :: BossFight.Memory, distance, now, s.roll)
		local side = if way == "right" then 1 else -1
		if way == "in" then
			go(b, dx, dz, speed, s, dt)
		elseif way == "back" then
			go(b, -dx, -dz, speed, s, dt, toward)
		elseif way == "stand" then
			go(b, 0, 0, 0, s, dt, toward)
		elseif row.waits.arc then
			stalk(b, s, dx, dz, side, row.waits.arc, speed, now, dt)
		else
			go(b, -dz * side, dx * side, speed, s, dt, toward)
		end
		return
	end
	if b.data.boss then
		-- it comes closer, prowls round, and gives way only when it would rather fight from further off
		local hold = b.data.hold
		if distance > hold + 1 then
			go(b, dx, dz, if distance > hold + 14 then b.data.run else b.data.walk, s, dt)
		elseif distance < hold * 0.4 and hold > 12 then
			go(b, -dx, -dz, b.data.walk, s, dt, toward)
		else
			local way = if (b.id + now // 4) % 2 == 0 then 1 else -1
			stalk(b, s, dx, dz, way, 65, b.data.walk * 0.7, now, dt)
		end
		return
	end
	local shy = (b.data :: any).skittish
	if shy then
		-- never planted: bounds away from anybody close, else sidles in short bursts, drifting to its range
		if distance < shy then
			go(b, -dx, -dz, b.data.run, s, dt, toward)
		elseif distance > b.data.hold + 6 then
			go(b, dx, dz, b.data.run, s, dt)
		else
			local way = if (b.id + now // 1.1) % 2 == 0 then 1 else -1
			local far = math.max(distance, 0.01)
			local out = math.clamp((distance - b.data.hold * 0.75) / 6, -0.8, 0.8)
			local burst = (now + b.id * 0.37) % 1.1 < 0.5
			local speed = if burst then b.data.run * 0.8 else b.data.walk
			go(b, (-dz * way + dx * out) / far, (dx * way + dz * out) / far, speed, s, dt, toward)
		end
		return
	end
	local want = spacing(b, now)
	if distance > want + 1 then
		go(b, dx, dz, if distance > want + 4 then b.data.run else b.data.walk * 1.2, s, dt)
	elseif want == b.data.hold and distance < want - 3 then
		go(b, -dx, -dz, b.data.walk, s, dt, toward)
	else
		-- never planted: it waits in a circle, half of them each way, so they come from more than one side
		local turns = if duel then now // duel.circle else 0
		local way = if (b.id + turns) % 2 == 0 then 1 else -1
		local speed = b.data.walk * (if duel then 1 else 0.9)
		if PACK[b.kind] then
			-- each of a pack has its own side of the target and makes for it the short way round, with a quick hop now
			-- and then
			local slot = b.id * 2.399963
			local off = (slot - math.atan2(-dz, -dx) + math.pi) % (2 * math.pi) - math.pi
			way = if math.abs(off) > 0.35
				then (if off > 0 then -1 else 1)
				else (if (now // 1.2 + b.id) % 2 == 0 then 1 else -1)
			if (now + b.id * 0.7) % 3.2 < 0.3 then
				speed = b.data.walk * 2.6
			end
		end
		go(b, -dz * way, dx * way, speed, s, dt, toward)
	end
end

-- a row moves the body in steps of its own directions, from the first tick on
local function carry(b: Brain, s: Sense, attack: any, t: number)
	local moves = attack.moves
	local target = s.target
	for _, step in moves do
		local when = step.aim or step.from
		if target and b.last < when and t >= when then
			local dx, dz = target.x - b.x, target.z - b.z
			if step.blink then
				local x, z, fx, fz = BossFight.blink(b.x, b.z, target.x, target.z, step.blink)
				b.x, b.z, b.yaw = x, z, Enemy.facing(fx, fz)
				b.version += 1
			elseif step.turn then
				b.yaw = turned(b.yaw, Enemy.facing(dx, dz), math.rad(step.turn))
				b.version += 1
			end
		end
	end
	local a0, r0 = BossFight.offset(moves, b.last, b.reach)
	local a1, r1 = BossFight.offset(moves, t, b.reach)
	local fx, fz = Enemy.look(b.yaw)
	b.x += fx * (a1 - a0) - fz * (r1 - r0)
	b.z += fz * (a1 - a0) + fx * (r1 - r0)
	-- where it would have begun looking this way, which is what the clients count from
	b.fromX, b.fromZ = b.x - (fx * a1 - fz * r1), b.z - (fz * a1 + fx * r1)
end

-- the body goes on to where it is t seconds into its attack
local function advance(b: Brain, s: Sense, attack: Mobs.Attack, t: number)
	local target = s.target
	local steps = attack.travel and attack.travel.steps
	if b.locked and steps and target then
		-- between the blows of a string he looks again, but turns only so far
		for _, step in steps do
			if step.from > attack.track and t >= step.from and b.last < step.from and step.from > steps[1].from then
				local toward = Enemy.facing(target.x - b.x, target.z - b.z)
				b.yaw = turned(b.yaw, toward, Enemy.REAIM)
				local fx, fz = Enemy.look(b.yaw)
				local distance = math.sqrt((target.x - b.x) ^ 2 + (target.z - b.z) ^ 2)
				local done = Enemy.travelled(attack, t)
				local left = (attack.travel :: any).distance * step.share
				local far = math.clamp(distance - Enemy.gap(b.data), 0, left)
				-- what is still to come is a share of the whole way, which is measured from where it would have begun
				b.reach = s.room(fx, fz, Enemy.roomInside(b, fx, fz, far)) / step.share
				b.fromX, b.fromZ = b.x - fx * b.reach * done, b.z - fz * b.reach * done
				b.version += 1
			end
		end
	end
	if (attack :: any).moves then
		carry(b, s, attack, t)
	elseif b.locked and attack.travel then
		local fx, fz = Enemy.look(b.yaw)
		local far = b.reach * Enemy.travelled(attack, t)
		b.x, b.z = b.fromX + fx * far, b.fromZ + fz * far
	end
	b.last = t
end

local function fight(b: Brain, s: Sense, now: number, dt: number, out: { Event })
	local attack = b.data.attacks[b.attack :: string]
	local t, before = now - b.start, b.last
	local target = s.target
	if t < attack.track then
		if target then
			b.yaw = turned(b.yaw, Enemy.facing(target.x - b.x, target.z - b.z), (b.data.turn or TURN) * 0.6 * dt)
		end
	elseif not b.locked then
		b.locked = true
		b.fromX, b.fromZ = b.x, b.z
		local moves = (attack :: any).moves
		if moves then
			-- with the place, not when it sets off: the mark lies there from now on
			local ahead, right = Enemy.moved(attack, b.last, 1)
			local fx, fz = Enemy.look(b.yaw)
			b.fromX, b.fromZ = b.x - (fx * ahead - fz * right), b.z - (fz * ahead + fx * right)
			if target then
				local distance = math.sqrt((target.x - b.x) ^ 2 + (target.z - b.z) ^ 2)
				local gap = if attack.style == "charge" then -Enemy.PAST else Enemy.gap(b.data)
				b.reach = math.max(BossFight.scale(moves, distance, gap), 0.01)
			end
		end
		local travel = if moves then nil else attack.travel
		if travel then
			local far = travel.distance
			if target then
				local distance = math.sqrt((target.x - b.x) ^ 2 + (target.z - b.z) ^ 2)
				if attack.style == "charge" then
					-- never ends on top of the one it was aimed at, it runs on behind him
					far = math.min(distance + Enemy.PAST, far)
				else
					local shape = attack.shape
					local gap = if shape.kind == "circle"
						then shape.ahead + 1
						elseif shape.kind == "cone" then shape.radius * 0.5
						else 0
					far = math.clamp(distance - math.max(gap, Enemy.gap(b.data)), 0, far)
				end
			end
			local fx, fz = Enemy.look(b.yaw)
			b.reach = s.room(fx, fz, Enemy.roomInside(b, fx, fz, far))
		end
		b.version += 1
	end
	-- the moment of a blow falls between two steps, and the body may turn or run on right after it
	local spots = {}
	for i = b.fired + 1, #attack.hits do
		if attack.hits[i] > t then
			break
		end
		advance(b, s, attack, math.max(attack.hits[i], b.last))
		spots[i] = { x = b.x, z = b.z, yaw = b.yaw }
	end
	advance(b, s, attack, t)
	local phase = Enemy.phase(attack, t)
	if phase ~= b.state then
		b.state = phase
	end
	if attack.sweep then
		for i, run in Enemy.blows(attack) do
			if t >= run.at and before <= run.til then
				table.insert(out, { type = "sweep", index = i } :: Event)
			end
		end
	end
	local zones = attack.zones
	while zones and attack.hits[b.planted + 1] and t >= attack.hits[b.planted + 1] - zones.warn do
		b.planted += 1
		table.insert(out, { type = "plant", index = b.planted } :: Event)
	end
	while attack.hits[b.fired + 1] and t >= attack.hits[b.fired + 1] do
		b.fired += 1
		local kind = if attack.shot then "shoot" elseif zones then "burst" else "hit"
		local spot = spots[b.fired]
		table.insert(
			out,
			{ type = kind, index = b.fired, dx = spot.x - b.x, dz = spot.z - b.z, yaw = spot.yaw } :: Event
		)
		local strikes = (attack :: any).strikes
		if if strikes then strikes[b.fired].ring else b.fired == 1 and attack.wave then
			table.insert(
				out,
				{ type = "wave", index = b.fired, dx = spot.x - b.x, dz = spot.z - b.z, yaw = spot.yaw } :: Event
			)
		end
		if b.fired == 1 and attack.call then
			table.insert(out, { type = "call", index = 1 } :: Event)
		end
	end
	if t >= attack.duration then
		become(b, "chase", now)
		local row = (b.data :: any).fight
		if row and b.memory and row.walk > 0 then
			b.rest = now + BossFight.breathe(row, b.memory, b.phase or 1, now, s.roll)
		else
			b.rest = now + b.breath[1] + b.breath[2] * s.roll()
			if row and b.memory then
				b.rest += BossFight.pause(row, b.memory, b.phase or 1, now, s.roll)
			end
		end
	end
end

-- the push of a blow
function Enemy.slid(b: Brain, dt: number)
	local slide = b.slide
	if slide then
		local step = math.min(dt, slide.left)
		b.x += slide.x * step
		b.z += slide.z * step
		b.fromX += slide.x * step
		b.fromZ += slide.z * step
		slide.left -= step
		if slide.left <= 0 then
			b.slide = nil
		end
	end
end

function Enemy.step(b: Brain, s: Sense, now: number, dt: number): { Event }
	local out: { Event } = {}
	if b.state == "dead" then
		return out
	end
	Enemy.slid(b, dt)
	local state = b.state
	if (ATTACKING :: any)[state] then
		fight(b, s, now, dt, out)
	elseif (CONTROLLED :: any)[state] then
		b.speed = 0
		if now >= b.till then
			if state == "launched" then
				become(b, "downed", b.till, Enemy.TIMES.downed)
			elseif state == "downed" then
				become(b, "rise", b.till, Enemy.TIMES.rise)
			elseif state == "pinned" then
				Enemy.release(b, b.holder, now)
			else
				become(b, "chase", now)
				b.rest = now + 0.25
			end
		end
	elseif state == "roar" then
		b.speed = 0
		if now >= b.till then
			become(b, "chase", now)
			b.rest = now + 0.3
		end
	elseif state == "wary" or state == "guard" or state == "parry" then
		b.speed = 0
		local target = s.target
		if target then
			go(b, 0, 0, 0, s, dt, Enemy.facing(target.x - b.x, target.z - b.z))
		end
		if now >= b.till then
			become(b, "chase", now)
			-- after a parry the answer comes at once, but not into the air
			local near = target ~= nil
				and (target.x - b.x) ^ 2 + (target.z - b.z) ^ 2 < (b.data.duel :: any).guard.near ^ 2
			if state == "parry" and near then
				b.rest, b.denied = now, now
			else
				b.next = nil
				b.rest = now + (if state == "guard" then 0.15 else b.breath[1] + b.breath[2] * s.roll())
			end
		end
	elseif state == "leash" then
		b.speed = 0
		local corner = s.corner
		if away(b) < 4 or now - b.start > 14 then
			if away(b) >= 4 then
				-- it cannot find the way back
				b.x, b.z = b.homeX, b.homeZ
			end
			b.hurt, b.poise, b.next, b.falls = false, 0, nil, 0
			become(b, "idle", now)
			table.insert(out, { type = "heal", index = 1 } :: Event)
		elseif corner then
			go(b, corner.x - b.x, corner.z - b.z, b.data.run, s, dt)
		else
			go(b, b.homeX - b.x, b.homeZ - b.z, b.data.run, s, dt)
		end
	elseif state == "idle" then
		b.speed = 0
		if s.target then
			local duel = b.data.duel
			if duel and not b.hurt then
				become(b, "wary", now, duel.alert)
			else
				become(b, "chase", now)
			end
			return out
		end
		if b.data.boss then
			return out
		end
		-- strolls round its home
		local x = b.homeX + math.sin(now * 0.3 + b.id * 1.7) * 5 - b.x
		local z = b.homeZ + math.cos(now * 0.23 + b.id * 2.3) * 5 - b.z
		if x * x + z * z > 1.5 then
			go(b, x, z, b.data.walk * 0.6, s, dt)
		end
	else
		hunt(b, s, now, dt)
	end
	Enemy.keepIn(b)
	return out
end

return Enemy
