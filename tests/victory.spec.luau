local fs = require("@lune/fs")
local HudLayout = require("../src/shared/Rules/HudLayout")
local Items = require("../src/shared/Data/Items")
local Loot = require("../src/shared/Data/Loot")
local Mobs = require("../src/shared/Data/Mobs")
local Moments = require("../src/shared/Rules/Moments")
local Progression = require("../src/shared/Rules/Progression")
local Reward = require("../src/shared/Rules/Reward")
local SkillTree = require("../src/shared/Rules/SkillTree")
local Victory = require("../src/shared/Rules/Victory")
local luau = require("@lune/luau")

local function always()
	return 0
end
local function beat(p, boss, names)
	local before = Victory.mark(p)
	local _, fallen = Reward.kill(p, boss, always)
	SkillTree.fell(p.skills, boss)
	return Victory.card(p, before, boss, fallen, names or { "Ann" })
end
local function hero()
	local p = Progression.newProfile()
	Progression.setRace(p, "cindren")
	return p
end

-- the real module with screens that tell whoever listens, as the engine does
local function screenClear()
	local gui = {}
	gui.__index = function(self, key)
		return if key == "Enabled" then rawget(self, "on") else gui[key]
	end
	gui.__newindex = function(self, key, value)
		assert(key == "Enabled")
		if rawget(self, "on") ~= value then
			rawset(self, "on", value)
			for _, f in table.clone(self.heard) do
				f()
			end
		end
	end
	function gui:IsA(class)
		return class == "ScreenGui"
	end
	function gui:GetPropertyChangedSignal()
		return {
			Connect = function(_, f)
				table.insert(self.heard, f)
				return {
					Disconnect = function()
						table.remove(self.heard, table.find(self.heard, f))
					end,
				}
			end,
		}
	end
	local one = setmetatable({ Name = "Shade", on = false, heard = {} }, gui)
	local screens = {
		GetChildren = function()
			return { one }
		end,
		ChildAdded = {
			Connect = function()
				return { Disconnect = function() end }
			end,
		},
	}
	local players = { LocalPlayer = {
		WaitForChild = function()
			return screens
		end,
	} }
	local module = luau.load(fs.readFile("src/client/ScreenClear.luau"), {
		environment = {
			game = {
				GetService = function()
					return players
				end,
			},
		},
		injectGlobals = true,
	})()
	return module, one
end

