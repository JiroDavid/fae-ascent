--!strict
-- what people say about a climber. Fame is no skill rank, the mastery of the race is that (Data/Ranks). It is counted
-- from deeds done once, so it can neither be farmed nor lost (Rules/Fame)
export type Tier = {
	name: string,
	fame: number,
	-- percent off at every counter but the one that has no sign
	off: number,
	-- what somebody says who has nothing special to say about him
	lines: { string },
}

local Fames = {}

Fames.tiers = {
	{
		name = "Nobody",
		fame = 0,
		off = 0,
		lines = { "Another climber? They all look the same from here.", "Mind the step. Climbers never mind the step." },
	},
	{
		name = "New Face",
		fame = 60,
		off = 2,
		lines = {
			"I have seen you before. Pip's climber, is it not?",
			"Still here? Most of them have gone home by now.",
		},
	},
	{
		name = "Talked About",
		fame = 200,
		off = 4,
		lines = {
			"My neighbour says you are taller. No offence meant.",
			"They tell stories about you down at the docks. Some are even true.",
		},
	},
	{
		name = "Known Name",
		fame = 500,
		off = 6,
		lines = {
			"It is you! The children play at being you. The small one always loses.",
			"You have people asking after you. Some of them do not give a name.",
		},
	},
	{
		name = "Floorbreaker",
		fame = 1300,
		off = 8,
		lines = { "You broke a floor. Nobody in my family has ever broken more than a plate." },
	},
	{
		name = "Renowned",
		fame = 2100,
		off = 10,
		lines = { "I told my sister I know you. Would you wave at that window? Thank you." },
	},
	{
		name = "Living Legend",
		fame = 3000,
		off = 10,
		lines = { "I had a whole sentence ready for this. It is gone. Good luck up there." },
	},
} :: { Tier }

-- fame for a finished job: of the story, of an island, of a race line and for its trial, and what a boss adds
Fames.STORY, Fames.SIDE, Fames.RACE, Fames.TRIAL, Fames.BOSS = 12, 10, 12, 40, 50

-- what somebody says about a deed, the last one in this list that was done counts
Fames.deeds = {
	{ quest = "first_blade", lines = { "Three slimes, was it? Everybody starts with three slimes." } },
	{
		quest = "howl_on_the_ridge",
		lines = { "You are the one who quieted Wolf Ridge. My cousin slept through the night." },
	},
	{
		quest = "the_bramble_witch",
		lines = { "She wanted the throne as well, they say, the Witch. You ended that. Do you want it too?" },
	},
	{
		quest = "the_thorn_golem",
		lines = {
			"You brought down the Golem! The whole gate shook, and then it was so quiet.",
			"Olwen gave you a seal. She does not even give me the time of day.",
		},
	},
	{ quest = "who_pays", lines = { "The ore carts are running again. They say that was you, out on the slag." } },
	{
		quest = "the_pale_shore",
		lines = { "The frogs are back at Mirror Lake. The ferryman told everybody who did it." },
	},
	{
		quest = "the_last_warden",
		lines = {
			"They say Vaelith nodded to you at the end. My mother cried when she heard.",
			"You laid the Warden to rest. Nobody else went in there twice.",
		},
	},
} :: { { quest: string, lines: { string } } }

return Fames
