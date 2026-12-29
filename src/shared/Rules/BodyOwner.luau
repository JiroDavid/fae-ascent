--!strict
-- who moves the joints of a body. Several things may want it at once, the highest of them gets it; BodyPose blends
-- from the pose on screen whenever that changes.
-- recover is an attack that may already be cancelled: it still beats walking and falling, not a roll or a climb.
-- act is what a body does outside a fight, see Rules/Act: it beats falling, because a seat or the water carries him
local BodyOwner = {}

export type Owner =
	"beaten"
	| "finisher"
	| "knocked"
	| "hurt"
	| "attack"
	| "roll"
	| "traversal"
	| "recover"
	| "act"
	| "air"
	| "ground"
export type Claims = { [string]: boolean }

BodyOwner.ORDER = {
	"beaten",
	"finisher",
	"knocked",
	"hurt",
	"attack",
	"roll",
	"traversal",
	"recover",
	"act",
	"air",
	"ground",
} :: { Owner }

local RANK: { [string]: number } = {}
for i, name in BodyOwner.ORDER do
	RANK[name] = i
end

-- seconds a new owner takes to come in from whatever the body was doing. What answers a key is quick
local BLEND: { [string]: number } = {
	beaten = 0.08,
	finisher = 0.06,
	knocked = 0.05,
	hurt = 0.05,
	attack = 0.06,
	roll = 0.04,
	traversal = 0.06,
	recover = 0.1,
	act = 0.12,
	air = 0.08,
	ground = 0.1,
}

function BodyOwner.pick(claims: Claims): Owner
	for _, name in BodyOwner.ORDER do
		if claims[name] then
			return name
		end
	end
	return "ground"
end

-- may something of this kind start while the claims stand
function BodyOwner.allows(claims: Claims, new: Owner): boolean
	return RANK[new] <= RANK[BodyOwner.pick(claims)]
end

function BodyOwner.blend(new: Owner): number
	return BLEND[new]
end

-- what the two attributes Combat.client keeps on the character say. It drops Burden once a move may be followed by
-- the next one, which is also when a roll may cut it short
function BodyOwner.fight(attacking: unknown, burden: unknown): Owner?
	if attacking ~= true then
		return nil
	end
	return if burden ~= nil then "attack" else "recover"
end

-- an attack is seen through to its end: no sprint, no dash and no jump off the ground before that. Only a roll gets out
-- of it earlier, once the blow has landed
function BodyOwner.committed(claims: Claims): boolean
	return claims.attack == true or claims.recover == true
end

return BodyOwner
