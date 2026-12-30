-- Map/InfectedBuild run outside Studio on lune's instances: both scenes build, the court is trimmed, and what they cost
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Site = require("../src/shared/Data/InfectedSite")

local function data(name)
	return luau.load(fs.readFile(`src/shared/Data/{name}.luau`), { debugName = name })()
end
local Redroot, Warden = data("RedrootSample"), data("WardenSample")

local tris: { [string]: number } = {}
local function note(meshes)
	for _, info in meshes do
		tris[info.name] = info.tris or 0
	end
end
for _, piece in Redroot.pieces do
	note(piece.meshes)
end
for _, piece in Warden.pieces do
	note(piece)
end
for _, piece in if Warden.crowns then Warden.crowns.pieces else {} do
	note(piece)
end

-- every mesh of both kits, as the two stashes of ServerStorage would have them
local function builder()
	local stash = roblox.Instance.new("Folder")
	for name in tris do
		local part = roblox.Instance.new("MeshPart")
		part.Name = name
		part.Parent = stash
	end
	local modules = { RedrootSample = Redroot, WardenSample = Warden, Crowns = require("../src/shared/Rules/Crowns") }
	local shared = { Rules = { Crowns = "Crowns" } }
	function shared.WaitForChild(_, name)
		return if modules[name] then name else shared
	end
	local services = {
		ReplicatedStorage = shared,
		ServerStorage = {
			FindFirstChild = function()
				return stash
			end,
		},
		CollectionService = { AddTag = function() end },
		InsertService = {},
	}
	return luau.load(fs.readFile("src/server/Map/InfectedBuild.luau"), {
		debugName = "InfectedBuild",
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			require = function(name)
				return modules[name]
			end,
			Instance = roblox.Instance,
			CFrame = roblox.CFrame,
			Vector3 = roblox.Vector3,
			Color3 = roblox.Color3,
			Enum = roblox.Enum,
			ColorSequence = roblox.ColorSequence,
			NumberSequence = roblox.NumberSequence,
			NumberSequenceKeypoint = roblox.NumberSequenceKeypoint,
		},
	})()
end

local function cost(folder)
	local parts, meshes, shadows, triangles, shadowed = 0, 0, 0, 0, 0
	for _, d in folder:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
			if d:IsA("MeshPart") then
				meshes += 1
				triangles += tris[d.Name] or 0
				if d.CastShadow then
					shadows += 1
					shadowed += tris[d.Name] or 0
				end
			end
		end
	end
	return { parts = parts, meshes = meshes, shadows = shadows, triangles = triangles, shadowed = shadowed }
end

local function scenes()
	local Build = builder()
	local forest = Build.redroot(roblox.CFrame.new(), { floor = false })
	local court = Build.warden(roblox.CFrame.new(), {
		floor = true,
		keep = function(x, z)
			return x * x + z * z <= Site.courtOuter ^ 2
		end,
	})
	return forest, court
end

return {
	["both scenes build with nothing missing"] = function()
		local forest, court = scenes()
		assert(forest.missing == 0 and court.missing == 0, `{forest.missing} {court.missing}`)
		assert(forest.drawn > 500 and court.drawn > 100, `{forest.drawn} {court.drawn}`)
		assert(forest.folder:FindFirstChild("ForestFloor") == nil, "the main map has its terrain")
		for name, built in { forest = forest, court = court } do
			local c = cost(built.folder)
			print(
				`  {name}: {c.parts} parts, {c.meshes} meshes, {c.triangles} triangles, {c.shadows} cast shadows ({c.shadowed} triangles)`
			)
		end
	end,
	["nothing small casts a shadow"] = function()
		local forest, court = scenes()
		for _, built in { forest, court } do
			for _, d in built.folder:GetDescendants() do
				if d:IsA("MeshPart") and d.CastShadow then
					assert(math.max(d.Size.X, d.Size.Y, d.Size.Z) >= 4, d.Name)
				end
			end
		end
	end,
	["the court's back fence is left away, so the stair can arrive there"] = function()
		local _, court = scenes()
		for _, d in court.folder:GetChildren() do
			if d.Name:find("^Fence") then
				assert(d.CFrame.Position.Z > Site.landing[3] - 16, `fence at {d.CFrame.Position.Z}`)
			end
		end
	end,
}
