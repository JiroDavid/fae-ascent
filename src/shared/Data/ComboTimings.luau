--!strict
-- the later swings of every left click combo and the two attacks in the air, see ComboPoses for how they look
-- hit, open, duration, range, shape, extra
-- shape is "arc", "sphere", or the half width of a line
local RATE = 3.05

local ROWS: { [string]: { any } } = {
	blade4 = { 0.24, 0.38, 0.62, 12, 3.5 },
	blade5 = { 0.27, 0.4, 0.66, 9, "arc" },
	blade6 = { 0.36, 0.72, 1.05, 10, "sphere" },
	greatsword4 = { 0.72, 1.15, 1.7, 12, 4 },
	greatsword5 = { 0.8, 1.25, 1.85, 12, "arc" },
	greatsword6 = { 0.95, 1.7, 2.35, 13, "sphere" },
	hammer4 = { 0.72, 1.15, 1.7, 12, 4 },
	hammer5 = { 0.95, 1.5, 2.1, 12, "arc" },
	hammer6 = { 1.2, 2.1, 2.75, 14, "sphere" },
	scythe4 = { 0.5, 0.82, 1.22, 12, "arc" },
	scythe5 = { 0.6, 0.92, 1.35, 12, "arc" },
	scythe6 = { 0.8, 1.4, 1.95, 12, "sphere", { again = { 0.98, 1.16 } } },
	sword_shield4 = { 0.3, 0.48, 0.78, 9, "arc" },
	sword_shield5 = { 0.3, 0.48, 0.78, 10, "arc" },
	sword_shield6 = { 0.6, 0.95, 1.4, 12, "sphere" },
	staff4 = { 0.42, 0.62, 0.95, 16, 4 },
	staff5 = { 0.46, 0.68, 1.02, 16, 4 },
	staff6 = { 0.75, 1.15, 1.65, 16, 4 },
	lute5 = { 0.3, 0.42, 0.68, 12, 4 },
	lute6 = { 0.42, 0.64, 1, 12, 4 },
	lute7 = { 0.55, 0.92, 1.3, 14, "sphere" },
	rapier5 = { 0.14, 0.52, 0.82, 12, 3.5, { again = { 0.26, 0.38 } } },
	rapier6 = { 0.24, 0.36, 0.62, 11, "arc" },
	rapier7 = { 0.44, 0.7, 1.05, 14, 4 },
	claws5 = { 0.3, 0.5, 0.82, 9, "arc" },
	claws6 = { 0.28, 0.44, 0.74, 9, "sphere" },
	claws7 = { 0.14, 0.64, 0.98, 9, "arc", { again = { 0.24, 0.34, 0.46 } } },
	daggers5 = { 0.14, 0.22, 0.4, 8, 3.5 },
	daggers6 = { 0.15, 0.24, 0.44, 8, "arc" },
	daggers7 = { 0.15, 0.24, 0.44, 8, "arc" },
	daggers8 = { 0.12, 0.54, 0.88, 8, "arc", { again = { 0.21, 0.3, 0.4 } } },

	blade_air1 = { 0.2, 0.36, 0.6, 10, "arc" },
	blade_air2 = { 0.46, 0.8, 1.05, 11, "sphere", { dive = 0.3 } },
	greatsword_air1 = { 0.5, 0.82, 1.15, 12, "sphere" },
	greatsword_air2 = { 0.72, 1.3, 1.75, 14, "sphere", { dive = 0.52 } },
	hammer_air1 = { 0.55, 0.88, 1.2, 12, "arc" },
	hammer_air2 = { 0.76, 1.4, 1.9, 15, "sphere", { dive = 0.56 } },
	scythe_air1 = { 0.36, 0.62, 0.95, 12, "arc" },
	scythe_air2 = { 0.56, 1, 1.35, 13, "sphere", { dive = 0.38 } },
	sword_shield_air1 = { 0.26, 0.44, 0.7, 10, "arc" },
	sword_shield_air2 = { 0.5, 0.9, 1.25, 12, "sphere", { dive = 0.32 } },
	staff_air1 = { 0.34, 0.56, 0.85, 12, "arc" },
	staff_air2 = { 0.56, 0.98, 1.3, 14, "sphere", { dive = 0.38 } },
	lute_air1 = { 0.3, 0.5, 0.8, 12, "arc" },
	lute_air2 = { 0.54, 0.95, 1.3, 13, "sphere", { dive = 0.36 } },
	rapier_air1 = { 0.14, 0.44, 0.7, 13, 4, { again = { 0.26 } } },
	rapier_air2 = { 0.42, 0.76, 1.05, 11, "sphere", { dive = 0.28 } },
	claws_air1 = { 0.22, 0.46, 0.72, 10, "sphere", { again = { 0.36 } } },
	claws_air2 = { 0.4, 0.74, 1.02, 11, "sphere", { dive = 0.26 } },
	daggers_air1 = { 0.16, 0.4, 0.62, 9, "sphere", { again = { 0.28 } } },
	daggers_air2 = { 0.38, 0.68, 0.95, 10, "sphere", { dive = 0.24 } },
}

