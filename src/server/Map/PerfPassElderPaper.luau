--!strict
-- Elderwood window paper merge (docs/PERF.md, "Elderwood paper merge results"). Every Sylvan house drew each of its
-- 19-57 translucent window panes (Paper Neon, PaperShut SmoothPlastic, Transparency 0.45 or 0.5) as its own draw
-- call. Here the panes of one house that look the same (name, material, colour, transparency, reflectance) become one
-- MeshPart from an uploaded mesh (ElderPaperData: signature -> asset id and centre), so a house draws its paper in
-- one or two calls. Name, material, colour and transparency stay, so NightGlow still lights a merged Paper after dusk
-- and greys it by day.
-- Panes that InteriorView turns see-through from inside a furnished room are never merged (they stay single).
-- The originals move to ServerStorage.PerfBackup_ElderPaper.<signature> (an ObjectValue Home points at the Sylvan
-- folder they came from); revert() puts them back. Idempotent. ElderVibeBuild.build calls run() last; a house whose
-- panes no longer match a stored signature keeps its single panes. New meshes: tools/perf_apply_elder_paper.luau.
local AssetService = game:GetService("AssetService")
local ServerStorage = game:GetService("ServerStorage")

local Data = require(script.Parent.ElderPaperData) :: { [string]: { number } }

local PerfPassElderPaper = {}

PerfPassElderPaper.BACKUP = "PerfBackup_ElderPaper"
PerfPassElderPaper.ATTR = "PerfPaperSig"
local NAMES = { Paper = true, PaperShut = true }
-- InteriorView.client.luau: the pane names it fades and its wall band test
local VIEW_PANES = { Paper = true, PaneInner = true, Glow = true, Window = true }

local function houses(): { Instance }
	local ev = workspace:FindFirstChild("ElderVibe")
	local h = ev and ev:FindFirstChild("Houses")
	return if h then h:GetChildren() else {}
end

-- panes InteriorView would pick for any furnished room of this house
local function roomPanes(house: Instance): { [Instance]: boolean }
	local out = {}
	for _, interior in house:GetDescendants() do
		if interior.Name ~= "Interior" or not interior:IsA("Folder") then
			continue
		end
		local model = interior.Parent
		local cf, size = interior:GetAttribute("RoomCF"), interior:GetAttribute("RoomSize")
		if not model or not model:IsA("Model") or typeof(cf) ~= "CFrame" or typeof(size) ~= "Vector3" then
			continue
		end
		local room = cf * CFrame.new(0, size.Y / 2, 0)
		local half = size / 2
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") and VIEW_PANES[d.Name] and not d:IsDescendantOf(interior) then
				local q = room:PointToObjectSpace(d.Position)
				local ax, ay, az = math.abs(q.X) - half.X, math.abs(q.Y) - half.Y, math.abs(q.Z) - half.Z
				if ax < 2.5 and ay < 0.5 and az < 2.5 and (ax > -1.5 or az > -1.5) then
					out[d] = true
				end
			end
		end
	end
	return out
end

local function r(x: number): number
	return math.floor(x * 10 + 0.5)
end

export type Group = { key: string, sig: string, panes: { MeshPart } }

-- the short form of a signature kept in the PerfPaperSig attribute (Play strips attribute strings over 50 characters):
-- P or S for Paper or PaperShut, the transparency, the pane count and the centroid, e.g. "S45|20|-50643,859,-1823"
function PerfPassElderPaper.tag(sig: string): string
	local parts = string.split(sig, "|")
	return string.format("%s%s|%s|%s", if parts[1] == "Paper" then "P" else "S", parts[4], parts[7], parts[8])
end

