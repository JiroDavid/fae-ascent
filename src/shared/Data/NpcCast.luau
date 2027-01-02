--!strict
-- the interactable NPCs: who they are, where they stand, what they say. Looks live in NpcLooks (generated from
-- art/npc_cast.json), the outfit kit in NpcKitData, race notes in RaceDesign. Ambient townsfolk come later.

export type Named = {
	id: string,
	name: string,
	title: string,
	home: string,
	role: string, -- "trainer", "quest" (the quest chain in Quests/NpcService) or "talk"
	teaches: string?,
	post: string?, -- a marker part (Forge TrainerPosts) that wins over pos when it exists
	postOffset: Vector3?, -- in the marker's own frame (X right, -Z its facing), to stand clear of props on the post
	faceToward: Vector3?, -- a world point the NPC faces at rest, overriding the marker's and yaw's facing
	pos: Vector3, -- feet position; snapped to the ground at spawn
	yaw: number,
	lines: { string },
}

local function facing(from: Vector3, to: Vector3): number
	local d = to - from
	return math.atan2(-d.X, -d.Z)
end

local FORGE_DOCK = Vector3.new(1611, 6, -3125)
-- points on EmberWay a little dockward of a yard, so its trainer greets players walking up from the landing
local EMBERWAY_BELOW_EMBER = Vector3.new(1933.2, 0, -3681.7)
local EMBERWAY_BELOW_EARTH = Vector3.new(1708.4, 0, -3292.0)

local Cast = {}

