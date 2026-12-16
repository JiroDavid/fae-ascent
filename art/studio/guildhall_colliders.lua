-- Re-run after swapping the Guild Hall model: the interior mesh collides as a solid blob, so plain parts stand in for it.
local m = workspace.AsterGuildHall
local old = m:FindFirstChild("Colliders")
if old then old:Destroy() end
local folder = Instance.new("Folder")
folder.Name = "Colliders"
folder.Parent = m
local body = m.GuildHall_Body_Interior
body.CanCollide = false
body.CanQuery = false

local function box(name, x, y, z, sx, sy, sz)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = Vector3.new(sx, sz, sy)
	p.Position = Vector3.new(-(40 + x), 148.836 + z, 58 + y)
	p.Anchored = true
	p.Transparency = 1
	p.CastShadow = false
	p.Parent = folder
end

local FL, rise, tread = 1.5, (10.5 - 1.5) / 8, 2.2
for k = 0, 7 do
	local top = FL + (k + 1) * rise
	box("Step", -22.475, -2.6 + (k + 0.5) * tread, (1.25 + top) / 2, 4.95, tread, top - 1.25)
end
box("StairRail", -19.85, 6.2, 8.5, 0.4, 17.6, 9)
box("Balcony", 0, 18.5, 10.15, 50, 7, 0.7)
box("Rail", 2.5, 15.25, 12.2, 45, 0.4, 3.4)
for _, x in { -18, -6, 6, 18 } do
	box("Post", x, 15.6, 5.65, 0.9, 0.9, 8.3)
end
box("Shelves", 0, 21, 5, 16.8, 1, 7)
for _, s in { -1, 1 } do
	box("DoorLeaf", s * 4.6, -15.5, 6.55, 0.4, 2.8, 10.1)
	box("DoorPost", s * 5.9, -10, 7.975, 2.4, 0.8, 13.05)
end
return #folder:GetChildren()
