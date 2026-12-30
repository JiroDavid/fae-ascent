--!strict
-- what the six block people of the game wear, do and hold, and who of them is drawn. Pure, the server dresses by it
-- (Services/NpcRigService) and the client moves by it (client/NpcBlocks). docs/combat/BLOCK_NPC.md
local NpcBlocks = {}

-- studs from the eye: nobody is drawn further off than FAR, beyond FULL only every second frame, never more than MAX
NpcBlocks.FAR, NpcBlocks.FULL, NpcBlocks.MAX = 90, 45, 24
-- seconds from one clip into the next
NpcBlocks.BLEND = 0.35
-- how far over a player's head turns theirs, radians
NpcBlocks.NEAR = 14
NpcBlocks.YAW, NpcBlocks.PITCH = math.rad(70), math.rad(20)

-- clothes that stand off a six block body are swapped for close ones, or left off
NpcBlocks.SLIM = {
	Robe = { "Tabard", "Sash" },
	LongCoat = { "Vest", "Sash" },
	Kimono = { "Vest", "Sash" },
	Dress = { "Vest", "Sash" },
	TatteredSkirt = { "Sash" },
	Faulds = { "StudBelt" },
	Cloak = {},
	CapeLong = {},
	OrbCharm = {},
	Mantle = {},
	FlowScarf = {},
	Pauldrons = {},
	PauldronBig = {},
	Cowl = { "HoodScarf" },
	MageHat = { "Headwrap" },
	WitchHat = { "Headwrap" },
	TopHat = { "Headwrap" },
	StrawHat = { "Headwrap" },
} :: { [string]: { string } }

-- kit pieces that are in a hand
NpcBlocks.HANDHELD = {
	Tome = true,
	Lantern = true,
	Tongs = true,
	Peel = true,
	Basket = true,
	Rod = true,
	Scroll = true,
	Teapot = true,
	Ladle = true,
	Broom = true,
	Pickaxe = true,
	SmithHammer = true,
	Hoe = true,
	Handbell = true,
} :: { [string]: boolean }

local NAMED: { [string]: string } = {
	hilda = "smith",
	blacksmith = "smith",
	osric = "guard",
	flight_master = "guard",
	elf_weaver = "read",
	lyra = "read",
	dorrik = "drink",
	ondo = "fish",
	cook = "stir",
	bessa = "lean",
	selune = "sit",
	nerin = "sit",
	tamsin = "sit",
}
local JOB: { [string]: string } = {
	smith = "smith",
	sweeper = "sweep",
	guard = "guard",
	scholar = "read",
	student = "read",
	porter = "carry",
	apprentice = "carry",
	fisher = "fish",
	gardener = "garden",
	weaver = "weave",
	musician = "lute",
	dancer = "dance",
	crier = "crier",
	lanternlighter = "lantern",
	miner = "mine",
	merchant = "lean",
	keeper = "lean",
}
NpcBlocks.ACTIVITIES = {
	"stand",
	"look",
	"smith",
	"sweep",
	"lean",
	"carry",
	"sit",
	"guard",
	"read",
	"drink",
	"fish",
	"garden",
	"weave",
	"lute",
	"drum",
	"dance",
	"crier",
	"call",
	"lantern",
	"mine",
	"stir",
}
-- the hand tool of Data/NpcTools each of them holds
NpcBlocks.TOOL = {
	smith = "hammer",
	sweep = "broom",
	carry = "crate",
	read = "book",
	drink = "mug",
	fish = "rod",
	garden = "trowel",
	weave = "basket",
	crier = "handbell",
	lantern = "lantern",
	mine = "pickaxe",
	stir = "ladle",
} :: { [string]: string }
-- what is in the other hand
NpcBlocks.ALSO = { stir = "bowl" } :: { [string]: string }
-- what hangs on the body itself
NpcBlocks.WORN = { drum = "drum" } :: { [string]: string }
-- these need something of the place within reach (server/Services/NpcPlaces); without it they do `else`
type Need = { kind: string, else_: string }
local NEEDS: { [string]: Need } = {
	smith = { kind = "anvil", else_ = "stand" },
	lean = { kind = "counter", else_ = "stand" },
	sit = { kind = "seat", else_ = "stand" },
	mine = { kind = "rock", else_ = "stand" },
}
-- a trade without its place still does what it did: a merchant cries his wares, a keeper keeps watch
local WITHOUT: { [string]: string } = { merchant = "call", keeper = "look", innkeeper = "look" }
-- these do not turn their bodies to somebody, it would take their feet or hands off what they touch
NpcBlocks.FIXED =
	{ smith = true, sweep = true, lean = true, sit = true, garden = true, mine = true, fish = true } :: { [string]: boolean }