Cast.named = {
	-- Forge Mountains: trainers on the dock-to-stair route
	{
		id = "hilda",
		name = "Hilda Emberhand",
		title = "Ember Trainer",
		home = "forge",
		role = "trainer",
		teaches = "Ember Cleave",
		post = "TrainerPost_Ember",
		faceToward = EMBERWAY_BELOW_EMBER,
		pos = Vector3.new(2008.3, 55.8, -3689.2),
		yaw = facing(Vector3.new(2008, 0, -3689), FORGE_DOCK),
		lines = {
			"Mind the sparks. Every blade on this street was quenched in the mountain's own fire.",
			"Cindren blood runs hot. I teach Ember Cleave: put the forge's heat into the edge, then let it go.",
			"Bring me ore from the deep vents and a steady arm, and I will show you what a hammer can sing.",
		},
	},
	{
		id = "brannoc",
		name = "Captain Brannoc",
		title = "Gate Warden",
		home = "forge",
		role = "trainer",
		teaches = "Iron Plating",
		post = "TrainerPost_QuestBoard",
		pos = Vector3.new(1658.3, 11, -3248.1),
		yaw = facing(Vector3.new(1658, 0, -3248), FORGE_DOCK),
		lines = {
			"Fresh off the boat? The board behind me holds the Forge's bounties. Read it, then come back armoured.",
			"The Ember Gate has never fallen. I teach Iron Plating: bolt it on, plant your feet and let the blow break on you.",
			"Up the stair lies the caldera. Keep your blade drawn and your feet off the slag.",
		},
	},
	{
		id = "tamsin",
		name = "Old Tamsin",
		title = "Smithing Trainer",
		home = "forge",
		role = "trainer",
		teaches = "Smithing",
		post = "TrainerPost_Smithing",
		postOffset = Vector3.new(-2.8, 0, -0.8),
		pos = Vector3.new(1784.3, 34.5, -3555.2),
		yaw = facing(Vector3.new(1784, 0, -3555), FORGE_DOCK),
		lines = {
			"Nails, hinges, rivets, rune-pins. If it is iron, I have it or I can get it.",
			"I teach smithing to anyone with patience: mending, tempering, setting a rune-pin true.",
			"The young ones want glowing swords. Glow is easy. Balance is the hard part.",
		},
	},
	{
		id = "grenmar",
		name = "Grenmar Stoneward",
		title = "Earth Trainer",
		home = "forge",
		role = "trainer",
		teaches = "Raise the Ramparts",
		post = "TrainerPost_Earth",
		faceToward = EMBERWAY_BELOW_EARTH,
		pos = Vector3.new(1791.8, 18.3, -3301.5),
		yaw = facing(Vector3.new(1791, 0, -3301), FORGE_DOCK),
		lines = {
			"Feel that? The mountain already listens to you. You just have not asked it anything yet.",
			"I teach Raise the Ramparts. Stamp, lift, hold. A wall of living rock between you and whatever comes.",
			"Step into the ring when you are ready. We start with one stone and end with a rampart.",
		},
	},
	{
		id = "dorrik",
		name = "Dorrik Slagkeel",
		title = "Ferryman of the Forge",
		home = "forge",
		role = "talk",
		pos = Vector3.new(1565.4, 8.4, -3035.3),
		yaw = -0.494,
		lines = {
			"Hammer's head down because it's finished working. I'm not. Where to?",
			"Bell's square. Round ones crack in this heat. Ask me how I know.",
		},
	},

	-- Moonmere
	{
		id = "selune",
		name = "Selune",
		title = "Teahouse Keeper",
		home = "moon",
		role = "talk",
		pos = Vector3.new(2234.93, 10.67, 5253.92),
		faceToward = Vector3.new(2232.9, 0, 5263.7),
		yaw = 0.2,
		lines = {
			"Sit, traveller. Moon-leaf tea steadies the hand that casts.",
			"When the lanterns float on the lake, the old spells listen closer.",
			"A mage who cannot hold a blade is half a guardian. A blade without a spell, the other half.",
		},
	},
	{
		id = "ondo",
		name = "Ondo",
		title = "Night Fisher",
		home = "moon",
		role = "talk",
		pos = Vector3.new(2355.15, 4.06, 5154.34),
		yaw = 1.634,
		lines = {
			"Shh. The silverfin only bite when the water holds the moon still.",
			"My grandmother fished a sword out of this lake once. Still humming when she cleaned it.",
		},
	},
	{
		id = "kaida",
		name = "Kaida",
		title = "Shadow Trainer",
		home = "moon",
		role = "trainer",
		teaches = "Blackglass Rush",
		post = "TrainerPost_Shadow",
		pos = Vector3.new(2043.8, 11.9, 5261.5),
		yaw = -2.06,
		lines = {
			"This dojo keeps the shadow arts. Step lightly on the boards.",
			"Umbral learn to vanish before they learn to strike. I teach Blackglass Rush: one breath in the dark, then straight through them.",
			"The moon-blade in the stone chooses its bearer. It has not chosen in a long while.",
		},
	},
	{
		id = "nerin",
		name = "Old Nerin",
		title = "Ferryman of Mirror Lake",
		home = "moon",
		role = "talk",
		pos = Vector3.new(2403.5, 4.6, 3709.1),
		yaw = 0,
		lines = {
			"Look down. The lake shows the boat before the mist shows it to you.",
			"Ondo and I share this water. He takes the fish. I take whoever scares them.",
		},
	},
	{
		id = "shiori",
		name = "Shiori",
		title = "Ferrywoman of Moonmere",
		home = "moon",
		role = "talk",
		pos = Vector3.new(2123.5, 4.6, 5127.9),
		yaw = 3.142,
		lines = {
			"New moon, half moon, full moon. Walk my pier to its end and a month has passed.",
			"The bell hangs from a moon-blade. It was drawn once. The tide has not come as high since.",
		},
	},

	-- Elderwood
	{
		id = "fennick",
		name = "Fennick Greenhollow",
		title = "Gardener",
		home = "elder",
		role = "talk",
		pos = Vector3.new(-5117.85, 32.6, 777.34),
		yaw = 1.794,
		lines = {
			"Talk to the roots and they grow straighter. Sounds silly. Works.",
			"Every potion in the herb halls starts in a bed like this one.",
		},
	},
	{
		id = "lyra",
		name = "Lyra Thistledown",
		title = "Herbalist",
		home = "elder",
		role = "talk",
		pos = Vector3.new(-5294.66, 47.33, 801.04),
		yaw = -1.655,
		lines = {
			"Gold-leaf draughts mend cuts, moss tonics mend spirits. Choose wisely.",
			"Swordsmen come for salves, mages for focus. Everyone leaves smelling of mint.",
		},
	},
	{
		id = "sylvan",
		name = "Warden Sylvan",
		title = "Wind Trainer",
		home = "elder",
		role = "trainer",
		teaches = "Skylark Thrust",
		pos = Vector3.new(-4413.5, 12.4, -8),
		yaw = -1.571,
		lines = {
			"Welcome to Elderwood. Every path into the forest starts at this dock, and I watch them all.",
			"Zephyrin feet barely touch the ground. I teach Skylark Thrust: ride the wind for three strides, point first.",
			"The world tree keeps its blade-leaves sharp. Do not climb carelessly.",
		},
	},
	{
		id = "wenna",
		name = "Wenna Reedlight",
		title = "Ferrywoman of Elderwood",
		home = "elder",
		role = "talk",
		pos = Vector3.new(-4206.4, 8.5, 3.9),
		yaw = 1.571,
		lines = {
			"The post grew around the blade, not the other way. We only hung the bell on it.",
			"Mind the moss. It was here before the dock, and it will tell you so.",
		},
	},

	-- Aster
	{
		id = "varro",
		name = "Sergeant Varro",
		title = "Drill Master",
		home = "aster",
		role = "talk",
		pos = Vector3.new(720.6, 223.02, -217.0),
		yaw = -1.571,
		lines = {
			"Feet first, then the blade. A swing without footing is a gift to your enemy.",
			"Aster stands because sword and spell stand together. Train both.",
		},
	},
	{
		id = "mirelle",
		name = "Archivist Mirelle",
		title = "Magic Academy",
		home = "aster",
		role = "talk",
		pos = Vector3.new(-258.2, 137, 33),
		faceToward = Vector3.new(-262, 137, 18),
		yaw = 2.075,
		lines = {
			"Runes are only words. It is the will behind them that cuts.",
			"Our founders etched their spells onto blades so the two could never be parted.",
		},
	},
	{
		id = "osric",
		name = "Osric",
		title = "Gatewarden",
		home = "aster",
		role = "talk",
		pos = Vector3.new(678.99, 222.33, -50.0),
		yaw = 2.138,
		lines = {
			"Welcome to the high quarter. Keep the peace and the peace keeps you.",
			"Forge, wood and moon, they all pass this gate. They used to come to trade. Now they come to climb.",
		},
	},
	{
		id = "bessa",
		name = "Bessa",
		title = "Baker",
		home = "aster",
		role = "talk",
		pos = Vector3.new(239.0, 141.45, -241.6),
		yaw = -1.985,
		lines = {
			"Fresh rune-rolls, still warm from the hearth stone.",
			"Even heroes need breakfast. Especially heroes.",
		},
	},
	{
		id = "corin",
		name = "Corin Hale",
		title = "Ferryman of Aster",
		home = "aster",
		role = "talk",
		pos = Vector3.new(-1206.6, 4.4, 539.1),
		yaw = 0,
		lines = {
			"Ring the bell on the longsword and I'll bring her in. No fare. Aster pays me in rune-rolls.",
			"That's a blade on the bow, not a figurehead. Mist won't move for wood.",
		},
	},

	-- the quest chain (Quests.luau, NpcService): names and greetings come from Npcs.luau
	{
		id = "guide",
		name = "",
		title = "Guide",
		home = "aster",
		role = "quest",
		pos = Vector3.new(300, 173.4, 22),
		yaw = math.pi,
		lines = {},
	},
	{
		id = "blacksmith",
		name = "",
		title = "Blacksmith",
		home = "aster",
		role = "quest",
		pos = Vector3.new(282, 173.4, 30),
		yaw = facing(Vector3.new(282, 0, 30), Vector3.new(300, 0, 60)),
		lines = {},
	},
	{
		id = "cook",
		name = "",
		title = "Cook",
		home = "aster",
		role = "quest",
		pos = Vector3.new(318, 173.4, 30),
		yaw = facing(Vector3.new(318, 0, 30), Vector3.new(300, 0, 60)),
		lines = {},
	},
	{
		id = "broker",
		name = "",
		title = "No Sign",
		home = "aster",
		role = "quest",
		-- the alley beside the harbour warehouse, in the shade of the wall
		pos = Vector3.new(-876, 109.8, 76),
		yaw = facing(Vector3.new(-876, 0, 76), Vector3.new(-868, 0, 110)),
		lines = {},
	},
	{
		id = "tower_keeper",
		name = "",
		title = "Tower Keeper",
		home = "aster",
		role = "quest",
		-- beside the tower gate (Data/TowerGate), out of the way of whoever looks through its bars
		pos = Vector3.new(301.5, 143.1, -315),
		yaw = facing(Vector3.new(301.5, 0, -315), Vector3.new(306, 0, -270)),
		lines = {},
	},
	{
		id = "elf_elder",
		name = "",
		title = "Elder",
		home = "elder",
		role = "quest",
		-- under the big tree on the street, in sight of whoever comes up from the dock
		pos = Vector3.new(-5238.5, 47.4, 772),
		yaw = facing(Vector3.new(-5238.5, 0, 772), Vector3.new(-5228, 0, 792)),
		lines = {},
	},
	{
		id = "flight_master",
		name = "",
		title = "Windwarden",
		home = "elder",
		role = "quest",
		pos = Vector3.new(-4414, 8.7, 9),
		yaw = -1.571,
		lines = {},
	},
	{
		id = "elf_weaver",
		name = "",
		title = "Weaver",
		home = "elder",
		role = "quest",
		pos = Vector3.new(-5312, 47, 784),
		yaw = -1.655,
		lines = {},
	},
} :: { Named }

Cast.byId = {} :: { [string]: Named }
for _, n in Cast.named do
	Cast.byId[n.id] = n
end

return Cast
