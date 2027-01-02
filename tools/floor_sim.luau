--!strict
-- a player who lives through Floor 1 in the rules and data of the game, from the first word with Pip to the Golem's end.
-- Blows, mana, drops, quests, counters and the smith are the real thing; walking, aiming and dodging are chances.
-- He rolls while he has the stamina, else now and then has his guard up. He strikes one enemy at a time, never staggers a
-- boss and uses no finishers, so real players do a little better. lune run tools/floor_report.luau writes it down, tests/floor.spec.luau holds the floor to it
local Bosses = require("../src/shared/Data/Bosses")
local Bounties = require("../src/shared/Data/Bounties")
local Items = require("../src/shared/Data/Items")
local Map = require("../src/shared/Data/MapLayout")
local Mobs = require("../src/shared/Data/Mobs")
local Moves = require("../src/shared/Data/Moves")
local Quests = require("../src/shared/Data/Quests")
local Races = require("../src/shared/Data/Races")
local Recipes = require("../src/shared/Data/Recipes")
local Shops = require("../src/shared/Data/Shops")
local Skills = require("../src/shared/Data/Skills")
local Spawns = require("../src/shared/Data/Spawns")
local Enemy = require("../src/shared/Rules/Enemy")
local Bounty = require("../src/shared/Rules/Bounty")
local Camp = require("../src/shared/Rules/Camp")
local Combat = require("../src/shared/Rules/Combat")
local Crafting = require("../src/shared/Rules/Crafting")
local Dodge = require("../src/shared/Rules/Dodge")
local Ferry = require("../src/shared/Rules/Ferry")
local Guard = require("../src/shared/Rules/Guard")
local Loadout = require("../src/shared/Rules/Loadout")
local Meal = require("../src/shared/Rules/Meal")
local Mercy = require("../src/shared/Rules/Mercy")
local Orbs = require("../src/shared/Rules/Orbs")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Race = require("../src/shared/Rules/Race")
local Rank = require("../src/shared/Rules/Rank")
local Reward = require("../src/shared/Rules/Reward")
local Shop = require("../src/shared/Rules/Shop")
local SkillTree = require("../src/shared/Rules/SkillTree")
local Stamina = require("../src/shared/Rules/Stamina")
local Stats = require("../src/shared/Rules/Stats")
local Status = require("../src/shared/Rules/Status")
local Turns = require("../src/shared/Rules/Turns")
local Weapon = require("../src/shared/Rules/Weapon")

local Sim = {}

export type Style = {
	-- the share of blows that land, and of enemy blows he tries to roll away from
	hit: number,
	dodge: number,
	-- of the blows he does not roll from, the share he has his guard up for, and of those the share that are perfect
	guard: number,
	perfect: number,
	-- the share of late blows he waits for, the others he rolls from too soon
	waits: number,
	-- how many enemies he has on him at once
	pull: number,
	-- goes on to the next fight with this much health, and eats below that much
	rest: number,
	eat: number,
	-- mint salves he likes to carry
	salves: number,
	-- spends points, rises in rank, wears armour and takes better weapons than the quests ask for
	tends: boolean,
	-- hunts for bounties too, instead of only handing in what got done on the way
	bounties: boolean,
}
Sim.STYLES = {
	careful = {
		hit = 0.65,
		dodge = 0.85,
		guard = 0.6,
		perfect = 0.35,
		waits = 0.5,
		pull = 1,
		rest = 0.85,
		eat = 0.5,
		salves = 4,
		tends = true,
		bounties = true,
	},
	average = {
		hit = 0.5,
		dodge = 0.6,
		guard = 0.35,
		perfect = 0.2,
		waits = 0.35,
		pull = 1,
		rest = 0.7,
		eat = 0.4,
		salves = 2,
		tends = true,
		bounties = false,
	},
	poor = {
		hit = 0.35,
		dodge = 0.35,
		guard = 0.2,
		perfect = 0.05,
		waits = 0.2,
		pull = 2,
		rest = 0.5,
		eat = 0.25,
		salves = 0,
		tends = true,
		bounties = false,
	},
} :: { [string]: Style }

export type Row = {
	id: string,
	-- level and health of the weapon when the quest was taken
	level: number,
	power: string,
	seconds: number,
	-- of those, walking and sailing, and waiting for health to come back
	travel: number,
	waiting: number,
	kills: number,
	lost: number,
}
export type Result = {
	race: string,
	style: string,
	rows: { Row },
	level: number,
	xp: number,
	-- on handing in the last quest, and after the last visits to the keepers
	final: number,
	coins: number,
	bag: { [string]: number },
	rank: number,
	deaths: number,
	seconds: number,
	-- level on first setting foot in each field
	arrival: { [string]: number },
	-- coins in the bag on reaching each level
	purse: { [number]: number },
	-- keepsakes in the order he bought them, with the level, and what he drank
	bought: { { item: string, level: number, price: number } },
	boons: number,
	-- levels with a skill point that nothing could be bought for
	idle: { [number]: boolean },
	-- where he could not go on
	stuck: string?,
	profile: Progression.Profile,
}
-- something he meets, gets or can do for the first time
export type News = { at: number, kind: string, id: string, level: number }

