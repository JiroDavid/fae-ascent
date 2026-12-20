--!strict
-- Studio-only: the sword x magic motifs of the Main Street test (workspace.AsterTheme) carried through the rest of
-- Aster: hanging trade signs (navy star and crystal for magic trades, wine crossed blades for sword trades, the city's
-- sword and star for every other shop), crossed blades over swordsmen's doors, door runes and crystal finials on teal
-- roofs, sword finials on orange roofs, and banner poles down Harbour Road. Pieces come from the AsterThemeCity upload
-- (art/theme.py in city mode, build.py -- themecity), each in its own Model so it can be moved or deleted.
local ServerStorage = game:GetService("ServerStorage")

local Data = require(script.Parent.ThemeCityData) :: any

local AsterThemeCity = {}

local KIT_ID = 115663465952504
local TEAL = Color3.fromHex("4DAFB5")

function AsterThemeCity.build(): number
	local kit = ServerStorage:FindFirstChild("AsterThemeCityKit")
	assert(kit, "insert asset " .. KIT_ID .. " into ServerStorage as AsterThemeCityKit first")
	local old = workspace:FindFirstChild("AsterThemeCity")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Model")
	root.Name = "AsterThemeCity"
	local models: { [string]: Model } = {}
	local placed = 0
	for name, centre in Data do
		local src = kit:FindFirstChild(name, true) :: MeshPart?
		if not src then
			continue
		end
		local glow = string.sub(name, -5) == "_Glow"
		local key = string.gsub(string.gsub(name, "_Glow$", ""), "^ThemeCity_", "")
		local m = models[key]
		if not m then
			m = Instance.new("Model")
			m.Name = key
			m.Parent = root
			models[key] = m
		end
		local p = src:Clone()
		for _, d in p:GetChildren() do
			d:Destroy()
		end
		p.Anchored = true
		p.CanCollide = false
		p.CanTouch = false
		p.CFrame = CFrame.new(centre :: Vector3)
		if glow then
			p.TextureID = ""
			p.Material = Enum.Material.Neon
			p.Color = TEAL
			p.CanQuery = false
			p.CastShadow = false
		end
		p.Parent = m
		placed += 1
	end
	-- a solid post like the Main Street poles: the crystal on top marks the pole's axis, the arm and cloth stay open
	for key, m in models do
		local glow = m:FindFirstChild("ThemeCity_" .. key .. "_Glow") :: BasePart?
		local mesh = m:FindFirstChild("ThemeCity_" .. key) :: BasePart?
		if string.find(key, "BannerPole") and glow and mesh then
			local foot = mesh.Position.Y - mesh.Size.Y / 2
			local post = Instance.new("Part")
			post.Name = "PoleCollider"
			post.Anchored = true
			post.CanTouch = false
			post.Transparency = 1
			post.Size = Vector3.new(1.4, 12, 1.4)
			post.CFrame = CFrame.new(glow.Position.X, foot + 6, glow.Position.Z)
			post.Parent = m
		end
	end
	root.Parent = workspace
	return placed
end

return AsterThemeCity
