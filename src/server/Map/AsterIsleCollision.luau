--!strict
-- Studio-only: finer collision for the island sections under Main Street, Forge Lane and Garden Lane. Roblox's
-- PreciseConvexDecomposition of a whole 300 x 650 stud section bridged the street channels by up to 4.5 studs, so
-- players walked on air above the paving. art/isle_collision_chunks.py cuts the same faces into about 24-stud pieces;
-- each piece gets its own decomposition that hugs the rock. The section mesh stays for rendering with CanCollide off,
-- the pieces collide and are invisible. Run AsterPaving.collision() afterwards: flat paving that rested on the old hull
-- needs its own collision back.
-- require(AsterIsleCollision).apply() / .revert()
local InsertService = game:GetService("InsertService")

local AsterIsleCollision = {}

AsterIsleCollision.SETS = {
	{ asset = 104285486254899, sections = { "IslandTest_Sec18" } },
	{ asset = 121477255429965, sections = { "IslandTest_Sec14", "IslandTest_Sec15" } },
	-- round two: hulls 0.4 to 0.7 over walkable rock and dense-quarter lanes
	{ asset = 85852589180297, sections = { "IslandTest_Sec09" } },
	{ asset = 76860126263674, sections = { "IslandTest_Sec10" } },
	{ asset = 77503490411442, sections = { "IslandTest_Sec16" } },
	{ asset = 74833805497209, sections = { "IslandTest_Sec19" } },
	{ asset = 130404227112718, sections = { "IslandTest_Sec21" } },
}

-- only: section names to (re)apply; nil applies every set
function AsterIsleCollision.apply(only: { string }?): { [string]: number }
	local isle = workspace:FindFirstChild("AsterIsle")
	assert(isle, "no workspace.AsterIsle")
	local out: { [string]: number } = {}
	for _, set in AsterIsleCollision.SETS do
		if only and not table.find(only, set.sections[1]) then
			continue
		end
		local ok, model = pcall(function()
			return InsertService:LoadAsset(set.asset)
		end)
		if not ok or not model then
			warn("AsterIsleCollision: asset " .. set.asset .. " did not load; sections keep their own collision")
			continue
		end
		for _, name in set.sections do
			local short = string.gsub(name, "^IslandTest_", "")
			local section = isle:FindFirstChild(name) :: BasePart?
			if not section then
				continue
			end
			local old = isle:FindFirstChild("Collision" .. short)
			if old then
				old:Destroy()
			end
			local folder = Instance.new("Folder")
			folder.Name = "Collision" .. short
			folder.Parent = isle
			local n = 0
			for _, d in model:GetDescendants() do
				if d:IsA("MeshPart") and string.sub(d.Name, 1, #short + 2) == short .. "_C" then
					d.Anchored = true
					d.Transparency = 1
					d.CastShadow = false
					d.CanTouch = false
					d.CanCollide = true
					d.CanQuery = true
					d.Material = Enum.Material.Rock
					d.TextureID = ""
					d.Parent = folder
					-- set once the part is in the workspace; set earlier it does not stick
					d.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
					n += 1
					if n % 40 == 0 then
						task.wait()
					end
				end
			end
			if n > 0 then
				section.CanCollide = false
				section:SetAttribute("A1CollisionByPieces", folder.Name)
			end
			out[name] = n
		end
		model:Destroy()
	end
	return out
end

function AsterIsleCollision.revert()
	local isle = workspace:FindFirstChild("AsterIsle")
	if not isle then
		return
	end
	for _, set in AsterIsleCollision.SETS do
		for _, name in set.sections do
			local section = isle:FindFirstChild(name) :: BasePart?
			if section then
				section.CanCollide = true
				section:SetAttribute("A1CollisionByPieces", nil)
			end
			local folder = isle:FindFirstChild("Collision" .. string.gsub(name, "^IslandTest_", ""))
			if folder then
				folder:Destroy()
			end
		end
	end
end

return AsterIsleCollision
