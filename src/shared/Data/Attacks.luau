--!strict
-- the ten attacks of every race: three on each branch for the first three ranks, then the ultimate in the middle
-- row: name, description, form, swings, extra
-- form is how it looks and what it hits: src/client/SkillForms.luau draws it, FORMS below gives it its shape
-- swings are played one after the other, each one lands its own hits
-- extra: anything from FORMS to replace it, how the body moves (leap, lunge, dash) and what it does besides damage
--   burn is a share of the hit over 4 seconds, heal a share of your health, drain a share of the damage
--   pull and push are studs, stun and guard are seconds
-- power scales the damage the rank gives, waves are extra hits that follow on their own
-- team: heal, shield and buffs also reach allies near you; shield is a share of health that soaks up blows
-- buffs and curses are { stat, amount, seconds }, see src/shared/Rules/Status.luau; stack is how many burns run at once
-- linger stays after the swing: a field that ticks every few seconds, or summons that hunt when summons is set
--   share is the part of the damage the field or the summons deal, heal is a share of health for allies inside
-- the attack in the last place is the ultimate of the race, it charges instead of cooling down
type Row = { any }

local ELEMENTS: { [string]: string } = {
	cindren = "fire",
	umbral = "shadow",
	zephyrin = "wind",
	felyn = "wild",
	undra = "water",
	noxling = "dark",
	melodin = "sound",
	terran = "earth",
	forgekin = "spark",
}

local WEAPONS: { [string]: string } = {
	cindren = "greatsword",
	umbral = "katana",
	zephyrin = "rapier",
	felyn = "claws",
	undra = "umbrella",
	noxling = "scythe",
	melodin = "fan",
	terran = "sword_shield",
	forgekin = "hammer",
}

-- width makes it a straight line, ahead moves the circle in front of you, neither is a circle around you
local FORMS: { [string]: { range: number, width: number?, ahead: number?, arc: boolean? } } = {
	sweep = { range = 13, arc = true },
	rush = { range = 17, width = 5 },
	lance = { range = 28, width = 4.5 },
	wave = { range = 32, width = 7 },
	spikes = { range = 28, width = 5.5 },
	fan = { range = 23, width = 8 },
	dash = { range = 28, width = 6 },
	slam = { range = 14 },
	spin = { range = 13 },
	burst = { range = 14 },
	vortex = { range = 17 },
	rain = { range = 15, ahead = 13 },
	meteor = { range = 18, ahead = 13 },
}

