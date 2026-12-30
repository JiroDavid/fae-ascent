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
		phases = {
			{ from = 1, attacks = { "lash", "thorns", "vault", "roots", "coil" }, breath = { 0.6, 0.6 } },
			{
				from = 0.5,
				attacks = { "lash", "fan", "thorns", "vault", "roots", "coil", "thicket" },
				breath = { 0.35, 0.5 },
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
		phases = {
			{ from = 1, attacks = { "sweep", "pound", "boulder", "stomp" }, breath = { 0.8, 0.6 } },
			{
				from = 0.65,
				attacks = { "sweep", "pound", "boulder", "stomp", "call", "spines" },
				breath = { 0.6, 0.6 },
				opens = "call",
			},
			{
				from = 0.3,
				attacks = { "sweep", "pound", "hammer", "boulder", "stomp", "call", "spines", "heart" },
				breath = { 0.4, 0.5 },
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

return Bosses
