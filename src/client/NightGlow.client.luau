--!strict
-- homeland lamps and windows are lit from dusk to dawn only. By day a window is dark glass and a paper lantern is
-- plain paper, and the street lamps' PointLights are off (they cannot be seen in sunlight anyway, and it saves the
-- renderer thousands of lights). Each lamp has its own switch-on point, so a town lights up one window at a time.
-- Room lights (Inside) and glowing flora, runes, crystals, lava and weapons are left alone.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

-- at Low the Graphics setting keeps street lamp PointLights beyond a reach dark (the glowing parts still glow)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local ROOTS = {
	"ForgeVibe",
	"ForgeDock",
	"ElderVibe",
	"MoonVibe",
	"MoonHarbour",
	"ElderHarbour",
	"ElderwoodDock",
	"ElderwoodDockRoute",
	"AsterUnity",
	"Ferry",
}
local GLOWS = { Glow = true, Paper = true }
local HOLDERS = { Glow = true, Paper = true, Lamp = true }
local DAY_GLASS = Color3.fromRGB(52, 56, 62)
local DAY_PAPER = Color3.fromRGB(236, 226, 206)
local AMBER = Color3.fromRGB(255, 172, 92)
local FLIPS_PER_TICK = 500

-- Aster's lit parts are baked into one textured *_Glow mesh per building (windows, lamp heads, lanterns). A texture
-- stops Neon from glowing, so at night the texture comes off and the mesh glows in one colour, back on by day.
-- At 0.32 the panes clipped to a flat yellow sheet (Garden Lane, Well Court) and the Magic Academy slits to flat
-- teal, so both burn lower and each building gets its own interior level (0.40 to 0.52), letting the mullions and
-- the house-to-house difference read. Darker than about 0.5 the neon stops glowing and looks painted.
local ASTER_AMBER = Color3.fromRGB(255, 172, 92)
local ASTER_AMBER_DIM = 0.4
local ASTER_AMBER_SPREAD = 0.12
local ASTER_TEAL = Color3.fromRGB(77, 175, 181):Lerp(Color3.new(), 0.45)
local ASTER_MAGIC = { "Magic", "Mage", "Rune", "StarTower", "CrystalCutter" }
-- the Main Street bunting, garland, arch and bandstand lanterns bloomed into flat orange discs that hid their caps
local PAPER_SHADE: { [string]: number } = { AsterUnity = 0.55 }

-- always-lit neon that clipped to a flat yellow or white blob after dark: dwarf windows, the tall door rune strips
-- and Moonmere crystals keep their glow but burn lower at night, so the surface still reads and the glow stays
-- inside the piece
local DIMS: { [string]: { [string]: number } } = {
	ForgeVibe = { Window = 0.25, TowerWindows = 0.25, Lantern = 0.3, LampGlow = 0.3, DoorRune = 0.35 },
	MoonVibe = { Crystal = 0.35 },
	Ferry = { Rune = 0.35 },
}
-- dimmed windows and wall lanterns go dark glass by day like every other homeland's windows; runes and crystals stay
-- lit. The Forge glass is deep orange, so it mixes further toward the grey glass than a pale pane would.
local DARK_BY_DAY = { Window = true, TowerWindows = true, Lantern = true, LampGlow = true }
local DARK_GLASS_MIX = 0.85

type Entry = {
	thr: number,
	on: boolean?,
	colour: Color3?,
	texture: string?,
	material: Enum.Material?,
	glow: Color3?,
	dim: number?,
	glass: boolean?,
	shade: number?,
	at: Vector3?,
}
-- street lamps were tuned under a brighter night exposure; at full strength they wash pale paving out to cream
local LAMP_SCALE = 0.82
local entries: { [Instance]: Entry } = {}

local function switchPoint(p: Vector3): number
	local x = math.sin(p.X * 12.9898 + p.Z * 78.233 + p.Y * 3.17) * 43758.5453
	return 0.22 + 0.36 * (x - math.floor(x))
end

local function excluded(d: Instance): boolean
	local node = d.Parent
	while node and node ~= workspace do
		if node:GetAttribute("WeaponKit") or string.sub(node.Name, 1, 5) == "Flora" then
			return true
		end
		node = node.Parent
	end
	return CollectionService:HasTag(d, "NightLight")
end

local function track(d: Instance, dims: { [string]: number }?, paperShade: number?)
	if entries[d] then
		return
	end
	if d:IsA("BasePart") then
		local dim = dims and dims[d.Name]
		if dim and d.Material == Enum.Material.Neon then
			entries[d] = { thr = switchPoint(d.Position), colour = d.Color, dim = dim, glass = DARK_BY_DAY[d.Name] }
		elseif GLOWS[d.Name] and d.Material == Enum.Material.Neon and not excluded(d) then
			entries[d] = {
				thr = switchPoint(d.Position),
				colour = d.Color,
				shade = if d.Name == "Paper" then paperShade else nil,
			}
		end
	elseif d:IsA("PointLight") and not d:GetAttribute("Inside") then
		local holder = d.Parent
		local part = if holder and holder:IsA("Attachment") then holder.Parent else holder
		if part and part:IsA("BasePart") and HOLDERS[part.Name] and not excluded(part) then
			local at = if holder and holder:IsA("Attachment") then holder.WorldPosition else part.Position
			if not d:GetAttribute("LampScaled") then
				d:SetAttribute("LampScaled", true)
				d.Brightness *= LAMP_SCALE
			end
			entries[d] = { thr = switchPoint(at), at = at }
		end
	end
