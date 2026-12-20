--!strict
-- every race climbs the same ranks and puts its own name in front, so the top one reads Cindren God
-- a race master hands out quests and pays rank xp for the finished ones, xp is what it takes to rise to this rank
-- the top rank also wants the whole tree below it and a trial, a number of enemies to defeat as this race
export type Rank = {
	name: string,
	xp: number,
	line: string,
	skills: number?,
	trial: { mob: string, count: number }?,
}

local Ranks: { Rank } = {
	{ name = "Fledgling", xp = 0, line = "Everybody starts somewhere." },
	{ name = "Apprentice", xp = 100, line = "You know which end to hold." },
	{ name = "Journeyman", xp = 250, line = "The road teaches the rest." },
	{ name = "Adept", xp = 500, line = "People have started to watch you fight." },
	{ name = "Expert", xp = 900, line = "There is little left to teach you." },
	{ name = "Champion", xp = 1500, line = "Your people follow where you walk." },
	{ name = "Master", xp = 2500, line = "Others now learn from you." },
	{ name = "Legend", xp = 4000, line = "They already sing about you." },
	{
		name = "God",
		xp = 8000,
		line = "There is nobody left above you.",
		skills = 32,
		trial = { mob = "oni", count = 100 },
	},
}

return Ranks
