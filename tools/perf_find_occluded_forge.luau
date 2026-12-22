--!nocheck
--# selene: allow(global_usage)
-- Finds Forge parts whose shadow can never be seen and marks them Perf_Occluded = true for PerfPassForge
-- (docs/PERF.md, "Forge optimisation results"). Edit mode, through execute_luau, one call per phase (each phase
-- yields and is resumable; state lives in _G.FO):
--   1. paste this file, then `return _G.FO.setup()`
--   2. `return _G.FO.scan(780)` until it reports idx = total (about 30 min for 39k parts)
--   3. `return _G.FO.verify(780)` until done (about 40 min): re-tests every hit with all hits treated as not casting,
--      so the final set holds even with every one of them switched off together
--   4. `return _G.FO.mark()`, then `require(ServerScriptService.Server.Map.PerfPassForge).run()`
-- A part counts as occluded when its centre and a 1.5-stud grid over its bounding box all see, in every sun and moon
-- direction of the day cycle (latitudes 20-60, clock 0-24, 4 degree steps) and towards every lamp that can cast
-- shadows within its range, an opaque caster first: a Forge part with CastShadow on, Transparency 0, not glass, neon,
-- a window pane or a moving part, or terrain (not water). Parts that do not take raycasts (CanQuery off) never count as
-- blockers, so the test only errs on the side of keeping a shadow. Room lamps in ForgeVibe are skipped as light
-- sources: LightShadows only lights them while the camera is inside their room and then without shadows.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")

local FO = {}
_G.FO = FO

local PANES = {
	Paper = true,
	PaneInner = true,
	Glow = true,
	Window = true,
	TowerWindows = true,
	Lantern = true,
	LampGlow = true,
}
local NONOCC_MAT = { [Enum.Material.Glass] = true, [Enum.Material.Neon] = true, [Enum.Material.ForceField] = true }

local function roots()
	return { workspace.ForgeVibe, workspace.ForgeCity, workspace.ForgeDock }
end

function FO.setup()
	local oldClock, oldLat = Lighting.ClockTime, Lighting.GeographicLatitude
	local dirs = {}
	local function add(v)
		if v.Y <= 0 then
			return
		end
		for _, d in dirs do
			if d:Dot(v) > math.cos(math.rad(4)) then
				return
			end
		end
		table.insert(dirs, v.Unit)
	end
	for lat = 20, 60, 5 do
		Lighting.GeographicLatitude = lat
		for c = 0, 24, 0.1 do
			Lighting.ClockTime = c
			add(Lighting:GetSunDirection())
			add(Lighting:GetMoonDirection())
		end
	end
	Lighting.ClockTime, Lighting.GeographicLatitude = oldClock, oldLat

	local crucible = workspace.ForgeVibe.Crucible
	local cands, lights = {}, {}
	for _, r in roots() do
		for _, d in r:GetDescendants() do
			if
				d:IsA("BasePart")
				and d.CastShadow
				and d.Transparency < 0.99
				and not d:IsDescendantOf(crucible)
				and not CollectionService:HasTag(d, "Spin")
			then
				table.insert(cands, d)
			elseif d:IsA("Light") then
				local roomLamp = d:IsDescendantOf(workspace.ForgeVibe) and d:GetAttribute("Inside")
				if not d:GetAttribute("Fill") and not roomLamp then
					local h = d.Parent
					local pos = if h:IsA("Attachment") then h.WorldPosition else h.Position
					table.insert(lights, { pos = pos, range = d.Range })
				end
			end
		end
	end
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	rp.IgnoreWater = true
	local ex = { crucible }
	for _, c in workspace:GetChildren() do
		if c ~= workspace.Terrain and c.Name ~= "ForgeVibe" and c.Name ~= "ForgeCity" and c.Name ~= "ForgeDock" then
			table.insert(ex, c)
		end
	end
	rp.FilterDescendantsInstances = ex
	FO.dirs, FO.cands, FO.lights, FO.rp = dirs, cands, lights, rp
	FO.idx, FO.found, FO.off = 1, {}, {}
	return #dirs .. " dirs, " .. #cands .. " candidates, " .. #lights .. " lights"
end

local function occluder(inst)
	if inst == workspace.Terrain then
		return true
	end
	if not inst:IsA("BasePart") then
		return false
	end
	if not inst.CastShadow or inst.Transparency > 0 or NONOCC_MAT[inst.Material] or PANES[inst.Name] then
		return false
	end
	return not CollectionService:HasTag(inst, "Spin") and not FO.off[inst]
end

