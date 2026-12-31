--!strict
-- the training of every race (Rules/Training): who teaches it, where, and what he says. The trainers are people of that
-- race who already live in the homeland (Data/NpcCast). A line stands at the top of the screen, a phone shows about 84
-- letters of it with the name

export type Point = { number }
export type Training = {
	-- an id of Data/NpcCast, and how he is called over his words
	trainer: string,
	called: string,
	-- shown while the screen is dark
	place: string,
	-- the dock of the homeland (Data/MapLayout), the last place to look for clear ground
	dock: string,
	-- looked at when there is no clear ground round the trainer
	yards: { Point },
	hello: { string },
	-- the words of the step, and what he says to it
	skill: { task: string, line: string, strikes: boolean },
	defend: { way: "guard" | "roll", line: string },
	bout: { line: string, seconds: number, damage: number, breath: { number } },
	farewell: string,
}

local MOON_SQUARES = { { 1985, 10.5, 5197 }, { 2045, 10.5, 5270 } }
local GLADE = { { -5293, 45.6, 792 }, { -5257, 48.3, 785 } }

local Trainings: { [string]: Training } = {
	cindren = {
		trainer = "hilda",
		called = "Hilda",
		place = "The Forge",
		dock = "forge",
		yards = {},
		hello = {
			"There you are, ember-blood. Your own fire knew you first.",
			"A greatsword is slow. Swing it like you mean it, all the way.",
		},
		skill = {
			task = "Ember Cleave: step close and let it go",
			line = "Now put the heat into the edge. That is Ember Cleave.",
			strikes = true,
		},
		defend = { way = "guard", line = "He hits back now. Flat of the blade up, just before it lands." },
		bout = {
			line = "Good. Now a real one. Nobody gets burnt, much.",
			seconds = 30,
			damage = 0.45,
			breath = { 2, 1.6 },
		},
		farewell = "Warm enough. Take this salve and go show Aster.",
	},
	forgekin = {
		trainer = "tamsin",
		called = "Tamsin",
		place = "The Forge",
		dock = "forge",
		yards = {},
		hello = {
			"Come closer, dear. My eyes are older than that hammer.",
			"Let the weight do the work. You only tell it where to go.",
		},
		skill = {
			task = "Anvil Drop: jump in from a few steps away",
			line = "Iron wants a big blow now and then. Anvil Drop, dear.",
			strikes = true,
		},
		defend = { way = "guard", line = "Now he swings. Handle up, and wait for the blow." },
		bout = {
			line = "Steady hands. Try him for real, I will count.",
			seconds = 30,
			damage = 0.45,
			breath = { 2, 1.6 },
		},
		farewell = "That will hold. Here, salve for the bruises.",
	},
	terran = {
		trainer = "grenmar",
		called = "Grenmar",
		place = "The Forge",
		dock = "forge",
		yards = {},
		hello = {
			"The mountain felt you land. Welcome home.",
			"Feet first, then the shield, then the sword. In that order.",
		},
		skill = {
			task = "Shield Bash: walk up to him and push",
			line = "A shield is a door. Slam it. We call it Shield Bash.",
			strikes = true,
		},
		defend = { way = "guard", line = "Hold the shield up and let him tire himself out." },
		bout = { line = "Now stand your ground against him.", seconds = 32, damage = 0.55, breath = { 1.3, 1.2 } },
		farewell = "You stand well. Take the salve. Stone chips too.",
	},
	umbral = {
		trainer = "kaida",
		called = "Kaida",
		place = "Moonmere",
		dock = "moonmere",
		yards = { MOON_SQUARES[2], MOON_SQUARES[1] },
		hello = {
			"You were loud on the way in. We will fix that.",
			"One blade. Draw, cut, gone.",
		},
		skill = {
			task = "Blackglass Rush: face him and go through",
			line = "One breath in the dark, then through him. Blackglass Rush.",
			strikes = true,
		},
		defend = { way = "roll", line = "A thin blade stops little. When he swings, do not be there." },
		bout = { line = "Better. Now he will try. So will you.", seconds = 28, damage = 0.4, breath = { 1.8, 1.4 } },
		farewell = "Quiet enough. Salve, for when you are not.",
	},
	undra = {
		trainer = "selune",
		called = "Selune",
		place = "Moonmere",
		dock = "moonmere",
		yards = { MOON_SQUARES[1], MOON_SQUARES[2] },
		hello = {
			"Sit later. First the umbrella, then the tea.",
			"Keep a little water between you and him, and strike through it.",
		},
		skill = {
			task = "Healing Rain: call it and stand in it",
			line = "You are never far from water. Ask it for Healing Rain.",
			strikes = false,
		},
		defend = { way = "roll", line = "Water steps aside. When he swings, so do you." },
		bout = {
			line = "Lovely. Now a round with him, before the kettle boils.",
			seconds = 30,
			damage = 0.35,
			breath = { 2.2, 1.6 },
		},
		farewell = "You pour well. A salve for the road, no charge.",
	},
	noxling = {
		trainer = "shiori",
		called = "Shiori",
		place = "Moonmere",
		dock = "moonmere",
		yards = { MOON_SQUARES[1], MOON_SQUARES[2] },
		hello = {
			"The boat told me you were coming. It is a good boat.",
			"A scythe draws half a moon. Stand where the edge is, not the pole.",
		},
		skill = {
			task = "Widow's Crescent: aim at him from afar",
			line = "Send the moon ahead of you. Widow's Crescent, we say.",
			strikes = true,
		},
		defend = { way = "guard", line = "He swings now. Pole up, right before it lands." },
		bout = { line = "The tide is with you. One round with him.", seconds = 30, damage = 0.4, breath = { 2.1, 1.6 } },
		farewell = "Mind the step. And take this salve across with you.",
	},
	zephyrin = {
		trainer = "sylvan",
		called = "Sylvan",
		place = "Elderwood",
		dock = "elderwood",
		yards = {},
		hello = {
			"The canopy said you would come. It is seldom wrong.",
			"A rapier has one sharp idea. Point first, then away.",
		},
		skill = {
			task = "Skylark Thrust: point at him and ride the wind",
			line = "Three strides on the wind. That is Skylark Thrust.",
			strikes = true,
		},
		defend = { way = "roll", line = "Listen for his arm. When it comes, be somewhere else." },
		bout = {
			line = "Light feet. Now a bout, close manners only.",
			seconds = 28,
			damage = 0.4,
			breath = { 1.8, 1.5 },
		},
		farewell = "The wind likes you. Lyra sends this salve.",
	},
	felyn = {
		trainer = "lyra",
		called = "Lyra",
		place = "Elderwood",
		dock = "elderwood",
		yards = GLADE,
		hello = {
			"Ears up! Finally, somebody with proper claws.",
			"Stay close and keep scratching. Do not let him think.",
		},
		skill = {
			task = "Pounce: crouch a few steps away and leap",
			line = "You know this one from the cradle. Pounce!",
			strikes = true,
		},
		defend = { way = "roll", line = "Now he swats at you. Tumble out of the way." },
		bout = { line = "Off you go, play nicely. Not too nicely.", seconds = 28, damage = 0.4, breath = { 1.8, 1.4 } },
		farewell = "Good claws. My own mint salve. It stings, do not lick it.",
	},
	melodin = {
		trainer = "elf_weaver",
		called = "Nimwe",
		place = "Elderwood",
		dock = "elderwood",
		yards = GLADE,
		hello = {
			"Three strands for a rope, a song to keep the count. Ready?",
			"Every swing of the fan is a beat. Do not rush the next.",
		},
		skill = {
			task = "Battle Hymn: play it with him close by",
			line = "Now the chord that rattles bones. Your Battle Hymn.",
			strikes = false,
		},
		defend = { way = "guard", line = "He is off the beat. Fan up, just as he comes in." },
		bout = { line = "In time! Now a duet with him.", seconds = 30, damage = 0.35, breath = { 2.1, 1.6 } },
		farewell = "I will hum that all day. Take a salve with you.",
	},
}

return Trainings
