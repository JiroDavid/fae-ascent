--!strict
-- the effects of Cindren's one handed light greatsword. Data/Kits/light_greatsword.luau names them (fx = "cleave") and
-- Casts.luau calls them. A cut is read out of the block clip itself, so it lies exactly where the drawn blade goes, a
-- little before and after the frame it is asked for. Colour is the caster's race, pale for wood and iron
-- (docs/combat/SLASHFX.md). Frame numbers are those of art/combat/r6/races6/night_light_greatsword.py and
-- night_light_greatsword_skills.py
local Players = game:GetService("Players")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clip = require(Shared.Rules.Clip)
local Imbue = require(Shared.Rules.Imbue)
local HeldWeapons = require(Shared.Data.HeldWeapons)
local Client = script.Parent.Parent
local Body6 = require(Client:WaitForChild("Body6"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
local SlashFx = require(Client:WaitForChild("SlashFx"))
type Context = FxContext.Context

local light_greatsword = {}

-- the fx of the plain blows also have something to show with a wooden or iron sword, for Casts to ask
light_greatsword.plain = {
	cleave = true,
	turnabout = true,
	point = true,
	stoke_down = true,
	stoke_up = true,
	wheel1 = true,
	wheel2 = true,
	spark1 = true,
	spark2 = true,
	comet1 = true,
	comet2 = true,
	comet_stab = true,
}

local TIP = HeldWeapons.edges.light_greatsword[2]
-- the outer half of the blade
local WIDE = 3
local UP = Vector3.yAxis

local function look(c: Context, time: number?): SlashFx.Look
	local player = Players:GetPlayerFromCharacter(c.char)
	local race = (c.move :: any).race or (player and player:GetAttribute("Race")) or "cindren"
	return {
		race = race,
		weight = SlashFx.weight("light_greatsword", race),
		plain = Imbue.plain(c.char:GetAttribute("Make"), c.move),
		time = time,
	}
end

-- the sword on a frame of the clip, -Z towards the point. asked: the frame it is now. Without a clip it is in the hand
local function steel(c: Context, frame: number, asked: number): CFrame
	local name = "light_greatsword_" .. (c.move.clip or "")
	local at = Body6.has(name) and Body6.weapon(Body6.sample(name, frame / 60), "RW")
	if not at then
		return c.hand()
	end
	local travel = Body6.raw(name).travel
	local x, z = 0, 0
	if travel then
		local x0, z0 = Clip.travel(travel, asked / 60)
		local x1, z1 = Clip.travel(travel, frame / 60)
		x, z = x1 - x0, z1 - z0
	end
	return c.cf * CFrame.new(x, 0, z) * at
end

local function tip(c: Context, frame: number, asked: number): Vector3
	return (steel(c, frame, asked) * CFrame.new(0, 0, -TIP)).Position
end

-- a layered slash along the way the blade goes from frame a to frame b
local function sweep(c: Context, a: number, b: number, asked: number, width: number?, time: number?)
	local places: { Vector3 }, out: { Vector3 } = {}, {}
	for k = 0, (b - a) * 2 do
		local at = steel(c, a + k / 2, asked)
		local place = (at * CFrame.new(0, 0, -TIP)).Position
		local last = places[#places]
		if not last or (place - last).Magnitude > 0.15 then
			table.insert(places, place)
			table.insert(out, at.LookVector)
		end
	end
	SlashFx.path(places, out, width or WIDE, look(c, time or 0.26))
end

-- a ring lying over the floor under him
local function ground(c: Context, radius: number, l: SlashFx.Look)
	SlashFx.ring(CFrame.lookAlong(c.floor + UP * 0.4, UP), radius, l)
end

local function reach(c: Context): number
	return c.move.range * (1 + c.reach)
end

-- the floor split where the point goes in
local function split(c: Context, frame: number, asked: number, size: number)
	local at = tip(c, frame, asked)
	-- from high in the air the floor is left alone
	if at.Y - c.floor.Y > 4 then
		return
	end
	SlashFx.crack(Vector3.new(at.X, c.floor.Y, at.Z), size, look(c))
end

---------------------------------------------------------------- the combo

function light_greatsword.cleave(c: Context)
	sweep(c, 10, 18, 14)
end

function light_greatsword.turnabout(c: Context)
	sweep(c, 10, 18, 14)
end

-- the point is hidden behind the body, the rings along it are not
function light_greatsword.point(c: Context)
	sweep(c, 10, 16, 15, WIDE * 0.6, 0.2)
	SlashFx.thrust(steel(c, 17, 15), TIP + 3, look(c, 0.26))
end

function light_greatsword.stoke_down(c: Context)
	sweep(c, 10, 17, 14, WIDE + 0.2)
	split(c, 16, 14, 4)
end

function light_greatsword.stoke_up(c: Context)
	sweep(c, 24, 32, 28, WIDE + 0.2)
end

-- the turn and a half in two halves, or one strip would cross itself
function light_greatsword.wheel1(c: Context)
	sweep(c, 19, 27, 22, WIDE + 0.2, 0.24)
end

function light_greatsword.wheel2(c: Context)
	sweep(c, 26, 33, 27, WIDE + 0.5, 0.28)
	ground(c, reach(c), look(c))
end

---------------------------------------------------------------- the air

function light_greatsword.spark1(c: Context)
	sweep(c, 10, 17, 13, WIDE, 0.22)
end

function light_greatsword.spark2(c: Context)
	sweep(c, 16, 24, 17, WIDE + 0.3)
end

function light_greatsword.comet1(c: Context)
	sweep(c, 10, 18, 13, WIDE, 0.22)
end

function light_greatsword.comet2(c: Context)
	sweep(c, 18, 26, 21, WIDE, 0.22)
end

function light_greatsword.comet_stab(c: Context)
	sweep(c, 25, 31, 29, WIDE + 0.4, 0.28)
	local l = look(c)
	split(c, 31, 29, 6)
	local at = tip(c, 31, 29)
	SlashFx.ring(CFrame.lookAlong(Vector3.new(at.X, c.floor.Y + 0.3, at.Z), UP), 6, l)
end

---------------------------------------------------------------- Q: Shoulder In

-- the blade is held still behind him while the dash carries him, so what it cuts is the way behind the point. Only the
-- last of it, the rest would lie in the lens of the camera
function light_greatsword.shoulder(c: Context)
	local l = look(c)
	SlashFx.after(c.char, { race = l.race, copies = 3, apart = 0.035 })
	local at = steel(c, 16, 14)
	local point = (at * CFrame.new(0, 0, -TIP)).Position
	local back = -c.cf.LookVector
	local way = at.LookVector
	SlashFx.path({ point + back * 9, point + back * 4.5, point }, { way, way, way }, WIDE, look(c, 0.26))
	SlashFx.speedLines(c.root.Position, c.cf.LookVector, l)
end

function light_greatsword.ram(c: Context)
	local l = look(c)
	local front = c.cf * CFrame.new(0, 0, -3)
	SlashFx.ring(front, 4.5, l)
	SlashFx.ring(front * CFrame.new(0, 0, -1.5), 2.8, l)
	SlashFx.speedLines(front.Position, c.cf.LookVector, l)
end

---------------------------------------------------------------- E: Backdraft

function light_greatsword.plunge(c: Context)
	sweep(c, 26, 35, 33, WIDE + 0.3, 0.28)
end

function light_greatsword.blast(c: Context)
	local l = look(c)
	split(c, 36, 36, 8)
	ground(c, reach(c), l)
	local at = tip(c, 36, 36)
	Fx.fling(
		CFrame.lookAlong(Vector3.new(at.X, c.floor.Y + 0.4, at.Z), UP),
		"ember",
		SlashFx.colours(l.race).body,
		14,
		7,
		0.45,
		65,
		0.3
	)
end

function light_greatsword.rip(c: Context)
	sweep(c, 54, 64, 59, WIDE, 0.26)
end

---------------------------------------------------------------- R: Hearthbreaker

function light_greatsword.hearth1(c: Context)
	sweep(c, 11, 22, 17, WIDE, 0.24)
end

function light_greatsword.hearth2(c: Context)
	sweep(c, 21, 34, 26, WIDE, 0.24)
end

function light_greatsword.hearth_fall(c: Context)
	sweep(c, 35, 43, 40, WIDE + 0.6, 0.3)
	local l = look(c)
	split(c, 42, 40, 9)
	ground(c, reach(c), l)
end

---------------------------------------------------------------- C: Furrow

-- sparks and dust where the point ploughs behind him
function light_greatsword.plough(c: Context)
	local l = look(c)
	local col = SlashFx.colours(l.race, false)
	for i, frame in { 12, 20, 28 } do
		task.delay((i - 1) * 8 / 60 / c.speed, function()
			local at = tip(c, frame, 12)
			local low = Vector3.new(at.X, c.floor.Y + 0.3, at.Z)
			local back = CFrame.lookAlong(low, UP - c.cf.LookVector)
			Fx.fling(back, "ember", col.body, 8, 5, 0.35, 35, 0.3)
			Fx.dust(low, 2.5, col.deep, 0.25, 4)
			SlashFx.path(
				{ low + c.cf.LookVector * -5, low + c.cf.LookVector * -2.5, low },
				{ UP, UP, UP },
				1.6,
				look(c, 0.24)
			)
		end)
	end
end

function light_greatsword.tear1(c: Context)
	sweep(c, 36, 42, 39, WIDE + 0.2, 0.24)
end

function light_greatsword.tear2(c: Context)
	sweep(c, 41, 49, 43, WIDE + 0.6, 0.3)
	local l = look(c)
	split(c, 37, 43, 6)
	local far = reach(c)
	-- what was torn up runs down the road
	for i = 1, 3 do
		SlashFx.slash(c.cf * CFrame.new(0, 0, -far * (i - 0.4) / 3) * CFrame.Angles(0, 0, math.rad(82)), {
			radius = 2.6 + 0.7 * i,
			from = -75,
			to = 75,
			race = l.race,
			plain = l.plain,
			weight = l.weight,
			time = 0.2,
			wait = (i - 1) * 0.05,
		})
	end
end

---------------------------------------------------------------- X: Falling Star

function light_greatsword.star_spin1(c: Context)
	sweep(c, 41, 50, 45, WIDE, 0.22)
end

function light_greatsword.star_spin2(c: Context)
	sweep(c, 49, 58, 51, WIDE + 0.4, 0.28)
	local l = look(c)
	SlashFx.ring(CFrame.lookAlong(c.root.Position, UP), reach(c), l)
end

-- the blade held up to the sun
function light_greatsword.sun(c: Context)
	local l = look(c)
	local col = SlashFx.colours(l.race)
	Fx.flare(tip(c, 76, 76), col.body, 2.5, 0.28)
end

function light_greatsword.star_over(c: Context)
	sweep(c, 108, 117, 112, WIDE + 0.2, 0.24)
end

function light_greatsword.star_fall(c: Context)
	sweep(c, 119, 127, 124, WIDE + 0.9, 0.3)
end

function light_greatsword.star_land(c: Context)
	local l = look(c)
	local at = tip(c, 127, 126)
	local low = Vector3.new(at.X, c.floor.Y, at.Z)
	SlashFx.crack(low, 11, l)
	SlashFx.ring(CFrame.lookAlong(low + UP * 0.3, UP), reach(c), l)
	for i = 1, 5 do
		local way = CFrame.Angles(0, i * math.pi * 2 / 5, 0).LookVector
		SlashFx.speedLines(low + way * 4 + UP * 3, UP, l)
	end
	if c.mine then
		SlashFx.frame(2)
	end
end

return light_greatsword