-- let go after holding: charge is the seconds to the first and the second stage
local CHARGES: { [string]: { any } } = {
	blade_charge = { 0.2, 0.6, 0.95, 15, 5, { charge = { 0.45, 1.1 } } },
	greatsword_charge = { 0.34, 1.3, 1.8, 20, 5.5, { charge = { 0.7, 1.6 } } },
	hammer_charge = { 0.4, 1.5, 2.1, 14, "sphere", { again = { 0.72 }, charge = { 0.75, 1.7 } } },
	scythe_charge = { 0.36, 1.05, 1.45, 13, "sphere", { charge = { 0.6, 1.4 } } },
	sword_shield_charge = { 0.2, 0.9, 1.3, 16, 5, { charge = { 0.5, 1.2 }, pull = -10, stun = 1.2 } },
	staff_charge = { 0.34, 1, 1.4, 16, 4.5, { charge = { 0.6, 1.4 } } },
	lute_charge = { 0.3, 0.9, 1.3, 14, "sphere", { charge = { 0.55, 1.3 } } },
	rapier_charge = { 0.16, 0.65, 1, 20, 4, { charge = { 0.4, 1.05 } } },
	claws_charge = { 0.3, 0.75, 1.1, 14, 5, { again = { 0.42 }, charge = { 0.4, 1.05 } } },
	daggers_charge = { 0.14, 0.7, 1, 13, "sphere", { again = { 0.22, 0.3, 0.38 }, charge = { 0.4, 1 } } },
}
for id, row in CHARGES do
	ROWS[id] = row
end

-- magic weapons throw something that flies to the first enemy in the way and bursts there
-- reach is studs, speed studs a second, splash the size of the burst, look picks the drawing in Bolts
local BOLTS: { [string]: { reach: number, speed: number, look: string, element: string } } = {
	staff = { reach = 52, speed = 95, look = "water", element = "water" },
	scythe = { reach = 46, speed = 85, look = "dark", element = "dark" },
	lute = { reach = 44, speed = 90, look = "note", element = "sound" },
}
-- the swings that end a string throw a bigger one
local HEAVY = {
	staff3 = true,
	staff6 = true,
	scythe3 = true,
	scythe5 = true,
	lute4 = true,
	lute7 = true,
}

local ComboTimings = {}

-- every swing starts on the side where the one before it ended, so a string of clicks is one long movement
-- when a swing is redrawn, look at what comes before and after it here
ComboTimings.ORDER = {
	blade = { 1, 5, 3, 2, 4, 6 },
	greatsword = { 1, 2, 3, 5, 4, 6 },
	hammer = { 1, 2, 4, 3, 5, 6 },
	scythe = { 1, 2, 5, 4, 3, 6 },
	sword_shield = { 1, 4, 3, 2, 5, 6 },
	staff = { 1, 2, 4, 5, 3, 6 },
	lute = { 1, 2, 5, 3, 4, 6, 7 },
	rapier = { 1, 5, 3, 4, 6, 2, 7 },
	claws = { 1, 2, 3, 5, 4, 6, 7 },
	daggers = { 1, 3, 6, 7, 2, 5, 4, 8 },
} :: { [string]: { number } }
for new, old in require("./WeaponStandIns").moves do
	ComboTimings.ORDER[new] = ComboTimings.ORDER[old]
end

-- no swing makes you wait much longer for the next one than the first of its weapon does
-- it gives up damage for that, so nothing gets stronger over time
local function tighten(moves: { [string]: any })
	local function rest(move: any): number
		return move.open - (if move.again then move.again[#move.again] else move.hit)
	end
	for kind, order in ComboTimings.ORDER do
		if not moves[kind .. 1] then
			continue
		end
		local most = rest(moves[kind .. 1]) * 1.25 + 0.02
		for _, i in order do
			local move = moves[kind .. i]
			local extra = rest(move) - most
			if extra > 0.01 then
				local open = math.round((move.open - extra) * 100) / 100
				move.multiplier = math.round(move.multiplier * open / move.open * 20) / 20
				move.open, move.cooldown = open, open
			end
		end
	end
end

function ComboTimings.fill(moves: { [string]: any })
	for id, row in ROWS do
		local shape, extra = row[5], row[6] or {}
		-- the time spent holding is paid for as well
		local spent = row[2] + (if extra.charge then extra.charge[1] else 0)
		moves[id] = {
			multiplier = math.round(RATE * spent * 20) / 20,
			cooldown = row[2],
			hit = row[1],
			open = row[2],
			duration = row[3],
			range = row[4],
			again = extra.again,
			dive = extra.dive,
			charge = extra.charge,
			pull = extra.pull,
			stun = extra.stun,
			shape = if type(shape) == "number"
				then { kind = "line", halfWidth = shape, front = row[4], back = 0 }
				else { kind = shape },
		}
	end
	tighten(moves)
	for id, move in moves do
		local bolt = BOLTS[string.match(id, "^(%a+)%d$") or string.match(id, "^(%a+)_air1$") or string.match(
			id,
			"^(%a+)_charge$"
		) or ""]
		if bolt then
			move.element = bolt.element
			move.bolt = {
				reach = bolt.reach,
				speed = bolt.speed,
				look = bolt.look,
				splash = if move.charge then 10 elseif HEAVY[id] then 9 else 5,
			}
		end
	end
end

return ComboTimings
