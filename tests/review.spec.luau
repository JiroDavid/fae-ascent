-- what the review of the server code found, one after the other. The rules are tried out, the services (which need the
-- engine) are read
local fs = require("@lune/fs")
local Aim = require("../src/shared/Rules/Aim")
local Combat = require("../src/shared/Rules/Combat")
local Dodge = require("../src/shared/Rules/Dodge")
local Enemy = require("../src/shared/Rules/Enemy")
local Loadout = require("../src/shared/Rules/Loadout")
local MoveCheck = require("../src/shared/Rules/MoveCheck")
local Moves = require("../src/shared/Data/Moves")
local Races = require("../src/shared/Data/Races")
local Progression = require("../src/shared/Rules/Progression")

local NAN = 0 / 0
local JITTER = 0.1
-- a request at 200 ms there and back is always late by the same amount, which no rule here sees. What they see is how much
-- closer together or further apart two of them arrive than they were sent
local UNEVEN = { -0.05, 0, 0.05 }

local function service(name: string): string
	return fs.readFile(`src/server/Services/{name}.luau`)
end
local function has(source: string, text: string): boolean
	return string.find(source, text, 1, true) ~= nil
end

return {
	["1 a player at no place moves no enemy"] = function()
		local b = Enemy.new("slime", 1, 5, 6, 0)
		for _, at in { { NAN, 6 }, { 5, NAN }, { NAN, NAN }, { math.huge, 6 } } do
			Enemy.apart(b, at[1], at[2], 1 / 60)
			assert(b.x == 5 and b.z == 6 and b.fromX == 5 and b.fromZ == 6, `{b.x} {b.z}`)
		end
		assert(has(service("MobService"), "root.Position.Magnitude < WORLD"), "people() takes everybody")
	end,
	["2 a roll before the blow drops the swing"] = function()
		local drop, now = Combat.interrupt("cindren_m1_1", 0.2, {}, JITTER)
		assert(drop and #now == 0)
		-- two blows, the first has landed
		drop, now = Combat.interrupt("cindren_m1_4", 0.4, { true }, 0)
		assert(drop and #now == 0)
	end,
	["2 whoever rolls when his own machine lets him never loses a blow, at any connection"] = function()
		for id in Moves do
			local strikes = Combat.strikes(id)
			local times = Combat.hitTimes(id)
			-- Combat.client: free = min(cancel, last hit + 0.1)
			local free = math.min(Combat.cancel(id), times[#times] + 0.1)
			-- the roll may come up to 0.1 s closer behind the swing than it was pressed. 200 ms on both changes nothing
			for _, uneven in { -0.1, -0.05, 0, 0.05 } do
				local t = free + uneven
				local struck = {}
				for i, at in times do
					struck[i] = at <= t or nil
				end
				local drop, now = Combat.interrupt(id, t, struck, JITTER)
				assert(not drop, `{id} loses a blow at {t}`)
				for _, i in now do
					assert(i <= #strikes and not struck[i], id)
				end
			end
		end
	end,
	["2 what has left the hand keeps falling after a roll"] = function()
		for id, move in Moves do
			if move.linger or move.waves then
				local struck = {}
				for i, at in Combat.strikes(id) do
					struck[i] = at <= Combat.cancel(id) or nil
				end
				assert(not (Combat.interrupt(id, Combat.cancel(id), struck, 0)), id)
			end
		end
	end,
	["2 the shield waits for the swing, and a new body holds none"] = function()
		local source = service("CombatService")
		assert(has(source, "swing.holds"), "Block does not look at the swing")
		assert(has(source, "DodgeService.onRoll("), "a roll does not reach the swing")
		assert(has(source, "FinisherService.onStart("), "a finisher does not reach the swing")
		assert(has(source, "CharacterAdded"), "BlockSince stays on a new body")
	end,
	["200 ms: a combo with a roll in every recovery loses no swing, no blow and not its place"] = function()
		for race, row in Races do
			local kit = Loadout.kit(race, row.training)
			if not kit then
				continue
			end
			for _, a in UNEVEN do
				for _, b in UNEVEN do
					local used, chain, sent = {}, nil :: { step: number, til: number }?, 0
					local late = 0
					for step, id in kit.combo do
						local at = sent + 0.1 + late
						assert(Combat.begin(used, id, at, 0, JITTER, 0, 1), `{race} {id} came too early`)
						local last = if chain and at < chain.til then chain.step else nil
						local follows = Loadout.follows(kit.combo, last, id)
						assert(follows, `{race} {id} does not follow`)
						chain = { step = step, til = at + Moves[id].duration + 1.2 }
						local times, struck = Combat.hitTimes(id), {}
						local free = math.min(Combat.cancel(id), times[#times] + 0.1)
						local t = free + a - late
						for i, hit in times do
							struck[i] = hit <= t or nil
						end
						assert(not (Combat.interrupt(id, t, struck, JITTER)), `{race} {id} was dropped`)
						sent += math.max(free + Dodge.EXIT, Combat.open(id) - 0.05)
						late = b
					end
				end
			end
		end
	end,
	["200 ms: a shield raised when the swing is over goes up at once"] = function()
		for id, move in Moves do
			-- Combat.client lets go of a swing when it has run out, never before
			assert(Combat.cancel(id) - move.duration <= 0.05, id)
		end
	end,
	["200 ms: running, strikes, dashes and a connection that stands still are never put back"] = function()
		local s, now, x = MoveCheck.new(), 0, 0
		MoveCheck.step(s, 0, 0, 0, 1, true, 0.2, 0)
		local arrives = 0
		for frame = 1, 60 * 30 do
			now = frame / 60
			x += MoveCheck.RUN / 60
			if frame % 72 == 0 then
				-- a shadow strike every 1.2 s, which is as often as it can be
				MoveCheck.grant(s, Aim.WAYS.strike.range + 6, 1.5, now)
				x += Aim.WAYS.strike.range
			elseif frame % 72 == 36 then
				MoveCheck.grant(s, 16, 1, now)
				x += 8
			end
			-- every four seconds nothing comes for half a second, and then all of it at once
			if frame % 240 == 0 then
				arrives = now + 0.5
			end
			if now >= arrives then
				assert(MoveCheck.step(s, x, 0, 0, 1, true, 0.2, now), `put back after {now} s, {s.budget} left`)
			end
		end
	end,
	["200 ms: he stands up, wakes and is moved without being put back"] = function()
		local s = MoveCheck.new()
		-- woken at a camp far away. For 0.2 s his machine still says the plaza, then it knows and he runs
		MoveCheck.rebase(s, 900, 40, 300, 0, 0.2 + 1)
		for frame = 1, 12 do
			assert(MoveCheck.step(s, 0, 5, 0, 1, true, 0.2, frame / 60))
		end
		for frame = 13, 240 do
			local x = 900 + (frame - 13) * MoveCheck.RUN / 60
			assert(MoveCheck.step(s, x, 40, 300, 1, true, 0.2, frame / 60))
			assert(s.x == x)
		end
	end,
	["3 aim and a move exclude each other"] = function()
		local source = service("AimService")
		local _, count = string.gsub(source, "lent%.busy%(player%)", "")
		assert(count >= 2, "a shot does not ask whether he is busy")
		local combat = service("CombatService")
		local _, stops = string.gsub(combat, "AimService%.stop%(player%)", "")
		assert(stops >= 2, "a move or a finisher leaves the aim on")
	end,
	["4 no charge for a kit, and a dropped swing gives its place in the combo back"] = function()
		local source = service("CombatService")
		assert(
			has(source, "Loadout.kit(character.race, character.weapon.id)"),
			"Charge does not look whether there is a charged swing"
		)
		assert(has(source, "chains[player] = swing.before"), "the combo stays ahead")
	end,
	["4 asking often gives no more way than asking a few times"] = function()
		local s = MoveCheck.new()
		MoveCheck.step(s, 0, 0, 0, 1, true, 0.1, 0)
		local x, now = 0, 0
		-- ten swings a second begun and dropped, for ten seconds, by somebody who is as fast as he is allowed to be
		for i = 1, 600 do
			now = i / 60
			if i % 6 == 0 then
				MoveCheck.grant(s, 16, 1, now)
			end
			if MoveCheck.step(s, x + 4, 0, 0, 1, true, 0, now) then
				x = s.x :: number
			end
		end
		local honest = MoveCheck.rate(1, true) * 11.5 + MoveCheck.BURST
		assert(x < honest + 380, `{x} studs in 10 s, {honest} without`)
	end,
	["6 an aim that ran out and was never ended is paid first"] = function()
		local state = Aim.new()
		assert(Aim.begin(state, 0))
		assert(not Aim.begin(state, 10), "it just starts again")
		assert(math.abs(Aim.finish(state, 10) - Aim.LONGEST) < 1e-6)
		assert(not Aim.begin(state, 10.1) and Aim.begin(state, 10 + Aim.REST))
		local source = service("AimService")
		assert(has(source, "Aim.expired("), "the service does not end it")
	end,
	["7 out of reach of an enemy nobody can hurt it"] = function()
		local b = Enemy.new("slime", 1, 0, 0, 0)
		assert(Enemy.unfair(b, 65, 0, 0) and Enemy.unfair(b, 5, 31, 0) and Enemy.unfair(b, NAN, 0, 0))
		assert(not Enemy.unfair(b, 50, 0, 0) and not Enemy.unfair(b, 3, 12, 0))
		-- at the end of its leash, struck by somebody who stands right in front of it
		b.x = b.data.leash
		assert(not Enemy.unfair(b, b.data.leash + 9, 0, 0))
		assert(Enemy.unfair(b, b.data.leash + 30, 0, 0))
		-- everything that can hit back can be hit
		for _, kind in { "slime", "boar", "wolf", "oni", "wendigo", "spitter" } do
			local e = Enemy.new(kind, 1, 0, 0, 0)
			for id, attack in e.data.attacks do
				assert(not Enemy.unfair(e, attack.to, 0, 0), `{kind} {id}`)
			end
		end
		assert(not Enemy.unfair(Enemy.new("thorn_golem", 1, 0, 0, 0), 500, 0, 0), "a boss has its arena")
	end,
	["8 a new place counts at once, late packets of the old one do not"] = function()
		local s = MoveCheck.new()
		MoveCheck.step(s, 0, 0, 0, 1, true, 0.2, 0)
		MoveCheck.rebase(s, 500, 10, 0, 1, 1)
		assert(MoveCheck.step(s, 2, 0, 0, 1, true, 0.2, 1.1) and s.x == 500, "an old packet")
		assert(MoveCheck.step(s, 503, 10, 0, 1, true, 0.2, 1.3) and s.x == 503, "he has arrived")
		assert(not MoveCheck.step(s, 900, 10, 0, 1, true, 0.2, 1.4), "and may not go on from there for free")
		local t = MoveCheck.new()
		MoveCheck.rebase(t, 0, 0, 0, 0, 1)
		assert(not MoveCheck.step(t, 900, 0, 0, 1, true, 0.2, 1.5) and t.x == 0, "never came")
	end,
	["9 far away or nowhere nobody picks or talks"] = function()
		local Near = require("../src/shared/Rules/Near")
		assert(Near.fits(3, 4, 0, 5) and not Near.fits(3, 4, 1, 5) and not Near.fits(NAN, 0, 0, 5))
		for _, name in { "GatherService", "NpcService" } do
			assert(has(service(name), "Reach.near("), name)
		end
	end,
	["10 the dead do not strike"] = function()
		local source = service("CombatService")
		local from = string.find(source, "local function wound(", 1, true)
		assert(from and has(string.sub(source, from, from + 400), "hum.Health <= 0"), "wound does not look")
	end,
	["11 only a real seat counts"] = function()
		local source = service("MoveGuard")
		assert(has(source, "SeatPart") and not has(source, "or hum.Sit or"), "Sit alone starts over")
	end,
	["12 a save that cannot be read stays as it was"] = function()
		local data: any = Progression.newAccount()
		data.slots[1].coins = 777
		data.slots[1].weapons = "broken"
		data.slots[1].version = 4
		local slots = data.slots
		local ok, why = Progression.prepare(data, function()
			data.gems = 99
		end)
		assert(not ok and why, "it says that it worked")
		assert(data.slots[1].coins == 777 and data.slots[1].weapons == "broken" and data.slots[1].version == 4)
		assert(data.gems == 0 and slots ~= nil)
		-- nothing to play with is an error as well, and no reason to hand out a new character
		local empty: any = Progression.newAccount()
		empty.active = 5
		assert(not Progression.prepare(empty, function() end) and empty.active == 5)
	end,
	["12 a good save is opened, with the list of trials it never had"] = function()
		local data: any = Progression.newAccount()
		data.slots[1].coins = 777
		data.slots[1].skills.felled = nil
		assert(Progression.prepare(data, function() end))
		assert(data.slots[1].coins == 777 and type(data.slots[1].skills.felled) == "table")
		assert(has(service("PlayerDataService"), "Progression.prepare("), "the service does not use it")
	end,
}
