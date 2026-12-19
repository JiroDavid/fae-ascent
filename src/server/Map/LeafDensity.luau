--!strict
-- Fuller Elderwood foliage from the leaf cards already in the place: an inner leaf mass in each forest and giant
-- crown (turned and drawn in, so the crown fills out without growing toward a roof), longer vine curtains on the rope
-- bridges and deck rims, and loose bush hedges along the lane edges, kept off doors, lamps, walls and stairs.
-- The added masses cast no shadow, so streets and doorways get the same light as before. The Melodin quarter is left
-- as it is. Everything added carries the LeafFill attribute and lives in its tree or in ElderVibe.LeafDensity;
-- clear() takes it all away again. ElderVibeBuild.build() runs it after CanopyBridges.
local LeafDensity = {}

local UP = Vector3.yAxis

-- per tree kind: which leaf card is cloned inward, how many layers, how far they turn and draw in
local FILL: { [string]: { { string | number } } } = {
	ETreeB = { { "Leaves", 137, 0.84, -0.05 }, { "LeavesGold", -101, 0.9, 0.03 } },
	EFir = { { "LeavesDeep", 90, 0.9, -0.03 } },
	ETreeD = { { "LeavesDeep", 150, 0.88, -0.04 } },
	ETreeA = { { "LeavesDeep", 180, 0.8, -0.06 } },
	EGiant = { { "LeavesDeep", 120, 0.84, -0.06 } },
}

local stats = { trees = 0, layers = 0, skippedRoof = 0, skippedMelodin = 0, vines = 0, bushes = 0, rejected = 0 }

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function hash01(x: number, z: number, salt: number): number
	local v = math.sin(x * 12.9898 + z * 78.233 + salt * 1.618) * 43758.5453
	return v - math.floor(v)
end

local function tag(p: Instance)
	p:SetAttribute("LeafFill", true)
end

-- the leaf masses of one tree as a box, to test against the house slates round it
local function crownHitsRoof(tree: Model, slates: OverlapParams): boolean
	for _, d in tree:GetChildren() do
		if d:IsA("BasePart") and d.Name:sub(1, 6) == "Leaves" then
			if #workspace:GetPartBoundsInBox(d.CFrame, d.Size * 0.8, slates) > 0 then
				return true
			end
		end
	end
	return false
end

local function fillTree(tree: Model, spec: { { string | number } }, slates: OverlapParams, melodin: ((Vector3) -> number)?): number
	if tree:GetAttribute("LeafFilled") then
		return 0
	end
	local pivot = tree:GetPivot()
	if melodin and melodin(pivot.Position) > 0 or tree:GetAttribute("Melodin") or tree:GetAttribute("MelodinOrig") then
		stats.skippedMelodin += 1
		return 0
	end
	if crownHitsRoof(tree, slates) then
		stats.skippedRoof += 1
		return 0
	end
	local axis = pivot.Position
	local added = 0
	for _, s in spec do
		local src = tree:FindFirstChild(s[1] :: string)
		if not (src and src:IsA("MeshPart")) then
			continue
		end
		local turn = math.rad((s[2] :: number) + (hash01(axis.X, axis.Z, 7) - 0.5) * 40)
		local k = s[3] :: number
		local drop = (s[4] :: number) * src.Size.Y
		local rel = src.Position - axis
		local moved = axis + CFrame.Angles(0, turn, 0) * Vector3.new(rel.X * k, rel.Y, rel.Z * k) + UP * drop
		local layer = src:Clone()
		layer:ClearAllChildren()
		local look = src:FindFirstChildOfClass("SurfaceAppearance")
		if look then
			look:Clone().Parent = layer
		end
		layer.Name = src.Name
		layer.Size = src.Size * k
		layer.CFrame = CFrame.new(moved) * CFrame.Angles(0, turn, 0) * src.CFrame.Rotation
		layer.CastShadow = false
		layer.CanCollide = false
		layer.CanQuery = false
		layer.CanTouch = false
		tag(layer)
		layer.Parent = tree
		added += 1
	end
	if added > 0 then
		tree:SetAttribute("LeafFilled", true)
		stats.trees += 1
		stats.layers += added
	end
	return added
end

