--!strict
-- the effects of the two swords, every race. Data/Kits/dual_blades.luau names them (fx = "left_cut") and Casts.luau
-- calls them. A cut is read out of the block clip itself, so it lies exactly where the drawn blade goes, a little before
-- and after the frame it is asked for. Colour is the caster's race, pale for wood and iron (docs/combat/SLASHFX.md).
-- Frame numbers are those of art/combat/r6/races6/night_dual_blades.py and night_dual_blades_skills.py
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

local dual_blades = {}

-- the fx of the plain blows also have something to show with wooden or iron swords, for Casts to ask
dual_blades.plain = {
	left_cut = true,
	rise = true,
	wheel = true,
	chop = true,
	bite = true,
	stab = true,
	breaker = true,
	cross1 = true,
	cross2 = true,
	somersault = true,
	fall = true,
}

local TIP = HeldWeapons.edges.dual_blades[2]
-- the outer half of the blade
local WIDE = 2.6
local UP = Vector3.yAxis

local function look(c: Context, time: number?): SlashFx.Look
	local player = Players:GetPlayerFromCharacter(c.char)
	local race = (c.move :: any).race or (player and player:GetAttribute("Race"))
	return {
		race = race,
		weight = SlashFx.weight("dual_blades", race),
		plain = Imbue.plain(c.char:GetAttribute("Make"), c.move),
		time = time,
	}
end

local function clipName(c: Context): string?
	local name = "dual_blades_" .. (c.move.clip or "")
	return if Body6.has(name) then name else nil
end

-- the frame of the clip this effect was asked for on
local function now(c: Context, name: string, asked: number): CFrame
	local travel = Body6.raw(name).travel
	if not travel then
		return c.cf
	end
	local x, z = Clip.travel(travel, asked / 60)
	return c.cf * CFrame.new(-x, 0, -z)
end

-- one sword on a frame of the clip, -Z towards the point. asked: the frame it is now
local function steel(c: Context, name: string, side: string, frame: number, asked: number): CFrame?
	local held = Body6.weapon(Body6.sample(name, frame / 60), if side == "left" then "LW" else "RW")
	if not held then
		return nil
	end
	local travel = Body6.raw(name).travel
	local x, z = 0, 0
	if travel then
		x, z = Clip.travel(travel, frame / 60)
	end
	return now(c, name, asked) * CFrame.new(x, 0, z) * held
end

