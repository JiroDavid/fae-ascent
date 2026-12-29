-- the scan behind src/shared/Data/RoomLampData.luau (docs/ROOM_LAMPS.md). Six parts, each run on its own and in this order in
-- Studio, Edit mode, through execute_luau; they hand their results on in _G. All of them only read the place

-- 1. every place one can walk to in Aster that has a ceiling and walls
do
	local P = RaycastParams.new()
	P.RespectCanCollide = true
	P.IgnoreWater = true
	local V = Vector3.new
	local out = {}
	local dirs = {}
	for i = 0, 7 do
		local a = i * math.pi / 4 + 0.2
		dirs[i + 1] = V(math.cos(a), 0, math.sin(a)) * 45
	end
	local S = 2.5
	local T = os.clock()
	local function run(tag, starts)
		local t0 = os.clock()
		local seen, q = {}, {}
		local function key(i, j, y)
			return i * 4e7 + j * 4e3 + math.floor(y / 3 + 0.5) + 500
		end
		for _, p in starts do
			local h = workspace:Raycast(p + V(0, 3, 0), V(0, -20, 0), P)
			if h then
				table.insert(q, { math.round(p.X / S), h.Position.Y, math.round(p.Z / S) })
			end
		end
		local head = 1
		local enc = {}
		while head <= #q and #q < 900000 do
			local c = q[head]
			q[head] = false
			head += 1
			local at = V(c[1] * S, c[2], c[3] * S)
			local r = workspace:Raycast(at + V(0, 1, 0), V(0, 40, 0), P)
			if r and r.Distance > 4 then
				local n = 0
				for i, d in dirs do
					if workspace:Raycast(at + V(0, 3, 0), d, P) then
						n += 1
					end
					if i - n > 1 then
						break
					end
				end
				if n >= 7 then
					table.insert(enc, { c[1], c[2], c[3], r.Distance + 1 })
				end
			end
			for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
				local v = V(d[1] * S, 0, d[2] * S)
				if
					not workspace:Raycast(at + V(0, 3.2, 0), v * 1.3, P)
					and not workspace:Raycast(at + V(0, 4.6, 0), v * 1.3, P)
				then
					local h = workspace:Raycast(at + v + V(0, 3.2, 0), V(0, -9, 0), P)
					if h and h.Normal.Y > 0.6 and h.Position.Y > 3 then
						local i, j = c[1] + d[1], c[3] + d[2]
						local k = key(i, j, h.Position.Y)
						if not seen[k] and not seen[k + 1] and not seen[k - 1] then
							seen[k] = true
							table.insert(q, { i, h.Position.Y, j })
						end
					end
				end
			end
			if os.clock() - T > 0.03 then
				task.wait()
				T = os.clock()
			end
		end
		table.insert(out, ("%s cells %d enclosed %d %.0fs"):format(tag, #q, #enc, os.clock() - t0))
		return enc
	end
	_G.enc = _G.enc or {}
	_G.enc.A = run("A", { V(-200, 140, 0), V(-958, 90, -350), V(60, 140, 0) })
	return table.concat(out, "\n")
end

-- 2. the same for the three homelands (E F M)
do
	local P = RaycastParams.new()
	P.RespectCanCollide = true
	P.IgnoreWater = true
	local V = Vector3.new
	local out = { "persist " .. tostring(_G.enc and _G.enc.A and #_G.enc.A) }
	local dirs = {}
	for i = 0, 7 do
		local a = i * math.pi / 4 + 0.2
		dirs[i + 1] = V(math.cos(a), 0, math.sin(a)) * 45
	end
	local S = 2.5
	local T = os.clock()
	local pts = {
		{ -4430, 8 },
		{ -4514, 121 },
		{ -4603, 242 },
		{ -4717, 328 },
		{ -4857, 512 },
		{ -4430, 8 },
		{ -4525, -71 },
		{ -4797, -120 },
		{ -5124, -327 },
		{ -5373, -380 },
		{ -5821, -558 },
		{ -5940, -600 },
		{ -6090, -320 },
		{ -6141, -184 },
		{ -6333, -85 },
		{ -6598, 59 },
		{ -4216, 2 },
		{ -4685, 193 },
		{ -4941, 197 },
		{ -5505, 194 },
		{ -5652, 239 },
		{ -6112, 355 },
		{ -4430, 8 },
		{ -4611, 152 },
		{ -6208, 368 },
		{ -6602, 203 },
		{ -5894, 690 },
		{ -5824, 992 },
		{ -4822, 872 },
		{ -5258, 925 },
		{ -5633, 994 },
		{ 1573, -3049 },
		{ 1736, -3180 },
		{ 2048, -3134 },
		{ 2348, -3212 },
		{ 2473, -3279 },
		{ 2010, 3690 },
		{ 2400, 3691 },
		{ 2120, 5146 },
		{ 2139, 5227 },
		{ 2008, -3689 },
		{ 1784, -3555 },
		{ 2430, -4727 },
		{ 2234, 5253 },
	}
	local ex = { E = {}, F = {}, M = {} }
	for _, p in pts do
		local h = workspace:Raycast(V(p[1], 600, p[2]), V(0, -900, 0), P)
		if h then
			table.insert(p[1] < 0 and ex.E or p[2] < 0 and ex.F or ex.M, h.Position)
		end
	end
	table.insert(ex.F, V(2434, 259, -4728))
	local function run(tag, starts)
		local t0 = os.clock()
		local seen, q = {}, {}
		local function key(i, j, y)
			return i * 4e7 + j * 4e3 + math.floor(y / 3 + 0.5) + 500
		end
		for _, p in starts do
			local h = workspace:Raycast(p + V(0, 3, 0), V(0, -20, 0), P)
			if h then
				table.insert(q, { math.round(p.X / S), h.Position.Y, math.round(p.Z / S) })
			end
		end
		local head = 1
		local enc = {}
		while head <= #q and #q < 1500000 do
			local c = q[head]
			q[head] = false
			head += 1
			local at = V(c[1] * S, c[2], c[3] * S)
			local r = workspace:Raycast(at + V(0, 1, 0), V(0, 40, 0), P)
			if r and r.Distance > 4 then
				local n = 0
				for i, d in dirs do
					if workspace:Raycast(at + V(0, 3, 0), d, P) then
						n += 1
					end
					if i - n > 1 then
						break
					end
				end
				if n >= 7 then
					table.insert(enc, { c[1], c[2], c[3], r.Distance + 1 })
				end
			end
			for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
				local v = V(d[1] * S, 0, d[2] * S)
				if
					not workspace:Raycast(at + V(0, 3.2, 0), v * 1.3, P)
					and not workspace:Raycast(at + V(0, 4.6, 0), v * 1.3, P)
				then
					local h = workspace:Raycast(at + v + V(0, 3.2, 0), V(0, -9, 0), P)
					if h and h.Normal.Y > 0.6 and h.Position.Y > 3 then
						local i, j = c[1] + d[1], c[3] + d[2]
						local k = key(i, j, h.Position.Y)
						if not seen[k] and not seen[k + 1] and not seen[k - 1] then
							seen[k] = true
							table.insert(q, { i, h.Position.Y, j })
						end
					end
				end
			end
			if os.clock() - T > 0.03 then
				task.wait()
				T = os.clock()
			end
		end
		table.insert(out, ("%s starts %d cells %d enclosed %d %.0fs"):format(tag, #starts, #q, #enc, os.clock() - t0))
		return enc
	end
	_G.enc = _G.enc or {}
	for t, s in ex do
		_G.enc[t] = run(t, s)
	end
	return table.concat(out, "\n")
end

-- 3. joins the places to rooms and measures the light in each
do
	local P = RaycastParams.new()
	P.RespectCanCollide = true
	P.IgnoreWater = true
	local V = Vector3.new
	local S = 2.5
	local T = os.clock()
	local function rest()
		if os.clock() - T > 0.03 then
			task.wait()
			T = os.clock()
		end
	end
	-- lights
	local HOLD = { Glow = true, Paper = true, Lamp = true }
	local NG = {
		ForgeVibe = 1,
		ForgeDock = 1,
		ElderVibe = 1,
		MoonVibe = 1,
		MoonHarbour = 1,
		ElderHarbour = 1,
		ElderwoodDock = 1,
		ElderwoodDockRoute = 1,
		AsterUnity = 1,
		Ferry = 1,
	}
	local L = {}
	local nn = 0
	local function bk(p)
		return math.floor(p.X / 40) .. "," .. math.floor(p.Z / 40)
	end
	for _, c in workspace:GetChildren() do
		for _, d in c:GetDescendants() do
			nn += 1
			if nn % 4000 == 0 then
				rest()
			end
			if d:IsA("Light") then
				local h = d.Parent
				local p = h:IsA("Attachment") and h.WorldPosition or h:IsA("BasePart") and h.Position
				if p then
					local ins = d:GetAttribute("Inside")
					local fill = d:GetAttribute("Fill")
					local part = h:IsA("Attachment") and h.Parent or h
					local kind = fill and "fill"
						or ins and "room"
						or (NG[c.Name] and part and HOLD[part.Name]) and "night"
						or "out"
					local b, r = d.Brightness, d.Range
					if kind == "room" then
						b *= 1.7
						r = math.max(r, 17)
					elseif kind ~= "fill" and r <= 30 then
						r *= 0.75
					end
					local k = bk(p)
					L[k] = L[k] or {}
					table.insert(L[k], { p = p, b = b, r = r, k = kind, o = d })
				end
			end
		end
	end
	local up = {}
	for i = 0, 23 do
		local z = (i + 0.5) / 24
		local a = i * 2.399
		local q = math.sqrt(1 - z * z)
		up[i + 1] = V(q * math.cos(a), z, q * math.sin(a)) * 120
	end
	local cl = {}
	_G.cl = cl
	local out = {}
	for _, t in { "A", "E", "F", "M" } do
		local cells = _G.enc[t]
		local grid = {}
		for i, c in cells do
			local k = c[1] .. "," .. c[3]
			grid[k] = grid[k] or {}
			table.insert(grid[k], i)
		end
		local seen = {}
		for i in cells do
			if not seen[i] then
				local st, mem = { i }, {}
				seen[i] = true
				while #st > 0 do
					local a = table.remove(st)
					table.insert(mem, a)
					local ca = cells[a]
					for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
						for _, j in grid[(ca[1] + d[1]) .. "," .. (ca[3] + d[2])] or {} do
							if not seen[j] and math.abs(cells[j][2] - ca[2]) < 1.2 then
								seen[j] = true
								table.insert(st, j)
							end
						end
					end
				end
				if #mem >= 8 then
					local r = { t = t, n = #mem, cells = {} }
					local sx, sy, sz, ch = 0, 0, 0, 0
					for _, a in mem do
						local c = cells[a]
						table.insert(r.cells, V(c[1] * S, c[2], c[3] * S))
						sx += c[1] * S
						sy += c[2]
						sz += c[3] * S
						ch += c[4]
					end
					r.at = V(sx, sy, sz) / #mem
					r.ch = ch / #mem
					local names = {}
					local used = {}
					local E, dark, sky, N = 0, 0, 0, 0
					for a = 1, #mem, math.max(1, #mem // 24) do
						local p = r.cells[a]
						N += 1
						rest()
						local h = workspace:Raycast(p + V(0, 1, 0), V(0, -3, 0), P)
						if h then
							local m = h.Instance
							while
								m.Parent
								and m.Parent ~= workspace
								and m:GetAttribute("Door") == nil
								and m.Parent.Parent ~= workspace
							do
								m = m.Parent
							end
							local nm = (m.Parent and m.Parent.Name or "") .. "/" .. m.Name
							names[nm] = (names[nm] or 0) + 1
							if not r.model or m:GetAttribute("Door") then
								r.model = m
							end
						end
						local q = p + V(0, 4, 0)
						local e = 0
						for gx = -1, 1 do
							for gz = -1, 1 do
								for _, l in L[bk(q + V(gx * 40, 0, gz * 40))] or {} do
									local d = (l.p - q).Magnitude
									if d < l.r then
										local ok
										if l.k == "fill" or l.k == "room" then
											ok = r.model and l.o:IsDescendantOf(r.model)
										elseif l.k == "out" then
											local w = workspace:Raycast(q, (l.p - q), P)
											ok = not w or (w.Position - l.p).Magnitude < 2.5
										end
										if ok then
											e += l.b * (1 - d / l.r) ^ 2
											used[l] = true
										end
									end
								end
							end
						end
						E += e
						if e < 0.12 then
							dark += 1
						end
						local s = 0
						for _, d in up do
							if not workspace:Raycast(q, d, P) then
								s += 1
							end
						end
						sky += s / 24
					end
					r.E = E / N
					r.dark = dark / N
					r.sky = sky / N
					local best, bn = "?", 0
					for k, v in names do
						if v > bn then
							best, bn = k, v
						end
					end
					r.name = best
					r.used = used
					local ln = 0
					for _ in used do
						ln += 1
					end
					r.ln = ln
					table.insert(cl, r)
				end
			end
		end
	end
	local sum = {}
	for i, r in cl do
		local k = r.t .. " " .. r.name
		sum[k] = sum[k] or {}
		table.insert(
			sum[k],
			("%d:%dc h%d L%d E%.2f d%.0f s%.0f"):format(i, r.n, r.ch, r.ln, r.E, r.dark * 100, r.sky * 100)
		)
	end
	local ks = {}
	for k in sum do
		table.insert(ks, k)
	end
	table.sort(ks)
	table.insert(out, #cl .. " rooms")
	for _, k in ks do
		local v = sum[k]
		table.insert(out, k .. " x" .. #v .. " | " .. table.concat(v, " | ", 1, math.min(#v, 6)))
	end
	return table.concat(out, "\n")
end

-- 4. joins what steps cut apart, and lays a turned box round each room
do
	local V = Vector3.new
	local T = os.clock()
	local function rest()
		if os.clock() - T > 0.03 then
			task.wait()
			T = os.clock()
		end
	end
	local cl = _G.cl
	local function pre(r)
		if r.t ~= "A" then
			return r.model and r.model:GetDebugId() or r.name
		end
		return (r.name:gsub("_Stone_.*", ""):gsub("_Body_.*", ""):gsub("_Counter.*", ""))
	end
	local pick = {}
	local skip = {
		["ElderVibe/CanopyBridges"] = 1,
		["ElderVibe/Tree"] = 1,
		["AsterFoundation/AsterFloor_02N"] = 1,
		["AsterIsle/IslandTest_Sec12"] = 1,
		["AsterIsle/IslandTest_Sec13"] = 1,
		["ElderHarbour/Buildings"] = 1,
		["ElderVibe/Landmarks"] = 1,
	}
	for i, r in cl do
		r.i = i
		if not skip[r.name] and not (r.name == "Workspace/Terrain" and r.n < 150) and r.sky < 0.12 then
			table.insert(pick, r)
		end
	end
	-- merge
	local rooms = {}
	local by = {}
	for _, r in pick do
		local k = pre(r)
		r.key = k
		by[k] = by[k] or {}
		table.insert(by[k], r)
	end
	for k, l in by do
		local done = {}
		for i, a in l do
			if not done[i] then
				done[i] = true
				local g = { a }
				local grew = true
				while grew do
					grew = false
					for j, b in l do
						if not done[j] then
							for _, c in g do
								if math.abs(c.at.Y - b.at.Y) < 4.5 then
									local near = false
									for ci = 1, #c.cells, 2 do
										for cj = 1, #b.cells, 2 do
											local d = c.cells[ci] - b.cells[cj]
											if math.abs(d.X) <= 5.1 and math.abs(d.Z) <= 5.1 then
												near = true
												break
											end
										end
										if near then
											break
										end
									end
									if near then
										done[j] = true
										table.insert(g, b)
										grew = true
										break
									end
								end
							end
						end
					end
					rest()
				end
				local m =
					{ t = a.t, name = a.name, model = a.model, cells = {}, n = 0, E = 0, dark = 0, sky = 0, ch = 0, used = {} }
				for _, c in g do
					for _, p in c.cells do
						table.insert(m.cells, p)
					end
					m.n += c.n
					m.E += c.E * c.n
					m.dark += c.dark * c.n
					m.sky += c.sky * c.n
					m.ch = math.max(m.ch, c.ch)
					for l in c.used do
						m.used[l] = true
					end
				end
				m.E /= m.n
				m.dark /= m.n
				m.sky /= m.n
				if m.n >= 10 then
					table.insert(rooms, m)
				end
			end
		end
	end
	-- rects
	for _, m in rooms do
		rest()
		local best = 1e9
		for d = 0, 87, 3 do
			local a = math.rad(d)
			local c, s = math.cos(a), math.sin(a)
			local x0, x1, z0, z1 = 1e9, -1e9, 1e9, -1e9
			for _, p in m.cells do
				local u, w = p.X * c + p.Z * s, -p.X * s + p.Z * c
				x0 = math.min(x0, u)
				x1 = math.max(x1, u)
				z0 = math.min(z0, w)
				z1 = math.max(z1, w)
			end
			local ar = (x1 - x0 + 2) * (z1 - z0 + 2)
			if ar < best - 1 then
				best = ar
				local u, w = (x0 + x1) / 2, (z0 + z1) / 2
				m.deg = d
				m.w = x1 - x0 + 3
				m.d = z1 - z0 + 3
				m.cx = u * c - w * s
				m.cz = u * s + w * c
			end
		end
		local y0, y1 = 1e9, -1e9
		for _, p in m.cells do
			y0 = math.min(y0, p.Y)
			y1 = math.max(y1, p.Y)
		end
		m.y0 = y0
		m.y1 = y1
		-- box: x axis = (c,s)
		local a = math.rad(m.deg)
		m.ux = V(math.cos(a), 0, math.sin(a))
		m.uz = V(-math.sin(a), 0, math.cos(a))
	end
	_G.rooms = rooms
	-- histogram
	local out = { #rooms .. " rooms" }
	local h = {}
	for _, m in rooms do
		local ln = 0
		for _ in m.used do
			ln += 1
		end
		m.ln = ln
		local k = m.t .. " L" .. math.min(ln, 3) .. " dark" .. math.floor(m.dark * 4) * 25
		h[k] = (h[k] or 0) + 1
	end
	for k, v in h do
		table.insert(out, k .. ": " .. v)
	end
	table.sort(out)
	for _, m in rooms do
		if
			m.t ~= "A" and (m.name:find("Land") or m.name:find("City") or m.name:find("Terr") and m.name:find("Work"))
		then
			table.insert(
				out,
				("%s @%d,%d,%d n%d ch%d %dx%d L%d"):format(m.name, m.cx, m.y0, m.cz, m.n, m.ch, m.w, m.d, m.ln)
			)
		end
	end
	return table.concat(out, "\n")
end

-- 5. finds what glows in the rooms with too little light: lanterns, hearths, panes. Loads the meshes, 5 minutes
do
	local V = Vector3.new
	local T = os.clock()
	local function rest()
		if os.clock() - T > 0.03 then
			task.wait()
			T = os.clock()
		end
	end
	local AS = game:GetService("AssetService")
	local need = {}
	for _, m in _G.rooms do
		m.fix = {}
		if m.dark >= 0.6 then
			table.insert(need, m)
		end
	end
	local G = {}
	local function bk(x, z)
		return math.floor(x / 60) .. "," .. math.floor(z / 60)
	end
	for _, m in need do
		local r = math.max(m.w, m.d) / 2 + 3
		local s = {}
		for x = m.cx - r, m.cx + r + 60, 30 do
			for z = m.cz - r, m.cz + r + 60, 30 do
				s[bk(math.min(x, m.cx + r), math.min(z, m.cz + r))] = true
			end
		end
		for k in s do
			G[k] = G[k] or {}
			table.insert(G[k], m)
		end
	end
	local function put(p, size, name, src)
		for _, m in G[bk(p.X, p.Z)] or {} do
			local d = V(p.X - m.cx, 0, p.Z - m.cz)
			local u, w = d:Dot(m.ux), d:Dot(m.uz)
			local bu, bw = m.w / 2 - math.abs(u), m.d / 2 - math.abs(w)
			if bu > -2.5 and bw > -2.5 and p.Y > m.y0 - 0.5 and p.Y < m.y1 + m.ch + 1 then
				table.insert(m.fix, { p = p, s = size, n = name, b = math.min(bu, bw), src = src })
			end
		end
	end
	local words = {
		"glow",
		"lantern",
		"lamp",
		"ember",
		"fire",
		"hearth",
		"candle",
		"flame",
		"forge_smithyin_glow",
		"brazier",
		"crystal",
		"window",
		"pane",
	}
	local nn, meshes = 0, 0
	local names = {}
	local fails = 0
	local cache = {}
	local Vibe = { ForgeVibe = 1, ElderVibe = 1, MoonVibe = 1, ForgeCity = 1 }
	for _, c in workspace:GetChildren() do
		if c.Name:sub(1, 5) == "Aster" or Vibe[c.Name] then
			for _, d in c:GetDescendants() do
				nn += 1
				if nn % 3000 == 0 then
					rest()
				end
				if d:IsA("BasePart") and d.Transparency < 1 then
					local l = d.Name:lower()
					local hit = d.Material == Enum.Material.Neon
					if not hit then
						for _, w in words do
							if l:find(w, 1, true) then
								hit = true
								break
							end
						end
					end
					if hit then
						local near = false
						local r = d.Size.Magnitude / 2
						for x = -1, 1 do
							for z = -1, 1 do
								for _, m in
									G[bk(d.Position.X + x * math.min(r, 40), d.Position.Z + z * math.min(r, 40))] or {}
								do
									if (V(m.cx, m.y0, m.cz) - d.Position).Magnitude < r + math.max(m.w, m.d) + 12 then
										near = true
									end
								end
							end
						end
						if near then
							local big = math.max(d.Size.X, d.Size.Y, d.Size.Z) > 7
							if big and d:IsA("MeshPart") then
								local isl = cache[d.MeshId]
								if isl == nil then
									meshes += 1
									local ok, m = pcall(function()
										return AS:CreateEditableMeshAsync(Content.fromUri(d.MeshId))
									end)
									if ok and m then
										isl = {}
										local par = {}
										local function f(x)
											while par[x] ~= x do
												par[x] = par[par[x]]
												x = par[x]
											end
											return x
										end
										local at = {}
										local id = {}
										local pk = {}
										for _, v in m:GetVertices() do
											local p = m:GetPosition(v)
											local k = math.round(p.X * 50)
												.. ","
												.. math.round(p.Y * 50)
												.. ","
												.. math.round(p.Z * 50)
											if not pk[k] then
												pk[k] = v
												par[v] = v
												at[v] = p
											end
											id[v] = pk[k]
										end
										for _, fa in m:GetFaces() do
											local vs = m:GetFaceVertices(fa)
											local a = f(id[vs[1]])
											for q = 2, #vs do
												par[f(id[vs[q]])] = a
											end
										end
										local bb = {}
										for v, p in at do
											local r = f(v)
											local b = bb[r]
											if not b then
												bb[r] = { p, p }
											else
												b[1] = b[1]:Min(p)
												b[2] = b[2]:Max(p)
											end
										end
										for _, b in bb do
											table.insert(isl, { (b[1] + b[2]) / 2, b[2] - b[1] })
										end
										m:Destroy()
									else
										fails += 1
										isl = false
									end
									cache[d.MeshId] = isl
									rest()
								end
								if isl then
									local k = d.Size / d.MeshSize
									for _, b in isl do
										put(d.CFrame * (b[1] * k), b[2] * k, d.Name, d)
									end
								end
							else
								put(d.Position, d.Size, d.Name, d)
							end
						end
					end
				end
			end
		end
	end
	local out = { ("need %d meshes %d fails %d"):format(#need, meshes, fails) }
	local h = {}
	for _, m in need do
		local i, b = 0, 0
		for _, f in m.fix do
			if f.b > 1.2 then
				i += 1
			else
				b += 1
			end
		end
		m.fi = i
		m.fb = b
		local k = m.t .. " " .. (i > 0 and "inside" or b > 0 and "windows only" or "none")
		h[k] = (h[k] or 0) + 1
	end
	for k, v in h do
		table.insert(out, k .. " " .. v)
	end
	_G.need = need
	return table.concat(out, "\n")
end

-- 6. chooses the lamps. Its lines after @@ go into tools/roomlamps.py
do
	local V = Vector3.new
	local T = os.clock()
	local P = RaycastParams.new()
	P.RespectCanCollide = true
	P.IgnoreWater = true
	local function rest()
		if os.clock() - T > 0.03 then
			task.wait()
			T = os.clock()
		end
	end
	local bad = { "doorrune", "uwindow", "towerrune", "_fallback" }
	local dirs = {}
	for i = 0, 7 do
		local a = i * math.pi / 4 + 0.2
		dirs[i + 1] = V(math.cos(a), 0, math.sin(a)) * 70
	end
	local function indoors(p)
		if not workspace:Raycast(p, V(0, 45, 0), P) then
			return false
		end
		local n = 0
		for _, d in dirs do
			if workspace:Raycast(p, d, P) then
				n += 1
			end
		end
		return n >= 7
	end
	local function E1(p, l)
		local d = (p - l.p).Magnitude
		return d < l.r and l.b * (1 - d / l.r) ^ 2 or 0
	end
	local out = {}
	local hist = {}
	local lines = {}
	local cnt = {}
	for ri, m in _G.need do
		rest()
		if m.name:find("Yard_Stone") or (m.t == "A" and m.n < 12) then
			continue
		end
		local pts = {}
		for a = 1, #m.cells, math.max(1, #m.cells // 40) do
			table.insert(pts, m.cells[a] + V(0, 4, 0))
		end
		local C = V(m.cx, m.y0, m.cz)
		local function sees(p)
			for _, q in pts do
				local d = (q - p).Magnitude
				if d < 26 then
					local h = workspace:Raycast(q, p - q, P)
					if not h or (h.Position - p).Magnitude < 0.9 then
						return true
					end
				end
			end
			return false
		end
		local function off(p)
			local d = p - C
			return math.max(math.abs(d:Dot(m.ux)) - m.w / 2, math.abs(d:Dot(m.uz)) - m.d / 2)
		end
		local lamps = {}
		for _, f in m.fix do
			local l = f.n:lower()
			local no = l == "rune"
			for _, w in bad do
				if l:find(w, 1, true) then
					no = true
				end
			end
			local s = { f.s.X, f.s.Y, f.s.Z }
			table.sort(s)
			if not no and s[2] > 0.18 and f.p.Y - m.y0 > 0.4 then
				local k = (s[3] > 2.2 and s[1] < 0.45 and f.s.Y > 2) and "window"
					or (s[3] >= 1.4 and f.p.Y - m.y0 < 5 or l:find("hearth") or l:find("ember")) and "hearth"
					or s[3] <= 2.4 and "lamp"
					or l:find("flame") and "lamp"
					or nil
				if k then
					local hit = false
					if k == "lamp" then
						for _, q in lamps do
							if
								q.k == "lamp"
								and math.abs(q.p.Y - f.p.Y) < 1.3
								and ((q.p - f.p) * V(1, 0, 1)).Magnitude < 3.6
							then
								q.sum += f.p
								q.n += 1
								q.p = q.sum / q.n
								hit = true
								break
							end
						end
					end
					if not hit then
						table.insert(lamps, { k = k, p = f.p, sum = f.p, n = 1 })
					end
				end
			end
		end
		local cand = {}
		for _, q in lamps do
			rest()
			local inward = (V(m.cx, 0, m.cz) - q.p) * V(1, 0, 1)
			local dn = inward.Magnitude > 0.1 and inward.Unit or V()
			local b = -off(q.p)
			local p
			if q.k == "window" then
				p = q.p + dn * 2.6
			elseif q.k == "hearth" then
				p = q.p + dn * 2.4 + V(0, 1.6, 0)
			else
				p = q.p + (b < 4 and dn * 1.8 or V()) + V(0, -1.5, 0)
			end
			if
				off(p) < 2
				and (q.k == "window" or indoors(q.p + V(0, -0.6, 0) + dn * 0.3))
				and indoors(p)
				and sees(p)
			then
				q.at = p
				table.insert(cand, q)
			end
		end
		local ex = {}
		for l in m.used do
			table.insert(ex, { p = l.p, b = l.b, r = l.r, o = l.o, k = l.k })
		end
		local function dark(ls)
			local n, s = 0, 0
			for _, p in pts do
				local e = 0
				for _, l in ls do
					e += E1(p, l)
				end
				s += e
				if e < 0.12 then
					n += 1
				end
			end
			return n / #pts, s / #pts
		end
		local ls = {}
		for _, l in ex do
			table.insert(ls, l)
		end
		local add, wide = {}, {}
		if #ex >= 3 then
			for _, l in ls do
				local dy = l.p.Y - m.y0
				if off(l.p) < 2 and dy > -1 and dy < m.y1 - m.y0 + m.ch + 2 then
					l.r = math.min(l.r * 1.5, 34)
					l.b = math.max(l.b, 0.8)
					table.insert(wide, l)
				end
			end
		else
			local span = math.max(m.w, m.d)
			local function hang()
				local best, bc = 0, nil
				for a = 1, #m.cells, math.max(1, #m.cells // 30) do
					rest()
					local c = m.cells[a]
					local h = workspace:Raycast(c + V(0, 1, 0), V(0, 40, 0), P)
					if h and h.Distance > 7 then
						local up = math.min(h.Distance + 1, 16)
						local y = math.min(up - 1.6, 9.5)
						if y > 6.6 then
							local p = c + V(0, y - 1.4, 0)
							local near = false
							for _, l in ls do
								if (l.p - p).Magnitude < 9 then
									near = true
								end
							end
							local clear = true
							for i = 0, 5 do
								local g = i * math.pi / 3
								if workspace:Raycast(p, V(math.cos(g), 0, math.sin(g)) * 2.5, P) then
									clear = false
								end
							end
							if clear and not near then
								local r = math.clamp(span * 0.8, 16, 28)
								local s = 0
								for _, q in pts do
									local e = 0
									for _, l in ls do
										e += E1(q, l)
									end
									s += math.min(0.35, e + E1(q, { p = p, b = 0.9, r = r })) - math.min(0.35, e)
								end
								if s > best then
									best = s
									bc = { p = p, b = 0.9, r = r, k = "hung", top = c.Y + h.Distance + 1 - (c.Y + y) }
								end
							end
						end
					end
				end
				return bc
			end
			while #ls < 3 do
				local bs, bc = 0, nil
				local d0 = dark(ls)
				if d0 <= 0.12 and #ls > 0 then
					break
				end
				local main = #add == 0
				for _, c in cand do
					if not c.took then
						local near = false
						for _, l in ls do
							if (l.p - c.at).Magnitude < math.min(9, span * 0.3) then
								near = true
							end
						end
						if not near then
							local r = main and math.clamp(span * 0.8, 16, 32)
								or math.clamp(span * 0.6, 14, span > 55 and 30 or 22)
							local b = ({ lamp = 0.9, hearth = 1.0, window = 0.7 })[c.k]
							local s = 0
							for _, p in pts do
								local e = 0
								for _, l in ls do
									e += E1(p, l)
								end
								s += math.min(0.35, e + E1(p, { p = c.at, b = b, r = r })) - math.min(0.35, e)
							end
							s /= #pts
							if c.k == "window" then
								s *= 0.6
							end
							if c.k == "hearth" then
								s *= 1.3
							end
							if c.k == "lamp" and c.p.Y - m.y0 > 18 then
								s *= 0.7
							end
							if s > bs then
								bs, bc = s, { p = c.at, b = b, r = r, k = c.k, c = c }
							end
						end
					end
				end
				if not bc or bs < 0.01 then
					if d0 > 0.3 then
						bc = hang()
					else
						bc = nil
					end
				end
				if not bc then
					break
				end
				if bc.c then
					bc.c.took = true
				end
				table.insert(ls, bc)
				table.insert(add, bc)
			end
		end
		local d1, e1 = dark(ls)
		local id = m.name:gsub("^Houses/", "")
		if m.t == "A" then
			id = m.name:gsub("^Aster%w+/", ""):gsub("_Stone_%w+", ""):gsub("_Body_%w+", "")
		end
		local a = {}
		for _, l in add do
			cnt[l.k] = (cnt[l.k] or 0) + 1
			table.insert(a, ("[%.1f,%.1f,%.1f,%d,%.1f,%.1f]"):format(l.p.X, l.p.Y, l.p.Z, l.r, l.b, l.top or 0))
		end
		local w = {}
		for _, l in wide do
			table.insert(w, ("[%.1f,%.1f,%.1f]"):format(l.p.X, l.p.Y, l.p.Z))
		end
		cnt.wide = (cnt.wide or 0) + (#w > 0 and 1 or 0)
		if #a + #w > 0 then
			table.insert(
				lines,
				('{"n":"%s","t":"%s","at":[%.1f,%.1f,%.1f],"deg":%d,"size":[%.1f,%.1f,%.1f],"had":%d,"dark":[%d,%d],"e":[%.2f,%.2f],"add":[%s],"wide":[%s]}'):format(
					id,
					m.t,
					m.cx,
					m.y0,
					m.cz,
					m.deg,
					m.w,
					m.y1 - m.y0 + m.ch,
					m.d,
					#ex,
					m.dark * 100,
					d1 * 100,
					m.E,
					e1,
					table.concat(a, ","),
					table.concat(w, ",")
				)
			)
		end
		local h = m.t .. " after " .. math.floor(d1 * 4) * 25
		hist[h] = (hist[h] or 0) + 1
		if d1 > 0.4 then
			table.insert(
				out,
				("%s @%d,%d,%d n%d ch%.0f L%d +%d ~%d %d E%.2f"):format(
					id,
					m.cx,
					m.y0,
					m.cz,
					m.n,
					m.ch,
					#ex,
					#add,
					#wide,
					d1 * 100,
					e1
				)
			)
		end
	end
	local a = {}
	for k, v in cnt do
		table.insert(a, k .. " " .. v)
	end
	for k, v in hist do
		table.insert(a, k .. ": " .. v)
	end
	return table.concat(a, "\n") .. "\n" .. table.concat(out, "\n") .. "\n@@\n" .. table.concat(lines, "\n")
end
