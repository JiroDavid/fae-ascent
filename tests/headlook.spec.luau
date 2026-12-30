local Engine = require("./fake/engine")
local HeadLook = require("../src/shared/Rules/HeadLook")

local function towards(degrees, up)
	local yaw, pitch = math.rad(degrees), math.rad(up or 0)
	return HeadLook.aim(-math.sin(yaw) * math.cos(pitch), math.sin(pitch), -math.cos(yaw) * math.cos(pitch))
end

local function near(a, b, by)
	return math.abs(a - b) < (by or 1e-6)
end

return {
	["the head looks where the camera looks, as far as it goes"] = function()
		assert(near(towards(30), math.rad(30)) and near(towards(-30), math.rad(-30)))
		assert(near(towards(95), HeadLook.SIDE))
		assert(near(select(2, towards(0, 80)), HeadLook.UP) and near(select(2, towards(0, -80)), HeadLook.DOWN))
	end,
	["all the way round it never jumps"] = function()
		local last = towards(-180)
		for degrees = -179, 180 do
			local yaw = towards(degrees)
			assert(math.abs(yaw - last) < math.rad(4), degrees)
			last = yaw
		end
		assert(near(towards(180), 0) and near(towards(-180), 0))
	end,
	["the neck does not turn past the shoulder"] = function()
		local side = math.rad(70)
		assert(HeadLook.within(side, 0, 0) == side)
		-- the chest of a stance looks right, the head ahead
		assert(near(HeadLook.within(side, 0, math.rad(-40)), math.rad(40)))
		assert(HeadLook.within(side, 0, math.rad(-120)) == 0)
	end,
	["the chest helps only when it goes far"] = function()
		assert(HeadLook.chest(math.rad(30)) == 0 and HeadLook.chest(math.rad(70)) > math.rad(10))
		assert(HeadLook.chest(math.rad(-70)) == -HeadLook.chest(math.rad(70)))
	end,
	["off in casts, finishers and rolls"] = function()
		assert(HeadLook.share("cast", 0) == 0 and HeadLook.share("other", 0) == 0 and HeadLook.share("roll", 0) == 0)
		assert(HeadLook.share("ground", 0) == 1 and HeadLook.share("ground", 1) < 1)
	end,
	["the spring arrives, does not swing over, and long frames do not break it"] = function()
		for _, dt in { 1 / 240, 1 / 60, 1 / 10, 1 } do
			local x, v = 0, 0
			for _ = 1, math.ceil(2 / dt) do
				x, v = HeadLook.spring(x, v, 1, 16, dt)
				assert(x <= 1 + 1e-9 and x >= 0, dt)
			end
			assert(near(x, 1, 1e-3), dt)
		end
	end,
	["it is said when it changed, at most eight times a second, and the last one twice"] = function()
		local said, sent = HeadLook.quiet(), 0
		local function run(from, til, yawAt)
			sent = 0
			for frame = math.floor(from * 60) + 1, til * 60 do
				if HeadLook.tell(said, yawAt(frame / 60), 0, frame / 60) then
					sent += 1
				end
			end
			return sent
		end
		local still = run(0, 1, function()
			return 0
		end)
		assert(still == 0, still)
		local turning = run(1, 3, function(t)
			return math.sin(t * 3)
		end)
		assert(turning > 8 and turning <= 17, turning)
		local kept = math.sin(9)
		local after = run(3, 5, function()
			return kept
		end)
		assert(after >= 1 and after <= 2 and said.yaw == math.round(math.deg(kept)), after)
		-- and now and then for whoever has just come near, before the old one is over
		assert(run(5, 5 + HeadLook.STALE, function()
			return kept
		end) >= 2)
	end,
	["what it says passes the check, nonsense does not"] = function()
		local said, at = HeadLook.quiet(), 0
		for degrees = -180, 180, 7 do
			at += 1
			local goal, up = towards(degrees, degrees / 2)
			local yaw, pitch = HeadLook.tell(said, goal, up, at)
			assert(yaw == nil or HeadLook.check(yaw, pitch))
		end
		for i, bad in
			{ { nil, 0 }, { 0 / 0, 0 }, { 0, 0 / 0 }, { math.huge, 0 }, { "1", 0 }, { 90, 0 }, { 0, 60 }, { 0, -45 } }
		do
			assert(not HeadLook.check(bad[1], bad[2]), i)
		end
	end,
	["the server passes it on to the others near by, not too often"] = function()
		local server = Engine.server(Engine.world())
		server.service("LookService").start()
		local one, two, three = server.join(1), server.join(2), server.join(3)
		three.Character.HumanoidRootPart.Position = Engine.Vector3.new(500, 0, 0)
		server.send(one, "Look", 20, -10)
		local sent = server.remotes.Look.sent
		assert(#sent == 1 and sent[1].player == two and sent[1][1] == one.Character)
		assert(sent[1][2] == 20 and sent[1][3] == -10)
		server.send(one, "Look", 900, 0)
		server.send(one, "Look", "left", {})
		assert(#sent == 1)
		for _ = 1, 60 do
			server.send(one, "Look", 20, 0)
		end
		assert(#sent == HeadLook.LIMIT, #sent)
		Engine.wait(1.1)
		one.Character:FindFirstChildOfClass("Humanoid").Health = 0
		server.send(one, "Look", 20, 0)
		assert(#sent == HeadLook.LIMIT and #server.errors == 0)
		server.leave(two)
		server.send(two, "Look", 20, 0)
		assert(#sent == HeadLook.LIMIT and #server.errors == 0)
	end,
}