return {
	["every boss has a card with all that it pays"] = function()
		for id, loot in Loot do
			if not loot.boss then
				continue
			end
			local p = hero()
			local card = assert(beat(p, id))
			assert(card.xp == Mobs[id].xp and card.coins == Mobs[id].coins and card.rankXp > 0, id)
			local waiting = 0
			for _, drop in loot.drops do
				-- a set's trophy falls by its own odds and only behind the switch
				waiting += if drop.pity then 1 else 0
			end
			assert(#card.items == #loot.drops - waiting, id)
			assert(string.find(Victory.title(id), Mobs[id].name, 1, true))
			for _, gain in Victory.gains(card) do
				assert(gain.text ~= "" and (gain.kind ~= "item" or Items[gain.item]))
			end
		end
	end,
	["first time and again"] = function()
		local p = hero()
		assert(Victory.times(beat(p, "thorn_golem").times) == "First victory")
		assert(Victory.times(beat(p, "thorn_golem").times) == "Victory 2")
	end,
	["a level up on the way still shows the whole xp, the highest level shows none"] = function()
		local p = hero()
		p.xp = Progression.xpToNext(p.level) - 1
		assert(beat(p, "thorn_golem").xp == Mobs.thorn_golem.xp)
		p.level = 1e4
		assert(beat(p, "thorn_golem").xp == 0)
	end,
	["nothing got, no card"] = function()
		local p = hero()
		assert(Victory.card(p, Victory.mark(p), "thorn_golem", {}, { "Ann" }) == nil)
	end,
	["names: no order of merit, five at most, whoever reads it is among them"] = function()
		assert(Victory.names({ "Zoe" }, "Zoe") == "Fought by Zoe")
		assert(Victory.names({ "Zoe", "ann" }, "Zoe") == "Fought by ann and Zoe")
		local many = { "G", "F", "E", "D", "C", "B", "A" }
		assert(Victory.names(many, "B") == "Fought by A, B, C, D, E and 2 more")
		assert(Victory.names(many, "G") == "Fought by A, B, C, D, G and 2 more")
		assert(Victory.names(many, "G", 1) == "Fought by G and 6 more")
		assert(many[1] == "G", "the list of the server stays as it is")
	end,
	["the card ends above the middle third in every window"] = function()
		for tall = 480, 1440, 23 do
			for _, wide in { 640, 954, 1366, 2560 } do
				for _, scale in { 0.86, 1, 1.4 } do
					local card = HudLayout.card(wide, tall, false, false, scale)
					assert(card.y + card.h <= tall / 3 - HudLayout.BAR + 0.01, `{wide} x {tall}`)
					assert(card.scale >= 0.86 and card.w <= wide - 160)
				end
			end
		end
		for _, tall in { 360, 390, 402 } do
			local card = HudLayout.card(800, tall, true, true, 1)
			assert(card.short and card.y + card.h <= tall / 3 - HudLayout.BAR + 1, tostring(tall))
		end
	end,
	["card, level, skill, then the news"] = function()
		local waiting = {}
		for _, kind in { "news", "skill", "skill", "level", "card" } do
			Moments.add(waiting, { kind = kind, at = #waiting })
		end
		local said = {}
		while #waiting > 0 do
			local one = table.remove(waiting, Moments.first(waiting))
			table.insert(said, `{one.kind}{one.at}`)
		end
		assert(table.concat(said, " ") == "card4 level3 skill1 skill2 news0")
	end,
	["two levels while waiting are said once, old refusals not at all"] = function()
		local waiting = {}
		Moments.add(waiting, { kind = "level", key = "level", text = "Level 4" })
		Moments.add(waiting, { kind = "news", till = 10 })
		Moments.add(waiting, { kind = "level", key = "level", text = "Level 5" })
		assert(#waiting == 2 and waiting[1].text == "Level 5")
		Moments.forget(waiting, 11)
		assert(#waiting == 1 and Moments.first({}) == nil)
	end,
	["only news makes way"] = function()
		assert(Moments.cuts("news", { { kind = "level" } }))
		assert(not Moments.cuts("news", { { kind = "news" } }) and not Moments.cuts("news", {}))
		assert(not Moments.cuts("level", { { kind = "card" } }))
	end,
	["a card that has to wait does not stop the others"] = function()
		local function held(one)
			return one.kind == "card"
		end
		local waiting = { { kind = "card" }, { kind = "news" }, { kind = "level" } }
		assert(Moments.first(waiting) == 1 and Moments.first(waiting, held) == 3)
		assert(not Moments.cuts("news", { { kind = "card" } }, held))
		assert(Moments.first({ { kind = "card" } }, held) == nil)
	end,
	["the server pays as before and tells the victory before the level"] = function()
		local source = fs.readFile("src/server/Services/MobService.luau")
		local body = assert(string.match(source, "local function reward%(mob: Mob%).-\nend\n"))
		local paid = assert(string.find(body, "Reward.kill(character, kind)", 1, true))
		local told = assert(string.find(body, "tellVictory(player", 1, true))
		local news = assert(string.find(body, "PlayerData.changed(player)", 1, true))
		assert(paid < told and told < news)
		assert(string.find(body, "if mob.fight then%s+%-%-[^\n]*%s+tellVictory"), "only for a boss")
	end,
	["a screen switched off during a scene stays off, one switched on comes back"] = function()
		local clear, gui = screenClear()
		clear.hide("ferry", {})
		assert(clear.busy())
		clear.set(gui, true)
		assert(not gui.Enabled)
		clear.set(gui, false)
		clear.show("ferry")
		assert(not gui.Enabled and not clear.busy())
		clear.hide("ferry", {})
		clear.set(gui, true)
		clear.show("ferry")
		assert(gui.Enabled)
		clear.set(gui, false)
		assert(not gui.Enabled)
		clear.hide("ferry", {})
		gui.Enabled = true
		assert(not gui.Enabled)
		clear.show("ferry")
		assert(gui.Enabled, "somebody who does not know of it is still heard")
	end,
}
