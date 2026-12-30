--!strict
-- what a body does outside a fight, and when it has to stop. The clips are drawn in art/combat/life.py, the client
-- plays them (src/client/Acts.luau); nothing here changes the game, it is only seen
local Act = {}

export type Spec = {
	-- arm: the free arm, chest and head, over whatever the legs and the weapon do. body: all of it
	part: "arm" | "body",
	-- the weapon that is put away meanwhile: of the free hand, of both, or none
	hides: "free" | "all" | nil,
	-- seconds it may wait for a quiet moment, otherwise it is dropped
	waits: number?,
	-- the stick does not move him before the clip gives control back
	still: boolean?,
	-- something other than his feet carries him
	carried: boolean?,
	prop: string?,
	-- drawn with the clip of this one
	clip: string?,
	-- carried, but over after so many seconds
	length: number?,
}
export type Now = {
	alive: boolean,
	grounded: boolean,
	moving: boolean,
	-- a swing, a blow taken, a roll, a climb or a finisher has the body
	busy: boolean,
	seated: boolean?,
	aboard: boolean?,
	swimming: boolean?,
	-- with the head under water
	under: boolean?,
	climbing: boolean?,
	-- over the edge at the top of a ladder: the name of that act
	over: string?,
	talking: boolean?,
	window: boolean?,
}

Act.SPECS = {
	drink = { part = "arm", hides = "free", prop = "cup" },
	drink_tea = { part = "arm", hides = "free", prop = "bowl", clip = "drink" },
	drink_wine = { part = "arm", hides = "free", prop = "goblet", clip = "drink" },
	eat = { part = "arm", hides = "free", prop = "bread" },
	take = { part = "arm", hides = "free" },
	talk = { part = "arm", hides = "free" },
	look = { part = "arm", hides = "free" },
	pick = { part = "body", hides = "all" },
	mine = { part = "body", hides = "all", prop = "pickaxe" },
	fish = { part = "body", hides = "all", prop = "net" },
	forge = { part = "body", hides = "all", prop = "hammer" },
	level_up = { part = "body", waits = 4 },
	rise_up = { part = "body", waits = 2, still = true },
	sit = { part = "body", hides = "all", carried = true },
	aboard = { part = "body", hides = "free", carried = true },
	swim = { part = "body", hides = "all", carried = true },
	tread = { part = "body", hides = "all", carried = true },
	dive = { part = "body", hides = "all", carried = true, clip = "swim" },
	climb = { part = "body", hides = "all", carried = true },
	climb_top = { part = "body", hides = "all", carried = true, clip = "climb", length = 26 / 60 },
	climb_down = { part = "body", hides = "all", carried = true, clip = "climb", length = 26 / 60 },
} :: { [string]: Spec }

-- out of what somebody drinks or eats this, by its name: tea and soup from a bowl, wine from a stemmed cup, the rest from
-- a mug
local VESSELS = {
	{ "tea", "drink_tea" },
	{ "broth", "drink_tea" },
	{ "soup", "drink_tea" },
	{ "stew", "drink_tea" },
	{ "wine", "drink_wine" },
	{ "sake", "drink_wine" },
	{ "draught", "drink_wine" },
	{ "tonic", "drink_wine" },
}
function Act.meal(id: string, kind: string?): string
	local plain = string.gsub(string.lower(id), "[^%a]+", "_")
	for _, row in VESSELS do
		if string.find(`_{plain}_`, `_{row[1]}_`, 1, true) then
			return row[2]
		end
	end
	return if kind == "food" then "eat" else "drink"
end

-- goes on until the moment is over
function Act.loops(name: string): boolean
	local spec = Act.SPECS[name]
	return (spec.carried == true and not spec.length) or name == "talk" or name == "look"
end

-- what holding the prompt of a gathering place looks like
Act.GATHER = { carrot = "pick", copper_ore = "mine", river_fish = "fish" } :: { [string]: string }

-- what goes on for as long as the moment lasts, or nothing
function Act.held(now: Now): string?
	if not now.alive then
		return nil
	elseif now.aboard then
		return "aboard"
	elseif now.seated then
		return "sit"
	elseif now.climbing then
		return now.over or "climb"
	elseif now.swimming then
		return if not now.moving then "tread" elseif now.under then "dive" else "swim"
	elseif now.busy or now.moving or not now.grounded then
		return nil
	elseif now.window then
		return if now.talking then "talk" else "look"
	end
	return nil
end

-- may something that is played once start now
function Act.may(name: string, now: Now): boolean
	local spec = Act.SPECS[name]
	if not spec or not now.alive or now.busy then
		return false
	end
	if now.aboard or now.seated or now.climbing or now.swimming then
		-- who sits can still drink
		return spec.part == "arm" and (now.seated == true or now.aboard == true)
	end
	return now.grounded and (spec.part == "arm" or spec.still == true or not now.moving)
end

-- is it over: at its end, or because something else wants the body. open is when the clip gives control back
function Act.over(name: string, time: number, length: number, open: number, now: Now): boolean
	local spec = Act.SPECS[name]
	if time >= length or not now.alive or now.busy then
		return true
	end
	if spec.part == "arm" then
		return not (now.grounded or now.seated or now.aboard)
	end
	if now.aboard or now.seated or now.climbing or now.swimming or not now.grounded then
		return true
	end
	return now.moving and (not spec.still or time >= open)
end

return Act
