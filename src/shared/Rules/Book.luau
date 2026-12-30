--!strict
-- the Tally: which enemies and things somebody has found, where they come from, the one he hunts and how unlucky he has
-- been. The server changes the state (Services/BookService), the client only reads it with these same rules
local Items = require("../Data/Items")
local Loot = require("../Data/Loot")
local Map = require("../Data/MapLayout")
local Mobs = require("../Data/Mobs")
local NewMobs = require("../Data/NewMobs")
local Npcs = require("../Data/Npcs")
local Relics = require("../Data/Relics")
local Races = require("../Data/Races")
local Recipes = require("../Data/Recipes")
local Shops = require("../Data/Shops")
local Crafting = require("./Crafting")
local Gear = require("./Gear")
local Inventory = require("./Inventory")
local Progression = require("./Progression")
local Relic = require("./Relic")

export type State = Progression.Book
export type Find = { relic: string, rank: number, chance: number, tries: number }
export type Tab = "Creatures" | "Relics" | "Weapons" | "Things"
export type Track = { id: string, name: string, lines: { string }, share: number }

local Book = {}

Book.TABS = { "Creatures", "Relics", "Weapons", "Things" } :: { Tab }
-- easiest first, a kind that is not named here goes to the end
local ORDER = { "slime", "boar", "spitter", "wolf", "oni", "wendigo", "bandit", "bramble_witch", "thorn_golem" }

local function percent(share: number): string
	local value = share * 100
	return if value == math.floor(value) then `{value}%` else `{math.floor(value + 0.5)}%`
end

local PIN = "relic:"

-- what a pin says for the relic of an enemy
function Book.relicPin(kind: string): string
	return PIN .. kind
end

