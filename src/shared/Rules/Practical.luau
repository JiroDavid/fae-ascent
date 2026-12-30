--!strict
-- practical lights: every visible lit thing should be the source of a small warm light. These are the rules; the
-- client script gives a light from a small pool to the nearest lit fixtures that have none of their own.
-- Small range and low brightness, so one glow never spills into the next
local Practical = {}

export type Rule = { range: number, bright: number, colour: Color3?, flicker: number }

local rgb = Color3.fromRGB

Practical.RULES = {
	lamp = { range = 16, bright = 0.8, colour = rgb(255, 196, 136), flicker = 0 },
	window = { range = 10, bright = 0.55, colour = rgb(255, 184, 118), flicker = 0 },
	brazier = { range = 20, bright = 1, colour = rgb(255, 150, 76), flicker = 0.14 },
	-- a crystal shines in its own colour
	crystal = { range = 11, bright = 0.6, colour = nil, flicker = 0 },
} :: { [string]: Rule }

Practical.NAMES = {
	Glow = "lamp",
	Paper = "lamp",
	Lantern = "lamp",
	LampGlow = "lamp",
	Window = "window",
	TowerWindows = "window",
	Brazier = "brazier",
	BrazierFire = "brazier",
	Flame = "brazier",
	Crystal = "crystal",
} :: { [string]: string }

-- pooled lights at once
Practical.COUNT = { High = 14, Medium = 7, Low = 0 } :: { [string]: number }
Practical.REACH = 90
-- a fixture larger than this is a merged mesh of many panes, and a light in its middle would sit inside the house
Practical.MAX_SIZE = 8
-- no pooled light closer to another light than this share of its range
Practical.SPACING = 0.5

function Practical.kind(name: string, size: Vector3): string?
	if math.max(size.X, size.Y, size.Z) > Practical.MAX_SIZE then
		return nil
	end
	return Practical.NAMES[name]
end

export type Fixture = { at: Vector3, kind: string }

-- the nearest fixtures that get a light: none where a light already is, none on top of one already picked
function Practical.pick(
	fixtures: { Fixture },
	here: Vector3,
	taken: (Vector3, number) -> boolean,
	count: number
): { Fixture }
	local sorted: { Fixture } = {}
	for _, f in fixtures do
		if (f.at - here).Magnitude < Practical.REACH then
			table.insert(sorted, f)
		end
	end
	table.sort(sorted, function(a: Fixture, b: Fixture): boolean
		return (a.at - here).Magnitude < (b.at - here).Magnitude
	end)
	local out: { Fixture } = {}
	for _, f in sorted do
		if #out >= count then
			break
		end
		local apart = Practical.RULES[f.kind].range * Practical.SPACING
		local free = not taken(f.at, apart)
		for _, other in out do
			if (other.at - f.at).Magnitude < apart then
				free = false
				break
			end
		end
		if free then
			table.insert(out, f)
		end
	end
	return out
end

return Practical
