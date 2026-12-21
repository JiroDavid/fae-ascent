--!strict
-- Forge slag canal lava. The canals had flat MoltenSkin strips (one 10 x 4 Neon plate every 4 studs) lying on
-- CrackedLava voxels; this lays the ForgeLavaKit channel pieces (art/forge_lava_kit.py: broken-edge basalt banks,
-- cracked crust floes with ember-lit edges, a molten bed and hot cores) along the same paths instead.
-- The strips are kept once in ServerStorage.HomelandOld.ForgeSlagV1 and the paths are always read from there, so a
-- rerun rebuilds the same channels. The SlagGlow lights stay where they are.
-- Run from Studio: require(game.ServerScriptService.Server.Map.ForgeLava).build()
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local ForgeLava = {}

ForgeLava.KIT = 90965198313717
-- colour maps of the bank meshes (the Neon molten and hot meshes take no texture)
ForgeLava.TEX = {
	LavaStraightA = 84603004189467,
	LavaStraightB = 139243457700422,
	LavaStraightC = 103367302078127,
	LavaStraightD = 89454961271113,
	LavaBend = 81246010191886,
	LavaJunction = 90106381880573,
	LavaPool = 114291509845865,
	LavaCascade = 71447650856692,
}
-- mesh centre relative to the Blender origin of each piece, in Blender (x, y, z); from art/forge_lava_centres.py
ForgeLava.CENTRES = {
	LavaBend = { -0.4688, 0, -0.1114 },
	LavaBend_Hot = { -1.1574, -0.4593, -0.01 },
	LavaBend_Molten = { -0.4718, 0, -0.2159 },
	LavaCascade = { 0, -0.0024, -1.005 },
	LavaCascade_Hot = { 0.05, -0.2632, -0.8045 },
	LavaCascade_Molten = { 0, 0, -1.0152 },
	LavaJunction = { 2.825, 0, -0.0979 },
	LavaJunction_Hot = { 3.6984, -0.1073, -0.01 },
	LavaJunction_Molten = { 2.825, 0, -0.2656 },
	LavaPool = { 0, -1.5541, 0.0344 },
	LavaPool_Hot = { 0.1159, -2.6351, -0.01 },
	LavaPool_Molten = { 0, -1.7514, -0.2152 },
	LavaStraightA = { 0, -0.0049, -0.1435 },
	LavaStraightA_Hot = { -0.4237, 0.586, -0.01 },
	LavaStraightA_Molten = { 0, 0, -0.2142 },
	LavaStraightB = { 0, -0.0332, 0.0178 },
	LavaStraightB_Hot = { 0.8603, 1.1432, -0.01 },
	LavaStraightB_Molten = { 0, 0, -0.2144 },
	LavaStraightC = { 0, 0.0185, 0.0551 },
	LavaStraightC_Hot = { -0.2778, 0.0279, 0.002 },
	LavaStraightC_Molten = { 0, 0, -0.211 },
	LavaStraightD = { 0, 0, -0.1161 },
	LavaStraightD_Hot = { 0.5829, -0.0067, 0.014 },
	LavaStraightD_Molten = { 0, 0, -0.2146 },
} :: { [string]: { number } }

local UP = Vector3.new(0, 1, 0)
local MOLTEN = Color3.fromRGB(255, 104, 28)
local HOT = Color3.fromRGB(255, 168, 62)
local PIECE = 16
local OVERLAP = 1
local POOL_BACK, POOL_FRONT = 8, 4.85 -- pool reaches 8 back from its pivot and 4.85 forward (round end)
local CASCADE_DROP = 1.6
local LIFT = 0.3 -- molten level above the old strip (the strip sat 0.25 over the terrain at the channel middle)

type Sample = { p: Vector3, s: number }

