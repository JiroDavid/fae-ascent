-- the bandit: somebody who fights like a person (Mobs.Duel)
local Enemy = require("../src/shared/Rules/Enemy")
local MobClip = require("../src/shared/Rules/MobClip")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local Mobs = require("../src/shared/Data/Mobs")

local FRAME = 1 / 60

local function sense(z: number): any
	return {
		target = { x = 0, z = z, seen = true },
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

local function guarding(): any
	local b = Enemy.new("bandit", 1, 0, 0, 0)
	Enemy.become(b, "guard", 1, 1.3)
	return b
end

return {
	["he looks before he comes, circles, and pauses after every string"] = function()
		local b, now = Enemy.new("bandit", 1, 0, 0, 0), 0
		local seen, order, sideways, ended = {}, {}, 0, nil
		local pause = math.huge
		for _ = 1, 60 * 40 do
			now += FRAME
			local x = b.x
			Enemy.step(b, sense(-12), now, FRAME)
			sideways += if b.state == "chase" then math.abs(b.x - x) else 0
			if not seen[b.state] then
				seen[b.state] = now
				table.insert(order, b.state)
			end
			if Enemy.attacking(b) then
				if ended then
					pause = math.min(pause, now - ended)
				end
				ended = nil
			elseif not ended then
				ended = now
			end
		end
		assert(order[1] == "wary" and order[2] == "chase", table.concat(order, " "))
		assert(seen.telegraph > Mobs.bandit.duel.alert + 0.7, `he strikes after {seen.telegraph} s`)
		assert(seen.guard, "he never raises his blade")
		assert(sideways > 20, `he went {sideways} studs round`)
		assert(pause > 0.6, `only {pause} s between two attacks`)
	end,
	["his raised blade throws a light blow back and the answer follows"] = function()
		local b = guarding()
		assert(Enemy.parries(b, "light", 0, -5, 1.2) and b.state == "parry")
		assert(Enemy.parries(b, "light", 0, -5, 1.4) and b.state == "parry" and b.start == 1.2)
		local now = 1.4
		while now < 2.2 and b.state ~= "telegraph" do
			now += FRAME
			Enemy.step(b, sense(-5), now, FRAME)
		end
		assert(b.attack == "riposte", b.state)
	end,
	["a blow from behind goes through, a heavy one breaks the guard and he kneels"] = function()
		local b = guarding()
		assert(not Enemy.parries(b, "light", 0, 5, 1.2) and b.state == "guard")
		assert(not Enemy.parries(b, "heavy", 0, -5, 1.2))
		assert(Enemy.hit(b, "heavy", 0, -5, 1.2) == "break" and b.state == "kneel")
		assert(not Enemy.canFinish(b, "a"), "no finisher on anybody but a boss")
	end,
	["nobody else throws blows back"] = function()
		for kind in Mobs do
			if kind ~= "bandit" then
				local b = Enemy.new(kind, 1, 0, 0, 0)
				assert(not Enemy.parries(b, "light", 0, -5, 1))
			end
		end
	end,
	["steps of a string end where the way ends"] = function()
		local attack = Mobs.bandit.attacks.string
		assert(Enemy.travelled(attack, 0.5) == 0 and math.abs(Enemy.travelled(attack, 2.2) - 1) < 1e-6)
		-- he stands still while the last blow hangs
		assert(Enemy.travelled(attack, 1.3) == Enemy.travelled(attack, 1.9))
	end,
	["between the blows of a string he turns after you, without a jump"] = function()
		local b, now = Enemy.new("bandit", 1, 0, 0, 0), 0
		b.hurt, b.next = true, "string"
		local x, z, jump = b.x, b.z, 0
		local yaw = nil
		for _ = 1, 60 * 6 do
			now += FRAME
			local s = sense(-6)
			if b.state == "strike" or (b.attack == "string" and now - b.start > 0.75) then
				-- he has walked round to the side
				s.target.x, s.target.z = 5, -4
				yaw = yaw or b.yaw
			end
			x, z = b.x, b.z
			Enemy.step(b, s, now, FRAME)
			if b.attack == "string" then
				jump = math.max(jump, math.sqrt((b.x - x) ^ 2 + (b.z - z) ^ 2))
			elseif yaw then
				break
			end
		end
		assert(yaw and math.abs(b.yaw - yaw) > 0.5, "he goes on into the air")
		assert(jump < 1, `he jumped {jump} studs in a frame`)
	end,
	["there is a clip for everything he can do, and its joints move with their turns"] = function()
		local states = {
			{ state = "idle" },
			{ state = "idle", speed = 3 },
			{ state = "wary" },
			{ state = "guard" },
			{ state = "parry" },
			{ state = "chase", speed = 0 },
			{ state = "chase", speed = 4, way = "left" },
			{ state = "chase", speed = 4, way = "right" },
			{ state = "chase", speed = 4, way = "back" },
			{ state = "chase", speed = 4, way = "front" },
			{ state = "chase", speed = 14, way = "front" },
			{ state = "stagger", react = "light", side = "left" },
			{ state = "stagger", react = "heavy", side = "back" },
			{ state = "stagger" },
			{ state = "kneel" },
			{ state = "launched" },
			{ state = "launched", react = "slam" },
			{ state = "downed" },
			{ state = "rise" },
			{ state = "pinned" },
			{ state = "dead" },
		}
		for _, moment in states :: { any } do
			moment.duel = true
			local name = MobClip.names(moment)[1]
			assert(MobClipIndex.has("bandit", name), `no clip {name}`)
		end
		for name in MobClipIndex.raw.bandit do
			local clip = MobClipIndex.get("bandit", name) :: any
			for joint, track in clip.joints do
				assert(#clip.at[joint].times == #track.times, `{name} {joint}`)
			end
		end
	end,
}
