--!strict
-- what a player may tell the others about how it moves (the Traverse remote): a name, sometimes a point and a number.
-- The server passes on only what stands here and makes sense from where it sees the body
local Act = require("./Act")

local MoveWire = {}

export type Kind = {
	-- how far from the root the point may be, nothing when the move has none
	reach: number?,
	-- the point has to be a tagged marker
	perch: boolean?,
	-- lasts until the next message
	hold: boolean?,
	-- the number: the side of a wall, the way of a dash as an angle, the time of a flight
	least: number?,
	most: number?,
	-- what somebody does outside a fight (Rules/Act): only seen, nothing in the game hangs on it
	act: string?,
}

MoveWire.MOVES = {
	-- the number: 0 ahead, -1 over the left shoulder, 1 over the right one
	roll_f = { least = -1, most = 1 },
	roll_b = {},
	hop = { reach = 28, perch = true, least = 0.4, most = 0.55 },
	hang = { reach = 7, hold = true },
	mantle = { reach = 7 },
	vault_l = { reach = 9 },
	vault_r = { reach = 9 },
	push_off = {},
	wall_up = {},
	dash = { least = -math.pi, most = math.pi },
	flip = {},
	wall = { hold = true, least = -1, most = 1 },
	glide = { hold = true },
	-- how low he is, see Rules/Low
	crouch = { hold = true },
	crawl = { hold = true },
	stop = {},
	-- the act is over
	act_stop = { act = "" },
} :: { [string]: Kind }
for name in Act.SPECS do
	MoveWire.MOVES["act_" .. name] = { act = name }
end

-- a body on the server is a little behind and moves fast
MoveWire.SLACK = 14
-- messages a second; a chain of hops, rolls and dashes needs about five
MoveWire.LIMIT = 15
-- acts have a count of their own, so they never cost anybody a roll
MoveWire.ACTS = 5

local function sane(n: unknown): boolean
	return type(n) == "number" and n == n and math.abs(n) < 1e6
end

-- the point comes as three numbers, from is the same for the root
function MoveWire.check(id: unknown, point: { unknown }?, from: { number }, value: unknown): boolean
	local kind = if type(id) == "string" then MoveWire.MOVES[id] else nil
	if not kind then
		return false
	end
	if kind.reach then
		if not point then
			return false
		end
		local far = 0
		for i = 1, 3 do
			if not sane(point[i]) then
				return false
			end
			far += ((point[i] :: number) - from[i]) ^ 2
		end
		if far > (kind.reach + MoveWire.SLACK) ^ 2 then
			return false
		end
	elseif point ~= nil then
		return false
	end
	if kind.least then
		return sane(value) and (value :: number) >= kind.least and (value :: number) <= kind.most :: number
	end
	return value == nil
end

return MoveWire