-- each rope bridge segment gets a second, longer vine on the other rail; each deck rim a deeper curtain
local function curtains(root: Instance)
	for _, d in root:GetDescendants() do
		if d:IsA("Model") and d.Name == "ERopeBridge" and not d:GetAttribute("LeafFilled") then
			local vine = d:FindFirstChild("Vine")
			if vine and vine:IsA("MeshPart") then
				local cf = d:GetPivot()
				local local_ = cf:ToObjectSpace(vine.CFrame)
				local p = local_.Position
				local v = vine:Clone()
				v:ClearAllChildren()
				local look = vine:FindFirstChildOfClass("SurfaceAppearance")
				if look then
					look:Clone().Parent = v
				end
				v.Size = Vector3.new(vine.Size.X, vine.Size.Y * 1.35, vine.Size.Z)
				v.CFrame = cf * CFrame.new(-p.X * 0.6, p.Y - vine.Size.Y * 0.18, -p.Z) * local_.Rotation
				v.CastShadow = false
				tag(v)
				v.Parent = d
				d:SetAttribute("LeafFilled", true)
				stats.vines += 1
			end
		elseif d:IsA("Model") and d.Name == "EGiantDeck" and not d:GetAttribute("LeafFilled") then
			local vine = d:FindFirstChild("Vine")
			if vine and vine:IsA("MeshPart") then
				local v = vine:Clone()
				v:ClearAllChildren()
				local look = vine:FindFirstChildOfClass("SurfaceAppearance")
				if look then
					look:Clone().Parent = v
				end
				v.Size = Vector3.new(vine.Size.X * 0.97, vine.Size.Y * 1.5, vine.Size.Z * 0.97)
				v.CFrame = vine.CFrame * CFrame.new(0, -vine.Size.Y * 0.3, 0) * CFrame.Angles(0, math.rad(40), 0)
				v.CastShadow = false
				tag(v)
				v.Parent = d
				d:SetAttribute("LeafFilled", true)
				stats.vines += 1
			end
		end
	end
end

