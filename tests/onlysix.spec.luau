-- nobody in the game has an R15 body: whoever is made here is R6 and gets his unseen limbs from SixBody
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Stand = require("../src/shared/Rules/Stand") :: any

type File = { path: string, source: string }

local function read(folder: string, into: { File }): { File }
	for _, name in fs.readDir(folder) do
		local path = `{folder}/{name}`
		if fs.isDir(path) then
			read(path, into)
		elseif string.match(name, "%.luau$") or string.match(name, "%.json$") then
			table.insert(into, { path = path, source = fs.readFile(path) })
		end
	end
	return into
end

local files = read("lab", read("src", {}))
table.insert(files, { path = "default.project.json", source = fs.readFile("default.project.json") })

return {
	["no script asks for an R15 body"] = function()
		for _, file in files do
			for _, words in { "HumanoidRigType%s*%.%s*R15", "HumanoidRigType%s*%[", '"R15"' } do
				assert(not string.find(file.source, words), `{file.path}: {words}`)
			end
			-- these two leave the choice of the rig to the place
			for _, call in { "CreateHumanoidModelFromUserId", "LoadCharacterWithHumanoidDescription" } do
				assert(not string.find(file.source, call, 1, true), `{file.path}: {call}`)
			end
		end
	end,
	["every body that is made is R6"] = function()
		local made = 0
		for _, file in files do
			for args in string.gmatch(file.source, "CreateHumanoidModelFromDescription%w*(%b())") do
				made += 1
				assert(string.find(args, "Enum.HumanoidRigType.R6", 1, true), `{file.path}: {args}`)
			end
		end
		assert(made > 0, "found no body at all")
	end,
	["there is one kind of block body"] = function()
		for _, path in { "src/client/Body6.luau", "src/server/Services/SixBody.luau" } do
			assert(not string.find(fs.readFile(path), '"lock"', 1, true), path)
		end
		for _, file in files do
			assert(not string.find(file.source, 'fit%([^\n]*"lock"'), file.path)
		end
	end,
	["people, dummies and the clothes of the bandits come from SixBody"] = function()
		for _, name in { "NpcRigService", "CombatService", "MobWear" } do
			local path = `src/server/Services/{name}.luau`
			local source = fs.readFile(path)
			assert(string.find(source, "SixBody.make(", 1, true), path)
			assert(luau.compile(source), path)
		end
	end,
	["feet are three studs under the root, on the old numbers and on R6"] = function()
		local root = { Size = { Y = 2 } }
		assert(Stand.of({ HipHeight = 0, RigType = { Name = "R6" } }, root) == 3)
		assert(Stand.of({ HipHeight = 2 }, root) == 3)
	end,
}
