--!strict
export type Npc = { name: string, greeting: string }

local Npcs: { [string]: Npc } = {
	guide = { name = "Pip the Guide", greeting = "Welcome, traveller. Let's get you a blade." },
	blacksmith = { name = "Dunmar the Smith", greeting = "Bring me materials and I will sharpen that thing." },
	cook = { name = "Mira the Cook", greeting = "An empty stomach loses fights." },
	tower_keeper = { name = "Keeper Olwen", greeting = "The tower gate stays shut until you are ready." },
	elf_elder = { name = "Elder Thessaly", greeting = "Sylvareth remembers every traveller who walked beneath it." },
	flight_master = {
		name = "Aeris the Windwarden",
		greeting = "So you want wings. Climb the trees and learn the height first. Lessons begin soon.",
	},
	tamsin = {
		name = "Old Tamsin",
		greeting = "Three anvils I wore out, and never a strap. Look around, the leather is good.",
	},
	selune = { name = "Selune", greeting = "Sit. The lake is quiet tonight, and the kettle is not." },
	elf_weaver = { name = "Nimwe the Weaver", greeting = "Every bridge up there, my family wove by hand." },
	broker = { name = "Hush", greeting = "I do not know you. That is not an insult. Come back when I do." },
	-- they give work beside the story; without any they only talk (client/NpcTalk.client)
	varro = { name = "Sergeant Varro", greeting = "You are late. Everybody is late. Feet apart." },
	mirelle = { name = "Archivist Mirelle", greeting = "Lower your voice. Some of these books are light sleepers." },
	osric = { name = "Osric", greeting = "They used to come here to trade. Now they come to climb." },
	bessa = { name = "Bessa the Baker", greeting = "Even climbers need breakfast. Especially climbers." },
	corin = { name = "Corin Hale", greeting = "No fare. Aster pays me in rune-rolls." },
	fennick = { name = "Fennick Greenhollow", greeting = "Morning! Or evening. It is all lovely green either way." },
	lyra = { name = "Lyra Thistledown", greeting = "Hold still. No, stiller. I can hear you fidgeting." },
	sylvan = { name = "Warden Sylvan", greeting = "Every path into the forest starts at this dock, and I watch them all." },
	wenna = { name = "Wenna Reedlight", greeting = "Mind the moss. It was here before the dock." },
	hilda = { name = "Hilda Emberhand", greeting = "Mind the sparks, and your manners." },
	brannoc = { name = "Captain Brannoc", greeting = "Off the boat? Mind the quay, and buckle that strap." },
	grenmar = { name = "Grenmar Stoneward", greeting = "No hurry. The mountain took an age to stand." },
	dorrik = { name = "Dorrik Slagkeel", greeting = "Do not stand there melting. Where to?" },
	ondo = { name = "Ondo", greeting = "Shh. They bite when the water holds still." },
	kaida = { name = "Kaida", greeting = "Step lightly on the boards." },
	shiori = { name = "Shiori", greeting = "The boat told me you were coming. It is a good boat." },
	nerin = { name = "Old Nerin", greeting = "Look down. The lake shows the boat before the mist does." },
}

return Npcs