local function blocked(self, o, v, len)
	local rp = FO.rp
	local origin, left = o, len
	for _ = 1, 40 do
		local r = workspace:Raycast(origin, v * left, rp)
		if not r then
			return false
		end
		local h = r.Instance
		if h ~= self and occluder(h) then
			return not (h == workspace.Terrain and r.Material == Enum.Material.Water)
		elseif h == self or FO.off[h] then
			-- the part itself or a candidate under test: step past it without adding it to the shared filter
			local step = (r.Position - origin).Magnitude + 0.02
			origin += v * step
			left -= step
			if left <= 0 then
				return false
			end
		else
			rp:AddToFilter(h)
		end
	end
	return false
end

local function samples(p)
	local cf, s = p.CFrame, p.Size
	local h = s / 2 - Vector3.new(0.03, 0.03, 0.03)
	h = Vector3.new(math.max(h.X, 0), math.max(h.Y, 0), math.max(h.Z, 0))
	local nx, ny, nz =
		math.max(1, math.ceil(s.X / 1.5)), math.max(1, math.ceil(s.Y / 1.5)), math.max(1, math.ceil(s.Z / 1.5))
	if 2 * ((nx + 1) * (ny + 1) + (ny + 1) * (nz + 1) + (nx + 1) * (nz + 1)) > 600 then
		return nil
	end
	local pts = { cf.Position }
	local function at(n, i)
		return if n == 0 then 0 else -1 + 2 * i / n
	end
	for i = 0, nx do
		for j = 0, ny do
			for k = 0, nz do
				if i == 0 or i == nx or j == 0 or j == ny or k == 0 or k == nz then
					table.insert(
						pts,
						cf:PointToWorldSpace(Vector3.new(h.X * at(nx, i), h.Y * at(ny, j), h.Z * at(nz, k)))
					)
				end
			end
		end
	end
	return pts
end

function FO.hidden(p)
	local pts = samples(p)
	if not pts then
		return false
	end
	local c = p.Position
	local reach = p.Size.Magnitude / 2
	local near = {}
	for _, l in FO.lights do
		if (l.pos - c).Magnitude < l.range + reach then
			table.insert(near, l)
		end
	end
	for _, o in pts do
		for _, d in FO.dirs do
			if not blocked(p, o, d, 1500) then
				return false
			end
		end
		for _, l in near do
			local v = l.pos - o
			if v.Magnitude < 0.5 or not blocked(p, o, v.Unit, v.Magnitude - 0.3) then
				return false
			end
		end
	end
	return true
end

function FO.scan(budget)
	local t0, tick = os.clock(), os.clock()
	while FO.idx <= #FO.cands and os.clock() - t0 < budget do
		local p = FO.cands[FO.idx]
		FO.idx += 1
		if p.Parent and FO.hidden(p) then
			table.insert(FO.found, p)
		end
		if os.clock() - tick > 0.2 then
			task.wait()
			tick = os.clock()
		end
	end
	return string.format("idx %d/%d found %d", FO.idx - 1, #FO.cands, #FO.found)
end

-- one round is enough: the kept set is a subset of the set treated as not casting during the test
function FO.verify(budget)
	if not FO.v then
		FO.v = { i = 1, keep = {} }
		FO.off = {}
		for _, p in FO.found do
			FO.off[p] = true
		end
	end
	local V = FO.v
	local t0, tick = os.clock(), os.clock()
	while V.i <= #FO.found and os.clock() - t0 < budget do
		local p = FO.found[V.i]
		V.i += 1
		if FO.hidden(p) then
			table.insert(V.keep, p)
		end
		if os.clock() - tick > 0.2 then
			task.wait()
			tick = os.clock()
		end
	end
	return string.format("verify %d/%d keep %d", V.i - 1, #FO.found, #V.keep)
end

-- marks the verified set with Perf_Occluded = true (PerfPassForge.occluded reads it) and clears stale marks
function FO.mark()
	local keep = {}
	for _, p in FO.v.keep do
		keep[p] = true
	end
	local set, cleared = 0, 0
	for _, r in roots() do
		for _, d in r:GetDescendants() do
			if d:IsA("BasePart") then
				if keep[d] then
					d:SetAttribute("Perf_Occluded", true)
					set += 1
				elseif d:GetAttribute("Perf_Occluded") ~= nil then
					d:SetAttribute("Perf_Occluded", nil)
					cleared += 1
				end
			end
		end
	end
	return string.format("marked %d, cleared %d", set, cleared)
end

return "perf_find_occluded_forge loaded"
