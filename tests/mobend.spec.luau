-- the ends of the bosses (client/MobEnd) need the engine, so these compare its numbers with the rigs and the server
local fs = require("@lune/fs")
local Bosses = require("../src/shared/Data/Bosses")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")

local source = fs.readFile("src/client/MobEnd.luau")
local function number(set: string, name: string): number
	local line = string.match(source, `local {set} = (%b\{})`) :: string
	return tonumber(string.match(line, `{name} = ([%d%.]+)`)) :: number
end

return {
	["the body is taken over before the server takes it away, and lies on for some seconds"] = function()
		local server = fs.readFile("src/server/Services/MobService.luau")
		local fades = tonumber(string.match(server, "local FADES = ([%d%.]+)")) :: number
		for set, kind in { GOLEM = "thorn_golem", WITCH = "bramble_witch" } do
			local takes, gone = number(set, "takes"), Bosses[kind].fall + fades
			assert(takes < gone - 1, `{kind} is gone at {gone}`)
			assert(takes + number(set, "lies") > gone, `{kind}: nothing stays`)
			-- a second body of the same death would be drawn after this
			assert(takes + 12 > gone)
		end
	end,
	["light shows only at joints the golem has, and the witch leaves what she wears"] = function()
		local joints, parts = {}, {}
		for _, joint in MobRigIndex.thorn_golem.joints do
			joints[joint.part1] = joint.part0
		end
		for _, part in MobRigIndex.bramble_witch.parts do
			parts[part.name] = true
		end
		local count = 0
		for name in string.gmatch(string.match(source, "local SEAMS = (%b{})") :: string, '"(%w+)"') do
			assert(joints[name] and joints[name] ~= "HumanoidRootPart", name)
			count += 1
		end
		assert(count > 8)
		for name in string.gmatch(string.match(source, "local KEPT = (%b{})") :: string, "(%w+) = true") do
			assert(parts[name], name)
		end
		assert(parts.Sword1)
	end,
	["MobView leaves a dead body to it before it places the parts"] = function()
		local view = fs.readFile("src/client/MobView.luau")
		local draw = string.find(view, "MobEnd.draw(", 1, true) :: number
		assert(draw < string.find(view, "MobBody.place(view.body", 1, true) :: number)
		assert(string.find(view, "MobEnd.step(now, dt)", 1, true) and string.find(view, "MobEnd.forget(", 1, true))
	end,
}
