local fs = require("@lune/fs")
local Enemy = require("../src/shared/Rules/Enemy")
local Mobs = require("../src/shared/Data/Mobs")

local FRAME = 1 / 60

local function sense(x: number): any
	return {
		target = { x = x, z = 0, seen = true },
		ask = function()
			return true
		end,
		room = function(_, _, distance)
			return distance
		end,
		roll = function()
			return 0.5
		end,
		slow = 0,
		pushX = 0,
		pushZ = 0,
	}
end

-- an enemy at home in 0, 0 with the sea from `shore` on, after somebody who swims at `x`. The way MobService does it:
-- a step into the water is refused, and what is cut off is asked a few times a second
local function chase(kind: string, shore: number, x: number, seconds: number)
	local b = Enemy.new(kind, 1, 0, 0, 0)
	b.hurt = true
	local s = sense(x)
	local now, furthest, left = 0, 0, nil
	for frame = 1, math.round(seconds / FRAME) do
		now += FRAME
		local px, pz = b.x, b.z
		Enemy.step(b, s, now, FRAME)
		if b.x > shore then
			b.x, b.z = px, pz
		end
		furthest = math.max(furthest, b.x)
		if frame % 9 == 0 then
			local far = math.sqrt((x - b.x) ^ 2 + b.z ^ 2)
			local cut = far > Enemy.arm(b.data) and shore - b.x < b.data.radius + 4
			if Enemy.waits(b, cut, now) then
				left = now
				s.target = nil
			end
		end
	end
	return b, furthest, left
end

return {
	["it stops at the shore, gives up and goes home"] = function()
		for _, kind in { "slime", "boar", "wolf", "oni", "wendigo" } do
			local b, furthest, left = chase(kind, 20, 42, 30)
			assert(furthest <= 20, `{kind} went {furthest} studs`)
			assert(left and left > Enemy.SHORE, `{kind} stays`)
			assert(b.state == "idle" and not b.hurt and math.abs(b.x) < 12, `{kind} is not home: {b.state} at {b.x}`)
		end
	end,
	["somebody in the shallows it can reach goes on fighting it"] = function()
		local _, _, left = chase("oni", 20, 24, 12)
		assert(not left, "it gave up though it could strike him")
	end,
	["it only gives up after waiting without a break, and ends its blow first"] = function()
		local b = Enemy.new("slime", 1, 0, 0, 0)
		b.state = "chase"
		assert(not Enemy.waits(b, true, 10) and not Enemy.waits(b, true, 12))
		assert(not Enemy.waits(b, false, 12.2) and not Enemy.waits(b, true, 13), "he came ashore, it starts again")
		b.state = "strike"
		assert(not Enemy.waits(b, true, 16))
		b.state = "chase"
		assert(Enemy.waits(b, true, 16.1) and b.state == "leash" and Enemy.immune(b))
		assert(not Enemy.waits(b, true, 30), "it is on its way home")
	end,
	["nobody shoots it for free out of the water"] = function()
		for kind, data in Mobs do
			local b, arm = Enemy.new(kind, 1, 0, 0, 0), Enemy.arm(data)
			assert(arm > data.radius, kind)
			if not data.boss then
				assert(Enemy.unfair(b, arm + 1, 0, 0, true), `{kind} can be shot from the water`)
				assert(not Enemy.unfair(b, arm + 1, 0, 0, false) or arm + 1 > data.keep, `{kind} on dry land`)
				assert(not Enemy.unfair(b, arm - 0.5, 0, 0, true), `{kind} strikes him and cannot be struck`)
			end
		end
		assert(Enemy.unfair(Enemy.new("slime", 1, 0, 0, 0), 0 / 0, 0, 0, true))
		assert(Enemy.arm(Mobs.boar) < 12 and Enemy.arm(Mobs.spitter) == 48, "a charge does not reach him, a shot does")
	end,
	["the server asks for water at every step and every blow"] = function()
		local source = fs.readFile("src/server/Services/MobService.luau")
		for _, words in
			{
				"depth > Walls.SHALLOW",
				"Enemy.waits(b, cut, t)",
				"at.Z, Walls.wet(at))",
				"Costs = { Water = math.huge }",
				"return Walls.dry(feet(mob), way,",
			}
		do
			assert(string.find(source, words, 1, true), words)
		end
	end,
	["people stand where a cast finds the floor"] = function()
		local rig = fs.readFile("src/server/Services/NpcRigService.luau")
		assert(not string.find(rig, "spec.groundY", 1, true), "a fixed height wins over the floor")
		assert(not string.find(fs.readFile("src/shared/Data/NpcTownsfolk.luau"), "groundY", 1, true))
		local start = fs.readFile("src/server/init.server.luau")
		local piers = string.find(start, "Services.FerryService).start", 1, true) :: number
		local people = string.find(start, "Services.NpcRigService).start", 1, true) :: number
		assert(piers < people, "Nerin and Shiori stand on piers that the ferry lays")
	end,
}