-- a layered slash along the way one sword goes from frame a to frame b
local function sweep(c: Context, side: string, a: number, b: number, asked: number, width: number, time: number?)
	local name = clipName(c)
	if not name then
		return
	end
	local places: { Vector3 }, out: { Vector3 } = {}, {}
	for k = 0, (b - a) * 2 do
		local at = steel(c, name, side, a + k / 2, asked)
		if at then
			local tip = (at * CFrame.new(0, 0, -TIP)).Position
			local last = places[#places]
			if not last or (tip - last).Magnitude > 0.15 then
				table.insert(places, tip)
				table.insert(out, at.LookVector)
			end
		end
	end
	SlashFx.path(places, out, width, look(c, time or 0.24))
end

local function both(c: Context, a: number, b: number, asked: number, width: number, time: number?)
	sweep(c, "right", a, b, asked, width, time)
	sweep(c, "left", a, b, asked, width, time)
end

local function ground(c: Context, up: number): CFrame
	return CFrame.lookAlong(c.floor + UP * up, UP)
end

---------------------------------------------------------------- the combo, the two swords in turn and then together

function dual_blades.left_cut(c: Context)
	sweep(c, "left", 6, 13, 9, WIDE + 0.3)
end

function dual_blades.rise(c: Context)
	sweep(c, "right", 4, 11, 7, WIDE)
	sweep(c, "left", 4, 11, 7, WIDE * 0.7)
end

-- the flat turn of the Wheel, then the chop that comes over the top
function dual_blades.wheel(c: Context)
	both(c, 7, 13, 10, WIDE * 0.85, 0.2)
end

function dual_blades.chop(c: Context)
	sweep(c, "right", 13, 20, 16, WIDE + 0.4, 0.26)
	sweep(c, "left", 13, 19, 16, WIDE * 0.6, 0.2)
end

function dual_blades.bite(c: Context)
	both(c, 8, 13, 10, WIDE)
end

-- both points driven out: a thrust is hidden behind the body, its rings are not
function dual_blades.stab(c: Context)
	local name = clipName(c)
	if not name then
		return
	end
	for _, side in { "right", "left" } do
		local at = steel(c, name, side, 19, 18)
		if at then
			SlashFx.thrust(at, TIP + 2, look(c, 0.24))
		end
	end
end

function dual_blades.breaker(c: Context)
	both(c, 20, 28, 23, WIDE + 0.6, 0.28)
	local l = look(c)
	SlashFx.speedLines((c.cf * CFrame.new(0, 0, -4)).Position, c.cf.RightVector, l)
	if not l.plain then
		SlashFx.crack((c.cf * CFrame.new(0, -1.5, -4)).Position, 4.5, l)
	end
end

---------------------------------------------------------------- the air

function dual_blades.cross1(c: Context)
	both(c, 8, 15, 13, WIDE)
end

function dual_blades.cross2(c: Context)
	both(c, 16, 23, 21, WIDE + 0.2)
end

function dual_blades.somersault(c: Context)
	both(c, 11, 19, 14, WIDE, 0.22)
end

function dual_blades.fall(c: Context)
	both(c, 19, 26, 23, WIDE + 0.4, 0.28)
	local l = look(c)
	if SlashFx.crack((c.cf * CFrame.new(0, 0, -3)).Position, 6, l) then
		SlashFx.ring(CFrame.lookAlong(Vector3.new(c.cf.X, c.floor.Y + 0.3, c.cf.Z) + c.cf.LookVector * 3, UP), 6, l)
	end
end

---------------------------------------------------------------- Q: Passing Star

function dual_blades.rush(c: Context)
	local l = look(c)
	SlashFx.after(c.char, { race = l.race, copies = 3, apart = 0.035 })
	SlashFx.speedLines(c.root.Position, c.cf.LookVector, l)
end

-- the blades are held still as wings while the dash carries him, so what they cut is the way behind each point. Only the
-- last of it, the rest would lie in the lens of the camera
function dual_blades.pass(c: Context)
	local name = clipName(c)
	if not name then
		return
	end
	local back = -c.cf.LookVector
	for _, side in { "right", "left" } do
		local at = steel(c, name, side, 17, 16)
		if at then
			local tip = (at * CFrame.new(0, 0, -TIP)).Position
			local way = at.LookVector
			SlashFx.path({ tip + back * 9, tip + back * 4.5, tip }, { way, way, way }, WIDE + 0.3, look(c, 0.28))
		end
	end
end

-- everything he went through comes open: two cuts crossing behind him, and the blades ripped out
function dual_blades.wound(c: Context)
	local l = look(c)
	both(c, 39, 46, 42, WIDE)
	for i, back in { 9, 5 } do
		SlashFx.slash(c.cf * CFrame.new(0, 0, back) * CFrame.Angles(0, 0, math.rad(if i == 1 then 38 else -38)), {
			radius = 5,
			from = -80,
			to = 80,
			race = l.race,
			weight = 1,
			time = 0.26,
			wait = (i - 1) * 0.03,
		})
	end
end

---------------------------------------------------------------- E: Flying Edges

-- crescents that leave the blades and run down the lane, each one a step further and a moment later
local function fly(c: Context, rolls: { number })
	local l = look(c)
	local far = c.move.range * (1 + c.reach)
	for i = 1, 3 do
		for _, roll in rolls do
			SlashFx.slash(c.cf * CFrame.new(0, 0.2, -far * (i - 0.6) / 3) * CFrame.Angles(0, 0, math.rad(roll)), {
				radius = 3.2 + 0.6 * i,
				from = -65,
				to = 65,
				race = l.race,
				weight = 0.9,
				time = 0.18,
				wait = (i - 1) * 0.05,
			})
		end
	end
end

function dual_blades.volley(c: Context)
	both(c, 9, 16, 12, WIDE)
	fly(c, { 6 })
end

function dual_blades.cross_volley(c: Context)
	both(c, 32, 39, 35, WIDE + 0.3, 0.26)
	fly(c, { 38, -38 })
end

---------------------------------------------------------------- R: Ring of Steel

function dual_blades.spin1(c: Context)
	both(c, 11, 18, 15, WIDE, 0.22)
end

function dual_blades.ring(c: Context)
	both(c, 17, 25, 21, WIDE + 0.3, 0.28)
	SlashFx.ring(ground(c, 0.6), c.move.range * (1 + c.reach), look(c))
end

function dual_blades.spin3(c: Context)
	both(c, 24, 31, 28, WIDE, 0.22)
	local l = look(c)
	SlashFx.after(c.char, { race = l.race, copies = 2 })
end

---------------------------------------------------------------- C: Starburst

-- one blade after the other
function dual_blades.flurry1(c: Context)
	sweep(c, "left", 5, 10, 7, WIDE, 0.22)
end

function dual_blades.flurry2(c: Context)
	sweep(c, "right", 11, 16, 13, WIDE, 0.22)
end

function dual_blades.flurry3(c: Context)
	sweep(c, "left", 17, 22, 19, WIDE, 0.22)
end

function dual_blades.flurry4(c: Context)
	sweep(c, "right", 23, 28, 25, WIDE, 0.22)
end

function dual_blades.flurry5(c: Context)
	sweep(c, "left", 29, 34, 31, WIDE, 0.22)
end

function dual_blades.burst(c: Context)
	both(c, 41, 49, 44, WIDE + 0.6, 0.28)
	local l = look(c)
	local reach = c.move.range * (1 + c.reach)
	SlashFx.ring(ground(c, 0.4), reach, l)
	SlashFx.crack(c.floor, 6, l)
	for i = 1, 5 do
		local way = CFrame.Angles(0, i * math.pi * 2 / 5, 0).LookVector
		SlashFx.speedLines(c.floor + way * reach * 0.55 + UP * 3, UP, l)
	end
end

---------------------------------------------------------------- X: Sixteen Stars

function dual_blades.star_left(c: Context)
	sweep(c, "left", 54, 61, 57, WIDE + 0.2)
end

function dual_blades.star_right(c: Context)
	sweep(c, "right", 60, 67, 63, WIDE + 0.2)
end

function dual_blades.star_cross(c: Context)
	both(c, 66, 73, 69, WIDE + 0.5, 0.28)
end

function dual_blades.star_turn1(c: Context)
	both(c, 81, 88, 85, WIDE, 0.22)
	local l = look(c)
	SlashFx.after(c.char, { race = l.race, copies = 3 })
end

function dual_blades.star_turn2(c: Context)
	both(c, 87, 94, 90, WIDE + 0.3, 0.26)
	SlashFx.ring(ground(c, 1.5), 8 * (1 + c.reach), look(c))
end

function dual_blades.star_turn3(c: Context)
	both(c, 102, 109, 105, WIDE + 0.3, 0.26)
	SlashFx.ring(ground(c, 1.5), 9 * (1 + c.reach), look(c))
end

function dual_blades.star_fall(c: Context)
	both(c, 132, 141, 137, WIDE + 0.9, 0.3)
	local l = look(c)
	local at = c.floor + c.cf.LookVector * 3
	SlashFx.crack(at, 9, l)
	SlashFx.ring(CFrame.lookAlong(at + UP * 0.3, UP), 10 * (1 + c.reach), l)
	for _, side in { "right", "left" } do
		Fx.flare(c.tip(side), SlashFx.colours(l.race).body, 2, 0.1)
	end
end

return dual_blades