local RUN = 30 -- studs a second on the road, between walking and sprinting
local WINDING = 1.3
local SAIL, TALK, RESPAWN, WORK = 22, 10, 6, 3
local GUARD = 0.4 -- as in MobService
local PARRY = 1.5
local REGEN = 0.01 -- the engine's own health script
local STEP = 0.05
local MOST_LOST = 25
local WOLF_PACK = 2
-- coins he keeps back for the smith and the next salve, for every level, until the story is done
local KEEP = 15
-- what he drinks before a boss: more arm, or a calmer hand for somebody who falls a lot
local CUPS = { "stirrup_cup", "mirror_tea" }

local function random(seed: number): () -> number
	local state = seed * 48271 % 2147483647
	return function()
		state = state * 48271 % 2147483647
		return state / 2147483647
	end
end

export type Hero = {
	p: Progression.Profile,
	style: Style,
	roll: () -> number,
	time: number,
	hp: number,
	mana: number,
	eaten: number?,
	x: number,
	z: number,
	row: Row,
	-- spends coins on keepsakes and drinks too
	fancy: boolean,
	out: Result,
	deaths: number,
	-- goes to the smith and the counters without waiting for the quests that lead there
	free: boolean?,
	-- told whenever time has passed or something may have changed, see tools/first_hour
	watch: ((Hero) -> ())?,
	-- told of enemies and places as he comes to them
	meet: ((Hero, string, string) -> ())?,
}

local function look(h: Hero)
	if h.watch then
		h.watch(h)
	end
end

local function meet(h: Hero, kind: string, id: string)
	if h.meet then
		h.meet(h, kind, id)
	end
end

local function tally(h: Hero)
	h.out.purse[h.p.level] = h.out.purse[h.p.level] or h.p.coins
	look(h)
end

local function life(h: Hero): number
	return math.round(Stats.of(h.p).maxHealth * (1 + SkillTree.bonus(h.p.skills, "maxHealth")))
end

local function pool(h: Hero): number
	local more = SkillTree.bonus(h.p.skills, "maxMana")
	return math.round((95 + 5 * h.p.level + Stats.of(h.p).mana) * (1 + more))
end

local function pass(h: Hero, seconds: number)
	h.time += seconds
	h.row.seconds += seconds
	h.hp = math.min(life(h), h.hp + life(h) * REGEN * seconds)
	h.mana = Combat.regen(h.mana, seconds, pool(h), SkillTree.bonus(h.p.skills, "manaRegen"))
	look(h)
end

local function go(h: Hero, x: number, z: number)
	local from, to = Ferry.nearest(h.x, h.z), Ferry.nearest(x, z)
	local far, sail = 0, 0
	if from == to then
		far = math.sqrt((h.x - x) ^ 2 + (h.z - z) ^ 2)
	else
		far = math.sqrt((h.x - from.x) ^ 2 + (h.z - from.z) ^ 2) + math.sqrt((to.x - x) ^ 2 + (to.z - z) ^ 2)
		sail = SAIL
	end
	local seconds = far * WINDING / RUN + sail
	h.row.travel += seconds
	pass(h, seconds)
	h.x, h.z = x, z
end

local function visit(h: Hero, npc: string)
	local at = Map.npcs[npc]
	if h.x ~= at[1] or h.z ~= at[2] then
		go(h, at[1], at[2])
		pass(h, TALK)
	end
	meet(h, "person", npc)
end

---------------------------------------------------------------- one fight

type Foe = {
	hp: number,
	busy: number,
	ready: { [string]: number },
	-- blows under way: when, how hard
	blows: { { at: number, damage: number, thrown: boolean?, late: boolean? } },
	phase: number,
	next: string?,
	-- perfect guards in a row against a boss
	parries: number?,
}

