--!strict
-- the movement clips as the game plays them: the drawn one of Data/Clips/movement and movement_more (or movement_weapons
-- for a size of weapon) with its own length, windows and way of the root, the stand-in of Data/MoveSet until it is there
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local MoveSet = require(Shared.Data.MoveSet)
local Clip = require(Shared.Rules.Clip)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local Rig = require(script.Parent:WaitForChild("Rig"))

local MoveSampler = {}

export type Window = {
	from: number,
	to: number,
	target: string,
	rotate: string?,
	rise: number?,
	cross: number?,
	-- where the contact is as the root sees it at that moment, worked out from the pose when it is not given
	at: Vector3?,
}
export type Move = {
	length: number,
	loop: boolean,
	windows: { Window },
	pin: { number }?,
	clip: Clip.Clip?,
	-- seconds from which the player has control again, and what the body does when the clip is over: another clip, or
	-- the run at this phase of its cycle. speed is how fast the ground goes by under the feet
	open: number?,
	next: string?,
	phase: number?,
	speed: number?,
	-- studs from the root to the wall it runs on
	wall: number?,
	-- from and to in which a foot stands on something
	feet: { { number } },
	-- the way of the root in the space it starts in: seconds, x, y, z, degrees to the left
	travel: { { number } }?,
	-- the clip is played the other way round
	mirrored: boolean?,
	-- the clip of the block body that goes with it, some have one for a size of weapon
	six: string?,
}

local function read(name: string): any
	local module = Shared.Data.Clips:FindFirstChild(name)
	if not module then
		return {}
	end
	local ok, found = pcall(require, module)
	if not ok then
		warn(`MoveSampler: Clips/{name} does not load: {found}`)
	end
	return if ok then found else {}
end
local base, sized = table.clone(read("movement")), read("movement_weapons")
for name, raw in read("movement_more") do
	base[name] = base[name] or raw
end

local SIZE: { [string]: string } = {}
for size, types in MoveSet.SIZES :: { [string]: { string } } do
	for _, id in types do
		SIZE[id] = size
	end
end

local made: { [string]: Move } = {}

local function feetOf(raw: any): { { number } }
	local out = {}
	for _, contact in raw.contacts or {} do
		if contact.part == "RightFoot" or contact.part == "LeftFoot" then
			table.insert(out, { contact.from, contact.to })
		end
	end
	return out
end

local function pinOf(raw: any, length: number): { number }?
	for _, contact in raw.contacts or {} do
		if contact.part == "RightHand" or contact.part == "LeftHand" then
			return { contact.from, if raw.loop then length else contact.to }
		end
	end
	return nil
end

-- a flight that is not drawn yet borrows the one that is, so drawn and stand-in poses never mix
local LIKE: { [string]: { name: string, mirrored: boolean } } = {
	hop_l = { name = "hop", mirrored = true },
	hop_far = { name = "hop", mirrored = false },
}

function MoveSampler.get(name: string, weapon: string?): Move
	local size = SIZE[weapon or ""] or "base"
	-- the fan is in the left hand for as long as the lute clips stand in
	local left = weapon == "fan"
	local key = `{name}:{size}:{left}`
	local found = made[key]
	if found then
		return found
	end
	local spec = MoveSet.moves[name]
	-- in the mirror the left roll is the right one
	local twin = if left then string.gsub(name, "_([lr])$", { l = "_r", r = "_l" }) else name
	local from = if base[twin] then twin else name
	local raw = (sized[size] and sized[size][from]) or base[from]
	local like = LIKE[name]
	if not raw and like then
		raw = (sized[size] and sized[size][like.name]) or base[like.name]
		left = left ~= like.mirrored
	end
	local move: Move
	if raw then
		local windows = {}
		for _, w in raw.windows or {} do
			table.insert(windows, {
				from = w.from,
				to = w.to,
				target = w.target,
				rotate = w.rotate,
				at = Vector3.new(if left then -w.at[1] else w.at[1], w.at[2], w.at[3]),
			})
		end
		move = {
			length = raw.length,
			loop = raw.loop == true,
			windows = windows,
			pin = if spec.pin then pinOf(raw, raw.length) else nil,
			clip = Clip.decode(raw),
			travel = raw.travel,
			open = raw.marks and raw.marks.open,
			next = raw.next,
			phase = raw.phase,
			speed = raw.speed,
			wall = raw.wall,
			feet = feetOf(raw),
			mirrored = left,
		} :: Move
	else
		move = {
			length = spec.length,
			loop = spec.loop == true,
			windows = (spec.windows or {}) :: any,
			pin = spec.pin,
			feet = {},
		} :: Move
	end
	local own = `{name}_{size}`
	move.six = if Body6.has("move_" .. own) then own else name
	made[key] = move
	return move
end

-- the same pose seen in a mirror
local function mirror(turns: ClipPlayer.Turns): ClipPlayer.Turns
	local out: ClipPlayer.Turns = {}
	for name, cf in turns do
		local x, y, z, a, b, c, d, e, f, g, h, i = cf:GetComponents()
		local other = if string.sub(name, 1, 5) == "Right"
			then "Left" .. string.sub(name, 6)
			elseif string.sub(name, 1, 4) == "Left" then "Right" .. string.sub(name, 5)
			else name
		out[other] = CFrame.new(-x, y, z, a, -b, -c, -d, e, f, -g, h, i)
	end
	return out
end
MoveSampler.mirror = mirror

-- how far the clip itself has carried the root after t seconds, and how far it has turned it, in radians to the left
function MoveSampler.travel(move: Move, t: number): (Vector3, number)
	local hand = if move.mirrored then -1 else 1
	local side = if move.mirrored then Vector3.new(-1, 1, 1) else Vector3.one
	local keys = move.travel
	if not keys or #keys == 0 then
		return Vector3.zero, 0
	end
	local before = keys[1]
	for _, key in keys do
		if key[1] >= t then
			local x = if key[1] > before[1] then math.clamp((t - before[1]) / (key[1] - before[1]), 0, 1) else 1
			local from, turned = Vector3.new(before[2], before[3], before[4]), before[5] or 0
			return from:Lerp(Vector3.new(key[2], key[3], key[4]), x) * side,
				math.rad(turned + ((key[5] or 0) - turned) * x) * hand
		end
		before = key
	end
	return Vector3.new(before[2], before[3], before[4]) * side, math.rad(before[5] or 0) * hand
end

-- studs a second the clip carries the root at that moment, in the space it starts in
function MoveSampler.pace(move: Move, t: number): Vector3
	local from, to = math.max(0, t - 1 / 120), math.min(move.length, t + 1 / 120)
	local a, b = MoveSampler.travel(move, from), MoveSampler.travel(move, to)
	return (b - a) / (to - from)
end

-- t in seconds of the clip
function MoveSampler.turns(rig: Rig.Rig, name: string, t: number, weapon: string?): ClipPlayer.Turns
	local move = MoveSampler.get(name, weapon)
	t = if move.loop then t % move.length else math.clamp(t, 0, move.length)
	-- the block body has a clip of its own for most of them, of the same length
	Body6.play(rig, move.six or name, t)
	if move.clip then
		local turns = ClipPlayer.sample(move.clip, t)
		return if move.mirrored then mirror(turns) else turns
	end
	local stand = MoveSet.moves[name].stand
	return Rig.solve(rig, Rig.sample(rig, stand, t, Rig.pose(rig, stand.keys[1])))
end

return MoveSampler