end

local function trackAster(d: Instance)
	if entries[d] or not d:IsA("MeshPart") or d.TextureID == "" or string.sub(d.Name, -5) ~= "_Glow" then
		return
	end
	local p = d.Position
	local x = math.sin(p.X * 4.1414 + p.Z * 17.31 + p.Y * 1.7) * 24634.6345
	local glow = ASTER_AMBER:Lerp(Color3.new(), ASTER_AMBER_DIM + ASTER_AMBER_SPREAD * (x - math.floor(x)))
	for _, word in ASTER_MAGIC do
		if string.find(d.Name, word) then
			glow = ASTER_TEAL
			break
		end
	end
	-- the plaza star is one big glowing face that clipped to white, so it burns lower than a window
	if string.find(d.Name, "StarFountain") then
		glow = ASTER_AMBER:Lerp(Color3.new(), 0.32):Lerp(Color3.new(), 0.4)
	end
	-- the castle gatehouse panes are big and face the road, so at a window's level they read as flat orange slabs
	if string.find(d.Name, "Gatehouse") then
		glow = ASTER_AMBER:Lerp(Color3.new(), 0.56)
	end
	entries[d] =
		{ thr = switchPoint(d.Position), texture = d.TextureID, material = d.Material, colour = d.Color, glow = glow }
end

local function set(d: Instance, entry: Entry, on: boolean)
	entry.on = on
	if entry.texture and d:IsA("MeshPart") then
		d.TextureID = if on then "" else entry.texture
		d.Material = if on then Enum.Material.Neon else entry.material :: Enum.Material
		d.Color = if on then entry.glow :: Color3 else entry.colour :: Color3
	elseif d:IsA("PointLight") then
		d.Enabled = on
	elseif d:IsA("BasePart") and entry.dim then
		local c = entry.colour :: Color3
		if on then
			d.Material = Enum.Material.Neon
			d.Color = c:Lerp(Color3.new(), entry.dim)
		elseif entry.glass then
			d.Material = Enum.Material.Glass
			d.Color = c:Lerp(DAY_GLASS, DARK_GLASS_MIX)
		else
			d.Color = c
		end
	elseif d:IsA("BasePart") and entry.colour then
		local c = entry.colour
		if on then
			d.Material = Enum.Material.Neon
			-- warm lamps lean amber so every homeland's windows read as the same candle and fire light
			-- neon clips toward yellow-white at full colour, so warm lamps are scaled down to keep their amber hue
			local warm = if c.R > c.B then c:Lerp(AMBER, 0.45) else c
			d.Color = warm:Lerp(Color3.new(), if d.Name == "Paper" then entry.shade or 0.3 else 0.2)
		elseif d.Name == "Paper" then
			d.Material = Enum.Material.SmoothPlastic
			d.Color = c:Lerp(DAY_PAPER, 0.5)
		else
			d.Material = Enum.Material.Glass
			d.Color = c:Lerp(DAY_GLASS, 0.62)
		end
	end
end

local function watch(root: Instance)
	local dims = DIMS[root.Name]
	local paperShade = PAPER_SHADE[root.Name]
	root.DescendantAdded:Connect(function(d)
		track(d, dims, paperShade)
	end)
	root.DescendantRemoving:Connect(function(d)
		entries[d] = nil
	end)
	local seen = 0
	for _, d in root:GetDescendants() do
		track(d, dims, paperShade)
		seen += 1
		if seen % 5000 == 0 then
			task.wait()
		end
	end
end

local function watchAster(top: Instance)
	if string.sub(top.Name, 1, 5) ~= "Aster" then
		return
	end
	top.DescendantAdded:Connect(trackAster)
	top.DescendantRemoving:Connect(function(d)
		entries[d] = nil
	end)
	local seen = 0
	for _, d in top:GetDescendants() do
		trackAster(d)
		seen += 1
		if seen % 5000 == 0 then
			task.wait()
		end
	end
end

workspace.ChildAdded:Connect(watchAster)
for _, top in workspace:GetChildren() do
	task.spawn(watchAster, top)
end

for _, name in ROOTS do
	task.spawn(function()
		local root = workspace:WaitForChild(name, 30)
		if root then
			watch(root)
		end
	end)
end

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	clock += dt
	if clock < 0.25 then
		return
	end
	clock = 0
	local night = (Lighting:GetAttribute("Night") or 1) :: number
	local rain = (Lighting:GetAttribute("Rain") or 0) :: number
	-- a downpour darkens the day enough that lamps come on early
	local level = math.max(night, rain * 0.45)
	local reach = GraphicsMode.preset.glowReach
	local camera = workspace.CurrentCamera
	local here = if reach and camera then camera.CFrame.Position else nil
	local flips = 0
	for d, entry in entries do
		local want = level > entry.thr
		if want and here and entry.at and (entry.at - here).Magnitude > (reach :: number) then
			want = false
		end
		if want ~= entry.on then
			set(d, entry, want)
			flips += 1
			if flips >= FLIPS_PER_TICK then
				break
			end
		end
	end
end)
