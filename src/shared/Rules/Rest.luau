--!strict
-- where the body of somebody who is beaten and the weapon he drops come to rest
local Rest = {}

-- how far under him the ground is looked for. With none he falls out of the world, as he would alive
Rest.DEEP = 400
Rest.GRAVITY = 196.2

-- one step of falling onto the floor: the new height and speed. It never goes through
function Rest.fall(y: number, speed: number, floor: number, dt: number): (number, number)
	if y <= floor then
		return floor, 0
	end
	speed += Rest.GRAVITY * dt
	local to = y - speed * dt
	if to <= floor then
		return floor, 0
	end
	return to, speed
end

export type Box = { x: number, half: number }

-- a weapon lies on its flat side: all of them are thinnest along the x of the hand. How far over the floor the hand
-- that held it would be then
function Rest.lift(boxes: { Box }): number
	local low = 0
	for _, box in boxes do
		low = math.min(low, box.x - box.half)
	end
	return -low
end

-- 0 in the hand, 1 on the ground: it falls faster and faster
function Rest.dropped(t: number, seconds: number): number
	local x = math.clamp(t / seconds, 0, 1)
	return x * x
end

return Rest
