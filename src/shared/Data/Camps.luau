--!strict
-- a camp on every island, at somebody who will look after you. Elderwood is so long that it has two: the dock is over
-- a thousand studs from the bosses
local Map = require("./MapLayout")

export type Camp = { id: string, x: number, z: number, npc: string, line: string }

local function at(npc: string, line: string): Camp
	return { id = npc, x = Map.npcs[npc][1], z = Map.npcs[npc][2], npc = npc, line = line }
end

return {
	at("guide", "Pip found you and dragged you back to the Central Plaza. Everything is still in your bag."),
	at("flight_master", "Aeris carried you down to the Elderwood dock on the wind. Nothing fell out of your bag."),
	at("elf_elder", "Elder Thessaly sang the roots awake and they carried you home. They took nothing for it."),
	at("brannoc", "Brannoc set you down inside the Ember Gate. He counted your coins twice, and they are all there."),
	at("ondo", "Old Ondo fished you out and laid you on the pier. Your bag is wet, and full."),
}
