--!strict
-- Breathing space around the Shadow Dojo pavilion in Moonmere: the town houses standing within REACH of the dojo's
-- centre hemmed it in on two sides, so they go aside to ServerStorage.HomelandOld.MoonDojoSquareV1 (whole models,
-- with a From attribute); the site by the square is cobbled and the one by the canal left as lawn. Called from MoonVibeBuild
-- before MoonMachiya, so a rebuild keeps the square open. MoonDojoSquare.restore() puts them back.
local ServerStorage = game:GetService("ServerStorage")

local MoonDojoSquare = {}

MoonDojoSquare.BACKUP = "MoonDojoSquareV1"
local REACH = 40
local PAVE = 36

local function store(): Folder
	local old = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local f = old:FindFirstChild(MoonDojoSquare.BACKUP) :: Folder?
	if not f then
		local nf = Instance.new("Folder")
		nf.Name = MoonDojoSquare.BACKUP
		nf.Parent = old
		f = nf
	end
	return f :: Folder
end

function MoonDojoSquare.ease(root: Instance?): number
	local mv = root or workspace:FindFirstChild("MoonVibe")
	local training = mv and mv:FindFirstChild("Training")
	local dojo = training and training:FindFirstChild("ShadowDojo")
	local houses = mv and mv:FindFirstChild("Houses")
	if not (dojo and dojo:IsA("Model") and houses) then
		return 0
	end
	local centre = dojo:GetBoundingBox().Position
	local aside = store()
	local n = 0
	for _, h in (houses :: Instance):GetChildren() do
		if h:IsA("Model") and h:GetAttribute("Door") ~= nil then
			local c = h:GetBoundingBox().Position
			local dist = (Vector3.new(c.X - centre.X, 0, c.Z - centre.Z)).Magnitude
			if dist < REACH then
				-- the site nearest the dojo joins the square's cobbles; the one by the canal becomes one even lawn (street
				-- cobbles under its eaves stay)
				local cf, size = h:GetBoundingBox()
				local lo = Vector3.new(cf.X - size.X / 2, centre.Y - 14, cf.Z - size.Z / 2)
				local hi = Vector3.new(cf.X + size.X / 2, centre.Y + 4, cf.Z + size.Z / 2)
				local region = Region3.new(lo, hi):ExpandToGrid(4)
				local to = if dist < PAVE then Enum.Material.Cobblestone else Enum.Material.Grass
				for _, from in { Enum.Material.Rock, Enum.Material.LeafyGrass, Enum.Material.Grass, Enum.Material.Ground, Enum.Material.Mud } do
					if from ~= to then
						workspace.Terrain:ReplaceMaterial(region, 4, from, to)
					end
				end
				-- the noren and lanterns hung on its front go with it
				for _, name in { "Props", "Lanterns", "Lamps" } do
					local f = (mv :: Instance):FindFirstChild(name)
					for _, m in if f then f:GetChildren() else {} do
						if m:IsA("Model") then
							local l = cf:PointToObjectSpace(m:GetPivot().Position)
							if math.abs(l.X) < size.X / 2 + 3 and math.abs(l.Y) < size.Y / 2 + 3 and math.abs(l.Z) < size.Z / 2 + 3 then
								m:SetAttribute("From", f:GetFullName())
								m.Parent = aside
							end
						end
					end
				end
				h:SetAttribute("From", h.Parent and h.Parent:GetFullName())
				h.Parent = aside
				n += 1
			end
		end
	end
	return n
end

function MoonDojoSquare.restore(): number
	local mv = workspace:FindFirstChild("MoonVibe")
	local houses = mv and mv:FindFirstChild("Houses")
	if not houses then
		return 0
	end
	local n = 0
	for _, h in store():GetChildren() do
		local from = h:GetAttribute("From")
		local folder = if typeof(from) == "string" then (mv :: Instance):FindFirstChild(string.match(from, "([%w_]+)$") or "") else nil
		h:SetAttribute("From", nil)
		h.Parent = folder or houses
		n += 1
	end
	return n
end

return MoonDojoSquare
