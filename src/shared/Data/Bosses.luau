--!strict
-- the fights of the bosses: arena, phases and what each attack asks of a player. Their numbers and attacks stand in
-- Mobs.luau like everybody else's, how a fight runs is Rules/Boss.luau
local BossFights = require("./BossFights")
local BossFight = require("../Rules/BossFight")

export type Phase = {
	-- begins when this share of its health is left
	from: number,
	attacks: { string },
	-- the pause after an attack: the least, and how much chance adds
	breath: { number },
	-- the first thing it does in this phase
	opens: string?,
}
export type Boss = {
	-- it wakes when somebody comes this close to it. Its arena is the area of the map (MapLayout.hunts)
	notice: number,
	-- seconds it takes to wake up, and to go from one phase into the next. Nothing hurts it meanwhile
	wake: number,
	roar: number,
	-- seconds its death takes (clip death_full). The body stays that long
	fall: number,
	phases: { Phase },
	-- the second wind of its fighters at a change of phase (BossFight.WIND)
	wind: number?,
	-- what a player has to do about each attack. No two of a boss ask the same
	asks: { [string]: string },
}

local Bosses: { [string]: Boss } = {
	-- whip and roots: she fights from fifteen studs away and punishes whoever stands still or only runs back
	bramble_witch = {
		notice = 30,
		wake = 2.4,
		roar = 2,
		fall = 2.8,
		wind = 0.3,
		phases = {
			{ from = 1, attacks = { "lash", "thorns", "vault", "roots", "coil" }, breath = { 0.36, 0.36 } },
			{
				from = 0.5,
				attacks = { "lash", "fan", "thorns", "vault", "roots", "coil", "thicket" },
				breath = { 0.21, 0.3 },
				opens = "thicket",
			},
		},
		asks = {
			lash = "step to the side, running back stays in the lane",
			fan = "stand still between two lanes",
			coil = "run in to her, the middle is safe",
			thorns = "do not stay against her",
			vault = "roll off the marked place when she lands",
			roots = "keep moving, three times",
			thicket = "choose the ground you fight on for the next seconds",
		},
	},
	-- the last exam of the first floor: dodge, break his stance, and deal with help
	thorn_golem = {
		notice = 38,
		wake = 3,
		roar = 2.6,
		fall = 4.5,
		wind = 0.45,
		phases = {
			{ from = 1, attacks = { "sweep", "pound", "boulder", "stomp" }, breath = { 0.48, 0.36 } },
			{
				from = 0.65,
				attacks = { "sweep", "pound", "boulder", "stomp", "call", "spines" },
				breath = { 0.36, 0.36 },
				opens = "call",
			},
			{
				from = 0.3,
				attacks = { "sweep", "pound", "hammer", "boulder", "stomp", "call", "spines", "heart" },
				breath = { 0.24, 0.3 },
				opens = "heart",
			},
		},
		asks = {
			sweep = "get behind him, he turns slowly",
			pound = "wait: the blow comes later than the arms go up",
			hammer = "when one fist sinks he is not done, wait for both",
			stomp = "jump the wave, or roll through it",
			boulder = "step aside, and do not stay far away",
			call = "choose whom to fight first",
			spines = "find a gap, then the next one",
			heart = "break his stance through the open chest, or get out in time",
		},
	},
}

Bosses.vaelith = BossFight.boss(BossFights.vaelith, {
	leaves = "the third comes late, wait for it",
	thrust = "step aside, never back",
	leap = "roll as he comes down, not before",
	sidecut = "he comes back from the side",
	backcut = "do not follow him when he springs back",
	riposte = "do not swing into his guard",
	slam = "his hand stays in the ground, get behind it",
	roots = "stand between the lines",
	grab = "no guard holds the hand, roll",
	flurry = "count five, the last one is wide",
	draw = "while the blade is still, do not guard, parry or leave",
})

