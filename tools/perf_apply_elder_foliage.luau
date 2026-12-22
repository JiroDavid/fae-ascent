--!nocheck
-- Applies or reverts the Elderwood foliage pass in Edit (docs/PERF.md, "Elderwood foliage results"). Paste through
-- execute_luau (datamodel Edit) after Rojo has synced src/server/Map/PerfPassElderFoliage.luau. Idempotent, yields
-- every 1000 instances. Set MODE to "revert" to undo (stashed layers go back to their tree, shadows back on).
-- Returns a JSON record of every part it touched (tree path, pivot, name, properties) for
-- art/out/perf/changes_elder_foliage.json.
local MODE = "apply"
local HttpService = game:GetService("HttpService")
local Pass = require(game.ServerScriptService.Server.Map.PerfPassElderFoliage)

if MODE == "revert" then
	return HttpService:JSONEncode(Pass.revert())
end

local function v3(v)
	return { v.X, v.Y, v.Z }
end

local function record(p, tree)
	local cf = { p.CFrame:GetComponents() }
	return {
		tree = tree:GetFullName(),
		treePivot = v3(tree:GetPivot().Position),
		name = p.Name,
		MeshId = p.MeshId,
		CFrame = cf,
		Size = v3(p.Size),
		Color = p.Color:ToHex(),
		Material = p.Material.Name,
		Transparency = p.Transparency,
		CastShadow = p.CastShadow,
		CanCollide = p.CanCollide,
		CanQuery = p.CanQuery,
		CanTouch = p.CanTouch,
		DoubleSided = p.DoubleSided,
		RenderFidelity = p.RenderFidelity.Name,
		CollisionFidelity = p.CollisionFidelity.Name,
		Anchored = p.Anchored,
		attributes = p:GetAttributes(),
	}
end

local r = Pass.run(Pass.DEFAULT)
local touched = {}
local seen = 0
for _, d in workspace.ElderVibe:GetDescendants() do
	seen += 1
	if seen % 1000 == 0 then
		task.wait()
	end
	if d:IsA("MeshPart") and d:GetAttribute("Perf_FoliageShadow") then
		local rec = record(d, d.Parent)
		rec.change = "CastShadow true -> false"
		table.insert(touched, rec)
	end
end
local store = game.ServerStorage:FindFirstChild(Pass.BACKUP)
for _, p in if store then store:GetChildren() else {} do
	local ref = p:FindFirstChild("PerfOrigParent")
	if ref and ref.Value then
		local rec = record(p, ref.Value)
		rec.change = "reparented to ServerStorage." .. Pass.BACKUP
		table.insert(touched, rec)
	end
end
return HttpService:JSONEncode({ result = r, parts = touched })