-- loose hedges of the place's own bushes along both lane edges, in runs with gaps, never at a door, lamp or wall
local function hedges(root: Instance, out: Folder, ElderVibeBuild: any, melodin: ((Vector3) -> number)?)
	local flora = root:FindFirstChild("Flora")
	if not flora then
		return
	end
	local bushes, ferns = {}, {}
	for _, m in flora:GetChildren() do
		if m:IsA("Model") then
			if m.Name == "EBushE" and #bushes < 40 then
				table.insert(bushes, m)
			elseif (m.Name == "EFernB" or m.Name == "EFern") and #ferns < 40 then
				table.insert(ferns, m)
			end
		end
	end
	if #bushes == 0 then
		return
	end
	local doors = {}
	local df = root:FindFirstChild("Doors")
	for _, d in (if df then df:GetChildren() else {}) do
		if d:IsA("BasePart") then
			table.insert(doors, d.Position)
		end
	end
	local lamps = {}
	local lf = root:FindFirstChild("Lamps")
	for _, l in (if lf then lf:GetChildren() else {}) do
		if l:IsA("Model") then
			table.insert(lamps, l:GetPivot().Position)
		end
	end
	local function near(list: { Vector3 }, p: Vector3, r: number): boolean
		for _, q in list do
			if flat(q - p).Magnitude < r and math.abs(q.Y - p.Y) < 14 then
				return true
			end
		end
		return false
	end
	local skip = { workspace.Terrain, out }
	for _, n in { "Flora", "Trees" } do
		local f = root:FindFirstChild(n)
		if f then
			table.insert(skip, f)
		end
	end
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = skip
	local down = RaycastParams.new()
	down.FilterType = Enum.RaycastFilterType.Exclude
	down.FilterDescendantsInstances = { out, root:FindFirstChild("Flora") :: Instance, root:FindFirstChild("Trees") :: Instance }
	local placed: { Vector3 } = {}
	local n = 0
	for _, d in ElderVibeBuild.Districts do
		for _, st in d.streets or {} do
			for i = 1, #st.pts - 1 do
				local a, b = st.pts[i], st.pts[i + 1]
				local a2, b2 = Vector3.new(a.X, 0, a.Z), Vector3.new(b.X, 0, b.Z)
				local len = (b2 - a2).Magnitude
				local dir = (b2 - a2).Unit
				local side = Vector3.new(-dir.Z, 0, dir.X)
				for t = 4, len - 4, 7 do
					for _, sgn in { 1, -1 } do
						local c = a2 + dir * t
						local run = math.noise(c.X / 38, c.Z / 38, 4.4 + sgn)
						if run < 0.05 then
							continue
						end
						local p = c + side * sgn * (st.width / 2 + 3.2 + hash01(c.X, c.Z, sgn) * 1.6)
						local hit = workspace:Raycast(Vector3.new(p.X, 900, p.Z), Vector3.new(0, -1100, 0), down)
						local mid = workspace:Raycast(Vector3.new(c.X, 900, c.Z), Vector3.new(0, -1100, 0), down)
						if not hit or not mid or hit.Instance ~= workspace.Terrain or hit.Material == Enum.Material.Water then
							stats.rejected += 1
							continue
						end
						local g = hit.Position
						if math.abs(g.Y - mid.Position.Y) > 3 or (melodin and melodin(g) > 0) then
							stats.rejected += 1
							continue
						end
						if near(doors, g, 10) or near(lamps, g, 4.5) or near(placed, g, 4.5) then
							stats.rejected += 1
							continue
						end
						local blocked = false
						for _, part in workspace:GetPartBoundsInBox(CFrame.new(g + UP * 3), Vector3.new(6, 5, 6), op) do
							if part:IsDescendantOf(root) and (part.CanCollide or part.Name == "Slate") then
								blocked = true
								break
							end
						end
						if blocked then
							stats.rejected += 1
							continue
						end
						local pickFern = hash01(g.X, g.Z, 11) < 0.22 and #ferns > 0
						local src = if pickFern then ferns[1 + math.floor(hash01(g.X, g.Z, 3) * #ferns)] else bushes[1 + math.floor(hash01(g.X, g.Z, 5) * #bushes)]
						local m = src:Clone()
						local k = 0.85 + hash01(g.X, g.Z, 13) * 0.45
						m:ScaleTo(math.max(0.2, k * (m:GetScale())))
						m:PivotTo(CFrame.new(g - UP * 0.3) * CFrame.Angles(0, hash01(g.X, g.Z, 17) * 6.28, 0))
						tag(m)
						m.Parent = out
						table.insert(placed, g)
						stats.bushes += 1
						n += 1
						if n % 60 == 0 then
							task.wait()
						end
					end
				end
			end
		end
	end
end

function LeafDensity.clear(root: Instance)
	local f = root:FindFirstChild("LeafDensity")
	if f then
		f:Destroy()
	end
	for _, d in root:GetDescendants() do
		if d:GetAttribute("LeafFill") then
			d:Destroy()
		elseif d:GetAttribute("LeafFilled") then
			d:SetAttribute("LeafFilled", nil)
		end
	end
end

function LeafDensity.run(root: Instance, ElderVibeBuild: any, opts: any?): { [string]: any }
	local o = opts or {}
	for k in stats do
		stats[k] = 0
	end
	LeafDensity.clear(root)
	local ok, Melodin = pcall(require, script.Parent.MelodinQuarter)
	local melodin = if ok and Melodin then (Melodin :: any).weight else nil
	local houses = root:FindFirstChild("Houses")
	local slates = OverlapParams.new()
	slates.FilterType = Enum.RaycastFilterType.Include
	local roofParts = {}
	for _, d in (if houses then houses:GetDescendants() else {}) do
		if d:IsA("BasePart") and d.Name == "Slate" then
			table.insert(roofParts, d)
		end
	end
	slates.FilterDescendantsInstances = roofParts
	local n = 0
	local sources: { Instance } = {}
	for _, n2 in { "Trees" } do
		local f = root:FindFirstChild(n2)
		if f then
			table.insert(sources, f)
		end
	end
	for _, f in sources do
		for _, t in f:GetChildren() do
			local spec = FILL[t.Name]
			if spec and t:IsA("Model") then
				fillTree(t, spec, slates, melodin)
				n += 1
				if n % 80 == 0 then
					task.wait()
				end
			end
		end
	end
	for _, d in root:GetDescendants() do
		if d:IsA("Model") and d.Name == "EGiant" then
			fillTree(d, FILL.EGiant, slates, melodin)
		end
	end
	curtains(root)
	local out = Instance.new("Folder")
	out.Name = "LeafDensity"
	out.Parent = root
	if o.hedges ~= false then
		hedges(root, out, ElderVibeBuild, melodin)
	end
	local parts = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") and (d:GetAttribute("LeafFill") or (d.Parent and d.Parent:GetAttribute("LeafFill")) or d:IsDescendantOf(out)) then
			parts += 1
		end
	end
	return { stats = table.clone(stats), parts = parts }
end

return LeafDensity