Bosses.antler_king = BossFight.boss(BossFights.antler_king, {
	sweep = "jump the crown or be out of its reach",
	feint = "the first swing stops short, wait",
	rear = "he stands a while before the hooves fall",
	kick = "do not stand behind him",
	roots = "jump the ring or stand in the gap",
	charge = "step out of his lane",
	leap = "roll off the landing, jump the ring",
	charge_turn = "he comes back once, move twice",
	thrash = "the second swing comes late",
})
Bosses.hesta = BossFight.boss(BossFights.hesta, {
	anvil = "roll late, to a side",
	beats = "two blows, guard both",
	rush = "step aside",
	ring = "jump the wave",
	coals = "stand between the coals",
	vent = "get out, then strike her back",
	leap = "out from under her",
	anvil2 = "roll twice",
	beats3 = "three blows now",
})
Bosses.dust_heir = BossFight.boss(BossFights.dust_heir, {
	needle = "two quick thrusts",
	needle_late = "he waits, then stabs",
	blink = "turn round, he is behind you",
	wingcut = "jump the wing",
	feint = "the wing drops, wait for the needle",
	pounce = "roll as he lands",
	veil = "get out of the dust",
	challenge = "five blows with uneven gaps",
})
Bosses.assayer = BossFight.boss(BossFights.assayer, {
	pan_drop = "walk out from under the gold",
	sweep = "jump the beam",
	counterweight = "give the pan back to him",
	coins = "leave the half it pours on",
	verdict = "lower your blade",
	court = "stand where you are",
	pan_drop2 = "get away from the far end",
	sweep2 = "jump the longer beam",
	counterweight2 = "turn the ram aside",
	coins2 = "the rain has moved, move again",
	verdict2 = "hold, while the cracked one walks",
	court2 = "stand still with them coming",
})

Bosses.slagback = BossFight.boss(BossFights.slagback, {
	chomp = "catch the jaws on your guard",
	club = "behind it, jump the tail",
	roll = "leave its right side, the whole length of it",
	slide = "out to the side, never straight back",
	spit = "keep walking",
	flare = "out of the glow, or put a rock between",
	club_double = "the tail comes back, jump twice",
	flare_double = "it flares again, stay out",
})

Bosses.silk_matron = BossFight.boss(BossFights.silk_matron, {
	stab = "roll off the blade",
	feint = "the first blade is empty, watch the other",
	eggs = "do not stand behind her when the tail curls",
	silk = "step off the thread, a guard will not hold it",
	shriek = "jump the ring",
	dust = "stand between the rings",
	roll = "get off her left side",
	rush = "step out of her line",
	pounce = "she lands where you stand, jump the ring",
	drop = "run from under her, then dodge late",
})
Bosses.drowned_toll = BossFight.boss(BossFights.drowned_toll, {
	palm = "two hands, one after the other",
	under = "three rolls, then walk out",
	drag = "jump the hand",
	clap = "forward or back, not sideways",
	toll = "out from under, then jump",
})
Bosses.red_cradle = BossFight.boss(BossFights.red_cradle, {
	stab = "guard the leg",
	trap = "out before the ribs shut",
	pendulum = "jump the pod",
	spill = "get out from under it",
	lines = "cross the line",
	brood = "back off the pod, then kill the growths",
	stab2 = "the leg again, guard it",
	trap2 = "the ribs still shut, get out",
	lines2 = "cross it, they come quicker now",
})
Bosses.aurel = BossFight.boss(BossFights.aurel, {
	measure = "one exact thrust, step aside",
	measure_delayed = "he holds it, wait",
	tides = "three blows, guard each",
	tides_delayed = "the third comes late",
	ebb = "step aside, never back",
	undertow = "the cut comes from low, guard late",
	highwater = "roll on the drop, no guard holds",
	highwater_delayed = "roll on the drop, not on the flash",
	breakwater = "do not swing at his guard",
	riposte = "he answers a parry",
	measure2 = "quicker now, step aside",
	feint2 = "the first move is nothing",
	tides2 = "three quick blows",
	ebb2 = "aside, and sooner",
	undertow2 = "guard it late",
	highwater2 = "roll, no guard holds",
	breakwater2 = "leave his blade alone",
	riposte2 = "he answers with one hand",
	spring_tide = "roll as he falls, jump the ring",
	spring_tide2 = "sooner: roll, then jump",
	backwash = "all round him, guard or roll",
	backwash2 = "the sweep again, sooner",
	tide_step2 = "he rises behind you",
	highwater_double2 = "two rings run out, jump both",
})
-- the new body fights the same fight
Bosses.thorn_golem_new = Bosses.thorn_golem
Bosses.bramble_witch_new = Bosses.bramble_witch

return Bosses
