-- Re-run in Studio Edit mode after re-placing AsterHarbourSet or AsterLighthouse: mesh stairs collide as solid blobs, so they get exact invisible parts
local function folder(model)
	local old = model:FindFirstChild("Colliders")
	if old then old:Destroy() end
	local f = Instance.new("Folder")
	f.Name = "Colliders"
	f.Parent = model
	return function(name, size, cf)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.Transparency, p.CastShadow = name, true, 1, false
		p.Size, p.CFrame, p.Parent = size, cf, f
	end
end

local harbour = workspace.AsterHarbourSet
for _, n in { "Harbourmaster_Body_Interior", "Warehouse_Body_Interior" } do
	harbour[n].CanCollide, harbour[n].CanQuery = false, false
end
local add = folder(harbour)
local function box(cx, cy, fz, name, x0, x1, y0, y1, z0, z1)
	add(name, Vector3.new(x1 - x0, z1 - z0, y1 - y0), CFrame.new(-cx + (x0 + x1) / 2, fz + (z0 + z1) / 2, cy - (y0 + y1) / 2))
end
local function stair(cx, cy, fz, x, y, fl, top, width, steps, tread)
	for k = 0, steps - 1 do
		box(cx, cy, fz, "Step", x - width / 2, x + width / 2, y + k * tread, y + (k + 1) * tread, fl - 0.3, fl + (k + 1) * (top - fl) / steps)
	end
end
box(860, 100, 112.206, "Deck", -7.6, 11, -8.2, 8.2, 12.3, 12.8)
box(860, 100, 112.206, "Deck", -11, -7.6, -8.2, -6, 12.3, 12.8)
stair(860, 100, 112.206, -9.3, -6, 0.8, 12.8, 3.2, 14, 1.0)
box(912, 100, 110.338, "Deck", -26, 26, 9, 15, 11.3, 11.8)
stair(912, 100, 110.338, 21.7, -4, 0.8, 11.8, 3.2, 10, 1.3)
for k = 0, 7 do
	local x = -25.4 + k * 7.2
	box(912, 100, 110.338, "Post", x - 0.4, x + 0.4, 11.6, 12.4, 0.8, 11.4)
end

local lighthouse = workspace.AsterLighthouse
lighthouse.Lighthouse_Body_Interior.CanCollide, lighthouse.Lighthouse_Body_Interior.CanQuery = false, false
local add2 = folder(lighthouse)
local function radial(name, a, radius, height, size)
	local out = Vector3.new(-math.cos(a), 0, math.sin(a))
	add2(name, size, CFrame.fromMatrix(Vector3.new(-1640, height, 330) + out * radius, out, Vector3.yAxis))
end
for k = 0, 57 do
	local a = math.rad(-30 + k * 360 / 17)
	local r = 13 - 4.5 * math.min(1, (k * 51.4 / 58) / 52) - 1.8
	radial("Step", a, (1.6 + r) / 2, 80.6 + k * 51.4 / 58, Vector3.new(r - 1.6, 0.6, 2.6))
end
local hole = { [18] = true, [19] = true, [0] = true, [1] = true, [2] = true, [3] = true, [4] = true }
for i = 0, 19 do
	local a = math.rad((i + 0.5) * 18)
	if not hole[i] then radial("Floor", a, 8.25, 131.7, Vector3.new(8.5, 0.6, 3.9)) end
	radial("Rail", a, 12.05, 134, Vector3.new(0.5, 4, 3.9))
end
radial("Pole", 0, 0, 106, Vector3.new(2.6, 52, 2.6))
