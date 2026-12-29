--!strict
-- being thrown to the ground by one of the few blows marked with knock in Data/Mobs: how far, how long, how often.
-- KnockService decides, src/client/Knocked.luau draws it (clips knocked and rise_up)
local Knock = {}

-- at most once in so many seconds, whoever it was
Knock.EVERY = 8
-- studs he is carried away from the blow, less where the ground ends
Knock.FAR = 9
-- seconds until he lies on the ground, and until he begins to get up
Knock.AIR, Knock.LIES = 0.5, 0.6
-- seconds until he stands and the stick moves him again
Knock.STANDS = Knock.LIES + 1.467
-- the message takes a moment to reach him, so he stands a little later than the server thinks
Knock.LATE = 0.15
-- a floor this much higher or lower still counts as the ground he stands on
Knock.STEP = 1.5
-- the ground has to go on this far past him and to either side
Knock.MARGIN, Knock.SIDE = 1.5, 1.5

-- how far he goes: ground is how far it is dry and level on each of the lanes he takes, room how far to a wall
function Knock.far(ground: { number }, room: number): number
	local far = math.min(Knock.FAR, room)
	for _, lane in ground do
		far = math.min(far, lane - Knock.MARGIN)
	end
	return math.max(far, 0)
end

function Knock.ready(last: number?, now: number): boolean
	return last == nil or now - last >= Knock.EVERY
end

-- the speed that brings him there in time
function Knock.pace(left: number, t: number, dt: number): number
	return if t >= Knock.AIR then 0 else math.min(left / math.max(Knock.AIR - t, dt), 45)
end

return Knock
