-- for npc_film.py: what the people of the lab's two rows wear, after Rules/NpcBlocks, as json
-- lune run art/combat/r6/npc_looks.luau OUT.json   (from the root of the game)
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local function load(path: string): any
	local chunk = require("@lune/luau").load(fs.readFile(path), {
		debugName = path,
		environment = { Color3 = roblox.Color3, Vector3 = roblox.Vector3, CFrame = roblox.CFrame },
	})
	return chunk()
end

local Looks = load("src/shared/Data/NpcLooks.luau")
local Rules = load("src/shared/Rules/NpcBlocks.luau")
local Town = load("src/shared/Data/NpcTownsfolk.luau")
local jobs = {}
for _, t in Town do
	jobs[t.id] = t.job
end

local function rgb(c)
	return { c.R * 255, c.G * 255, c.B * 255 }
end

local out = {}
for role, id, activity in
	string.gmatch(fs.readFile("lab/server/NpcRow.server.luau"), '{ role = "([^"]+)", id = "([^"]+)"(.-)}')
do
	local does = string.match(activity, 'activity = "([^"]+)"') or Rules.activity(id, jobs[id])
	local look = Looks[id]
	if not look then
		print("no authored look: " .. id)
		continue
	end
	look = Rules.look(look, does)
	local colours = {}
	for name, c in look.colours do
		colours[name] = rgb(c)
	end
	table.insert(out, {
		role = role,
		id = id,
		activity = does,
		race = look.race,
		skin = rgb(look.skin),
		shirt = rgb(look.shirt),
		pants = rgb(look.pants),
		bareArms = look.bareArms == true,
		bareTorso = look.bareTorso == true,
		wear = look.wear,
		colours = colours,
		pole = look.pole ~= nil,
	})
end
fs.writeFile(process.args[1], serde.encode("json", out))
print(#out .. " looks")