-- how much of the head turn is left while the eyes are on something
NpcBlocks.LOOK = {
	smith = 0.35,
	sweep = 0.6,
	read = 0.45,
	drink = 0.4,
	garden = 0.3,
	weave = 0.45,
	mine = 0.3,
	dance = 0.4,
	stir = 0.5,
} :: { [string]: number }

function NpcBlocks.activity(id: string, job: string?): string
	return NAMED[id] or JOB[job or ""] or "stand"
end

-- what this activity needs of the place
function NpcBlocks.need(activity: string): string?
	local need = NEEDS[activity]
	return need and need.kind
end

-- what he does when the place has nothing of the kind
function NpcBlocks.without(activity: string, job: string?): string
	local need = NEEDS[activity]
	return WITHOUT[job or ""] or (need and need.else_) or "stand"
end

-- what each race is known by, added where a look has none of it
type Feature = { has: string, piece: string }
local RACE: { [string]: { Feature } } = {
	Cindren = { { has = "Horns", piece = "HornsSweep" } },
	Terran = { { has = "Horns", piece = "HornsSweep" } },
	Forgekin = { { has = "Goggles", piece = "GogglesUp" } },
	Zephyrin = { { has = "Ears", piece = "EarsElfLong" } },
	Felyn = { { has = "Ears", piece = "EarsCatBig" }, { has = "Tail", piece = "TailCat" } },
	Melodin = { { has = "Ears", piece = "EarsCatBig" } },
	Undra = { { has = "Coral", piece = "CoralCrown" } },
	Noxling = { { has = "Horns", piece = "HornsRam" } },
	Umbral = { { has = "Hood", piece = "HoodScarf" } },
}
local HAIR: { [string]: string } = {
	Cindren = "HairSpikyBack",
	Terran = "HairCrop",
	Forgekin = "HairMessy",
	Zephyrin = "HairSwept",
	Felyn = "HairMane",
	Melodin = "HairBob",
	Undra = "HairFlowing",
	Noxling = "HairShaggy",
	Umbral = "HairSwept",
}
NpcBlocks.RACES = RACE
local EXTRA: { [string]: string } = { horns = "Horns", coral = "Coral", tail = "Tail", lute = "Lute" }

local function covers(wear: { string }, extras: { any }, word: string): boolean
	for _, piece in wear do
		if string.find(piece, word, 1, true) then
			return true
		end
	end
	for _, e in extras do
		if EXTRA[e.kind] == word then
			return true
		end
	end
	return false
end

