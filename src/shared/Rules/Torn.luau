--!strict
-- a stroke that looks torn and not drawn: hairs of uneven width and length side by side, thin and see-through at both ends.
-- Plain numbers, client/SkillFx draws them (Fx.tear) with the brush picture across every hair; tests/finisherfx.spec holds them.
local Torn = {}

-- the hair runs from one share of the way to another. aside and wide are in studs, glow is how much light it adds
export type Hair = {
	colour: Color3,
	wide: number,
	aside: number?,
	from: number?,
	to: number?,
	glow: number?,
	clear: number?,
	-- how it is at its leading end
	head: Color3?,
}
export type Joint = { x: number, aside: number, wide: number, clear: number }

Torn.PIECES = 8
-- shares of its length in which a hair comes up and thins out: long at the back, short in front
Torn.TAIL, Torn.HEAD = 0.45, 0.32

-- a line that wanders: a new height at every third joint and a soft way between them, or the hair would be a saw
local function wander(count: number, random: () -> number): { number }
	local marks, out = {}, {}
	for i = 1, count // 3 + 3 do
		marks[i] = random()
	end
	local start = random()
	for k = 0, count do
		local x = k / 3 + start
		local i = math.floor(x)
		local soft = (1 - math.cos(math.pi * (x - i))) / 2
		out[k + 1] = marks[i + 1] + (marks[i + 2] - marks[i + 1]) * soft
	end
	return out
end

-- rough: how far a joint strays from the way, as a share of the width. random gives 0 to 1
function Torn.joints(hair: Hair, rough: number, random: () -> number, pieces: number?): { Joint }
	local out = {}
	local from, to = hair.from or 0, hair.to or 1
	local clear = hair.clear or 0
	local count = pieces or Torn.PIECES
	local strays, widths = wander(count, random), wander(count, random)
	for k = 0, count do
		local u = k / count
		local full = math.min(u / Torn.TAIL, (1 - u) / Torn.HEAD, 1)
		out[k + 1] = {
			x = from + (to - from) * u,
			aside = (hair.aside or 0) + (strays[k + 1] - 0.5) * 2 * rough * hair.wide * full,
			wide = hair.wide * full ^ 0.7 * (0.5 + 0.7 * widths[k + 1]),
			clear = 1 - (1 - clear) * full,
		}
	end
	return out
end

-- a bundle: one broad soft hair underneath and count uneven ones over the width, lit in broken pieces near its front (at +wide / 2)
function Torn.bundle(
	wide: number,
	count: number,
	body: Color3,
	edge: Color3?,
	glow: number,
	random: () -> number
): { Hair }
	local out: { Hair } = { { colour = body, wide = wide, clear = 0.3, glow = glow, from = 0.04, to = 0.95 } }
	for i = 1, count do
		local share = (i - 0.5) / count - 0.5
		table.insert(out, {
			colour = body,
			wide = wide * (0.22 + 0.3 * random()),
			aside = share * wide * 0.95,
			from = 0.3 * random(),
			to = 1 - 0.28 * random(),
			clear = 0.05 + 0.2 * random(),
			glow = glow,
		})
	end
	-- never one line along the whole of it: that would be an outline
	for i = 1, if edge then 3 else 0 do
		local from = 0.12 + 0.24 * (i - 1) + 0.1 * random()
		table.insert(out, {
			colour = edge :: Color3,
			wide = wide * (0.1 + 0.08 * random()),
			aside = wide * (0.42 - 0.3 * random()),
			from = from,
			to = math.min(from + 0.28 + 0.16 * random(), 0.98),
			clear = 0.12 + 0.2 * random(),
			glow = 0.5,
		})
	end
	return out
end

-- how much of the place x is still there: it is drawn from the back to the front and goes the same way
function Torn.there(x: number, passed: number, draw: number, stay: number, gone: number): number
	local reach = 0.5 + 0.6 * math.min(passed / draw, 1)
	local left = math.clamp((passed - draw - stay) / gone, 0, 1)
	return math.clamp((reach - x) * 8, 0, 1) * (1 - math.clamp(left * 1.7 - x * 0.7, 0, 1))
end

return Torn