local function pinnedRelic(pin: string): string?
	local kind = if string.sub(pin, 1, #PIN) == PIN then string.sub(pin, #PIN + 1) else nil
	return if kind and Relics[kind] then kind else nil
end

-- the chance of the next defeat after this many without it
function Book.chance(prize: Relics.Relic, misses: number): number
	if misses + 1 >= prize.sure then
		return 1
	end
	return math.min(1, prize.chance + prize.step * math.max(0, misses - prize.after))
end

function Book.creatures(): { string }
	local out, seen = {}, {}
	for _, kind in ORDER do
		if Mobs[kind] then
			table.insert(out, kind)
			seen[kind] = true
		end
	end
	local rest = {}
	for kind in Mobs do
		if not seen[kind] then
			table.insert(rest, kind)
		end
	end
	table.sort(rest)
	return table.move(rest, 1, #rest, #out + 1, out)
end

function Book.pages(p: Progression.Profile, tab: Tab): { string }
	if tab == "Creatures" then
		return Book.creatures()
	elseif tab == "Relics" then
		local relics = {}
		for _, kind in Book.creatures() do
			if Relics[kind] then
				table.insert(relics, kind)
			end
		end
		return relics
	end
	local out = {}
	local race = Races[p.race]
	local own = race and Items[race.training]
	for id, item in Items do
		if tab == "Weapons" then
			if item.kind == "weapon" and own and item.weaponType == own.weaponType then
				table.insert(out, id)
			end
		elseif item.kind ~= "weapon" and item.kind ~= "food" and item.kind ~= "quest" then
			table.insert(out, id)
		end
	end
	local KINDS = { material = 1, armour = 2, temper = 3, belt = 4, outfit = 5 } :: { [string]: number }
	table.sort(out, function(a, b)
		local one, other = Items[a], Items[b]
		local x = one.attack or KINDS[one.kind] or 0
		local y = other.attack or KINDS[other.kind] or 0
		return if x ~= y then x < y else a < b
	end)
	for i = #out, 1, -1 do
		if Gear.hidden(out[i]) then
			table.remove(out, i)
		end
	end
	return out
end

local function isPage(p: Progression.Profile, id: string): boolean
	return table.find(Book.pages(p, "Weapons"), id) ~= nil or table.find(Book.pages(p, "Things"), id) ~= nil
end

function Book.known(p: Progression.Profile, id: string): boolean
	if Mobs[id] then
		return (p.book.felled[id] or 0) > 0
	end
	return p.book.found[id] == true
end

local function gear(id: string): boolean
	return Items[id].kind == "weapon" or Crafting.single(id)
end

-- how many make the hunt done: the most any one recipe asks for
function Book.goal(id: string): number
	if gear(id) then
		return 1
	end
	local most = 1
	for _, recipe in Recipes do
		most = math.max(most, recipe.cost[id] or 0)
	end
	return most
end

function Book.have(p: Progression.Profile, id: string): number
	if gear(id) then
		return if Crafting.owned(p, id) then 1 else 0
	end
	return Inventory.count(p, id)
end

function Book.reached(p: Progression.Profile, id: string): boolean
	return Book.have(p, id) >= Book.goal(id)
end

function Book.place(kind: string): string
	local field = Map.hunts[kind]
	local area = field and Map.areas[field]
	return if area then area.name else "somewhere far off"
end

-- every enemy that can leave this thing
local function carriers(id: string): { { kind: string, chance: number } }
	local out = {}
	for _, kind in Book.creatures() do
		for _, drop in if Loot[kind] then Loot[kind].drops else {} do
			if drop.item == id then
				table.insert(out, { kind = kind, chance = drop.chance })
			end
		end
	end
	return out
end

-- the odds of the relic on the next defeat, as one says them
function Book.odds(p: Progression.Profile, kind: string): string
	local relic = Relics[kind]
	local misses = p.book.misses[kind] or 0
	local chance = Book.chance(relic, misses)
	local each = if chance > relic.chance then "next time" else "each time"
	return `{percent(chance)} {each}, certain after {relic.sure} ({misses} so far)`
end

-- its name once he has found it
function Book.relicName(p: Progression.Profile, kind: string): string
	return if Relic.rank(p, kind) > 0 then Relics[kind].name else "???"
end

function Book.rareDrop(p: Progression.Profile, kind: string): string
	local rank = Relic.rank(p, kind)
	local name = Book.relicName(p, kind)
	if rank >= Relic.RANKS then
		return `Rare drop: {name}, found. Rank {rank} of {Relic.RANKS}`
	elseif rank > 0 then
		return `Rare drop: {name}, rank {rank} of {Relic.RANKS}. {Book.odds(p, kind)}`
	end
	return `Rare drop: {name}, {Book.odds(p, kind)}`
end

-- where a thing comes from. An enemy that was never defeated only gives away where it lives
function Book.sources(p: Progression.Profile, id: string): { string }
	local out, unmet, listed = {}, {}, {}
	for _, one in carriers(id) do
		local place = Book.place(one.kind)
		if not Book.known(p, one.kind) then
			if not listed[place] then
				listed[place] = true
				table.insert(unmet, place)
			end
		else
			table.insert(out, `{Mobs[one.kind].name}, {place}: {percent(one.chance)}`)
		end
	end
	if #unmet > 0 then
		table.insert(out, `Something in {table.concat(unmet, ", ")} carries it`)
	end
	for _, shop in Shops do
		for _, ware in shop.wares do
			if ware.item == id then
				table.insert(out, `Sold at {shop.name} for {ware.price} coins`)
			end
		end
	end
	for _, recipe in Recipes do
		if recipe.makes == id then
			table.insert(out, `Made by {Npcs[recipe.npc].name}`)
		end
	end
	if Items[id].training then
		table.insert(out, "Handed to you with your race")
	end
	table.sort(out, function(a, b)
		local x, y =
			string.find(a, "^Sold") or string.find(a, "^Made"), string.find(b, "^Sold") or string.find(b, "^Made")
		return if (x == nil) ~= (y == nil) then x == nil else a < b
	end)
	return out
end

-- what a creature's page tells once it was defeated
function Book.carries(p: Progression.Profile, kind: string): { string }
	if not Book.known(p, kind) then
		return { `Lives in {Book.place(kind)}` }
	end
	local out = { `{Book.place(kind)}, defeated {p.book.felled[kind]}` }
	local parts = {}
	for _, drop in if Loot[kind] then Loot[kind].drops else {} do
		if Gear.hidden(drop.item) then
			continue
		end
		table.insert(parts, `{Items[drop.item].name} {percent(drop.chance)}`)
	end
	if #parts > 0 then
		table.insert(out, table.concat(parts, ", "))
	end
	local relic = NewMobs.counts[kind] or kind
	if Relics[relic] then
		table.insert(out, Book.rareDrop(p, relic))
	end
	return out
end

-- only one recipe makes a thing
local function recipeFor(id: string): Recipes.Recipe?
	for _, recipe in Recipes do
		if recipe.makes == id then
			return recipe
		end
	end
	return nil
end

-- the hunt on the screen, nil without one
function Book.track(p: Progression.Profile): Track?
	local id = p.book.pin
	local kind = pinnedRelic(id)
	if kind then
		local rank = Relic.rank(p, kind)
		local misses = p.book.misses[kind] or 0
		return {
			id = id,
			name = if rank > 0 then Relics[kind].name else `Relic of the {Mobs[kind].name}`,
			lines = {
				`Rank {rank} of {Relic.RANKS}: {percent(Book.chance(Relics[kind], misses))}`,
				`Certain after {Relics[kind].sure} ({misses} so far)`,
			},
			share = misses / Relics[kind].sure,
		}
	end
	if id == "" or not Items[id] then
		return nil
	end
	local name = if Book.known(p, id) then Items[id].name else "Not found yet"
	local track: Track = { id = id, name = name, lines = {}, share = 0 }
	if gear(id) then
		local recipe = recipeFor(id)
		if recipe then
			local parts, have, need = {}, 0, 0
			local items = {}
			for item in recipe.cost do
				table.insert(items, item)
			end
			table.sort(items)
			for _, item in items do
				local n = recipe.cost[item]
				local got = math.min(n, Inventory.count(p, item))
				have, need = have + got, need + n
				table.insert(parts, `{Items[item].name} {got}/{n}`)
			end
			table.insert(track.lines, `Made from: {table.concat(parts, ", ")}`)
			track.share = have / math.max(1, need)
		end
		if #track.lines == 0 then
			table.insert(track.lines, Book.sources(p, id)[1] or "Nobody knows where it comes from")
		end
	else
		local goal = Book.goal(id)
		table.insert(track.lines, `{Inventory.count(p, id)} of {goal} in your bag`)
		table.insert(track.lines, Book.sources(p, id)[1] or "Nobody knows where it comes from")
		track.share = math.min(1, Inventory.count(p, id) / goal)
	end
	return track
end

-- "" takes the pin out. A relic can be hunted once its enemy was defeated. Says whether anything changed
function Book.pin(p: Progression.Profile, id: unknown): boolean
	if type(id) ~= "string" or id == p.book.pin then
		return false
	end
	local kind = pinnedRelic(id)
	if kind then
		if not Book.known(p, kind) or Relic.rank(p, kind) >= Relic.RANKS then
			return false
		end
	elseif id ~= "" and (not isPage(p, id) or Book.reached(p, id)) then
		return false
	end
	p.book.pin = id
	return true
end

-- writes down what he holds, however he came by it, and takes out a pin that is done. Returns that thing
function Book.sync(p: Progression.Profile): string?
	-- saves from before the Tally already counted defeats in the skill tree
	for kind, count in p.skills.felled do
		if Mobs[kind] and not p.book.felled[kind] then
			p.book.felled[kind] = count
		end
	end
	local found = p.book.found
	for id, count in p.inventory do
		if count > 0 and Items[id] then
			found[id] = true
		end
	end
	for id in p.weapons do
		if Items[id] then
			found[id] = true
		end
	end
	for _, id in { p.weapon.id, p.armour, p.look.belt, p.look.temper } do
		if Items[id] then
			found[id] = true
		end
	end
	local pin = p.book.pin
	local kind = pinnedRelic(pin)
	if kind then
		if Relic.rank(p, kind) >= Relic.RANKS then
			p.book.pin = ""
			return pin
		end
	elseif pin ~= "" and (not Items[pin] or Book.reached(p, pin)) then
		p.book.pin = ""
		return if Items[pin] then pin else nil
	end
	return nil
end

-- one defeat he is paid for. `fallen` is what Reward.kill gave him. force: the lab's own switch. Returns the relic if
-- it came or rose a rank, and whether this enemy is new to him
function Book.kill(
	p: Progression.Profile,
	kind: string,
	fallen: { [string]: number },
	dice: () -> number,
	force: boolean?
): (Find?, boolean)
	if not Mobs[kind] then
		return nil, false
	end
	local before = p.book.felled[kind] or math.max(0, (p.skills.felled[kind] or 0) - 1)
	p.book.felled[kind] = before + 1
	for id in fallen do
		p.book.found[id] = true
	end
	local new = before == 0
	-- a kind that counts as an older one fills that page too and may leave its relic
	local also = NewMobs.counts[kind]
	if also then
		p.book.felled[also] = (p.book.felled[also] or 0) + 1
		kind = also
	end
	local relic, rank = Relics[kind], Relic.rank(p, kind)
	if not relic or rank >= Relic.RANKS then
		return nil, new
	end
	local misses = p.book.misses[kind] or 0
	local chance = Book.chance(relic, misses)
	if not force and dice() >= chance then
		p.book.misses[kind] = misses + 1
		return nil, new
	end
	p.book.misses[kind] = nil
	p.book.relics[kind] = rank + 1
	return { relic = kind, rank = rank + 1, chance = chance, tries = misses + 1 }, new
end

return Book