-- the mergeable panes of one Sylvan folder, grouped by look; sig names the group by look, count and centroid
function PerfPassElderPaper.groups(sylvan: Instance, skip: { [Instance]: boolean }): { Group }
	local byKey: { [string]: { MeshPart } } = {}
	for _, d in sylvan:GetChildren() do
		if
			d:IsA("MeshPart")
			and NAMES[d.Name]
			and d.Transparency > 0
			and d.Transparency < 1
			and not skip[d]
			and d:GetAttribute(PerfPassElderPaper.ATTR) == nil
		then
			local key = string.format(
				"%s|%s|%s|%d|%d|%s",
				d.Name,
				d.Material.Name,
				d.Color:ToHex(),
				math.floor(d.Transparency * 100 + 0.5),
				math.floor(d.Reflectance * 100 + 0.5),
				tostring(d.DoubleSided)
			)
			local list = byKey[key]
			if not list then
				list = {}
				byKey[key] = list
			end
			table.insert(list, d)
		end
	end
	local out = {}
	for key, list in byKey do
		if #list < 2 then
			continue
		end
		local c = Vector3.zero
		for _, p in list do
			c += p.Position
		end
		c /= #list
		table.insert(
			out,
			{ key = key, sig = string.format("%s|%d|%d,%d,%d", key, #list, r(c.X), r(c.Y), r(c.Z)), panes = list }
		)
	end
	table.sort(out, function(a, b)
		return a.sig < b.sig
	end)
	return out
end

-- every mergeable group in Elderwood, as { house, sylvan, group }
function PerfPassElderPaper.collect(): { { house: Instance, sylvan: Instance, group: Group } }
	local out = {}
	for i, house in houses() do
		local sylvan = house:FindFirstChild("Sylvan")
		if sylvan then
			local skip = roomPanes(house)
			for _, g in PerfPassElderPaper.groups(sylvan, skip) do
				table.insert(out, { house = house, sylvan = sylvan, group = g })
			end
		end
		if i % 20 == 0 then
			task.wait()
		end
	end
	return out
end

-- one EditableMesh of a group's panes in world space about the group's bounding-box centre (Edit only: it reads the
-- pane meshes). cache: MeshId -> EditableMesh, shared across calls
function PerfPassElderPaper.geometry(panes: { MeshPart }, cache: { [string]: EditableMesh }): (EditableMesh, Vector3)
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	local jobs = {}
	for _, p in panes do
		local src = cache[p.MeshId]
		if not src then
			src = AssetService:CreateEditableMeshAsync(Content.fromUri(p.MeshId), { FixedSize = true })
			cache[p.MeshId] = src
		end
		local mlo, mhi = Vector3.one * math.huge, -Vector3.one * math.huge
		for _, v in src:GetVertices() do
			local q = src:GetPosition(v)
			mlo, mhi = mlo:Min(q), mhi:Max(q)
		end
		local mid = (mlo + mhi) / 2
		local ext = mhi - mlo
		local k = Vector3.new(
			if ext.X > 0 then p.Size.X / ext.X else 1,
			if ext.Y > 0 then p.Size.Y / ext.Y else 1,
			if ext.Z > 0 then p.Size.Z / ext.Z else 1
		)
		local world: { [number]: Vector3 } = {}
		for _, v in src:GetVertices() do
			local w = p.CFrame:PointToWorldSpace((src:GetPosition(v) - mid) * k)
			world[v] = w
			lo, hi = lo:Min(w), hi:Max(w)
		end
		table.insert(jobs, { src = src, cf = p.CFrame, k = k, world = world })
	end
	local centre = (lo + hi) / 2
	local em = AssetService:CreateEditableMesh({ FixedSize = true })
	for _, j in jobs do
		local src: EditableMesh = j.src
		local vmap, nmap, umap = {}, {}, {}
		for v, w in j.world do
			vmap[v] = em:AddVertex(w - centre)
		end
		for _, f in src:GetFaces() do
			local vs = src:GetFaceVertices(f)
			local face = em:AddTriangle(vmap[vs[1]], vmap[vs[2]], vmap[vs[3]])
			local ns = src:GetFaceNormals(f)
			if #ns == 3 then
				local ids = {}
				for i, n in ns do
					if not nmap[n] then
						local local_ = src:GetNormal(n)
						local m = if local_ then (local_ :: Vector3) / j.k else Vector3.zAxis
						nmap[n] = em:AddNormal(j.cf:VectorToWorldSpace(m.Unit))
					end
					ids[i] = nmap[n]
				end
				em:SetFaceNormals(face, ids)
			end
			local us = src:GetFaceUVs(f)
			if #us == 3 then
				local ids = {}
				for i, u in us do
					if not umap[u] then
						umap[u] = em:AddUV(src:GetUV(u) :: Vector2)
					end
					ids[i] = umap[u]
				end
				em:SetFaceUVs(face, ids)
			end
		end
	end
	return em, centre
end

local function backupRoot(): Folder
	local b = ServerStorage:FindFirstChild(PerfPassElderPaper.BACKUP)
	if not b then
		local f = Instance.new("Folder")
		f.Name = PerfPassElderPaper.BACKUP
		f.Parent = ServerStorage
		b = f
	end
	return b :: Folder
end

-- swap a group for one merged MeshPart built from `content` at `centre`; the panes move to the backup folder
function PerfPassElderPaper.place(sylvan: Instance, g: Group, content: Content, centre: Vector3): MeshPart
	local first = g.panes[1]
	local m = AssetService:CreateMeshPartAsync(content, {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	m.Name = first.Name
	m.Anchored = true
	m.CFrame = CFrame.new(centre)
	m.Material = first.Material
	m.MaterialVariant = first.MaterialVariant
	m.Color = first.Color
	m.Transparency = first.Transparency
	m.Reflectance = first.Reflectance
	m.DoubleSided = first.DoubleSided
	m.CastShadow = first.CastShadow
	m.CanCollide = false
	m.CanQuery = false
	m.CanTouch = false
	m.Locked = first.Locked
	m:SetAttribute(PerfPassElderPaper.ATTR, PerfPassElderPaper.tag(g.sig))
	local keep = Instance.new("Folder")
	keep.Name = g.sig
	local home = Instance.new("ObjectValue")
	home.Name = "Home"
	home.Value = sylvan
	home.Parent = keep
	for _, p in g.panes do
		p.Parent = keep
	end
	keep.Parent = backupRoot()
	m.Parent = sylvan
	return m
end

-- backup entries whose Sylvan folder is gone (a rebuild replaced the houses) are dropped
local function prune(): number
	local b = ServerStorage:FindFirstChild(PerfPassElderPaper.BACKUP)
	local n = 0
	if b then
		for _, keep in b:GetChildren() do
			local home = keep:FindFirstChild("Home") :: ObjectValue?
			if not home or not home.Value or not home.Value:IsDescendantOf(workspace) then
				keep:Destroy()
				n += 1
			end
		end
	end
	return n
end

-- merge every group that ElderPaperData has a mesh for
function PerfPassElderPaper.run(): { [string]: number }
	local out = { groups = 0, merged = 0, panes = 0, missing = 0, pruned = prune() }
	for i, item in PerfPassElderPaper.collect() do
		out.groups += 1
		local entry = Data[item.group.sig]
		if not entry then
			out.missing += 1
			continue
		end
		local ok, err = pcall(function()
			PerfPassElderPaper.place(
				item.sylvan,
				item.group,
				Content.fromUri("rbxassetid://" .. tostring(entry[1])),
				Vector3.new(entry[2], entry[3], entry[4])
			)
		end)
		if ok then
			out.merged += 1
			out.panes += #item.group.panes
		else
			warn("PerfPassElderPaper:", item.group.sig, err)
			out.missing += 1
		end
		if i % 10 == 0 then
			task.wait()
		end
	end
	return out
end

function PerfPassElderPaper.revert(): { [string]: number }
	local out = { groups = 0, panes = 0 }
	local b = ServerStorage:FindFirstChild(PerfPassElderPaper.BACKUP)
	if not b then
		return out
	end
	for i, keep in b:GetChildren() do
		local home = keep:FindFirstChild("Home") :: ObjectValue?
		local sylvan = home and home.Value
		if not sylvan or not sylvan:IsDescendantOf(workspace) then
			continue
		end
		local tag = PerfPassElderPaper.tag(keep.Name)
		for _, d in sylvan:GetChildren() do
			if d:GetAttribute(PerfPassElderPaper.ATTR) == tag then
				d:Destroy()
			end
		end
		for _, p in keep:GetChildren() do
			if p:IsA("BasePart") then
				p.Parent = sylvan
				out.panes += 1
			end
		end
		keep:Destroy()
		out.groups += 1
		if i % 20 == 0 then
			task.wait()
		end
	end
	if #b:GetChildren() == 0 then
		b:Destroy()
	end
	return out
end

return PerfPassElderPaper
