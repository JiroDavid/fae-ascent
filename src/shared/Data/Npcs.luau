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
}

return Npcs
