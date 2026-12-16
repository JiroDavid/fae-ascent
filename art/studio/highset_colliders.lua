-- Re-run in Studio Edit mode after re-placing AsterHighSet: exact stair and upper floor hitboxes (mirrors highset.py)
local model = workspace.AsterHighSet
local old = model:FindFirstChild("Colliders")
if old then old:Destroy() end
local folder = Instance.new("Folder")
folder.Name = "Colliders"
folder.Parent = model
local function part(size, cf)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.Transparency, p.CastShadow = "Step", true, 1, false
	p.Size, p.CFrame, p.Parent = size, cf, folder
end

local function gbox(x0, x1, y0, y1, z0, z1)
	part(Vector3.new(y1 - y0, z1 - z0, x1 - x0), CFrame.new(692 + (y0 + y1) / 2, 224.178 + (z0 + z1) / 2, -25 + (x0 + x1) / 2))
end
local function flight(x, y, z0, z1, up, steps)
	for k = 0, steps - 1 do
		local c = y + up * (k + 0.5)
		gbox(x - 1.6, x + 1.6, c - 0.5, c + 0.5, z0 - 0.3, z0 + (k + 1) * (z1 - z0) / steps)
	end
end
local function slab(x0, y0, x1, y1, top, hx0, hy0, hx1, hy1)
	for _, r in { { x0, y0, hx0, y1 }, { hx1, y0, x1, y1 }, { hx0, y0, hx1, hy0 }, { hx0, hy1, hx1, y1 } } do
		if r[3] - r[1] > 0.05 and r[4] - r[2] > 0.05 then gbox(r[1], r[3], r[2], r[4], top - 0.6, top) end
	end
end
for _, s in { -1, 1 } do
	local tx = s * 25
	slab(tx - 8.4, -8.4, tx + 8.4, 8.4, 13.5, tx - 8.4, -5.5, tx - 5, 7.5)
	flight(tx - 6.6, -5.5, 0.5, 13.5, 1, 13)
	slab(tx - 8.4, -8.4, tx + 8.4, 8.4, 26.5, tx + 5, -7.5, tx + 8.4, 5.5)
	flight(tx + 6.6, 5.5, 13.5, 26.5, -1, 13)
	slab(tx - 8.4, -8.4, tx + 8.4, 8.4, 38, tx - 8.4, -5.5, tx - 5, 6.5)
	flight(tx - 6.6, -5.5, 26.5, 38, 1, 12)
end

local function radial(radius, a, z, size)
	local t = 2.954 + a
	local out = Vector3.new(-math.cos(t), 0, math.sin(t))
	part(size, CFrame.fromMatrix(Vector3.new(953.948, 233.749 + z, 133.29) + out * radius, out, Vector3.yAxis))
end
for k = 0, 57 do
	radial(6, -math.pi / 6 + k * 2 * math.pi / 17, 0.7 + k * 51 / 58, Vector3.new(8.8, 0.6, 2.6))
end
radial(0, 0, 26, Vector3.new(2.8, 52, 2.8))
for i = 0, 19 do
	if not (i >= 18 or i <= 4) then radial(6.25, (i + 0.5) * math.pi / 10, 51.7, Vector3.new(8.5, 0.6, 3.4)) end
end
for _, p in model:GetChildren() do
	if p.Name:find("^Gatehouse_Body_Interior") then p.CanCollide, p.CanQuery = false, false end
end
return #folder:GetChildren()
