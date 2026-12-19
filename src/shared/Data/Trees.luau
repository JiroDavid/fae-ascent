--!strict
-- what grows around the attacks of every race: the first skill, the passives and the skill of a god
-- row: name, description, what it gives, and exact numbers when they should not follow from the rank
-- what it gives is one or two stats from Skills.BASE
-- paths are the names of the three branches
-- twigs grow beside the branches, the one in place n opens at rank n
export type Row = { any }
export type Tree = { paths: { string }, start: Row, twigs: { Row }, god: Row }

local Trees: { [string]: Tree } = {
	cindren = {
		paths = { "Edge", "Flame", "Hearth" },
		start = { "Emberblood", "The fire in your veins feeds the blade.", "damage", { damage = 0.03 } },
		twigs = {
			{ "Bellows Swing", "Breathe in, haul back, let go.", "comboDamage" },
			{ "Mana Kiln", "Waste nothing, not even the smoke.", "manaCost" },
			{ "Ashen Guard", "A veil of ash turns blows aside.", "damageTaken" },
			{ "White Hot", "The steel glows before it bites.", "critChance critDamage" },
			{ "Wildfire", "Fire that will not die.", "burnDuration burnDamage" },
			{ "Feeding Flame", "What you burn, you keep.", "lifesteal" },
			{ "Slag Breaker", "The last swing lands like a falling forge.", "finisher" },
			{ "Sunforged Oath", "Sword and flame become one.", "cooldown damage" },
		},
		god = {
			"Heart of the First Fire",
			"The flame that lit the world burns in your chest.",
			"",
			{ damage = 0.15, skillDamage = 0.25, burnDamage = 0.3 },
		},
	},
	umbral = {
		paths = { "Knives", "Smoke", "Blood" },
		start = { "Born in Shade", "The dark likes you. It shows you where to cut.", "critChance" },
		twigs = {
			{ "Quiet Steel", "Daggers that never ring.", "comboDamage" },
			{ "Held Breath", "Run longer, gasp less.", "stamina" },
			{ "Soft Places", "You know where armour ends.", "critChance critDamage" },
			{ "Slipskin", "Blows land where you were.", "damageTaken" },
			{ "Thin Red Line", "One cut, drawn slowly.", "critDamage" },
			{ "Loose Change", "Nothing a foe drops goes to waste.", "orbHeal" },
			{ "No Second Breath", "The weak do not get away.", "execute" },
			{ "Perfect Murder", "No sound, no mark, no doubt.", "critChance critDamage" },
		},
		god = {
			"The Last Shadow",
			"When every light goes out, what is left is you.",
			"",
			{ critChance = 0.1, critDamage = 0.4, moveSpeed = 0.08 },
		},
	},
	zephyrin = {
		paths = { "Point", "Wind", "Calm" },
		start = { "First Breeze", "The wind has carried you since birth.", "moveSpeed" },
		twigs = {
			{ "Clean Line", "The straightest way is through.", "comboDamage" },
			{ "Tailwind", "It always blows your way.", "moveSpeed" },
			{ "Needle Eye", "You could thread a rapier through rain.", "critChance" },
			{ "Morning Air", "You wake up mended.", "healthRegen" },
			{ "Long Gust", "The wind finishes what the point began.", "reach" },
			{ "Thin Air", "Up where others choke, you sing.", "manaRegen" },
			{ "Last Courtesy", "The bow comes after the final thrust.", "finisher" },
			{ "Storm Runner", "Thunder arrives after you.", "cooldown damage" },
		},
		god = {
			"Throne of Nine Winds",
			"Every wind that blows asks you first.",
			"",
			{ moveSpeed = 0.1, comboDamage = 0.2, cooldown = -0.1 },
		},
	},
	felyn = {
		paths = { "Claw", "Hunt", "Pack" },
		start = { "Cat Eyes", "You see the twitch before the move.", "critChance" },
		twigs = {
			{ "Sharpened on Bark", "Every tree near home carries your marks.", "comboDamage" },
			{ "Tireless Trail", "You can follow a track for days.", "stamina" },
			{ "Blood on the Wind", "One scent and you are awake.", "lifesteal" },
			{ "Thick Fur", "Winter never bothered you.", "damageTaken" },
			{ "Playing with Food", "You decide when it ends.", "execute" },
			{ "Lick Your Wounds", "It works better than it looks.", "healthRegen" },
			{ "Throat Finder", "Instinct is faster than thought.", "critChance critDamage" },
			{ "Nine Lives", "You have plenty left.", "maxHealth damageTaken" },
		},
		god = {
			"Mother of the Wild Hunt",
			"Every beast in the world runs with you.",
			"",
			{ comboDamage = 0.2, lifesteal = 0.02, moveSpeed = 0.08 },
		},
	},
	undra = {
		paths = { "Wave", "Spring", "Pearl" },
		start = { "Tidal Heart", "Your blood rises and falls with the sea.", "healthRegen" },
		twigs = {
			{ "Salt Sting", "Water with an edge.", "comboDamage" },
			{ "Overflowing Cup", "Gifts double in your hands.", "orbHeal" },
			{ "Slow River", "Nothing is ever wasted.", "manaCost" },
			{ "Coral Bones", "Grown slowly, broken never.", "maxHealth" },
			{ "Rolling Swell", "Each wave a little taller.", "skillDamage" },
			{ "Returning Tide", "What you spend comes back.", "manaRegen" },
			{ "Black Pearl", "Pressure made it. Pressure made you.", "critChance critDamage" },
			{ "Abyssal Mantle", "You wear the deep like a cloak.", "damageTaken maxHealth" },
		},
		god = {
			"The Sea Remembers",
			"Every wave that ever broke returns to you.",
			"",
			{ maxHealth = 0.15, healthRegen = 0.006, skillDamage = 0.25 },
		},
	},
	noxling = {
		paths = { "Reaping", "Hex", "Pact" },
		start = { "Bad Omen", "Things go wrong around you, mostly for others.", "damage" },
		twigs = {
			{ "Curved Smile", "The scythe grins with you.", "comboDamage" },
			{ "Thorned Word", "Some sentences leave marks.", "burnDamage" },
			{ "Black Candle", "It burns and never gets shorter.", "maxMana" },
			{ "Cold Company", "They stand between you and the blade.", "damageTaken" },
			{ "Ripe Enough", "You can tell when it is time.", "execute" },
			{ "Doubled Curse", "One for them, one for their shadow.", "burnDuration burnDamage" },
			{ "Black Scripture", "Every page is a wound.", "skillDamage" },
			{ "The Unsaid Name", "Even you only whisper it.", "critChance critDamage" },
		},
		god = {
			"The Night That Ate the Stars",
			"Count them while you can.",
			"",
			{ skillDamage = 0.25, execute = 0.3, lifesteal = 0.015 },
		},
	},
	melodin = {
		paths = { "Strings", "Dance", "Choir" },
		start = { "Humming Bones", "There is always a tune in you.", "comboDamage" },
		twigs = {
			{ "Firm Strum", "Louder is also a technique.", "comboDamage" },
			{ "Side Step", "It was part of the dance.", "damageTaken" },
			{ "Long Breath", "Hold the note, keep the mana.", "manaCost" },
			{ "Wrong Foot", "Theirs, never yours.", "critChance" },
			{ "Harmony", "A second voice carries you.", "healthRegen" },
			{ "Big Finish", "Leave them ringing.", "finisher" },
			{ "Perfect Pitch", "Not one note goes astray.", "skillDamage" },
			{ "Never Miss a Beat", "The world moves in your time.", "cooldown moveSpeed" },
		},
		god = {
			"Song Before Silence",
			"The first song ever sung, and the last.",
			"",
			{ skillDamage = 0.25, finisher = 0.3, healthRegen = 0.005 },
		},
	},
	terran = {
		paths = { "Bulwark", "Blade", "Roots" },
		start = { "Stone Born", "The mountain never moved for anyone either.", "damageTaken" },
		twigs = {
			{ "Planted Feet", "Here is fine.", "maxHealth" },
			{ "Follow Through", "Finish what you start.", "finisher" },
			{ "Farmer's Back", "Built by carrying.", "stamina" },
			{ "Thick Oak", "The shield is older than the war.", "damageTaken" },
			{ "Patient Cut", "Wait. Now.", "critDamage critChance" },
			{ "Harvest Share", "Waste nothing the field gives.", "orbHeal" },
			{ "Debt of Stone", "Everything they did to you, returned.", "damage" },
			{ "Last Wall Standing", "Behind you, everyone is safe.", "maxHealth damageTaken" },
		},
		god = {
			"The Mountain Wakes",
			"You stand up and the horizon changes.",
			"",
			{ maxHealth = 0.25, damageTaken = -0.1, skillDamage = 0.2 },
		},
	},
	forgekin = {
		paths = { "Hammer", "Gears", "Plate" },
		start = { "Soot and Iron", "You were handed a hammer before a spoon.", "finisher" },
		twigs = {
			{ "Good Swing", "Let the head do the work.", "comboDamage" },
			{ "Oiled Joints", "No squeak, no ache.", "stamina" },
			{ "Lunch Break", "Never fight on an empty stomach.", "orbHeal" },
			{ "Extra Grip", "Two more inches of handle.", "reach" },
			{ "Lucky Cog", "It fell out of something. You kept it.", "critChance" },
			{ "Better Boiler", "Version seven.", "manaRegen" },
			{ "Heavier Head", "More is more.", "finisher" },
			{ "Overclocked", "The warning light is only a light.", "cooldown damage" },
		},
		god = {
			"Maker of Makers",
			"You built the tool that built the world.",
			"",
			{ skillDamage = 0.25, finisher = 0.25, damageTaken = -0.06 },
		},
	},
}

return Trees
