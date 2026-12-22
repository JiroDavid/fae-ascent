--!nocheck
-- Far tree detail templates (docs/PERF.md, "Far tree detail"). Paste through execute_luau in Edit; idempotent.
-- A game script cannot write MeshPart.RenderFidelity (PluginOrOpenCloud capability), so the client cannot switch a
-- leaf to Performance itself. This builds ReplicatedStorage.TreeLodTemplates: one clone per distinct leaf look (mesh,
-- SurfaceAppearance maps, DoubleSided) with RenderFidelity Performance, and gives every Elderwood leaf mesh the
-- attribute LodT = its template's name. TreeLod.client.luau clones that template into a far twin of the leaf.
-- Run again after the Elderwood trees are rebuilt: a leaf without LodT simply never switches.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MODELS = { ETreeA = true, ETreeB = true, ETreeC = true, ETreeD = true, EFir = true, EGiant = true }
local FOLDERS = {
	{ "ElderVibe", "Trees" },
	{ "ElderVibe", "Canopy" },
	{ "ElderVibe", "CanopyBridges" },
	{ "ElderHarbour", "Setting", "Trees" },
	{ "ElderHarbour", "Setting", "GrownTrees" },
}

local function isLeaf(d)
	return d:IsA("MeshPart")
		and not d.CanCollide
		and d.Parent
		and d.Parent:IsA("Model")
		and MODELS[d.Parent.Name]
		and (d.Name == "Vine" or string.sub(d.Name, 1, 6) == "Leaves")
end

local function look(d)
	local sa = d:FindFirstChildOfClass("SurfaceAppearance")
	local s = "none"
	if sa then
		s = table.concat({
			tostring(sa.ColorMap),
			tostring(sa.NormalMap),
			tostring(sa.RoughnessMap),
			tostring(sa.MetalnessMap),
			tostring(sa.AlphaMode),
			tostring(sa.Color),
		}, ",")
	end
	return table.concat({ d.MeshId, d.TextureID, s, tostring(d.DoubleSided), tostring(d.Material) }, "|")
end

local old = ReplicatedStorage:FindFirstChild("TreeLodTemplates")
if old then
	old:Destroy()
end
local folder = Instance.new("Folder")
folder.Name = "TreeLodTemplates"

local index, count, tagged, seen = {}, 0, 0, 0
for _, path in FOLDERS do
	local node = workspace
	for _, name in path do
		node = node and node:FindFirstChild(name)
	end
	if not node then
		continue
	end
	for _, d in node:GetDescendants() do
		seen += 1
		if seen % 5000 == 0 then
			task.wait()
		end
		if not isLeaf(d) then
			continue
		end
		local key = look(d)
		local name = index[key]
		if not name then
			count += 1
			name = tostring(count)
			index[key] = name
			local t = d:Clone()
			for _, c in t:GetChildren() do
				if not c:IsA("SurfaceAppearance") then
					c:Destroy()
				end
			end
			for k in t:GetAttributes() do
				t:SetAttribute(k, nil)
			end
			t.Name = name
			t.RenderFidelity = Enum.RenderFidelity.Performance
			t.Anchored = true
			t.CanCollide = false
			t.CanQuery = false
			t.CanTouch = false
			t.CFrame = CFrame.new()
			t.Parent = folder
		end
		if d:GetAttribute("LodT") ~= name then
			d:SetAttribute("LodT", name)
			tagged += 1
		end
	end
end
folder.Parent = ReplicatedStorage
return string.format("templates=%d tagged=%d scanned=%d", count, tagged, seen)
