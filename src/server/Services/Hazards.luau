--!strict
-- what bosses leave on the ground: patches that burst where they were marked, and waves that run out. MobService steps
-- them with everything else and says what a touch does. Clients draw them from one message (client/MobHazard)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Hazard = require(ReplicatedStorage.Shared.Rules.Hazard)
local Walls = require(script.Parent.Walls)

export type Victim = { player: Player, hum: Humanoid, at: Vector3 }
-- answers: what a guard can do about it, the letters of Rules/BossFight
export type Blow = { damage: number, blow: string, answers: string? }
type Patch = { source: any, at: Vector3, radius: number, burst: number, til: number, nextTick: number, blow: Blow }
type Wave = {
	source: any,
	at: Vector3,
	start: number,
	last: number,
	speed: number,
	reach: number,
	blow: Blow,
	-- everybody meets it once
	met: { [Player]: boolean },
}

local FLAT = Vector3.new(1, 0, 1)
-- half the width of a player, and his middle above the floor
local BODY, STAND = 1, 3

local Hazards = {}
local patches: { Patch } = {}
local waves: { Wave } = {}

-- burst: when it goes off (server clock). stay: how long it hurts after that
function Hazards.patch(source: any, at: Vector3, radius: number, burst: number, stay: number, blow: Blow)
	table.insert(patches, {
		source = source,
		at = at,
		radius = radius,
		burst = burst,
		til = burst + stay,
		nextTick = burst,
		blow = blow,
	})
end

function Hazards.lifted(at: Vector3): boolean
	local floor = Walls.floor(at)
	return floor == nil or at.Y - floor - STAND > Hazard.OVER
end

function Hazards.wave(source: any, at: Vector3, start: number, speed: number, reach: number, blow: Blow)
	table.insert(waves, {
		source = source,
		at = at,
		start = start,
		last = start,
		speed = speed,
		reach = reach,
		blow = blow,
		met = {},
	})
end

function Hazards.clear(source: any)
	for _, list in { patches, waves } :: { { any } } do
		for i = #list, 1, -1 do
			if list[i].source == source then
				table.remove(list, i)
			end
		end
	end
end

function Hazards.step(
	victims: { Victim },
	t: number,
	touch: (
		source: any,
		victim: Victim,
		from: Vector3,
		damage: number,
		blow: string,
		answers: string?
	) -> ()
)
	for i = #patches, 1, -1 do
		local patch = patches[i]
		if t >= patch.nextTick then
			local first = patch.nextTick == patch.burst
			patch.nextTick += Hazard.EVERY
			for _, victim in victims do
				local gap = victim.at - patch.at
				if (gap * FLAT).Magnitude <= patch.radius + BODY and math.abs(gap.Y - STAND) < 6 then
					touch(
						patch.source,
						victim,
						patch.at,
						patch.blow.damage * (if first then 1 else Hazard.LESS),
						patch.blow.blow,
						patch.blow.answers
					)
				end
			end
		end
		if patch.nextTick > patch.til then
			table.remove(patches, i)
		end
	end
	for i = #waves, 1, -1 do
		local wave = waves[i]
		local before, after = wave.last - wave.start, t - wave.start
		wave.last = t
		for _, victim in victims do
			local far = ((victim.at - wave.at) * FLAT).Magnitude
			if wave.met[victim.player] or not Hazard.crossed(wave.speed, wave.reach, before, after, far) then
				continue
			end
			wave.met[victim.player] = true
			-- over it in a jump, or behind something solid
			local lifted = Hazards.lifted(victim.at)
			if not lifted and Walls.clear(wave.at, victim.at, 2) then
				touch(wave.source, victim, wave.at, wave.blow.damage, wave.blow.blow)
			end
		end
		if after * wave.speed > wave.reach then
			table.remove(waves, i)
		end
	end
end

return Hazards