-- by place in the list: the first nine open on ranks 1 to 3, the tenth is the ultimate
-- damage follows the cooldown, so a slow attack hits as hard as it waits and no place deals more each second
-- the masteries on the higher ranks make them grow; src/shared/Rules/Balance.luau checks that races stay level
local COOLDOWN = { 5, 6, 8, 8, 10, 12, 12, 14, 16, 60 }
local PER_SECOND = 0.5
local POWER = table.create(#COOLDOWN, 0)
for i, cooldown in COOLDOWN do
	POWER[i] = cooldown * PER_SECOND
end
POWER[#POWER] = 9.5
-- the one dial per race that keeps them level: races that live through more fights hit a little softer
-- tuned with lune run tools/balance_report.luau until tests/balance.spec.luau passes
local RACE_POWER: { [string]: number } = {
	cindren = 1,
	umbral = 1.12,
	zephyrin = 1.2,
	felyn = 1.1,
	undra = 0.9,
	noxling = 1.08,
	melodin = 0.92,
	terran = 0.9,
	forgekin = 0.92,
}
local MANA = { 18, 20, 24, 26, 30, 34, 38, 42, 46, 60 }
local ULTIMATE_STAMINA = 40
local SPEED = 1.2
local WAVE_GAP = 0.28

local rows: { [string]: { Row } } = {
	-- main damage: burning ground, armour that melts and a blade that grows hotter, all for yourself
	cindren = {
		{
			"Ember Cleave",
			"A wide greatsword sweep that sets everything in front of you burning.",
			"",
			{},
			{ made = "emberCleave" },
		},
		{
			"Flarebrand",
			"Thrust forward and send a lance of fire through every enemy in a line.",
			"",
			{},
			{ made = "flarebrand" },
		},
		{
			"Hearthguard",
			"Plant your sword. A ring of heat pushes enemies back, and you take 40% less damage for 5 seconds.",
			"burst",
			{ "greatsword3" },
			{ push = 12, guard = 5, power = 0.7 },
		},
		{
			"Cinderfall",
			"Leap up and slam your greatsword down in a burst of fire.",
			"",
			{},
			{ made = "cinderfall" },
		},
		{
			"Wheel of Embers",
			"Two heavy swings in a burning wheel. The ground stays on fire for 5 seconds.",
			"spin",
			{ "greatsword1", "greatsword2" },
			{ burn = 0.3, linger = { kind = "fire", time = 5, every = 1, radius = 12, share = 0.35 } },
		},
		{
			"Phoenix Breath",
			"Heal yourself with fire. The flames burn every enemy around you.",
			"burst",
			{ "greatsword2" },
			{ heal = 0.25, burn = 0.3, power = 0.8 },
		},
		{
			"Blazing Blade",
			"Set your greatsword on fire and swing. You deal 15% more damage for 10 seconds.",
			"sweep",
			{ "greatsword1" },
			{ burn = 0.3, buffs = { { "damage", 0.15, 10 } } },
		},
		{
			"Furnace Road",
			"A line of eruptions races ahead. Enemies it hits take 20% more damage for 6 seconds.",
			"spikes",
			{ "greatsword3" },
			{ burn = 0.3, range = 36, curses = { { "expose", 0.2, 6 } } },
		},
		{
			"Pyre Circle",
			"Stab the ground and a ring of fire rises around you. It burns whoever comes close for 6 seconds.",
			"burst",
			{ "greatsword3" },
			{ burn = 0.3, push = 6, linger = { kind = "fire", time = 6, every = 1, radius = 11, share = 0.6 } },
		},
		{
			"Falling Sun",
			"Call a burning sun out of the sky. Its crater burns for 6 seconds, and you deal 25% more damage for 12 seconds.",
			"meteor",
			{ "greatsword2", "greatsword3" },
			{
				burn = 0.4,
				range = 22,
				buffs = { { "damage", 0.25, 12 } },
				linger = { kind = "fire", time = 6, every = 1, radius = 16, share = 0.3 },
			},
		},
	},

	-- assassin and illusion: knives and bleeding, smoke, shadow clones and quick hands
	umbral = {
		{
			"Twofold Lie",
			"Two crossing cuts. The second one is your shadow.",
			"sweep",
			{ "daggers2", "daggers4" },
			{},
		},
		{
			"Blackglass Rush",
			"Dash straight through your enemies and cut them on the way.",
			"dash",
			{ "daggers4" },
			{ dash = 24 },
		},
		{
			"Blood Toll",
			"A flurry of cuts. A quarter of the damage comes back to you as health.",
			"sweep",
			{ "daggers1", "daggers2", "daggers4" },
			{ drain = 0.25 },
		},
		{
			"Knife Fan",
			"Throw a fan of thin blades. Every throw adds a bleed, up to three at once.",
			"fan",
			{ "daggers1", "daggers4" },
			{ burn = 0.4, stack = 3 },
		},
		{
			"Smoke Veil",
			"Drop a smoke bomb that stays for 6 seconds. You and allies inside take 35% less damage, enemies inside deal 35% less.",
			"burst",
			{ "daggers3" },
			{
				stun = 1,
				power = 0.5,
				linger = {
					kind = "smoke",
					time = 6,
					every = 1,
					radius = 15,
					share = 0.2,
					buffs = { { "armor", 0.35, 1.5 } },
					curses = { { "weaken", 0.35, 1.5 } },
				},
			},
		},
		{
			"Hungry Shadow",
			"Your shadow opens its mouth and pulls every enemy around you in.",
			"vortex",
			{ "daggers3", "daggers4" },
			{ pull = 12 },
		},
		{
			"Night Carousel",
			"Spin through the dark in widening rings of blades.",
			"spin",
			{ "daggers3", "daggers3", "daggers3" },
			{},
		},
		{
			"Mirror of Night",
			"Two shadow clones step out of you and attack enemies for 8 seconds.",
			"burst",
			{ "daggers3", "daggers4" },
			{
				power = 1.2,
				linger = { kind = "shadow", summons = 2, time = 8, every = 0.8, radius = 24, share = 0.85 },
			},
		},
		{
			"Quickened Shade",
			"For 8 seconds your combo is 35% faster, you deal 10% more damage and you run 20% faster.",
			"spin",
			{ "daggers3" },
			{ power = 0.6, buffs = { { "haste", 0.35, 8 }, { "damage", 0.1, 8 }, { "speed", 0.2, 8 } } },
		},
		{
			"Thousand Shadows",
			"The sky goes black and needles rain down. Four shadow clones attack enemies for 10 seconds.",
			"rain",
			{ "daggers4" },
			{
				waves = 3,
				range = 18,
				linger = { kind = "shadow", summons = 4, time = 10, every = 0.8, radius = 28, share = 0.6 },
			},
		},
	},

	-- swift duelist and crowd control: long thrusts, gusts that slow, pull and gather foes, tornados
	zephyrin = {
		{
			"Skylark Thrust",
			"A long, fast thrust that carries you forward.",
			"lance",
			{ "rapier4" },
			{ lunge = 50, range = 20 },
		},
		{
			"Gale Cutter",
			"Send a blade of wind flying. Enemies it hits move 30% slower for 4 seconds.",
			"wave",
			{ "rapier3" },
			{ curses = { { "slow", 0.3, 4 } } },
		},
		{
			"Updraft",
			"Wind bursts up around you, pushes enemies back and heals you a little. You run 25% faster for 6 seconds.",
			"burst",
			{ "rapier3" },
			{ push = 14, heal = 0.12, power = 0.7, leap = 40, buffs = { { "speed", 0.25, 6 } } },
		},
		{
			"Hundred Petals",
			"Thrusts so fast they look like falling flowers.",
			"fan",
			{ "rapier1", "rapier2", "rapier1", "rapier2", "rapier4" },
			{ range = 16 },
		},
		{
			"Gathering Gale",
			"A gust pulls every enemy around you together and holds them there.",
			"vortex",
			{ "rapier3", "rapier4" },
			{ pull = 18, stun = 1.2, range = 20 },
		},
		{
			"Still Air",
			"The wind stops, and every enemy near you is stunned for 2.5 seconds.",
			"burst",
			{ "rapier3" },
			{ stun = 2.5, power = 0.7, range = 17 },
		},
		{
			"One Perfect Touch",
			"One very long thrust. Enemies it hits take 15% more damage for 6 seconds.",
			"lance",
			{ "rapier2", "rapier4" },
			{ range = 44, curses = { { "expose", 0.15, 6 } } },
		},
		{
			"Cyclone",
			"Send a tornado ahead. For 5 seconds it pulls enemies in and damages them.",
			"vortex",
			{ "rapier3" },
			{
				ahead = 10,
				range = 11,
				linger = { kind = "tornado", time = 5, every = 0.5, radius = 11, drift = 2.5, pull = 6, share = 0.75 },
			},
		},
		{
			"Quickening Breeze",
			"The wind guides your hand. Your combo is 35% faster for 10 seconds.",
			"fan",
			{ "rapier1", "rapier2" },
			{ range = 14, buffs = { { "haste", 0.35, 10 } } },
		},
		{
			"Heaven's Edge",
			"A storm comes down from the sky. For 6 seconds it pulls enemies in and cuts them.",
			"vortex",
			{ "rapier3", "rapier4" },
			{
				ahead = 14,
				range = 20,
				pull = 8,
				linger = { kind = "tornado", time = 6, every = 0.5, radius = 18, pull = 7, share = 0.6 },
			},
		},
	},

	-- hunter and tamer: claws, bleeding, marked prey and spirit beasts
	felyn = {
		{
			"Pounce",
			"Leap at an enemy and land claws first.",
			"slam",
			{ "claws4" },
			{ leap = 46, lunge = 34, range = 11 },
		},
		{
			"Thresher Wheel",
			"Roll through a whole group of enemies without slowing down.",
			"rush",
			{ "claws3", "claws3" },
			{},
		},
		{
			"Alpha Roar",
			"A roar that stuns enemies. You deal 10% more damage and take 20% less damage for 8 seconds.",
			"burst",
			{ "claws4" },
			{ stun = 1.2, power = 0.6, buffs = { { "damage", 0.1, 8 }, { "armor", 0.2, 8 } } },
		},
		{
			"Open Wounds",
			"Four quick cuts that leave enemies bleeding. Two bleeds can work at once.",
			"sweep",
			{ "claws1", "claws2", "claws1", "claws2" },
			{ burn = 0.5, range = 11, stack = 2 },
		},
		{
			"Savage Leap",
			"Vanish for a moment and strike from the other side of your enemy.",
			"dash",
			{ "claws4" },
			{ dash = 26, range = 30 },
		},
		{
			"Spirit Companion",
			"Call a spirit beast to your side. It attacks enemies for 12 seconds.",
			"burst",
			{ "claws4" },
			{ power = 1, linger = { kind = "beast", summons = 1, time = 12, every = 1, radius = 26, share = 0.85 } },
		},
		{
			"Moonlit Frenzy",
			"A storm of swipes in every direction at once.",
			"spin",
			{ "claws1", "claws2", "claws3", "claws4" },
			{},
		},
		{
			"Hunter's Mark",
			"Mark every enemy in a line. They take 20% more damage from everyone for 8 seconds.",
			"lance",
			{ "claws1", "claws4" },
			{ range = 30, curses = { { "expose", 0.2, 8 } } },
		},
		{
			"Feast",
			"Tear into your enemies. 30% of the damage comes back to you as health.",
			"sweep",
			{ "claws1", "claws4" },
			{ drain = 0.3 },
		},
		{
			"Wild Hunt",
			"Three spirit beasts run down everything ahead and keep attacking for 10 seconds.",
			"wave",
			{ "claws3", "claws4" },
			{
				range = 42,
				width = 10,
				linger = { kind = "beast", summons = 3, time = 10, every = 1, radius = 30, share = 0.6 },
			},
		},
	},

	-- healer: rain and springs that mend over time, bubbles that soak blows, blessings for the group
	undra = {
		{
			"Salt Spray",
			"Throw a fan of salt water. Enemies it hits move 25% slower for 3 seconds.",
			"fan",
			{ "staff1" },
			{ curses = { { "slow", 0.25, 3 } } },
		},
		{
			"Healing Rain",
			"Rain falls around you for 6 seconds. It heals you and every ally in it each second.",
			"rain",
			{ "staff3" },
			{
				ahead = 0,
				power = 0.5,
				linger = { kind = "rain", time = 6, every = 1, radius = 16, heal = 0.06, share = 0.5 },
			},
		},
		{
			"Bubble Shell",
			"Bubbles push enemies away and shield you and your allies. Each shield is worth 25% of your health.",
			"burst",
			{ "staff3" },
			{ push = 10, power = 0.5, team = true, shield = 0.25 },
		},
		{
			"Undertow",
			"Pull every enemy around you in. They move 30% slower for 4 seconds.",
			"vortex",
			{ "staff2" },
			{ pull = 14, curses = { { "slow", 0.3, 4 } } },
		},
		{
			"Lotus Spring",
			"A water lotus opens under you and heals you and your allies. For 8 seconds it keeps healing whoever stands in it.",
			"burst",
			{ "staff3" },
			{
				power = 0.4,
				team = true,
				heal = 0.1,
				linger = { kind = "spring", time = 8, every = 1, radius = 12, heal = 0.07, share = 0.3 },
			},
		},
		{
			"Tidal Blessing",
			"Water washes over you and your allies. It heals 25% of your health, and you all take 25% less damage for 8 seconds.",
			"burst",
			{ "staff2" },
			{ power = 0.4, team = true, heal = 0.25, buffs = { { "armor", 0.25, 8 } } },
		},
		{
			"Tidal Wave",
			"A wall of water that pushes enemies away.",
			"wave",
			{ "staff2", "staff1" },
			{ push = 16, width = 11, range = 36 },
		},
		{
			"Geyser Line",
			"A line of geysers bursts out of the ground. Enemies they hit take 15% more damage for 6 seconds.",
			"spikes",
			{ "staff1", "staff2" },
			{ curses = { { "expose", 0.15, 6 } } },
		},
		{
			"Pearl Cage",
			"Shells close over the enemies around you. They are stunned for 2.5 seconds.",
			"burst",
			{ "staff3" },
			{ stun = 2.5, power = 0.6, range = 15 },
		},
		{
			"Moonlit Deluge",
			"A great wave falls from the sky and stuns enemies. You and allies near you heal 40% and get a shield worth 25% of your health.",
			"meteor",
			{ "staff2", "staff3" },
			{ range = 22, stun = 1.5, team = true, heal = 0.4, shield = 0.25 },
		},
	},

	-- dark mage: poison that stacks, curses that weaken and expose, rot that stays on the ground
	noxling = {
		{
			"Widow's Crescent",
			"Throw a poisoned crescent. Up to three of your poisons can work on an enemy at once.",
			"wave",
			{ "scythe1" },
			{ burn = 0.3, stack = 3 },
		},
		{
			"Ill Omen",
			"A dark bolt with strong poison. Enemies it hits deal 15% less damage for 4 seconds.",
			"lance",
			{ "scythe2" },
			{ burn = 0.6, stack = 3, curses = { { "weaken", 0.15, 4 } } },
		},
		{
			"Soul Sip",
			"A wide swing. 30% of the damage comes back to you as health.",
			"sweep",
			{ "scythe1" },
			{ drain = 0.3 },
		},
		{
			"Harvest Moon",
			"Huge spinning cuts. Every cut poisons, up to three times at once.",
			"spin",
			{ "scythe3", "scythe3" },
			{ range = 16, burn = 0.3, stack = 3 },
		},
		{
			"Nightmare Garden",
			"Black thorns grow in a line and poison enemies. They take 15% more damage for 6 seconds.",
			"spikes",
			{ "scythe2" },
			{ burn = 0.5, stack = 3, curses = { { "expose", 0.15, 6 } } },
		},
		{
			"Gravepull",
			"Cold hands pull every enemy around you in.",
			"vortex",
			{ "scythe2", "scythe1" },
			{ pull = 14 },
		},
		{
			"Plague Cloud",
			"A cloud of poison surrounds you for 6 seconds. Enemies inside are poisoned and move 30% slower.",
			"burst",
			{ "scythe2", "scythe1" },
			{
				power = 0.6,
				burn = 0.3,
				stack = 3,
				linger = {
					kind = "plague",
					time = 6,
					every = 1,
					radius = 14,
					share = 0.6,
					curses = { { "slow", 0.3, 1.5 } },
				},
			},
		},
		{
			"Withering Hex",
			"Curse every enemy around you. For 6 seconds they deal 30% less damage, move 30% slower and take 15% more damage.",
			"burst",
			{ "scythe3" },
			{
				power = 0.7,
				curses = { { "weaken", 0.3, 6 }, { "slow", 0.3, 6 }, { "expose", 0.15, 6 } },
			},
		},
		{
			"Bone Debt",
			"Spirits stand around you. You take 40% less damage for 6 seconds, and part of the damage you deal comes back as health.",
			"burst",
			{ "scythe3" },
			{ guard = 6, drain = 0.2, power = 0.7 },
		},
		{
			"Black Eclipse",
			"The moon falls on your enemies. For 6 seconds everything it catches takes 30% more damage and deals 30% less.",
			"meteor",
			{ "scythe1", "scythe3" },
			{
				range = 22,
				burn = 0.5,
				stack = 3,
				curses = { { "expose", 0.3, 8 }, { "weaken", 0.3, 8 } },
				linger = { kind = "plague", time = 6, every = 1, radius = 16, share = 0.35 },
			},
		},
	},

	-- music support: songs that make the whole group stronger, faster and harder to hurt
	melodin = {
		{
			"Sour Note",
			"A chord so wrong that it pushes enemies back. They deal 15% less damage for 4 seconds.",
			"fan",
			{ "lute1" },
			{ push = 8, curses = { { "weaken", 0.15, 4 } } },
		},
		{
			"Twirl",
			"One quick spin that hits everyone around you with your fan.",
			"spin",
			{ "lute3" },
			{},
		},
		{
			"Battle Hymn",
			"Play a battle song. You and allies near you deal 15% more damage for 12 seconds.",
			"burst",
			{ "lute1" },
			{ power = 0.4, team = true, buffs = { { "damage", 0.15, 12 } } },
		},
		{
			"Arrow of Song",
			"A sharp note that flies through every enemy in a line.",
			"lance",
			{ "lute2", "lute1" },
			{ range = 34 },
		},
		{
			"Whirling Reel",
			"Dance through the crowd and hit everyone on the beat.",
			"rush",
			{ "lute3", "lute3" },
			{ lunge = 60, range = 20 },
		},
		{
			"Chorus",
			"A choir joins in. You and allies near you heal 30%.",
			"burst",
			{ "lute1", "lute4" },
			{ heal = 0.3, power = 0.5, team = true },
		},
		{
			"Lullaby",
			"Every enemy who hears it is stunned for 2.5 seconds.",
			"burst",
			{ "lute2", "lute4" },
			{ stun = 2.5, power = 0.6, range = 17 },
		},
		{
			"Allegro",
			"A quick, bright tune. For 10 seconds the combo of you and allies near you is 25% faster, and you all run 15% faster.",
			"spin",
			{ "lute3" },
			{ power = 0.4, team = true, buffs = { { "haste", 0.25, 10 }, { "speed", 0.15, 10 } } },
		},
		{
			"Ballad of Stone",
			"A slow, steady song rings around you for 8 seconds. Allies inside take 30% less damage and heal a little every second.",
			"burst",
			{ "lute2" },
			{
				power = 0.4,
				linger = {
					kind = "song",
					time = 8,
					every = 1,
					radius = 16,
					heal = 0.025,
					share = 0.3,
					buffs = { { "armor", 0.3, 1.5 } },
				},
			},
		},
		{
			"Grand Finale",
			"Every song you know at once. Notes rain on your enemies. You and allies near you heal 30%, and for 12 seconds deal 25% more damage with a 25% faster combo.",
			"rain",
			{ "lute1", "lute2", "lute4" },
			{
				waves = 5,
				range = 20,
				team = true,
				heal = 0.3,
				buffs = { { "damage", 0.25, 12 }, { "haste", 0.25, 12 } },
			},
		},
	},

	-- tank: stone shields, a group that takes less damage, ground that will not stop shaking
	terran = {
		{
			"Shield Bash",
			"Hit enemies with your shield and stun them for 1 second.",
			"rush",
			{ "sword_shield2" },
			{ stun = 1, lunge = 40, range = 14, power = 0.85 },
		},
		{
			"Boulder Cut",
			"Cut the ground and throw the pieces at your enemies.",
			"wave",
			{ "sword_shield1" },
			{},
		},
		{
			"Stone Skin",
			"Rock covers you. You get a shield worth 25% of your health and take 20% less damage for 10 seconds.",
			"burst",
			{ "sword_shield2" },
			{ power = 0.5, shield = 0.25, buffs = { { "armor", 0.2, 10 } } },
		},
		{
			"Shieldquake",
			"Jump and land shield first. Enemies around you are stunned for 1.2 seconds.",
			"slam",
			{ "sword_shield2", "sword_shield3" },
			{ leap = 44, stun = 1.2, range = 16, power = 0.85 },
		},
		{
			"Landslide",
			"Cut, bash and thrust, each one stronger than the last. Enemies take 15% more damage for 6 seconds.",
			"sweep",
			{ "sword_shield1", "sword_shield2", "sword_shield3" },
			{ push = 5, curses = { { "expose", 0.15, 6 } } },
		},
		{
			"Earthquake",
			"Shake the ground for 5 seconds. Enemies on it take damage, move 40% slower and keep stumbling.",
			"slam",
			{ "sword_shield3" },
			{
				range = 16,
				linger = {
					kind = "quake",
					time = 5,
					every = 1,
					radius = 16,
					share = 0.6,
					stun = 0.4,
					curses = { { "slow", 0.4, 1.5 } },
				},
			},
		},
		{
			"Mountain's Oath",
			"Raise your shield. You and allies near you get a shield worth 15% of your health and take 15% less damage for 10 seconds.",
			"burst",
			{ "sword_shield1" },
			{ power = 0.4, team = true, shield = 0.15, buffs = { { "armor", 0.15, 10 } } },
		},
		{
			"Raise the Ramparts",
			"Stone walls burst from the ground and push enemies away.",
			"spikes",
			{ "sword_shield3" },
			{ push = 14, width = 8, range = 32 },
		},
		{
			"Good Soil",
			"The earth hurts enemies around you and heals you for 22% of your health.",
			"burst",
			{ "sword_shield1" },
			{ heal = 0.22, power = 0.6 },
		},
		{
			"Fall of the Mountain",
			"A mountain falls on your enemies and stuns them. The ground shakes for 5 seconds, and you get a shield worth 50% of your health.",
			"meteor",
			{ "sword_shield1", "sword_shield3" },
			{
				range = 23,
				stun = 2,
				shield = 0.5,
				linger = {
					kind = "quake",
					time = 5,
					every = 1,
					radius = 20,
					share = 0.3,
					stun = 0.4,
					curses = { { "slow", 0.4, 1.5 } },
				},
			},
		},
	},

	-- smith and gadgets, tanky: heavy hammer blows, turrets that fight for you, iron plating
	forgekin = {
		{
			"Anvil Drop",
			"Jump and slam your hammer down where you land.",
			"slam",
			{ "hammer2" },
			{ leap = 50, range = 12 },
		},
		{
			"Nail Storm",
			"Knock a box of hot nails into the air. They burn the enemies they hit.",
			"fan",
			{ "hammer1" },
			{ burn = 0.3 },
		},
		{
			"Iron Plating",
			"Bolt plates onto yourself. You get a shield worth 30% of your health and take 20% less damage for 8 seconds.",
			"burst",
			{ "hammer1" },
			{ power = 0.5, shield = 0.3, buffs = { { "armor", 0.2, 8 } } },
		},
		{
			"Sparkthrower",
			"Hit the ground and send sparks along it.",
			"spikes",
			{ "hammer2" },
			{},
		},
		{
			"Spark Turret",
			"Build a turret. It shoots the nearest enemy for 12 seconds.",
			"slam",
			{ "hammer2" },
			{
				range = 10,
				power = 1,
				linger = { kind = "turret", summons = 1, time = 12, every = 0.8, radius = 34, share = 0.85 },
			},
		},
		{
			"Patch Kit",
			"Hit yourself with the small hammer. Strangely, it heals 20% of your health.",
			"burst",
			{ "hammer1" },
			{ heal = 0.2, power = 0.6 },
		},
		{
			"Full Steam",
			"Pull the lever and spin with your hammer, hitting everything around you.",
			"spin",
			{ "hammer3", "hammer3" },
			{ range = 16 },
		},
		{
			"Magnet Core",
			"Switch on a magnet that pulls every enemy around you in.",
			"vortex",
			{ "hammer1", "hammer2" },
			{ pull = 15 },
		},
		{
			"Overcharge",
			"Let the steam out. It stuns enemies, you take 40% less damage for 5 seconds, and your combo is 25% faster for 8 seconds.",
			"burst",
			{ "hammer2" },
			{ stun = 1.5, guard = 5, power = 0.8, buffs = { { "haste", 0.25, 8 } } },
		},
		{
			"Worldsplitter",
			"A hammer the size of a house falls. Then two heavy turrets shoot enemies for 12 seconds.",
			"meteor",
			{ "hammer1", "hammer3" },
			{
				range = 23,
				stun = 1.5,
				linger = { kind = "turret", summons = 2, time = 12, every = 0.8, radius = 36, share = 0.5 },
			},
		},
	},
}

local Attacks = {
	rows = rows,
	elements = ELEMENTS,
	weapons = WEAPONS,
	WAVE_GAP = WAVE_GAP,
}

function Attacks.idOf(race: string, name: string): string
	local plain = string.gsub(string.gsub(string.lower(name), "[^%w%s]", ""), "%s+", "_")
	return `{race}_{plain}`
end

local function effects(list: { { any } }?): { { stat: string, amount: number, time: number } }?
	if not list then
		return nil
	end
	local out = {}
	for _, e in list do
		table.insert(out, { stat = e[1], amount = e[2], time = e[3] })
	end
	return out
end

-- adds every attack to the moves, timed by the weapon swings it is made of
function Attacks.fill(moves: { [string]: any })
	for race, list in rows do
		for rank, row in list do
			local extra = row[5]
			if extra.made then
				continue
			end
			local form = FORMS[row[3]]
			local clock, parts, hits = 0, {}, {}
			local open = 0
			for _, name in row[4] do
				local swing = moves[name]
				table.insert(parts, { swing = name, at = clock, speed = SPEED })
				for _, moment in { swing.hit, table.unpack(swing.again or {}) } do
					table.insert(hits, clock + moment / SPEED)
				end
				open = clock + swing.open / SPEED
				clock = open
			end
			local last = moves[row[4][#row[4]]]
			local range, width = extra.range or form.range, extra.width or form.width
			local ahead = extra.ahead or form.ahead or 0
			local power = POWER[rank] * (extra.power or 1) * (RACE_POWER[race] or 1)
			local linger = extra.linger
			if linger then
				linger = table.clone(linger)
				linger.buffs, linger.curses = effects(linger.buffs), effects(linger.curses)
			end
			-- what keeps burning is part of the same damage, not more on top
			local burnt = extra.burn or 0
			moves[Attacks.idOf(race, row[1])] = {
				multiplier = power / (1 + burnt),
				cooldown = COOLDOWN[rank],
				mana = MANA[rank],
				range = if width then math.sqrt(range * range + width * width) else range,
				duration = parts[#parts].at + last.duration / SPEED,
				open = open,
				hit = table.remove(hits, 1),
				again = if #hits > 0 then hits else nil,
				waves = extra.waves,
				shape = if width
					then { kind = "line", halfWidth = width, front = range, back = if extra.dash then 4 else 1 }
					elseif form.arc then { kind = "arc" }
					else { kind = "sphere", ahead = if ahead > 0 then ahead else nil },
				element = ELEMENTS[race],
				burn = if extra.burn then { multiplier = power * burnt / (1 + burnt), duration = 4 } else nil,
				heal = extra.heal,
				drain = extra.drain,
				pull = extra.pull or (if extra.push then -extra.push else nil),
				stun = extra.stun,
				guard = extra.guard,
				dash = extra.dash,
				leap = extra.leap,
				lunge = extra.lunge,
				form = row[3],
				parts = parts,
				team = extra.team,
				shield = extra.shield,
				buffs = effects(extra.buffs),
				curses = effects(extra.curses),
				stack = extra.stack,
				linger = linger,
				ultimate = if rank == #list then true else nil,
				stamina = if rank == #list then ULTIMATE_STAMINA else nil,
			}
		end
	end
end

return Attacks