-- true when he won. What fell is paid like the server pays it
local function fight(h: Hero, kind: string, count: number): boolean
	local p, roll, style, mob, boss = h.p, h.roll, h.style, Mobs[kind], Bosses[kind]
	local kit = Loadout.kit(p.race, p.weapon.id)
	assert(kit, `{p.race} fights with {p.weapon.id}`)
	local skills = p.skills
	local attack = (Items[p.weapon.id].attack or 0) + p.weapon.upgrade * Stats.PER_UPGRADE
	local bonus = function(stat: any, id: string?): number
		return SkillTree.bonus(skills, stat, id)
	end
	-- a slime hardly gets in the way, see Balance.TARGETS
	local hit = if kind == "slime" then math.min(0.95, style.hit * 1.6) else style.hit
	local used: { [string]: number } = {}
	local on: { [string]: { amount: number, til: number } } = {}
	local function active(stat: string, now: number): number
		local e = on[stat]
		return if e and e.til > now then e.amount else 0
	end
	local function apply(stat: string, amount: number, now: number, time: number)
		if amount >= active(stat, now) then
			on[stat] = { amount = amount, til = now + time }
		end
	end
	local shield, guardTil, swing = 0, 0, 1
	local ledger = Stamina.new()
	local thrift = Stamina.effort(bonus("stamina"))
	local weapon = Guard.of(Items[p.weapon.id].weaponType)
	local book: Turns.Book = {}
	local foes: { Foe } = {}
	for i = 1, count do
		foes[i] = { hp = mob.health, busy = 0.5 + i * 0.4, ready = {}, blows = {}, phase = 1 }
	end
	type Blow = { at: number, id: string, index: number, burn: number? }
	local flying: { Blow } = {}
	if boss then
		for _, cup in CUPS do
			if not p.boon and Meal.eat(p, cup, h.time, nil, 1, 1) then
				h.out.boons += 1
			end
		end
	end
	local now = if boss then boss.wake else 1
	pass(h, now)
	meet(h, "enemy", kind)

	while #foes > 0 do
		now += STEP
		h.time += STEP
		h.row.seconds += STEP
		local maxHealth, maxMana = life(h), pool(h)
		h.mana = Combat.regen(h.mana, STEP, maxMana, bonus("manaRegen"))
		h.hp = math.min(maxHealth, h.hp + maxHealth * (REGEN + bonus("healthRegen")) * STEP)

		if h.hp < maxHealth * style.eat then
			for _, id in { "pier_stew", "mint_salve" } do
				local meal = Meal.eat(p, id, h.time, h.eaten, h.hp / maxHealth, 1)
				if meal then
					h.eaten = h.time
					h.hp = math.min(maxHealth, h.hp + maxHealth * meal.health)
				end
			end
		end

		-- the strongest thing that is ready, else the next swing of the combo
		local cast: string? = nil
		for _, slot in { "X", "C", "R", "E", "Q" } do
			local id = Loadout.moveOn(p.race, p.weapon.id, skills, slot, p.level)
			local cost = id and (Moves[id].mana or 0) * (1 + bonus("manaCost", id))
			local effort = id and (Moves[id].stamina or 0) * thrift
			if
				id
				and h.mana >= cost
				and Stamina.can(ledger, effort :: number, now)
				and Combat.begin(used, id, now, bonus("cooldown", id), 0, active("haste", now))
			then
				h.mana -= cost
				Stamina.spend(ledger, effort :: number, now)
				cast = id
				break
			end
		end
		if not cast then
			local id = kit.combo[swing]
			if Combat.begin(used, id, now, 0, 0, active("haste", now)) then
				cast = id
				swing = swing % #kit.combo + 1
			end
		end
		if cast then
			local pace = Combat.pace(cast, active("haste", now))
			local ranked = false
			for index, at in Combat.hitTimes(cast) do
				local times = if Combat.isLinger(cast, index) then (Moves[cast].linger :: any).summons or 1 else 1
				for _ = 1, times do
					if roll() < hit then
						table.insert(flying, { at = now + at / pace, id = cast, index = index })
						if not ranked and Combat.isSkill(cast) then
							ranked = true
							Rank.use(p, cast)
						end
					end
				end
			end
			local move, effect = Moves[cast], 1 + bonus("effect", cast)
			h.hp = math.min(maxHealth, h.hp + maxHealth * (move.heal or 0) * effect)
			if move.shield then
				shield = math.max(shield, maxHealth * move.shield * effect)
			end
			for _, buff in move.buffs or {} do
				apply(buff.stat, buff.amount, now, buff.time * effect)
			end
			if move.guard then
				guardTil = now + move.guard * effect
			end
			local linger = move.linger
			if linger then
				h.hp =
					math.min(maxHealth, h.hp + maxHealth * (linger.heal or 0) * Combat.lingerTicks(cast) * effect * 0.7)
				for _, buff in linger.buffs or {} do
					apply(buff.stat, buff.amount, now, linger.time)
				end
			end
		end

		for i = #flying, 1, -1 do
			local blow = flying[i]
			local foe = foes[1]
			if blow.at > now or not foe then
				continue
			end
			table.remove(flying, i)
			if blow.burn then
				foe.hp -= blow.burn
				continue
			end
			local move, isSkill = Moves[blow.id], Combat.isSkill(blow.id)
			local has = {}
			for _, stat in { "damage", "skillDamage", "comboDamage", "finisher", "execute" } do
				has[stat] = bonus(stat, blow.id)
			end
			has.damage += active("damage", now)
			local more = Combat.hitBonus(has, isSkill, blow.id == kit.combo[#kit.combo], foe.hp / mob.health)
			local crit = Combat.critical(bonus("critChance"), bonus("critDamage"), roll())
			local power = Stats.of(p, kind).power
			local damage =
				math.floor(Combat.damage(blow.id, power, attack, more, crit, blow.index) * (1 + active("expose", now)))
			foe.hp -= damage
			h.hp = math.min(maxHealth, h.hp + damage * (bonus("lifesteal") + (move.drain or 0)))
			for second, tick in
				Combat.burn(blow.id, power, attack, bonus("burnDamage", blow.id), bonus("burnDuration", blow.id))
			do
				if blow.index == 1 then
					table.insert(flying, { at = now + second, id = blow.id, index = 0, burn = tick })
				end
			end
			local lingers = Combat.isLinger(blow.id, blow.index)
			for _, curse in (if lingers then (move.linger :: any).curses else move.curses) or {} do
				apply(curse.stat, curse.amount, now, curse.time)
			end
			if move.stun and not lingers and mob.tough.stun < 1 then
				foe.busy = math.max(foe.busy, now + move.stun * (1 - mob.tough.stun))
				foe.blows = {}
			end
		end

		if foes[1] and foes[1].hp <= 0 then
			Turns.done(book, foes[1])
			table.remove(foes, 1)
			Reward.kill(p, kind, roll)
			tally(h)
			SkillTree.fell(skills, kind)
			h.row.kills += 1
			local drop = Orbs.new(kind, now) :: Orbs.Drop
			while Orbs.take(drop, "health", now, 0) do
				h.hp = math.min(maxHealth, h.hp + maxHealth * Orbs.health * (1 + bonus("orbHeal")))
			end
			while Orbs.take(drop, "mana", now, 0) do
				h.mana = math.min(maxMana, h.mana + maxMana * Orbs.mana)
			end
		end

		for _, foe in foes do
			for i = #foe.blows, 1, -1 do
				-- a perfect block above has thrown away what was still coming
				local blow = foe.blows[i]
				if not blow then
					continue
				end
				if blow.at <= now then
					table.remove(foe.blows, i)
					local through = 1
					local early = blow.late and roll() >= style.waits
					if roll() < style.dodge and Stamina.can(ledger, Dodge.COST * thrift, now) then
						Stamina.spend(ledger, Dodge.COST * thrift, now)
						through = if early then 1 else 0
					elseif weapon and roll() < style.guard then
						through = weapon.through
						if not early and roll() < style.perfect then
							through = 0
							-- thrown back: the enemy goes to its knee. A boss goes down to three in a row (Enemy.parried)
							if boss then
								foe.parries = (foe.parries or 0) + 1
								if foe.parries >= Enemy.PARRIES then
									foe.parries = 0
									foe.busy = math.max(foe.busy, now + mob.tough.kneel)
									table.clear(foe.blows)
								end
							elseif not blow.thrown then
								foe.busy = math.max(foe.busy, now + PARRY)
								table.clear(foe.blows)
							end
						end
					end
					if through > 0 then
						if boss and not (weapon and through == weapon.through) then
							foe.parries = 0
						end
						local guard = bonus("damageTaken")
							+ Stats.of(p, kind).guard
							- (if guardTil > now then GUARD else 0)
						local hurt = through
							* Status.incoming(blow.damage, active("armor", now), active("weaken", now), guard)
						shield, hurt = Status.absorb(shield, hurt)
						h.hp -= hurt
					end
				end
			end
			if foe.busy > now then
				continue
			end
			local breath, allowed = { 0.2, 0.5 }, nil :: { string }?
			if boss then
				local phase = boss.phases[foe.phase]
				local following = boss.phases[foe.phase + 1]
				if following and foe.hp / mob.health <= following.from then
					foe.phase += 1
					h.hp = math.min(maxHealth, h.hp + maxHealth * (boss.wind or 0))
					phase = following
					foe.busy = now + boss.roar
					foe.next = following.opens
					continue
				end
				breath, allowed = phase.breath, phase.attacks
			end
			-- mostly toe to toe, now and then he has stepped back
			local distance = if roll() < 0.7 then 4 else 4 + 20 * roll()
			local fits: { string }, total = {}, 0
			for id, a in mob.attacks do
				if
					(foe.ready[id] or 0) <= now
					and distance >= a.from
					and distance <= a.to
					and (not allowed or table.find(allowed, id))
				then
					table.insert(fits, id)
					total += a.weight
				end
			end
			table.sort(fits)
			local pick, at = foe.next or fits[#fits], roll() * total
			if not foe.next then
				for _, id in fits do
					at -= mob.attacks[id].weight
					if at <= 0 then
						pick = id
						break
					end
				end
			end
			foe.next = nil
			if not pick then
				foe.busy = now + 0.3
				continue
			end
			local a = mob.attacks[pick]
			local hits = if #a.hits > 0 then a.hits else { if a.sweep then a.sweep.from + 0.3 else a.release }
			local class = Turns.class(a)
			if not Turns.ask(book, "him", foe, class, now + hits[1], now, now + hits[#hits]) then
				foe.busy = now + 0.35 + 0.25 * roll()
				continue
			end
			for _, when in hits do
				table.insert(
					foe.blows,
					{ at = now + when, damage = mob.damage * a.damage, thrown = a.shot ~= nil, late = a.late }
				)
			end
			foe.ready[pick] = now + a.duration + a.cooldown
			foe.busy = now + a.duration + breath[1] + breath[2] * roll()
		end

		if h.hp <= 0 then
			h.deaths += 1
			h.row.lost += 1
			Mercy.fell(p, h.x, h.z)
			local camp = Camp.nearest(h.x, h.z)
			h.x, h.z = camp.x, camp.z
			pass(h, RESPAWN)
			h.hp, h.mana = life(h), pool(h)
			return false
		elseif now > 1200 then
			h.out.stuck = h.out.stuck or `{kind} outlasts him`
			return false
		end
	end
	return true
end

---------------------------------------------------------------- everything between the fights

local function tend(h: Hero)
	local p = h.p
	if not h.style.tends then
		return
	end
	while SkillTree.canRankUp(p.skills, p.race) do
		SkillTree.rankUp(p.skills, p.race)
	end
	while true do
		local best: string? = nil
		for id, skill in Skills do
			if skill.race == p.race and SkillTree.canUnlock(p.skills, p.race, p.level, id) then
				local other = best and Skills[best]
				if
					not other
					or (skill.moveId ~= nil and other.moveId == nil)
					or ((skill.moveId ~= nil) == (other.moveId ~= nil) and id < best :: string)
				then
					best = id
				end
			end
		end
		if not best then
			break
		end
		SkillTree.unlock(p.skills, p.race, p.level, best)
	end
	if SkillTree.pointsLeft(p.skills, p.level) > 0 then
		h.out.idle[p.level] = true
	end
	while Stats.pointsLeft(p) > 0 do
		-- two into strength, two into vitality, one into spirit
		local n = Stats.pointsLeft(p) % 5
		Stats.spend(p, if n < 2 then "strength" elseif n < 4 then "vitality" else "spirit", 1)
	end
	look(h)
end

-- the best thing he owns goes into his hand and onto his back
local function dress(h: Hero)
	local p = h.p
	local own = Items[p.weapon.id].weaponType
	for id, upgrade in table.clone(p.weapons) do
		local item, held = Items[id], Items[p.weapon.id]
		local better = (item.attack or 0) + 2 * upgrade > (held.attack or 0) + 2 * p.weapon.upgrade
		if item.weaponType == own and better then
			Weapon.equip(p, id)
		end
	end
	if h.style.tends then
		for id in p.inventory do
			local item, worn = Items[id], Items[p.armour]
			if item.kind == "armour" and (not worn or (item.health or 0) > (worn.health or 0)) then
				Stats.wear(p, id)
			end
		end
	end
	look(h)
end

local function mine(h: Hero, id: string): boolean
	local made = Recipes[id].makes
	local item = made and Items[made]
	if item and item.kind == "weapon" then
		return item.weaponType == Items[Races[h.p.race].training].weaponType
	end
	return true
end

-- what is missing for a recipe and can be bought at a counter, item to count, with its price. nil when it cannot
local function shopping(p: Progression.Profile, id: string, shop: string): ({ [string]: number }?, number)
	local list, coins = {}, Recipes[id].coins
	for item, n in Recipes[id].cost do
		local missing = n - (p.inventory[item] or 0)
		if missing > 0 then
			local price = Shop.price(shop, item)
			if not price then
				return nil, 0
			end
			list[item] = missing
			coins += missing * price
		end
	end
	return if p.coins >= coins then list else nil, coins
end

local function counter(npc: string): (string, string)
	if Map.npcs[npc][1] < -3000 then
		return "nimwe", "elf_weaver"
	end
	return "mira", "cook"
end

local function here(h: Hero, npc: string): boolean
	local at = Map.npcs[npc]
	return Ferry.nearest(at[1], at[2]).island == Ferry.nearest(h.x, h.z).island
end

-- worth the way: a better weapon or armour that can be made and used now, and the next step for the blade
local function worth(h: Hero, id: string): boolean
	local recipe, p = Recipes[id], h.p
	if not mine(h, id) or not shopping(p, id, (counter(recipe.npc))) then
		return false
	end
	if recipe.makes then
		if Crafting.owned(p, recipe.makes) then
			return false
		end
	else
		-- nobody sails for two points of attack
		if p.weapon.upgrade ~= recipe.upgradeFrom or not here(h, recipe.npc) then
			return false
		end
	end
	local item = recipe.makes and Items[recipe.makes]
	if not item then
		-- nobody feeds the last materials to a blade that is about to be put away
		local tier = Items[p.weapon.id].tier
		return not (
			(tier == "wood" and (p.quests.done.shadow_at_gate or h.free))
			or (tier == "iron" and recipe.cost.oni_horn ~= nil)
		)
	end
	if (item.level or 1) > p.level then
		return false
	end
	if item.kind == "weapon" then
		return (item.attack or 0) > (Items[p.weapon.id].attack or 0)
	end
	local worn = Items[p.armour]
	return item.kind == "armour" and (item.health or 0) > (worn and worn.health or 0)
end

-- he saves for the cheapest keepsake he does not have, and buys it when he passes its keeper
local function wish(h: Hero)
	local p, isle = h.p, Ferry.nearest(h.x, h.z).island
	while true do
		local best: { shop: string, item: string, price: number }? = nil
		for id, shop in Shops do
			local at = Map.npcs[shop.npc]
			if Ferry.nearest(at[1], at[2]).island ~= isle then
				continue
			end
			for _, ware in shop.wares do
				if
					Crafting.single(ware.item)
					and Items[ware.item].kind ~= "armour"
					and not Crafting.owned(p, ware.item)
					and not Shop.sealed(p, ware.item)
					and (not best or ware.price < best.price or (ware.price == best.price and ware.item < best.item))
				then
					best = { shop = id, item = ware.item, price = ware.price }
				end
			end
		end
		if not best or p.coins < best.price + (if p.quests.done.the_thorn_golem then 0 else KEEP * p.level) then
			return
		end
		visit(h, Shops[best.shop].npc)
		assert(not Shop.buy(p, best.shop, best.item, 1, 5), best.item)
		table.insert(h.out.bought, { item = best.item, level = p.level, price = best.price })
	end
end

-- whether a walk to the smith or Nimwe is worth it now
local function wants(h: Hero): boolean
	for id in Recipes do
		if worth(h, id) then
			return true
		end
	end
	return false
end

-- the most of each material that one recipe wants. Somebody free of the story sells what goes beyond it
local MOST: { [string]: number } = {}
for _, recipe in Recipes do
	for item, n in recipe.cost do
		MOST[item] = math.max(MOST[item] or 0, n)
	end
end

local function sell(h: Hero)
	local shop, keeper = "mira", "cook"
	if h.x < -3000 then
		shop, keeper = "nimwe", "elf_weaver"
	end
	local spare, worthIt = {}, 0
	for id, n in h.p.inventory do
		if Items[id].kind == "material" and MOST[id] and n > MOST[id] then
			spare[id] = n - MOST[id]
			worthIt += spare[id] * (Items[id].value or 0)
		end
	end
	if worthIt == 0 then
		return
	end
	visit(h, keeper)
	for id, n in spare do
		for left = n, 1, -Shop.MOST do
			assert(not Shop.sell(h.p, shop, id, math.min(left, Shop.MOST), 5), id)
		end
	end
end

local function errands(h: Hero)
	local p = h.p
	if h.free then
		sell(h)
	end
	if h.style.tends and (p.quests.done.shadow_at_gate or h.free) then
		while true do
			-- what can be had here comes before what is a crossing away, then the best thing
			local best: string? = nil
			for id, one in Recipes do
				if not worth(h, id) then
					continue
				end
				local other = best and Recipes[best]
				local near, far = here(h, one.npc), other and here(h, other.npc)
				if
					not other
					or (near and not far)
					or (near == far and (one.order > other.order or (one.order == other.order and id < best :: string)))
				then
					best = id
				end
			end
			if not best then
				break
			end
			local id = best :: string
			local maker = Recipes[id].npc
			local shop, keeper = counter(maker)
			local list = shopping(p, id, shop) :: { [string]: number }
			if next(list) then
				visit(h, keeper)
			end
			for item, n in list do
				assert(not Shop.buy(p, shop, item, n, 5), `{shop} refuses {n} {item}`)
			end
			visit(h, maker)
			assert(Crafting.craft(p, id))
			dress(h)
		end
	end
	if h.style.tends and (p.quests.done.iron_over_wood or h.free) then
		local shop = if h.x < -3000 then "nimwe" else "mira"
		local npc = if shop == "mira" then "cook" else "elf_weaver"
		if shop == "mira" and p.armour == "" and p.coins >= Shop.price("mira", "street_wanderer") :: number then
			visit(h, npc)
			Shop.buy(p, shop, "street_wanderer", 1, 5)
			dress(h)
		end
		local want = h.style.salves - (p.inventory.mint_salve or 0)
		if want > 0 and p.coins >= 14 * want then
			visit(h, npc)
			Shop.buy(p, shop, "mint_salve", want, 5)
		end
		if h.fancy then
			local cup = if shop == "mira" then CUPS[1] else CUPS[2]
			if
				(p.quests.done.horns_in_the_cloister or (h.free and p.level >= 8))
				and (p.inventory[cup] or 0) == 0
				and p.coins >= KEEP * p.level
			then
				visit(h, npc)
				Shop.buy(p, shop, cup, 1, 5)
			end
			wish(h)
		end
	end
	tend(h)
end

-- fights until done says so. Every fight that was lost begins again from the camp
local function hunt(h: Hero, kind: string, done: () -> boolean)
	local area = Map.areas[Map.hunts[kind]]
	while not done() and not h.out.stuck do
		go(h, area.x, area.z)
		h.out.arrival[Map.hunts[kind]] = h.out.arrival[Map.hunts[kind]] or h.p.level
		meet(h, "place", Map.hunts[kind])
		while not done() do
			local pack = if kind == "wolf" then math.max(WOLF_PACK, h.style.pull) else h.style.pull
			if not fight(h, kind, if Mobs[kind].boss then 1 else math.min(pack, #Spawns[kind])) then
				break
			end
			tend(h)
			if not done() then
				pass(h, WORK)
				local missing = h.style.rest - h.hp / life(h)
				if missing > 0 then
					h.row.waiting += missing / REGEN
					pass(h, missing / REGEN)
				end
			end
		end
		if h.row.lost >= MOST_LOST then
			h.out.stuck = h.out.stuck or `{kind}: {MOST_LOST} fights lost`
		end
	end
end

local function gather(h: Hero, targets: { [string]: boolean }, record: (string) -> ())
	local best, closest = nil, math.huge
	for _, node in Map.nodes do
		local far = (node.x - h.x) ^ 2 + (node.z - h.z) ^ 2
		if targets[node.item] and far < closest then
			best, closest = node, far
		end
	end
	assert(best, "nothing to gather")
	go(h, best.x, best.z)
	pass(h, WORK)
	h.p.inventory[best.item] = (h.p.inventory[best.item] or 0) + 1
	record(best.item)
end

-- meadow gel pays for whatever the smith still wants
local function forge(h: Hero, id: string)
	local p, recipe = h.p, Recipes[id]
	while Crafting.refuse(p, id) and not h.out.stuck do
		local coins, short = recipe.coins, 0
		for item, n in recipe.cost do
			local missing = n - (p.inventory[item] or 0)
			local price = Shop.price("mira", item)
			if missing > 0 and price then
				coins += missing * price
			elseif missing > 0 then
				short += missing
			end
		end
		if short == 0 and p.coins >= coins then
			visit(h, "cook")
			for item, n in recipe.cost do
				local missing = n - (p.inventory[item] or 0)
				if missing > 0 then
					assert(not Shop.buy(p, "mira", item, missing, 5), `Mira refuses {missing} {item}`)
				end
			end
		else
			local aim = h.row.kills + 1
			hunt(h, "slime", function()
				return h.row.kills >= aim
			end)
		end
	end
	if not h.out.stuck then
		visit(h, recipe.npc)
		assert(Crafting.craft(p, id))
		Quest.record(p, { kind = "craft", target = id })
		dress(h)
	end
end

local function handIn(h: Hero)
	for id, progress in table.clone(h.p.bounties.active) do
		local bounty = Bounties[id]
		if
			progress >= bounty.count
			and Ferry.nearest(Map.npcs[bounty.npc][1], Map.npcs[bounty.npc][2]) == Ferry.nearest(h.x, h.z)
		then
			visit(h, bounty.npc)
			assert(Bounty.turnIn(h.p, id, bounty.npc))
		end
	end
end

local function bounties(h: Hero)
	local ids = {}
	for id in h.p.bounties.active do
		if not Bounties[id].weekly then
			table.insert(ids, id)
		end
	end
	table.sort(ids)
	for _, id in ids do
		local bounty = Bounties[id]
		local at = Map.npcs[bounty.npc]
		-- the ones of this island, the others when he gets there
		if Ferry.nearest(at[1], at[2]) ~= Ferry.nearest(h.x, h.z) then
			continue
		end
		local function done(): boolean
			return (h.p.bounties.active[id] or math.huge) >= bounty.count
		end
		while not done() and not h.out.stuck do
			if bounty.kind == "kill" then
				hunt(h, next(bounty.targets) :: string, done)
			else
				gather(h, bounty.targets, function(item)
					Bounty.record(h.p, { kind = "gather", target = item })
				end)
			end
		end
	end
	handIn(h)
end

local function row(h: Hero, id: string): Row
	local item = Items[h.p.weapon.id]
	local new: Row = {
		id = id,
		level = h.p.level,
		power = if item then `{item.tier} +{h.p.weapon.upgrade}` else "none",
		seconds = 0,
		travel = 0,
		waiting = 0,
		kills = 0,
		lost = 0,
	}
	h.row = new
	table.insert(h.out.rows, new)
	return new
end

-- somebody new in the Central Plaza, a moment after choosing a race
function Sim.hero(race: string, styleName: string, seed: number): Hero
	local p = Progression.newProfile()
	local style = Sim.STYLES[styleName]
	assert(Race.choose(p, race, false))
	local out: Result = {
		race = race,
		style = styleName,
		rows = {},
		level = 1,
		xp = 0,
		final = 0,
		coins = 0,
		bag = p.inventory,
		rank = 1,
		deaths = 0,
		seconds = 0,
		arrival = {},
		purse = {},
		bought = {},
		boons = 0,
		idle = {},
		profile = p,
	}
	local h: Hero = {
		p = p,
		style = style,
		roll = random(seed + 17),
		time = 0,
		hp = 100,
		mana = 100,
		x = Map.spawn[1],
		z = Map.spawn[2],
		row = nil :: any,
		out = out,
		deaths = 0,
		fancy = true,
	}
	return h
end

-- day is a number of days since 1970, it decides the bounties. thrifty: buys only what the fights ask for
-- hero: somebody made by Sim.hero, with a watch over him
function Sim.run(race: string, styleName: string, seed: number, day: number?, thrifty: boolean?, hero: Hero?): Result
	local h = hero or Sim.hero(race, styleName, seed)
	h.fancy = not thrifty
	local p, style, out = h.p, h.style, h.out
	local today = (day or 20816) * 86400
	for _, id in Quest.FIRST do
		local quest = Quests[id]
		local mark = row(h, id)
		errands(h)
		visit(h, quest.npc)
		if not Quest.accept(p, id) then
			out.stuck = `{id} cannot be taken`
			break
		end
		mark.level = p.level
		mark.power = `{Items[p.weapon.id].tier} +{p.weapon.upgrade}`
		local function done(): boolean
			return p.quests.active[id] >= quest.count
		end
		if quest.kind == "kill" then
			hunt(h, next(quest.targets) :: string, done)
		elseif quest.kind == "gather" then
			while not done() do
				gather(h, quest.targets, function(item)
					Quest.record(p, { kind = "gather", target = item })
				end)
			end
		elseif quest.kind == "craft" and not done() then
			for target in quest.targets do
				if mine(h, target) then
					forge(h, target)
					break
				end
			end
		elseif quest.kind == "talk" and not done() then
			local who = next(quest.targets) :: string
			visit(h, who)
			Quest.record(p, { kind = "talk", target = who })
		end
		if out.stuck then
			break
		end
		visit(h, Quest.receiver(quest))
		assert(Quest.turnIn(p, id, Quest.receiver(quest)), id)
		tally(h)
		tend(h)
		Bounty.refresh(p, today)
		handIn(h)
		-- the islands have work of their own: once in Aster, once when Elderwood has got to know him
		if style.bounties and (id == "shadow_at_gate" or id == "horns_in_the_cloister") then
			row(h, "bounties")
			-- the second evening
			if id == "horns_in_the_cloister" then
				Bounty.refresh(p, today + 86400)
			end
			bounties(h)
		end
		if out.stuck then
			break
		end
	end
	-- the last purse is spent at home, with the seal in the bag
	out.final, out.seconds, out.deaths = p.coins, h.time, h.deaths
	if not out.stuck and h.fancy then
		row(h, "home")
		errands(h)
		visit(h, "blacksmith")
		wish(h)
	end
	out.level, out.xp, out.coins, out.rank = p.level, p.xp, p.coins, p.skills.rank
	return out
end

-- what a player does, for simulations of other kinds of player
Sim.go, Sim.visit, Sim.pass, Sim.fight, Sim.hunt = go, visit, pass, fight, hunt
Sim.tend, Sim.errands, Sim.gather, Sim.forge, Sim.handIn, Sim.row = tend, errands, gather, forge, handIn, row
Sim.mine, Sim.wants = mine, wants

return Sim
