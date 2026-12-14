--!strict
export type Npc = { name: string, greeting: string }

local Npcs: { [string]: Npc } = {
	guide = { name = "Pip the Guide", greeting = "Welcome, traveller. Let's get you a blade." },
	blacksmith = { name = "Brannoc the Smith", greeting = "Bring me materials and I will sharpen that thing." },
	cook = { name = "Mira the Cook", greeting = "An empty stomach loses fights." },
	tower_keeper = { name = "Keeper Olwen", greeting = "The tower gate stays shut until you are ready." },
}

return Npcs
