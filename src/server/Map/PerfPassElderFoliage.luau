--!strict
-- Elderwood foliage pass (docs/PERF.md, "Elderwood foliage results"). Runs after PerfPassElderwood in
-- ElderVibeBuild.build, and alone through tools/perf_apply_elder_foliage.luau. Idempotent.
--   stash: inner leaf layers that LeafDensity cloned into a crown (LeafFill) and that the outer shells cover move to
--     ServerStorage.PerfBackup_ElderFoliage. Nothing is destroyed: each moved part keeps an ObjectValue
--     PerfOrigParent pointing at its tree, and revert() puts it back.
--   shadow: CastShadow off on inner canopy layers whose ground shadow is already drawn by the outer shell. The part
--     keeps Perf_FoliageShadow = true so revert() can turn it back on.
local ServerStorage = game:GetService("ServerStorage")

local PerfPassElderFoliage = {}

PerfPassElderFoliage.BACKUP = "PerfBackup_ElderFoliage"
PerfPassElderFoliage.ROOTS = { { "ElderVibe" } }

export type Options = {
	-- tree model name -> leaf layer names whose LeafFill clone is stashed
	stash: { [string]: { string } }?,
	-- tree model name -> leaf layer names (original, not LeafFill) whose CastShadow goes off
	shadow: { [string]: { string } }?,
}

-- the settings that passed the same-session captures
PerfPassElderFoliage.DEFAULT = {
	stash = {},
	shadow = {},
} :: Options

local CHUNK = 1000

local function roots(): { Instance }
	local list = {}
	for _, path in PerfPassElderFoliage.ROOTS do
		local node: Instance? = workspace
		for _, name in path do
			node = node and node:FindFirstChild(name)
		end
		if node then
			table.insert(list, node)
		end
	end
	return list
end

local function lookup(spec: { [string]: { string } }?): { [string]: { [string]: boolean } }
	local t = {}
	for kind, names in spec or {} do
		local set = {}
		for _, name in names do
			set[name] = true
		end
		t[kind] = set
	end
	return t
end

local function backup(): Folder
	local f = ServerStorage:FindFirstChild(PerfPassElderFoliage.BACKUP)
	if not f then
		f = Instance.new("Folder")
		f.Name = PerfPassElderFoliage.BACKUP
		f.Parent = ServerStorage
	end
	return f :: Folder
end

local function isLeaf(p: Instance): boolean
	return p:IsA("MeshPart") and p:FindFirstChildOfClass("SurfaceAppearance") ~= nil
end

function PerfPassElderFoliage.run(opts: Options?): { [string]: number }
	local o: Options = opts or PerfPassElderFoliage.DEFAULT
	local stash, shadow = lookup(o.stash), lookup(o.shadow)
	local out = { trees = 0, stashed = 0, shadow = 0 }
	local store: Folder? = nil
	local seen = 0
	for _, root in roots() do
		for _, m in root:GetDescendants() do
			seen += 1
			if seen % CHUNK == 0 then
				task.wait()
			end
			if not m:IsA("Model") then
				continue
			end
			local st, sh = stash[m.Name], shadow[m.Name]
			if not (st or sh) then
				continue
			end
			out.trees += 1
			for _, c in m:GetChildren() do
				if not isLeaf(c) then
					continue
				end
				local part = c :: MeshPart
				local fill = part:GetAttribute("LeafFill") == true
				if fill and st and st[part.Name] then
					store = store or backup()
					local ref = Instance.new("ObjectValue")
					ref.Name = "PerfOrigParent"
					ref.Value = m
					ref.Parent = part
					part.Parent = store
					out.stashed += 1
				elseif not fill and sh and sh[part.Name] and part.CastShadow then
					part:SetAttribute("Perf_FoliageShadow", true)
					part.CastShadow = false
					out.shadow += 1
				end
			end
		end
	end
	return out
end

-- what = "stash", "shadow" or nil for both
function PerfPassElderFoliage.revert(what: string?): { [string]: number }
	local out = { restored = 0, orphaned = 0, shadow = 0 }
	if what == nil or what == "stash" then
		local store = ServerStorage:FindFirstChild(PerfPassElderFoliage.BACKUP)
		for i, part in if store then store:GetChildren() else {} do
			if i % CHUNK == 0 then
				task.wait()
			end
			local ref = part:FindFirstChild("PerfOrigParent")
			local tree = ref and (ref :: ObjectValue).Value
			if tree and tree:IsDescendantOf(workspace) then
				(ref :: Instance):Destroy()
				part.Parent = tree
				out.restored += 1
			else
				out.orphaned += 1
			end
		end
	end
	if what == nil or what == "shadow" then
		local seen = 0
		for _, root in roots() do
			for _, d in root:GetDescendants() do
				seen += 1
				if seen % CHUNK == 0 then
					task.wait()
				end
				if d:IsA("BasePart") and d:GetAttribute("Perf_FoliageShadow") ~= nil then
					d.CastShadow = true
					d:SetAttribute("Perf_FoliageShadow", nil)
					out.shadow += 1
				end
			end
		end
	end
	return out
end

return PerfPassElderFoliage