local function strips(root: Instance): { BasePart }
	local holder = ServerStorage:FindFirstChild("HomelandOld") or Instance.new("Folder")
	if not holder.Parent then
		holder.Name = "HomelandOld"
		holder.Parent = ServerStorage
	end
	local backup = holder:FindFirstChild("ForgeSlagV1")
	if not backup then
		local folder = Instance.new("Folder")
		folder.Name = "ForgeSlagV1"
		local slag = root:FindFirstChild("Slag")
		if slag then
			for _, c in slag:GetChildren() do
				if c.Name == "MoltenSkin" and c:IsA("BasePart") then
					c.Parent = folder
				end
			end
		end
		folder.Parent = holder
		backup = folder
	else
		-- a rebuilt Slag folder brings fresh strips back: the backup already holds the originals
		local slag = root:FindFirstChild("Slag")
		if slag then
			for _, c in slag:GetChildren() do
				if c.Name == "MoltenSkin" and c:IsA("BasePart") then
					c:Destroy()
				end
			end
		end
	end
	local list = {}
	for _, c in (backup :: Instance):GetChildren() do
		if c:IsA("BasePart") then
			table.insert(list, c)
		end
	end
	return list
end

-- strips into ordered chains: joined when closer than 6.5, ordered from the far end, then chains whose ends meet
-- within 12 studs are joined (one canal split by a short run without lava voxels)
local function chains(list: { BasePart }): { { Vector3 } }
	local parent = {}
	for i = 1, #list do
		parent[i] = i
	end
	local function find(i: number): number
		while parent[i] ~= i do
			i = parent[i]
		end
		return i
	end
	for i = 1, #list do
		for j = i + 1, #list do
			if (list[i].Position - list[j].Position).Magnitude < 6.5 then
				parent[find(i)] = find(j)
			end
		end
	end
	local groups: { [number]: { Vector3 } } = {}
	for i, p in list do
		local r = find(i)
		groups[r] = groups[r] or {}
		table.insert(groups[r], p.Position)
	end
	local out: { { Vector3 } } = {}
	for _, g in groups do
		local c = Vector3.zero
		for _, p in g do
			c += p
		end
		c /= #g
		local start, best = 1, -1
		for i, p in g do
			if (p - c).Magnitude > best then
				best, start = (p - c).Magnitude, i
			end
		end
		local used = { [start] = true }
		local order = { g[start] }
		while #order < #g do
			local last = order[#order]
			local nb, nd = 0, math.huge
			for i, p in g do
				if not used[i] and (p - last).Magnitude < nd then
					nb, nd = i, (p - last).Magnitude
				end
			end
			used[nb] = true
			table.insert(order, g[nb])
		end
		table.insert(out, order)
	end
	local merged = true
	while merged do
		merged = false
		for i = 1, #out do
			for j = 1, #out do
				if i ~= j and not merged then
					local a, b = out[i], out[j]
					local function rev(t: { Vector3 }): { Vector3 }
						local r = {}
						for k = #t, 1, -1 do
							table.insert(r, t[k])
						end
						return r
					end
					local pairsToTry = { { a, b }, { a, rev(b) }, { rev(a), b }, { rev(a), rev(b) } }
					for _, pr in pairsToTry do
						if not merged and (pr[1][#pr[1]] - pr[2][1]).Magnitude < 12 then
							local joined = table.clone(pr[1])
							for _, p in pr[2] do
								table.insert(joined, p)
							end
							out[i] = joined
							table.remove(out, j)
							merged = true
						end
					end
				end
			end
			if merged then
				break
			end
		end
	end
	return out
end

-- arc-length samples of a chain, molten level smoothed over five strips
local function samples(chain: { Vector3 }): ({ Sample }, number)
	local out: { Sample } = {}
	local s = 0
	for i, p in chain do
		local sum, n = 0, 0
		for k = math.max(1, i - 2), math.min(#chain, i + 2) do
			sum += chain[k].Y
			n += 1
		end
		if i > 1 then
			local d = p - chain[i - 1]
			s += Vector3.new(d.X, 0, d.Z).Magnitude
		end
		table.insert(out, { p = Vector3.new(p.X, sum / n + LIFT, p.Z), s = s })
	end
	return out, s
end

local function at(sm: { Sample }, s: number): Vector3
	if s <= 0 then
		local d = sm[2].p - sm[1].p
		local flat = Vector3.new(d.X, 0, d.Z).Unit
		return sm[1].p + flat * s
	end
	for i = 2, #sm do
		if sm[i].s >= s then
			local a, b = sm[i - 1], sm[i]
			local t = (s - a.s) / math.max(b.s - a.s, 1e-6)
			return a.p:Lerp(b.p, t)
		end
	end
	local n = #sm
	local d = sm[n].p - sm[n - 1].p
	local flat = Vector3.new(d.X, 0, d.Z).Unit
	return sm[n].p + flat * (s - sm[n].s)
end

local function heading(sm: { Sample }, s0: number, s1: number): Vector3
	local d = at(sm, s1) - at(sm, s0)
	return Vector3.new(d.X, 0, d.Z).Unit
end

local kit: { [string]: MeshPart } = {}

local function loadKit()
	local cached = ServerStorage:FindFirstChild("ForgeLavaKit")
	if not cached then
		local model = InsertService:LoadAsset(ForgeLava.KIT)
		model.Name = "ForgeLavaKit"
		model.Parent = ServerStorage
		cached = model
	end
	for _, d in (cached :: Instance):GetDescendants() do
		if d:IsA("MeshPart") then
			kit[d.Name] = d
			d.Anchored = true
			d.CastShadow = true
			if d.Name:match("_Molten$") or d.Name:match("_Hot$") then
				d.TextureID = ""
				d.Material = Enum.Material.Neon
				d.Color = if d.Name:match("_Hot$") then HOT else MOLTEN
				d.CanCollide = false
				d.CanQuery = false
				d.CanTouch = false
				d.CastShadow = false
			else
				local tex = ForgeLava.TEX[d.Name]
				if tex and tex ~= 0 then
					d.TextureID = "rbxassetid://" .. tex
				end
				d.Material = Enum.Material.Basalt
				d.Color = Color3.new(1, 1, 1)
				d.CanCollide = true
				d.CanQuery = true
				d.CanTouch = false
				d.CollisionFidelity = Enum.CollisionFidelity.Default
			end
		end
	end
end

local made = { pieces = 0, parts = 0, byType = {} :: { [string]: number } }

-- one kit piece: its bank, molten and hot meshes placed in the piece frame cf (local +Z = Blender +Y), scaled in
-- height by ky (cascades fitted to the real drop)
local function put(parent: Instance, name: string, cf: CFrame, ky: number)
	local m = Instance.new("Model")
	m.Name = name
	for _, suffix in { "", "_Molten", "_Hot" } do
		local src = kit[name .. suffix]
		local c = ForgeLava.CENTRES[name .. suffix]
		if src and c then
			local p = src:Clone()
			p.Size = Vector3.new(src.Size.X, src.Size.Y * ky, src.Size.Z)
			p.CFrame = cf * CFrame.new(-c[1], c[3] * ky, c[2])
			p.Parent = m
			made.parts += 1
		end
	end
	m.Parent = parent
	made.pieces += 1
	made.byType[name] = (made.byType[name] or 0) + 1
end

-- frame at point c whose local +Z runs along dir (so Blender +Y follows dir)
local function frame(c: Vector3, dir: Vector3): CFrame
	return CFrame.lookAlong(c, -dir)
end

local function layChain(parent: Instance, sm: { Sample }, total: number, rng: Random)
	-- round pool ends at both ends of the canal, basin outward
	local t0 = heading(sm, 0, 6)
	put(parent, "LavaPool", frame(at(sm, POOL_FRONT - 0.35), -t0), 1)
	local t1 = heading(sm, total - 6, total)
	put(parent, "LavaPool", frame(at(sm, total - POOL_FRONT + 0.35), t1), 1)
	local a = POOL_FRONT - 0.35 + POOL_BACK - OVERLAP
	local b = total - (POOL_FRONT - 0.35 + POOL_BACK - OVERLAP)
	local span = b - a
	if span <= 2 then
		return
	end
	local n = math.max(1, math.ceil((span - PIECE) / (PIECE - OVERLAP)) + 1)
	local step = if n > 1 then (span - PIECE) / (n - 1) else 0
	local last = ""
	for i = 0, n - 1 do
		local sc = if n > 1 then a + PIECE / 2 + step * i else (a + b) / 2
		local s0, s1 = sc - PIECE / 2, sc + PIECE / 2
		local p0, p1 = at(sm, s0), at(sm, s1)
		local h0, h1 = heading(sm, s0, s0 + 4), heading(sm, s1 - 4, s1)
		local turn = math.deg(math.acos(math.clamp(h0:Dot(h1), -1, 1)))
		local dir = heading(sm, s0, s1)
		local dh = p1.Y - p0.Y
		local c = at(sm, sc)
		if turn > 20 and turn < 55 then
			local cross = h0:Cross(h1).Y
			-- the bend's curve centre lies on UP x dir when placed along dir; otherwise turn it round
			local d = if cross > 0 then heading(sm, sc - 1, sc + 1) else -heading(sm, sc - 1, sc + 1)
			put(parent, "LavaBend", frame(c, d), 1)
			last = "LavaBend"
		elseif math.abs(dh) > 1.1 then
			-- upper level on the Blender -Y side: Blender +Y points downhill
			local down = if dh < 0 then dir else -dir
			local upper = math.max(p0.Y, p1.Y)
			local ky = math.clamp(math.abs(dh) / CASCADE_DROP, 0.6, 1.6)
			put(parent, "LavaCascade", frame(Vector3.new(c.X, upper, c.Z), down), ky)
			last = "LavaCascade"
		else
			-- four straight designs, each also turned round, never the same design twice in a row
			local name = last
			while name == last do
				local r = rng:NextNumber()
				name = if r < 0.3 then "LavaStraightA" elseif r < 0.55 then "LavaStraightB" elseif r < 0.75 then "LavaStraightC" else "LavaStraightD"
			end
			local d = (dir * PIECE + UP * dh).Unit
			if rng:NextNumber() < 0.5 then
				d = -d
			end
			put(parent, name, frame(c, d), 1)
			last = name
		end
	end
end

function ForgeLava.build(opts: { root: Instance? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	made = { pieces = 0, parts = 0, byType = {} }
	loadKit()
	local list = strips(root)
	local slag = root:FindFirstChild("Slag")
	if not slag then
		slag = Instance.new("Folder")
		slag.Name = "Slag"
		slag.Parent = root
	end
	local old = (slag :: Instance):FindFirstChild("Channel")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Channel"
	local rng = Random.new(77)
	local cs = chains(list)
	local lengths = {}
	for _, ch in cs do
		if #ch >= 3 then
			local sm, total = samples(ch)
			table.insert(lengths, math.floor(total))
			layChain(folder, sm, total, rng)
		end
	end
	folder.Parent = slag
	return { strips = #list, chains = #cs, lengths = lengths, pieces = made.pieces, parts = made.parts, byType = made.byType }
end

-- the caldera lava lake: art/forge_lava_lake.py crust floes and shore shelf over the molten fan of ForgeLavaLake,
-- replacing its 16 flat Crust boxes (kept in HomelandOld.ForgeLakeCrustV1). ForgeLavaLake.build() rebuilds the
-- basin from scratch, so run ForgeLava.lake() again after it.
ForgeLava.LAKE_KIT = 102348735466177
ForgeLava.LAKE_TEX = {
	LakeCrust1 = 87097308409597,
	LakeCrust2 = 138868153009027,
	LakeCrust3 = 81543717203057,
	LakeCrust4 = 74833473776671,
}
ForgeLava.LAKE_CENTRES = {
	LakeCrust1 = { -21.9137, 16.5989, -0.238 },
	LakeCrust2 = { 16.6819, 18.1625, -0.2435 },
	LakeCrust3 = { 16.4875, -21.5279, -0.214 },
	LakeCrust4 = { -21.0478, -21.2558, -0.2498 },
	LakeHot = { -0.08, -0.324, -0.0075 },
} :: { [string]: { number } }
ForgeLava.LAKE_CENTRE = Vector3.new(2541.4, 249.5, -4976.0) -- lake centre on the molten top (ForgeLavaLake LEVEL + 0.5)

function ForgeLava.lake(): { [string]: any }
	local basin = workspace:FindFirstChild("ForgeVibe") and workspace.ForgeVibe:FindFirstChild("LavaLakeBasin")
	assert(basin, "ForgeVibe.LavaLakeBasin missing")
	local cached = ServerStorage:FindFirstChild("ForgeLakeCrustKit")
	if not cached then
		local model = InsertService:LoadAsset(ForgeLava.LAKE_KIT)
		model.Name = "ForgeLakeCrustKit"
		model.Parent = ServerStorage
		cached = model
	end
	local holder = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local backup = holder:FindFirstChild("ForgeLakeCrustV1")
	if not backup then
		backup = Instance.new("Folder")
		backup.Name = "ForgeLakeCrustV1"
		backup.Parent = holder
	end
	local moved = 0
	local fresh = #backup:GetChildren() > 0 -- after a basin rebuild the originals are already kept
	for _, c in basin:GetChildren() do
		if c.Name == "Crust" and c:IsA("BasePart") then
			if fresh then
				c:Destroy()
			else
				c.Parent = backup
			end
			moved += 1
		end
	end
	local old = basin:FindFirstChild("LakeCrust")
	if old then
		old:Destroy()
	end
	local model = Instance.new("Model")
	model.Name = "LakeCrust"
	local parts = 0
	for _, d in (cached :: Instance):GetDescendants() do
		local c = d:IsA("MeshPart") and ForgeLava.LAKE_CENTRES[d.Name]
		if c then
			local p = (d :: MeshPart):Clone()
			p.Anchored = true
			p.CanTouch = false
			if p.Name == "LakeHot" then
				p.TextureID = ""
				p.Material = Enum.Material.Neon
				p.Color = HOT
				p.CanCollide = false
				p.CanQuery = false
				p.CastShadow = false
			else
				p.TextureID = "rbxassetid://" .. ForgeLava.LAKE_TEX[p.Name]
				p.Material = Enum.Material.Basalt
				p.Color = Color3.new(1, 1, 1)
				p.CanCollide = true
				p.CanQuery = true
				p.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
			end
			p.CFrame = CFrame.new(ForgeLava.LAKE_CENTRE) * CFrame.new(-c[1], c[3], c[2])
			p.Parent = model
			parts += 1
		end
	end
	model.Parent = basin
	return { crustBoxesMoved = moved, parts = parts }
end

-- the crater rim kerb: art/forge_lake_kerb.py hewn parapet segments and posts in place of ForgeLavaLake's Slate
-- LakeKerb boxes and KerbCap blocks (kept in HomelandOld.ForgeLakeKerbV1). Each segment takes the old box's place and
-- length, its plaza face turned away from the lake. Like lake(), run it again after ForgeLavaLake.build().
ForgeLava.KERB_KIT = 100343713018355
ForgeLava.KERB_TEX = {
	KerbA = 124279151619306,
	KerbB = 102056849177211,
	KerbC = 127162375401727,
	KerbPost = 135680041441214,
}
ForgeLava.KERB_CENTRES = {
	KerbA = { 0, 0.0362, 0.3975 },
	KerbB = { 0, 0.0165, 0.3939 },
	KerbC = { 0, -0.1893, 0.3923 },
	KerbPost = { 0, 0, 1.325 },
} :: { [string]: { number } }
local KERB_LEN = { KerbA = 6.8, KerbB = 8.4, KerbC = 8.4 }

function ForgeLava.lakeKerb(): { [string]: any }
	local basin = workspace.ForgeVibe:FindFirstChild("LavaLakeBasin")
	assert(basin, "ForgeVibe.LavaLakeBasin missing")
	local cached = ServerStorage:FindFirstChild("ForgeLakeKerbKit")
	if not cached then
		local model = InsertService:LoadAsset(ForgeLava.KERB_KIT)
		model.Name = "ForgeLakeKerbKit"
		model.Parent = ServerStorage
		cached = model
	end
	local src: { [string]: MeshPart } = {}
	for _, d in (cached :: Instance):GetDescendants() do
		if d:IsA("MeshPart") then
			src[d.Name] = d
		end
	end
	local holder = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local backup = holder:FindFirstChild("ForgeLakeKerbV1")
	if not backup then
		backup = Instance.new("Folder")
		backup.Name = "ForgeLakeKerbV1"
		backup.Parent = holder
	end
	local fresh = #backup:GetChildren() > 0 -- after a basin rebuild the originals are already kept
	for _, c in basin:GetChildren() do
		if (c.Name == "LakeKerb" or c.Name == "KerbCap") and c:IsA("BasePart") then
			if fresh then
				c:Destroy()
			else
				c.Parent = backup
			end
		end
	end
	local old = basin:FindFirstChild("RimKerb")
	if old then
		old:Destroy()
	end
	local centre = ForgeLava.LAKE_CENTRE
	local model = Instance.new("Model")
	model.Name = "RimKerb"
	local rng = Random.new(4242)
	local counts = {}
	local function put(name: string, base: CFrame, kx: number)
		local c = ForgeLava.KERB_CENTRES[name]
		local p = src[name]:Clone()
		p.Size = Vector3.new(p.Size.X * kx, p.Size.Y, p.Size.Z)
		p.CFrame = base * CFrame.new(-c[1] * kx, c[3], c[2])
		p.TextureID = "rbxassetid://" .. ForgeLava.KERB_TEX[name]
		p.Material = Enum.Material.Basalt
		p.Color = Color3.new(1, 1, 1)
		p.Anchored = true
		p.CanCollide = true
		p.CanQuery = true
		p.CanTouch = false
		p.CollisionFidelity = if name == "KerbPost" then Enum.CollisionFidelity.Box else Enum.CollisionFidelity.Hull
		p.Parent = model
		counts[name] = (counts[name] or 0) + 1
	end
	local last
	for _, k in backup:GetChildren() do
		if k.Name == "LakeKerb" then
			local box = k :: BasePart
			local len = box.Size.Z
			local name = if len < 7.6 then "KerbA" elseif rng:NextNumber() < 0.35 and last ~= "KerbC" then "KerbC" else "KerbB"
			last = name
			local base = box.CFrame * CFrame.new(0, -box.Size.Y / 2, 0) * CFrame.Angles(0, math.pi / 2, 0)
			local out = Vector3.new(base.X - centre.X, 0, base.Z - centre.Z)
			if base.LookVector:Dot(out) < 0 then
				base *= CFrame.Angles(0, math.pi, 0)
			end
			put(name, base, len / KERB_LEN[name])
		elseif k.Name == "KerbCap" then
			local at = (k :: BasePart).Position - Vector3.new(0, 3.7, 0)
			put("KerbPost", CFrame.lookAt(at, Vector3.new(centre.X, at.Y, centre.Z)) * CFrame.Angles(0, math.pi, 0), 1)
		end
	end
	model.Parent = basin
	return counts
end

return ForgeLava