-- the look of Data/NpcLooks as it is for a six block body that does this. The table that comes in is not touched
function NpcBlocks.look(look: any, activity: string): any
	local tool = NpcBlocks.TOOL[activity]
	local both = tool == "broom"
		or tool == "crate"
		or tool == "book"
		or tool == "pickaxe"
		or NpcBlocks.ALSO[activity] ~= nil
	-- on a counter, in a lap, on strings or in the dance the hands are empty
	local free = tool ~= nil
		or activity == "lean"
		or activity == "sit"
		or activity == "lute"
		or activity == "drum"
		or activity == "dance"
		or activity == "call"
		or activity == "guard"
	local pole: any = nil
	local wear: { string } = {}
	local taken: { [string]: boolean } = {}
	local function add(piece: string)
		if not taken[piece] then
			taken[piece] = true
			table.insert(wear, piece)
		end
	end
	for _, piece in look.wear do
		-- a free hand may keep what it has, a working one has the tool in it
		if free and NpcBlocks.HANDHELD[piece] then
			continue
		end
		-- the crate is a tool of its own now
		if piece == "Crate" and tool == "crate" then
			continue
		end
		for _, close in NpcBlocks.SLIM[piece] or { piece } do
			add(close)
		end
	end
	for _, feature in RACE[look.race] or {} do
		local covered = covers(wear, look.extras, feature.has)
		-- a helm is already where the goggles would be
		if not covered and not (feature.has == "Goggles" and taken.Helm) then
			add(feature.piece)
		end
	end
	if not (covers(wear, {}, "Hair") or taken.Helm or taken.HoodScarf or taken.BakerCap or taken.Headwrap) then
		add(HAIR[look.race] or "HairCrop")
	end
	local weapons = {}
	for _, w in look.weapons do
		local inHand = w.part == "RightHand" or w.part == "LeftHand"
		local shield = w.part == "LeftLowerArm"
		-- a guard keeps his own spear or halberd, on the grip the clips move
		if
			activity == "guard"
			and w.part == "RightHand"
			and (string.find(w.kit, "Spear") or string.find(w.kit, "Halberd"))
		then
			pole = w
		elseif not ((free and inHand) or (both and shield)) then
			table.insert(weapons, w)
		end
	end
	local out = table.clone(look)
	-- players are all one size
	out.width, out.height = 1, 1
	out.wear, out.weapons = wear, weapons
	-- and one who has none is given a spear of the same kit
	out.pole = if activity == "guard" then pole or { kit = "WSpear", s = 0.8 } else nil
	return out
end

-- a long thing stays in the right hand: that arm does not wave about in talk
function NpcBlocks.armed(look: any): boolean
	for _, w in look.weapons do
		if w.part == "RightHand" then
			return true
		end
	end
	return false
end

-- the clip for this moment, without the npc_ in front. talk counts the conversations, t is the body's own time
function NpcBlocks.clip(
	activity: string,
	moving: boolean,
	talking: boolean,
	armed: boolean,
	talk: number,
	t: number,
	stand: number,
	look: number
): string
	if moving then
		return if activity == "carry"
			then "walk_carry"
			elseif activity == "guard" then "walk_pole"
			elseif activity == "lantern" then "walk_hold"
			else "walk"
	end
	if activity ~= "stand" then
		return activity
	end
	if talking and not armed then
		return if talk % 2 == 0 then "talk_a" else "talk_b"
	end
	-- most of the time he stands, now and then he has a look round
	return if t % (2 * stand + look) < 2 * stand then "stand" else "look"
end

-- the small life between the loops
NpcBlocks.SMALL = { "stretch", "scratch", "sky" }
-- seconds from one to the next, and how near counts as a neighbour
NpcBlocks.SMALL_MIN, NpcBlocks.SMALL_MAX, NpcBlocks.NEIGHBOUR = 9, 22, 10

-- whether this one may be a free hand's moment: nobody near is in the middle of one
function NpcBlocks.quiet(here: any, others: { any }): boolean
	for _, there in others do
		if (there - here).Magnitude < NpcBlocks.NEIGHBOUR then
			return false
		end
	end
	return true
end

-- what somebody does when a player walks up. standing: in a loop that lets go of the arms. nothing: a nod instead
function NpcBlocks.greeting(home: string?, standing: boolean, armed: boolean): string
	if not standing then
		return "nod"
	end
	-- the Moon isles bow
	if home == "moon" then
		return "bow"
	end
	return if armed then "wave_l" else "wave"
end

-- how fast and from where somebody's clips run, so that no two move in step
function NpcBlocks.pace(seed: number): (number, number)
	return 0.88 + (seed * 7.13 % 1) * 0.24, seed * 97.7
end

-- who is drawn: the nearest MAX that are within FAR. distances: studs from the eye, by whatever names them
function NpcBlocks.choose<K>(distances: { [K]: number }): { [K]: boolean }
	local near: { { who: K, far: number } } = {}
	for who, far in distances do
		if far <= NpcBlocks.FAR then
			table.insert(near, { who = who, far = far })
		end
	end
	table.sort(near, function(a, b)
		return a.far < b.far
	end)
	local out: { [K]: boolean } = {}
	for i = 1, math.min(#near, NpcBlocks.MAX) do
		out[near[i].who] = true
	end
	return out
end

return NpcBlocks
