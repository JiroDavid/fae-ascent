--!strict
-- the blow of a finisher in the one material of its race: fire, shadow, wind, claw marks, water, the crescent of the
-- scythe, rings of sound, rock, the forge. The shape of the last blow is about as tall as the enemy and stands across the
-- view, so it reads from everywhere; the first is a small one of the same (Rules/FinisherForce). By day light that is only
-- added is lost against the sky, so there is always something solid in it. It is the material itself, thrown or torn along
-- the blow: no ring, no crescent, nothing filled flat or outlined (tests/finisherfx.spec looks for that)
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local FinisherForce = require(Shared.Rules.FinisherForce)
local Torn = require(Shared.Rules.Torn)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local SlashFx = require(script.Parent:WaitForChild("SlashFx"))

local FinisherFx = {}

local rgb, rad = Color3.fromRGB, math.rad
local UP = Vector3.yAxis
local INK, RIM = rgb(16, 11, 26), rgb(140, 92, 235)

local function low(): boolean
	return Players.LocalPlayer:GetAttribute("Effects") == false
end
local function speed(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

-- size: studs the shape reaches across. face: at the wound, across the view: x the way of the blow, y up from it, looking
-- away from the lens. way: at the wound, looking into the body. out: where what it throws goes.
-- floor: the ground under it
type Blow = { size: number, hang: number, heavy: boolean, face: CFrame, way: CFrame, out: CFrame, floor: Vector3 }

-- the way of the weapon across the view, bowed like a swing. x: -0.5 to 0.5 of the size, turn in degrees round the wound
local function swing(b: Blow, long: number, bow: number, turn: number, up: number?): (number) -> (Vector3, Vector3)
	local face = b.face * CFrame.Angles(0, 0, rad(turn)) * CFrame.new(0, up or 0, 0)
	return function(x: number): (Vector3, Vector3)
		local off = x - 0.5
		local slope = Vector3.new(1, -8 * bow * off, 0).Unit
		return face * Vector3.new(off * long, bow * long * (1 - 4 * off * off) - bow * long * 0.5, 0),
			face:VectorToWorldSpace(Vector3.new(-slope.Y, slope.X, 0))
	end
end

-- smoke, dust or spray that is torn off along a swing
local function trailed(at: (number) -> (Vector3, Vector3), count: number, size: number, colour: Color3, time: number)
	for i = 1, Fx.thin(count) do
		local x = i / (count + 1)
		local place = at(x)
		Fx.billow(CFrame.lookAlong(place, at(x + 0.05) - place), size, colour, 1, size * 4, 24, time)
	end
end

-- rock that breaks out of the floor round a place and sinks back
local function spikes(floor: Vector3, ring: number, tall: number, count: number, colours: { Color3 }, stay: number)
	local first = math.random() * 360
	for i = 1, count do
		local high = tall * (0.6 + math.random() * 0.4)
		local stand = CFrame.new(floor)
			* CFrame.Angles(0, rad(first + i * 360 / count), 0)
			* CFrame.new(0, 0, -ring * (0.8 + math.random() * 0.3))
			* CFrame.Angles(rad(-28), math.random() * 6, 0)
		local wide = high * 0.42
		local spike = Fx.mesh(
			"fx_rock_spike",
			stand * CFrame.new(0, -high, 0),
			Vector3.new(wide, high / 2.2, wide),
			colours[i % #colours + 1],
			Enum.Material.Slate
		)
		if spike then
			local rate = speed()
			local up = spike.CFrame + stand.UpVector * high
			TweenService
				:Create(
					spike,
					TweenInfo.new(0.06 / rate, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
					{ CFrame = up }
				)
				:Play()
			task.delay((0.06 + stay) / rate, function()
				if spike.Parent then
					Fx.fade(spike, 0.3, { CFrame = up - stand.UpVector * high })
				end
			end)
			Debris:AddItem(spike, (stay + 0.6) / rate)
		end
	end
end

local BLOWS: { [string]: (Blow) -> () } = {
	-- fire driven through him, that rolls into smoke, and burnt ground
	cindren = function(b)
		local s, big = b.size, b.heavy
		Fx.jet(b.out, if big then 9 else 4, s * 0.95, s * 7, 20, 0.36)
		Fx.jet(b.out * CFrame.Angles(0.5, 0, 0), if big then 4 else 1, s * 0.7, s * 4, 40, 0.42)
		Fx.flames(b.out.Position - UP * s * 0.25, s * 0.8, 0.42, if big then 6 else 2, s * 0.6)
		Fx.fling(b.out, "ember", rgb(255, 112, 36), if big then 26 else 8, s * 1.3, 0.2 + s * 0.045, 34, 0.55)
		task.delay(0.09 / speed(), function()
			local after = b.out + b.out.LookVector * s * 0.25
			Fx.billow(after, s * 0.55, rgb(58, 46, 42), if big then 6 else 2, s * 3.2, 26, 0.75, 0.45)
		end)
		Fx.scorch(b.floor, s * 1.1, rgb(30, 30, 31), if big then 2.2 else 1)
		if big then
			Fx.scorch(b.floor + UP * 0.03, s * 0.7, rgb(255, 104, 30), 0.35, 0.6)
		end
	end,
	-- black ink torn open along his way
	umbral = function(b)
		local s = b.size
		local at = swing(b, s, 0.09, 0)
		Fx.tear(
			at,
			{ hairs = Torn.bundle(s * 0.2, 6, INK, RIM, 0, math.random), rough = 0.4, stay = b.hang, gone = 0.18 }
		)
		trailed(at, if b.heavy then 6 else 2, s * 0.24, rgb(40, 32, 60), 0.6)
		if b.heavy then
			local cross = swing(b, s * 0.6, -0.12, 48)
			local hairs = Torn.bundle(s * 0.11, 3, INK, RIM, 0, math.random)
			Fx.tear(cross, { hairs = hairs, rough = 0.4, stay = b.hang * 0.7, gone = 0.16 })
		end
		Fx.wisps(b.face.Position, rgb(28, 22, 46), if b.heavy then 8 else 3, 1.3, 6)
	end,
	-- a gust goes through him: dust and leaves along the blow, and a thread or two of torn air
	zephyrin = function(b)
		local s, big = b.size, b.heavy
		local hairs: { Torn.Hair } = {
			{ colour = rgb(232, 244, 236), wide = s * 0.07, glow = 0.2, clear = 0.25 },
			{ colour = rgb(206, 228, 214), wide = s * 0.035, aside = s * 0.06, from = 0.3, to = 0.9, clear = 0.4 },
			{ colour = rgb(206, 228, 214), wide = s * 0.03, aside = -s * 0.05, from = 0.05, to = 0.55, clear = 0.4 },
		}
		Fx.tear(swing(b, s * 1.1, 0.1, 0), { hairs = hairs, rough = 0.6, stay = b.hang * 0.4, gone = 0.14 })
		Fx.billow(b.out, s * 0.5, rgb(150, 160, 144), if big then 5 else 2, s * 6, 20, 0.5, 0.8)
		for i, green in { rgb(98, 158, 84), rgb(146, 186, 96), rgb(70, 128, 88) } do
			Fx.fling(b.out, "leaf", green, if big then 7 else 2, s * (1 + i * 0.2), 0.24 + s * 0.035, 32, 0.75)
		end
	end,
	-- three claws went through: thin uneven tears, hot in front, gone at once
	felyn = function(b)
		local s = b.size
		for i, look in { { 0.84, 0.17 }, { 1, 0 }, { 0.72, -0.16 } } do
			local wide = s * (if i == 2 then 0.055 else 0.042)
			local hairs: { Torn.Hair } = {
				{ colour = rgb(120, 52, 16), wide = wide * 1.9, clear = 0.35 },
				{ colour = rgb(214, 104, 30), head = rgb(255, 214, 150), wide = wide, glow = 0.4, from = 0.08 },
				{ colour = rgb(255, 206, 140), head = rgb(255, 244, 224), wide = wide * 0.45, glow = 0.7, from = 0.4 },
			}
			local at = swing(b, s * look[1], 0.1, (i - 2) * 4, s * look[2])
			Fx.tear(at, { hairs = hairs, rough = 0.5, draw = 0.03, stay = b.hang, gone = 0.05 })
			local tip = at(0.85)
			local way = CFrame.lookAlong(tip, b.face.RightVector + UP * 0.25)
			Fx.fling(way, "ember", rgb(236, 138, 56), if b.heavy then 6 else 2, s * 0.8, 0.16 + s * 0.03, 22, 0.4)
		end
		Fx.billow(b.out, s * 0.34, rgb(158, 134, 104), if b.heavy then 5 else 2, s * 4, 30, 0.45, 0.5)
	end,
	-- a sheet of water thrown through him, that falls and leaves the ground wet
	undra = function(b)
		local s, big = b.size, b.heavy
		local deep, main, foam = rgb(34, 98, 170), rgb(70, 154, 218), rgb(222, 242, 250)
		local at = swing(b, s * 1.05, 0.2, 8)
		local hairs: { Torn.Hair } = {}
		for i = 1, if big then 8 else 4 do
			table.insert(hairs, {
				colour = if i % 3 == 0 then foam elseif i % 2 == 0 then main else deep,
				head = foam,
				wide = s * (0.05 + 0.08 * math.random()),
				aside = s * (i / (if big then 8 else 4) - 0.5) * 0.34,
				from = 0.25 * math.random(),
				to = 1 - 0.3 * math.random(),
				glow = 0.12,
				clear = 0.2 + 0.25 * math.random(),
			})
		end
		Fx.tear(at, { hairs = hairs, rough = 0.6, stay = b.hang * 0.5, gone = 0.2 })
		Fx.splash(b.floor, rgb(176, 218, 240), s * 0.95, 0.5)
		Fx.billow(b.out, s * 0.42, rgb(158, 188, 206), if big then 5 else 2, s * 6, 26, 0.42, 0.78)
		for i, blue in { main, foam, deep } do
			Fx.fling(b.out, "drop", blue, if big then 14 else 4, s * (0.8 + 0.25 * i), 0.18 + s * 0.04, 38, 0.7)
		end
		Fx.scorch(b.floor, s * 1.2, rgb(40, 50, 60), if big then 2 else 0.9)
	end,
	-- the hook drags the dark along: a ragged smear, and smoke that is torn off it
	noxling = function(b)
		local s = b.size
		local at = swing(b, s * 1.05, 0.3, 12)
		local dark = Torn.bundle(s * 0.26, 7, rgb(34, 12, 50), rgb(134, 66, 178), 0, math.random)
		Fx.tear(at, { hairs = dark, rough = 0.55, stay = b.hang * 0.6, gone = 0.24 })
		trailed(at, if b.heavy then 8 else 3, s * 0.3, rgb(46, 26, 62), 0.7)
		Fx.billow(b.out, s * 0.4, rgb(36, 20, 48), if b.heavy then 5 else 1, s * 4, 28, 0.6, 0.35)
		Fx.wisps(b.way.Position, rgb(84, 12, 116), if b.heavy then 6 else 2, 1.3, 5)
	end,
	-- the kit adds its clap and its note
	melodin = function(b)
		local s, big = b.size, b.heavy
		for i = 1, if big then 3 else 1 do
			local hairs: { Torn.Hair } = {
				{ colour = rgb(222, 84, 152), head = rgb(255, 190, 218), wide = s * 0.07, clear = 0.1, glow = 0.2 },
				{ colour = rgb(240, 200, 120), wide = s * 0.025, aside = s * 0.035, from = 0.2, to = 0.85, glow = 0.4 },
			}
			local up = if big then s * 0.2 * (i - 2) else 0
			local at = swing(b, s * (0.7 + 0.2 * (i % 3)), if i % 2 == 0 then 0.14 else -0.1, 14 * (2 - i), up)
			Fx.tear(at, { hairs = hairs, rough = 0.4, stay = b.hang * 0.6, gone = 0.18 })
		end
		Fx.billow(b.out, s * 0.4, rgb(236, 186, 204), if big then 6 else 2, s * 5, 28, 0.5, 0.5)
	end,
	terran = function(b)
		local s, big = b.size, b.heavy
		local out = b.way * CFrame.Angles(0.5, math.pi, 0)
		spikes(
			b.floor,
			s * 0.32,
			s * 0.6,
			if big then 7 else 4,
			{ rgb(112, 82, 56), rgb(150, 118, 84), rgb(66, 50, 38) },
			b.hang
		)
		Fx.fling(out, "chip", rgb(150, 118, 84), if big then 18 else 6, s, 0.4 + s * 0.13, 65, 0.7)
		Fx.fling(out, "splinter", rgb(112, 82, 56), if big then 10 else 4, s * 0.8, 0.3 + s * 0.08, 70, 0.55)
	end,
	-- hot steel: the shower of the kit, and the blow driven outward in short torn streaks
	forgekin = function(b)
		local s, big = b.size, b.heavy
		local count = if big then 9 else 5
		for i = 1, count do
			local ray = (b.face * CFrame.Angles(0, 0, rad(i * 360 / count + math.random() * 14))).RightVector
			local side = ray:Cross(b.face.LookVector)
			local long = s * (if i % 2 == 0 then 0.5 else 0.36)
			local middle = b.face.Position
			local hairs: { Torn.Hair } = {
				{ colour = rgb(236, 104, 24), head = rgb(255, 170, 70), wide = s * 0.09, glow = 0.35, clear = 0.1 },
				{ colour = rgb(255, 206, 120), wide = s * 0.035, from = 0.1, to = 0.8, glow = 0.6 },
			}
			Fx.tear(function(x: number): (Vector3, Vector3)
				return middle + ray * (s * 0.1 + long * x), side
			end, { hairs = hairs, stay = b.hang * 0.5, gone = 0.12, pieces = 4 })
		end
		local up = b.way * CFrame.Angles(0.7, math.pi, 0)
		Fx.fling(up, "ember", rgb(255, 150, 48), if big then 26 else 9, s * 1.2, 0.24 + s * 0.06, 75, 0.6)
	end,
}

-- how the ground of a race looks when something comes down on it: dust, and a crack that stays a moment
type Ground = { dust: Color3, crack: Color3?, rock: { Color3 }? }
local GROUND: { [string]: Ground } = {
	cindren = { dust = rgb(112, 96, 86), crack = rgb(255, 112, 36) },
	umbral = { dust = rgb(62, 54, 86) },
	zephyrin = { dust = rgb(168, 186, 172) },
	felyn = { dust = rgb(150, 128, 96) },
	undra = { dust = rgb(150, 196, 224) },
	noxling = { dust = rgb(88, 74, 100), crack = rgb(84, 12, 116) },
	melodin = { dust = rgb(214, 176, 186) },
	terran = { dust = rgb(176, 148, 112), crack = rgb(48, 36, 28), rock = { rgb(112, 82, 56), rgb(66, 50, 38) } },
	forgekin = { dust = rgb(150, 134, 120), crack = rgb(255, 132, 40), rock = { rgb(92, 86, 84), rgb(62, 56, 54) } },
}
local PLAIN: Ground = { dust = rgb(168, 150, 126) }

-- the ground answers. size: studs the shape of the last blow would have
function FinisherFx.ground(race: string, floor: Vector3, size: number, hard: boolean)
	local g = GROUND[race] or PLAIN
	if low() then
		size *= FinisherForce.LOW
	end
	floor += UP * 0.05
	Fx.dust(floor, size * 0.95, g.dust, 0.55, if low() then 6 else 11)
	local crack = g.crack
	if crack then
		local turned = CFrame.new(floor) * CFrame.Angles(0, math.random() * 6.28, 0)
		Fx.crackMark(turned, size * 1.1, size * 1.1, rgb(31, 31, 32), 0.9)
		if crack ~= g.dust and race ~= "terran" then
			-- it glows for a moment and stays as a dark split
			Fx.crackMark(turned * CFrame.new(0, 0.03, 0), size * 1.05, size * 1.05, crack, 0.2)
		end
	end
	if g.rock and hard then
		spikes(floor, size * 0.42, size * 0.26, if low() then 4 else 8, g.rock, 0.35)
	end
end

local function framed(at: Vector3, from: Vector3, along: Vector3): (CFrame, CFrame)
	local flat = Vector3.new(at.X - from.X, 0, at.Z - from.Z)
	local way = if flat.Magnitude > 0.1 then CFrame.lookAlong(at, flat) else CFrame.new(at)
	local lens = workspace.CurrentCamera.CFrame
	local away = (at - lens.Position).Unit
	local x = along - away * along:Dot(away)
	-- a blow straight at the lens has no way across the view
	x = if x.Magnitude > 0.25 * along.Magnitude and x.Magnitude > 1e-3 then x.Unit else lens.RightVector
	x = (x - away * x:Dot(away)).Unit
	local y = away:Cross(-x)
	y = if y.Y < 0 then -y else y
	-- a little in front of the body, or half of the shape is inside it
	return way, CFrame.fromMatrix(at - away * 0.9, x, y)
end

-- along: the way the weapon went. height: of the enemy. Second answer: false for a race whose kit adds its own impact
function FinisherFx.blow(
	race: string,
	at: Vector3,
	from: Vector3,
	along: Vector3,
	floor: Vector3,
	height: number,
	heavy: boolean
): boolean
	local draw, kind = BLOWS[race], FinisherForce.RACES[race]
	if not draw or not kind then
		return false
	end
	local way, face = framed(at, from, along)
	-- a blow that goes down throws forwards and up again
	local flat = Vector3.new(along.X, math.max(along.Y, 0), along.Z)
	local throw = flat + way.LookVector * 0.45 + UP * 0.3
	draw({
		size = FinisherForce.across(race, height, heavy, low()),
		hang = if heavy then kind.hang else kind.hang * 0.5,
		heavy = heavy and not low(),
		face = face,
		way = way,
		out = CFrame.lookAlong(way.Position, throw.Unit),
		floor = floor,
	})
	return race ~= "melodin" and race ~= "forgekin"
end

---------------------------------------------------------------- the beats of a boss finisher by weapon kit

-- wound: where the weapon is in the boss. floor: the ground under the wound. along: the way the weapon points.
-- size: of the boss, studs. plain: wood and iron
export type Moment = {
	char: Model,
	model: Model,
	race: string,
	plain: boolean,
	mine: boolean,
	wound: Vector3,
	floor: Vector3,
	along: Vector3,
	size: number,
}

local function look(m: Moment, weight: number)
	return { race = m.race, plain = m.plain, weight = weight }
end

-- the dual blades: one cut through the wound, across the view. turn: degrees from level, long: studs
local function twinLine(m: Moment, turn: number, long: number, weight: number)
	local lens = workspace.CurrentCamera.CFrame
	local d = lens.RightVector * math.cos(rad(turn)) + lens.UpVector * math.sin(rad(turn))
	local side = lens.LookVector:Cross(d).Unit
	local mid = m.wound - lens.LookVector * 0.9
	SlashFx.path(
		{ mid - d * long / 2, mid + side * long * 0.08, mid + d * long / 2 },
		{ side, side, side },
		0.9 * weight,
		look(m, weight)
	)
end

local BEATS: { [string]: (Moment) -> () } = {
	-- light greatsword (FinisherKits/light_greatsword). The weight goes in behind the blade
	lg_lean = function(m)
		SlashFx.ring(CFrame.lookAlong(m.wound - m.along * 0.3, m.along), 2, look(m, 0.9))
		SlashFx.flash(m.model, look(m, 0.9))
	end,
	-- the wrist wrenches over inside it
	lg_wrench = function(m)
		SlashFx.impact(m.wound - m.along * 0.4, -m.along, "heavy", not m.mine, look(m, 0.9))
		SlashFx.flash(m.model, look(m, 1.2))
		local out = CFrame.lookAlong(m.wound, UP - m.along * 0.5)
		Fx.fling(out, if m.plain then "chip" else "ember", SlashFx.colours(m.race, m.plain).body, if low() then 5 else 12, 8, 0.28, 45, 0.5)
		Fx.dust(m.floor, 3, rgb(168, 150, 126), 0.4, 6)
	end,
	-- overhead and down through head and shoulder
	lg_cleave = function(m)
		twinLine(m, 52, 12, 1.5)
		SlashFx.impact(m.wound + UP, -UP, "heavy", not m.mine, look(m, 1.4))
		SlashFx.flash(m.model, look(m, 1.2))
		SlashFx.speedLines(m.wound, -UP, look(m, 1.2))
		Fx.dust(m.floor, 4, rgb(168, 150, 126), 0.4, 8)
	end,
	-- dual blades (FinisherKits/dual_blades). The leap in: a ring from each edge
	twin_ring = function(m)
		local root = m.char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root then
			SlashFx.ring(CFrame.lookAlong(root.Position + UP * 0.6, UP), 3.8, look(m, 0.8))
			SlashFx.ring(CFrame.lookAlong(root.Position - UP * 0.6, UP), 3, look(m, 0.6))
		end
	end,
	twin_cross = function(m)
		twinLine(m, 36, 9, 1.3)
		twinLine(m, -36, 9, 1.3)
	end,
	-- the three big cuts of the left blade: high diagonal, low rising, the wide cross
	twin_high = function(m)
		twinLine(m, -38, 10, 1.15)
		SlashFx.impact(m.wound, workspace.CurrentCamera.CFrame.RightVector, "light", not m.mine, look(m, 1))
		SlashFx.flash(m.model, look(m, 0.8))
	end,
	twin_rise = function(m)
		twinLine(m, 34, 10, 1.15)
		SlashFx.impact(m.wound, workspace.CurrentCamera.CFrame.RightVector, "light", not m.mine, look(m, 1))
		SlashFx.flash(m.model, look(m, 0.8))
	end,
	twin_wide = function(m)
		twinLine(m, -10, 13, 1.35)
		SlashFx.impact(m.wound, workspace.CurrentCamera.CFrame.RightVector, "light", not m.mine, look(m, 1))
		SlashFx.flash(m.model, look(m, 0.8))
	end,
	-- both torn out to opposite sides
	twin_tear = function(m)
		twinLine(m, 32, 12, 1.55)
		twinLine(m, 26, 10, 1.1)
		SlashFx.impact(m.wound, -m.along, "heavy", not m.mine, look(m, 1.4))
		SlashFx.speedLines(m.wound, -m.along, look(m, 1.4))
	end,
	-- every cut he left in it opens at once
	twin_star = function(m)
		for i = 0, 7 do
			twinLine(m, i * 22.5 + (if i % 2 == 0 then 6 else -6), 8 + (i % 3) * 2, 1.1)
		end
		SlashFx.impact(m.wound, m.along, "finisher", not m.mine, look(m, 1.55))
		SlashFx.flash(m.model, look(m, 1.55))
		SlashFx.crack(m.floor, math.clamp(m.size * 0.5, 5, 9), look(m, 1.3))
	end,
	-- the skip in: what he leaves behind him
	dash = function(m)
		SlashFx.after(m.char, { race = m.race, plain = m.plain, copies = 3, apart = 0.03 })
	end,
	plant = function(m)
		local root = m.char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root then
			local foot = Vector3.new(root.Position.X, m.floor.Y, root.Position.Z)
			SlashFx.ring(CFrame.lookAlong(foot + UP * 0.2, UP), 3.6, look(m, 0.8))
			Fx.dust(foot + UP * 0.05, 3, rgb(168, 150, 126), 0.4, 6)
		end
	end,
	-- the blade goes in: on top of the race's own blow
	contact = function(m)
		SlashFx.impact(m.wound, m.along, "finisher", not m.mine, look(m, 1.55))
		SlashFx.flash(m.model, look(m, 1.55))
	end,
	sink = function(m)
		SlashFx.ring(CFrame.lookAlong(m.wound - m.along * 0.6, m.along), 2.2, look(m, 0.6))
	end,
	twist = function(m)
		SlashFx.impact(m.wound, m.along:Cross(UP), "heavy", not m.mine, look(m, 1.2))
		SlashFx.flash(m.model, look(m, 1))
	end,
	haul = function(m)
		SlashFx.speedLines(m.wound, UP + m.along * 0.3, look(m, 1.4))
		SlashFx.crack(m.floor, 4, look(m, 1))
	end,
	slam = function(m)
		SlashFx.crack(
			m.floor,
			math.clamp(m.size * 0.6, 6, 11),
			{ race = m.race, plain = m.plain, weight = 1.55, stay = 1.2 }
		)
		SlashFx.impact(m.wound, -UP, "finisher", not m.mine, look(m, 1.55))
		Fx.dust(m.floor, 7, rgb(168, 150, 126), 0.7, 12)
	end,
	rip = function(m)
		SlashFx.impact(m.wound, -m.along, "heavy", not m.mine, look(m, 1.4))
		SlashFx.speedLines(m.wound, -m.along, look(m, 1.55))
	end,
	stagger = function(m)
		Fx.dust(m.floor, 4, rgb(168, 150, 126), 0.4, 6)
	end,
	fall = function(m)
		SlashFx.crack(m.floor, math.clamp(m.size * 0.45, 5, 8), look(m, 1.2))
		Fx.dust(m.floor, 5, rgb(168, 150, 126), 0.6, 9)
	end,
	-- forgekin's hammer is knocked on the floor once, as a smith knocks on his anvil
	tap = function(m)
		local root = m.char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root then
			local at = root.CFrame:PointToWorldSpace(Vector3.new(3, 0, 2.5))
			at = Vector3.new(at.X, m.floor.Y + 0.1, at.Z)
			local ember = if m.plain then rgb(232, 232, 236) else rgb(255, 170, 70)
			Fx.fling(CFrame.lookAlong(at, UP), "ember", ember, 8, 2.5, 0.25, 70, 0.35)
			Fx.dust(at, 1.6, rgb(150, 134, 120), 0.3, 4)
		end
	end,
	-- forgekin's hammer: the thruster in the head lights while it hangs behind him
	ignite = function(m)
		local hand = (m.char:FindFirstChild("Right Arm") or m.char:FindFirstChild("RightHand")) :: BasePart?
		if not hand then
			return
		end
		local head = hand.Position + m.along * 3.75
		local out = CFrame.lookAlong(head, (m.along + UP * 0.2).Unit)
		if not m.plain then
			Fx.jet(out, 6, 3.4, 16, 14, 0.3)
			Fx.flames(head, 1.8, 0.35, 2, 1)
		end
		Fx.fling(out, "ember", if m.plain then rgb(232, 232, 236) else rgb(255, 170, 70), 10, 3, 0.3, 40, 0.45)
	end,
	-- the second strike rings like a bell: rings that leave the anvil one after another
	toll = function(m)
		local at = CFrame.lookAlong(m.floor + UP * 0.25, UP)
		local wide = math.clamp(m.size * 0.55, 5, 10)
		for i = 1, 3 do
			task.delay((i - 1) * 0.11 / speed(), function()
				SlashFx.ring(at, wide * (0.55 + 0.3 * i), look(m, 1.4 - 0.3 * i))
			end)
		end
		Fx.fling(at, "ember", if m.plain then rgb(232, 232, 236) else rgb(255, 150, 48), 24, wide, 0.4, 70, 0.6)
	end,
}

-- zephyrin's rapier (races6/night_rapier_finish): the five points of her star, right and up from the wound, in the order
-- they are pricked, so that the lines from one to the next draw it
local STAR = { { 0, 1 }, { 0.59, -0.81 }, { -0.95, 0.31 }, { 0.95, 0.31 }, { -0.59, -0.81 } }
local function starred(m: Moment, i: number): (Vector3, Vector3)
	local flat = Vector3.new(m.along.X, 0, m.along.Z)
	local way = if flat.Magnitude > 1e-3 then flat.Unit else Vector3.zAxis
	local wide = if m.size >= 12 then 1.5 elseif m.size >= 9 then 1.15 else 0.9
	local at = m.wound - way * 0.5 + way:Cross(UP) * (STAR[i][1] * wide) + UP * (STAR[i][2] * wide)
	return at, way
end
for i = 1, 5 do
	BEATS[`star{i}`] = function(m)
		local at, way = starred(m, i)
		SlashFx.thrust(CFrame.lookAlong(at - way * 4, way), 4.6, look(m, 0.8))
		SlashFx.impact(at, way, "light", not m.mine, look(m, 0.9))
	end
end
-- the salute: a star of light on the hilt
BEATS.glint = function(m)
	local hand = (m.char:FindFirstChild("Right Arm") or m.char:FindFirstChild("RightHand")) :: BasePart?
	if hand then
		SlashFx.impact(hand.Position + UP * 1.6, UP, "light", true, look(m, 0.6))
	end
end
-- the second lunge through the same point
BEATS.pierce = function(m)
	SlashFx.thrust(CFrame.lookAlong(m.wound - m.along * 5, m.along), 8, look(m, 1.4))
	SlashFx.impact(m.wound, m.along, "heavy", not m.mine, look(m, 1.4))
	SlashFx.flash(m.model, look(m, 1.2))
end
-- the blade is whipped clear
BEATS.whip = function(m)
	SlashFx.speedLines(m.wound - m.along * 1.5, UP * 0.5 - m.along, look(m, 0.9))
end
-- the five points go off, and the star stands between them for a moment
BEATS.burst = function(m)
	for i = 1, 5 do
		local a, way = starred(m, i)
		local b = starred(m, i % 5 + 1)
		local side = (b - a):Cross(way).Unit
		SlashFx.path({ a - way * 0.4, b - way * 0.4 }, { side, side }, 0.35, look(m, 1.2))
		SlashFx.impact(a, a - m.wound, "light", not m.mine, look(m, 1.1))
	end
	SlashFx.impact(m.wound, m.along, "finisher", not m.mine, look(m, 1.55))
	SlashFx.flash(m.model, look(m, 1.55))
	Fx.dust(m.floor, 4, rgb(168, 186, 172), 0.5, 9)
end

-- the katana's kit (races6/night_katana_finish.py). The umbral draw it in their own ink, others in their slash
local function inked(m: Moment, from: Vector3, to: Vector3, wide: number)
	if m.race ~= "umbral" then
		SlashFx.path({ from, to }, { m.along, m.along }, wide, look(m, 1))
		return
	end
	local side = (to - from):Cross(workspace.CurrentCamera.CFrame.LookVector)
	side = if side.Magnitude > 1e-3 then side.Unit else UP
	Fx.tear(function(x: number): (Vector3, Vector3)
		return from:Lerp(to, x), side
	end, { hairs = Torn.bundle(wide * 0.35, 3, INK, RIM, 0, math.random), rough = 0.3, stay = 0.14, gone = 0.14 })
end

-- the passing cut before the blade is driven back
BEATS.draw = function(m)
	local way = m.along:Cross(UP)
	way = if way.Magnitude > 1e-3 then way.Unit else Vector3.xAxis
	inked(m, m.wound - way * 4.5, m.wound + way * 4.5, 2.2)
end
-- the whole length pulled out through it
BEATS.drag = function(m)
	SlashFx.impact(m.wound, -m.along, "heavy", not m.mine, look(m, 1.2))
	SlashFx.speedLines(m.wound, m.along:Cross(UP), look(m, 1.2))
end
BEATS.flick = function(m)
	local root = m.char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		Fx.dust(Vector3.new(root.Position.X, m.floor.Y + 0.05, root.Position.Z), 2.2, rgb(120, 112, 130), 0.3, 4)
	end
end
-- the guard meets the scabbard, and what was cut opens: three lines through the wound, one after another
BEATS.noto = function(m)
	local held = m.char:FindFirstChild("Weapon") :: BasePart?
	if held then
		SlashFx.ring(CFrame.lookAlong(held.Position, held.CFrame.LookVector), 1.1, look(m, 0.5))
	end
	local lens = workspace.CurrentCamera.CFrame
	local long = math.clamp(m.size * 0.55, 4, 8)
	for i, turned in { 28, -36, 84 } do
		task.delay((i - 1) * 0.07 / speed(), function()
			local way = lens.RightVector * math.cos(rad(turned)) + lens.UpVector * math.sin(rad(turned))
			local middle = m.wound - lens.LookVector
			inked(m, middle - way * long, middle + way * long, 1.8)
		end)
	end
end

-- melodin's war fan (races6/night_fan_finish): what the fan cut opens like a fan, torn ribs spread from one root across
-- the view. tilt: degrees the whole spread is turned. long: studs of a rib
local function ribbed(m: Moment, count: number, long: number, tilt: number)
	local lens = workspace.CurrentCamera.CFrame
	local root = m.wound - lens.LookVector * 1.1
	for i = 1, Fx.thin(count) do
		local a = rad(tilt + 15 + 150 * (i - 1) / math.max(1, count - 1))
		local ray = lens.RightVector * math.cos(a) + lens.UpVector * math.sin(a)
		local side = ray:Cross(lens.LookVector)
		local hairs: { Torn.Hair } = {
			{
				colour = if m.plain then rgb(226, 228, 236) else rgb(222, 84, 152),
				head = if m.plain then rgb(255, 255, 255) else rgb(255, 190, 218),
				wide = long * 0.11,
				clear = 0.15,
				glow = 0.2,
			},
			{
				colour = if m.plain then rgb(255, 255, 255) else rgb(240, 200, 120),
				wide = long * 0.035,
				from = 0.2,
				to = 0.9,
				glow = 0.45,
			},
		}
		Fx.tear(function(x: number): (Vector3, Vector3)
			return root + ray * (long * (0.12 + 0.88 * x)), side
		end, { hairs = hairs, rough = 0.3, stay = 0.16, gone = 0.14, pieces = 4 })
	end
end

-- the fan snaps open inside it
BEATS.bloom = function(m)
	ribbed(m, 7, math.clamp(m.size * 0.45, 3.4, 6.5), 0)
	SlashFx.impact(m.wound, UP, "heavy", not m.mine, look(m, 1.3))
	SlashFx.flash(m.model, look(m, 1.2))
end
-- she snaps it shut with her back to it: everything it was cut with opens at once
BEATS.click = function(m)
	local long = math.clamp(m.size * 0.6, 4.5, 8.5)
	ribbed(m, 9, long, 0)
	task.delay(0.08 / speed(), function()
		ribbed(m, 7, long * 0.65, 180)
	end)
	SlashFx.impact(m.wound, -UP, "finisher", not m.mine, look(m, 1.55))
	SlashFx.flash(m.model, look(m, 1.55))
	Fx.dust(m.floor, 5, rgb(214, 176, 186), 0.6, 10)
end
-- the thrown fan bites as it goes round
BEATS.saw = function(m)
	local held = m.char:FindFirstChild("Weapon") :: BasePart?
	if held then
		local way = held.Position - m.wound
		way = if way.Magnitude > 1e-3 then way.Unit else UP
		SlashFx.speedLines(held.Position, way:Cross(UP), look(m, 0.9))
		SlashFx.impact(held.Position, way:Cross(UP), "light", not m.mine, look(m, 1))
	end
end

-- felyn's claws (races6/night_claws_finish): three torn lines through the wound for every swipe, the other way each time
local raked = 0
BEATS.rake = function(m)
	raked += 1
	local lens = workspace.CurrentCamera.CFrame
	local turned = rad(if raked % 2 == 0 then 38 else -38)
	local way = lens.RightVector * math.cos(turned) + lens.UpVector * math.sin(turned)
	local side = way:Cross(lens.LookVector)
	local long = math.clamp(m.size * 0.5, 3.6, 6.5)
	local middle = m.wound - lens.LookVector * 1.1
	for i = -1, 1 do
		local hairs: { Torn.Hair } = {
			{
				colour = if m.plain then rgb(226, 228, 236) else rgb(214, 104, 30),
				head = if m.plain then rgb(255, 255, 255) else rgb(255, 214, 150),
				wide = long * (if i == 0 then 0.075 else 0.055),
				clear = 0.1,
				glow = 0.3,
			},
			{
				colour = if m.plain then rgb(255, 255, 255) else rgb(255, 244, 224),
				wide = long * 0.022,
				from = 0.3,
				glow = 0.6,
			},
		}
		local from = middle + side * (i * long * 0.17) - way * (long * 0.5)
		Fx.tear(function(x: number): (Vector3, Vector3)
			return from + way * (long * x) + side * (math.sin(x * math.pi) * long * 0.07), side
		end, { hairs = hairs, rough = 0.5, draw = 0.03, stay = 0.12, gone = 0.08 })
	end
	Fx.fling(CFrame.lookAlong(m.wound, way), "chip", rgb(158, 134, 104), if low() then 3 else 7, 6, 0.24, 40, 0.4)
	local Sfx = require(script.Parent:WaitForChild("Sfx")) :: any
	Sfx.play("hit_light", { at = m.wound, race = m.race })
end

---------------------------------------------------------------- the umbrella's canopy (FinisherKits/umbrella)
-- Body6 holds a paired clip's umbrella shut, so a kit's finisher opens it itself: a copy of the open mesh rides on the
-- one in the hand, and the furled one is hidden under it until it is shut again
do
	local canopies: { [Model]: { parts: { BasePart }, hidden: { BasePart } } } = setmetatable({}, { __mode = "k" }) :: any

	local function formOf(part: BasePart): string?
		local said = part:GetAttribute("Form")
		if type(said) == "string" then
			return said
		end
		if not part:IsA("MeshPart") then
			return nil
		end
		local meshes = game:GetService("ReplicatedStorage"):FindFirstChild("Meshes")
		for _, mesh in if meshes then meshes:GetDescendants() else {} do
			if mesh:IsA("MeshPart") and mesh.MeshId == part.MeshId then
				if string.find(mesh.Name, "_open") then
					return "open"
				elseif string.find(mesh.Name, "_closed") or string.find(mesh.Name, "_shut") then
					return "closed"
				end
			end
		end
		return nil
	end

	local function shut(char: Model)
		local made = canopies[char]
		if not made then
			return
		end
		canopies[char] = nil
		for _, part in made.parts do
			part:Destroy()
		end
		for _, part in made.hidden do
			part.LocalTransparencyModifier = 0
		end
	end

	local function open(char: Model)
		shut(char)
		local made: { parts: { BasePart }, hidden: { BasePart } } = { parts = {}, hidden = {} }
		local closed = {}
		for _, part in char:GetChildren() do
			if part.Name ~= "Weapon" or not part:IsA("BasePart") then
				continue
			end
			local form = formOf(part)
			if form == "closed" then
				table.insert(closed, part)
			elseif form == "open" then
				local copy = part:Clone()
				for _, child in copy:GetChildren() do
					if not (child:IsA("SpecialMesh") or child:IsA("SurfaceAppearance")) then
						child:Destroy()
					end
				end
				copy.Name, copy.Transparency, copy.Anchored = "Canopy", 0, false
				copy.CFrame = part.CFrame
				local weld = Instance.new("Weld")
				weld.Part0, weld.Part1 = part, copy
				weld.Parent = copy
				copy.Parent = char
				table.insert(made.parts, copy)
			end
		end
		-- without an open mesh the furled one stays
		if #made.parts == 0 then
			return
		end
		for _, part in closed do
			part.LocalTransparencyModifier = 1
			table.insert(made.hidden, part)
		end
		canopies[char] = made
		-- a finisher that is broken off may not leave it open
		task.delay(3.5 / speed(), function()
			if canopies[char] == made then
				shut(char)
			end
		end)
	end

	-- the middle of the canopy, ahead of the hand along the shaft
	local function crown(m: Moment): Vector3
		local made = canopies[m.char]
		return if made then made.parts[1].Position else m.wound - m.along * 1.5
	end

	local function water(m: Moment, at: Vector3, out: Vector3, count: number, wide: number)
		if m.race ~= "undra" or low() then
			return
		end
		for i, blue in { rgb(70, 154, 218), rgb(222, 242, 250), rgb(34, 98, 170) } do
			local way = CFrame.lookAlong(at, out)
			Fx.fling(way, "drop", blue, count, wide * (0.8 + 0.25 * i), 0.3, 70, 0.6)
		end
	end

	BEATS.um_open = function(m)
		open(m.char)
		local at = crown(m)
		SlashFx.ring(CFrame.lookAlong(at, m.along), 2.6, look(m, 0.9))
		water(m, at, m.along, 5, 2.5)
	end
	BEATS.um_shut = function(m)
		local at = crown(m)
		shut(m.char)
		water(m, at, -m.along, 3, 1.5)
	end
	-- it opens in the wound or against it: the biggest water of the clip
	BEATS.um_burst = function(m)
		open(m.char)
		SlashFx.ring(CFrame.lookAlong(m.wound - m.along * 0.5, m.along), 5, look(m, 1.55))
		SlashFx.ring(CFrame.lookAlong(m.floor + UP * 0.2, UP), 6, look(m, 1))
		SlashFx.impact(m.wound, m.along, "finisher", not m.mine, look(m, 1.55))
		if m.race == "undra" then
			Fx.splash(m.floor, rgb(176, 218, 240), math.clamp(m.size * 0.6, 5, 10), 0.6)
		end
		water(m, m.wound, UP - m.along, 14, 6)
	end
end

-- the spear: everything it does is a long line or a wheel
local function underfoot(m: Moment): Vector3?
	local root = m.char:FindFirstChild("HumanoidRootPart") :: BasePart?
	return root and Vector3.new(root.Position.X, m.floor.Y, root.Position.Z)
end

-- the pole goes round over him
BEATS.spearWheel = function(m)
	local foot = underfoot(m)
	if foot then
		SlashFx.ring(CFrame.lookAlong(foot + UP * 5.4, UP), 5, look(m, 0.9))
	end
end

-- one needle of light from behind the hands and out through the far side
BEATS.spearPierce = function(m)
	SlashFx.thrust(CFrame.lookAlong(m.wound - m.along * 7, m.along), 12, look(m, 1.55))
	SlashFx.speedLines(m.wound + m.along * 1.5, m.along, look(m, 1.4))
end

BEATS.spearLever = function(m)
	SlashFx.speedLines(m.wound, UP, look(m, 1.4))
	local foot = underfoot(m)
	if foot then
		SlashFx.crack(foot, 5, look(m, 1))
		Fx.dust(foot + UP * 0.05, 4, rgb(168, 150, 126), 0.5, 8)
	end
end

-- the flat of the whole pole, taken round at the waist
BEATS.spearReap = function(m)
	local foot = underfoot(m)
	if foot then
		SlashFx.ring(CFrame.lookAlong(foot + UP * 2.6, UP), 6.5, look(m, 1.4))
	end
	SlashFx.impact(m.wound, m.along:Cross(UP), "heavy", not m.mine, look(m, 1.4))
	SlashFx.flash(m.model, look(m, 1.2))
end

BEATS.spearDrive = function(m)
	local foot = underfoot(m)
	if foot then
		Fx.dust(foot + UP * 0.05, 4, rgb(168, 150, 126), 0.45, 8)
	end
	Fx.dust(m.floor, 3, rgb(168, 150, 126), 0.4, 6)
end

-- the butt bites into the floor
BEATS.spearButt = function(m)
	local foot = underfoot(m)
	if foot then
		SlashFx.crack(foot, 4.5, look(m, 1.1))
		SlashFx.ring(CFrame.lookAlong(foot + UP * 0.2, UP), 2.6, look(m, 0.7))
	end
end

BEATS.spearVault = function(m)
	SlashFx.after(m.char, { race = m.race, plain = m.plain, copies = 3, apart = 0.04 })
	local foot = underfoot(m)
	if foot then
		SlashFx.speedLines(foot + UP * 2, UP + m.along, look(m, 1.2))
	end
end

-- the falling crescent: one line from high over him down into it
BEATS.spearFall = function(m)
	SlashFx.thrust(CFrame.lookAlong(m.wound + UP * 8 - m.along * 3, m.along * 3 - UP * 8), 11, look(m, 1.55))
	SlashFx.speedLines(m.wound, -UP, look(m, 1.55))
	SlashFx.flash(m.model, look(m, 1.55))
end

-- the terran's sword and shield (finish_kits/sword_shield): the sword is the chisel, the shield the mallet, and the
-- rock answers every blow on the pommel
do
	local Sfx = require(script.Parent:WaitForChild("Sfx"))
	local STONE = { rgb(112, 82, 56), rgb(150, 118, 84), rgb(66, 50, 38) }

	local function knock(m: Moment, hard: number)
		-- the shield rings on the hilt, a little behind the wound
		local hilt = m.wound - m.along * 2.4
		SlashFx.impact(hilt, m.along, "heavy", not m.mine, look(m, 1.1 * hard))
		SlashFx.impact(m.wound, m.along, "heavy", not m.mine, look(m, 1.2 * hard))
		SlashFx.flash(m.model, look(m, hard))
		local on = CFrame.lookAlong(m.wound, m.along)
		Fx.fling(on, "chip", STONE[2], if low() then 4 else math.floor(9 * hard), 6 * hard, 0.7, 65, 0.6)
		Fx.dust(m.floor, 4 * hard, rgb(176, 148, 112), 0.5, if low() then 4 else 8)
		spikes(m.floor, 2.6 * hard, 2 * hard, if low() then 3 else 6, STONE, 0.3)
		Sfx.play("hit_light", { at = hilt, race = m.race })
	end

	BEATS.keyKnock = function(m)
		knock(m, 1)
	end
	BEATS.keyDrive = function(m)
		knock(m, 1.45)
	end
	-- the face of the shield throws it off the blade
	BEATS.keyShove = function(m)
		SlashFx.impact(m.wound, m.along, "finisher", not m.mine, look(m, 1.4))
		SlashFx.speedLines(m.wound, m.along, look(m, 1.4))
		Fx.fling(CFrame.lookAlong(m.wound, m.along), "splinter", STONE[1], if low() then 4 else 10, 7, 0.6, 70, 0.55)
		Fx.dust(m.floor, 6, rgb(176, 148, 112), 0.6, if low() then 5 else 10)
		Sfx.play("hit_finisher", { at = m.wound, race = m.race })
	end
end

-- the scythe (races6/night_scythe_finish.py): the yank drags dust and the dark back along the haft
BEATS.reapHook = function(m)
	local back = -Vector3.new(m.along.X, 0, m.along.Z)
	if back.Magnitude > 0.1 then
		SlashFx.speedLines(m.wound, back.Unit, look(m, 1.3))
		Fx.dust(m.floor + back.Unit * 1.5, 4.5, rgb(88, 74, 100), 0.45, 7)
	end
	Fx.wisps(m.wound, SlashFx.hue(m.race), 4, 1.2, 4)
end
-- the turn into the last reap leaves him behind, and the dark gathers on the blade
BEATS.reapMoon = function(m)
	SlashFx.after(m.char, { race = m.race, plain = m.plain, copies = 4, apart = 0.025 })
	local root = m.char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		Fx.wisps(root.Position, SlashFx.hue(m.race), 6, 1.4, 6)
	end
end

-- false when nothing is drawn for this beat
function FinisherFx.beat(what: string, m: Moment): boolean
	local draw = BEATS[what]
	if draw then
		draw(m)
	end
	return draw ~= nil
end

-- where somebody was when he struck, for a race that is gone before it is felt
function FinisherFx.after(char: Model)
	if low() then
		return
	end
	local ghost = Instance.new("Model")
	ghost.Name = "Afterimage"
	local count = 0
	for _, part in char:GetDescendants() do
		if part:IsA("BasePart") and part.Transparency < 0.9 and count < 24 then
			local copy = part:Clone()
			for _, child in copy:GetChildren() do
				if not child:IsA("SpecialMesh") then
					child:Destroy()
				end
			end
			copy.Anchored, copy.CanCollide, copy.CanQuery, copy.CanTouch = true, false, false, false
			copy.CastShadow, copy.Color, copy.Material = false, INK, Enum.Material.SmoothPlastic
			copy.Transparency = 0.35
			copy.Parent = ghost
			count += 1
		end
	end
	local rim = Instance.new("Highlight")
	rim.FillColor, rim.FillTransparency = INK, 0.25
	rim.OutlineColor, rim.OutlineTransparency = RIM, 0.1
	rim.DepthMode = Enum.HighlightDepthMode.Occluded
	rim.Parent = ghost
	ghost.Parent = workspace
	local gone = TweenInfo.new(0.3 / speed(), Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.1 / speed())
	TweenService:Create(rim, gone, { FillTransparency = 1, OutlineTransparency = 1 }):Play()
	for _, part in ghost:GetChildren() do
		if part:IsA("BasePart") then
			TweenService:Create(part, gone, { Transparency = 1 }):Play()
		end
	end
	Debris:AddItem(ghost, 0.45 / speed())
end

-- the impact frame of the last blow, for the one who strikes it
local framedAt = -math.huge
function FinisherFx.frame()
	local now = os.clock()
	if low() or now - framedAt < FinisherForce.APART then
		return
	end
	framedAt = now
	local hard = Instance.new("ColorCorrectionEffect")
	hard.Name = "ImpactFrame"
	hard.Contrast, hard.Saturation = FinisherForce.CONTRAST, FinisherForce.SATURATION
	hard.Brightness = FinisherForce.BRIGHTNESS
	hard.Parent = Lighting
	local back = TweenInfo.new(
		FinisherForce.BACK,
		Enum.EasingStyle.Quad,
		Enum.EasingDirection.Out,
		0,
		false,
		FinisherForce.FRAME
	)
	TweenService:Create(hard, back, { Contrast = 0, Saturation = 0, Brightness = 0 }):Play()
	Debris:AddItem(hard, FinisherForce.FRAME + FinisherForce.BACK + 0.05)
end

-- a little of the same while the weapon stays in
local HOLDS: { [string]: (Vector3) -> () } = {
	cindren = function(at)
		Fx.flames(at, 1.4, 0.3, 1, 0.8)
	end,
	umbral = function(at)
		Fx.wisps(at, rgb(28, 22, 46), 2, 1.1, 2)
	end,
	undra = function(at)
		Fx.fling(CFrame.lookAlong(at, UP), "drop", rgb(48, 136, 245), 2, 2, 0.4, 60, 0.4)
	end,
	noxling = function(at)
		Fx.wisps(at, rgb(84, 12, 116), 1, 1, 2)
	end,
	forgekin = function(at)
		Fx.fling(CFrame.lookAlong(at, UP), "ember", rgb(255, 170, 70), 2, 2.5, 0.3, 60, 0.4)
	end,
	terran = function(at)
		Fx.fling(CFrame.lookAlong(at, UP), "chip", rgb(112, 82, 56), 1, 1.5, 0.5, 70, 0.4)
	end,
}
function FinisherFx.hold(race: string, at: Vector3)
	local hold = HOLDS[race]
	if hold then
		hold(at)
	end
end

return FinisherFx
