--!strict
-- puts the two boss places into the running world, the ruin of Thorn Court and the briars of Bramble Hollow, and the
-- homes of the ordinary enemies, and the sealed gate on the plaza of Aster. The models
-- come from art/arenas and art/gate (Data/Arenas has their ids, ArenaData where each piece stands). A kit without an id is left out
-- together with its colliders, and a place none of whose kits is there keeps its trees. Nothing in the saved place is
-- touched: with ArenasMode off all of this is gone
local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Arenas = require(ReplicatedStorage.Shared.Data.Arenas)
local TowerGate = require(ReplicatedStorage.Shared.Data.TowerGate)
local ArenaData = require(script.Parent.ArenaData)
local retry = require(script.Parent.Parent.Services.Retry)

local CloisterHome = require(script.Parent.CloisterHome)
local BoarHome = require(script.Parent.BoarHome)

local ArenaBuild = {}

local LAMP = Color3.fromRGB(255, 184, 112)
-- what lies on the ground: nobody bumps into it, no ray stops at it and it throws no shadow
local FLOOR = { CourtFloor = true, HollowFloor = true }

type Pieces = { [string]: MeshPart }

local function load(name: string, kit: Arenas.Kit): Pieces?
	if kit.model == 0 then
		return nil
	end
	local model = retry(`arenas: {name}`, function()
		return InsertService:LoadAsset(kit.model)
	end)
	if not model then
		return nil
	end
	local pieces: Pieces = {}
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			pieces[d.Name] = d
		end
	end
	for piece in ArenaData.kits[name].parts do
		if not pieces[piece] then
			warn(`arenas: {name} has no {piece}`)
			return nil
		end
	end
	return pieces
end

local function dress(name: string, kit: Arenas.Kit, pieces: Pieces, at: CFrame, parent: Instance, lamp: Color3)
	local data = ArenaData.kits[name]
	local folder = Instance.new("Folder")
	folder.Name = name
	for piece, p in data.parts do
		local part = pieces[piece]
		local glows = piece == "Glow"
		local lies = FLOOR[name] or string.sub(piece, 1, 5) == "Floor"
		part.Anchored = true
		part.CanCollide, part.CanTouch = false, false
		-- rays find it, so that it fades when it hangs between the camera and a player (client/CameraClear)
		part.CanQuery = not (lies or glows)
		part.CastShadow = not (lies or glows)
		part.Size = Vector3.new(p[4], p[5], p[6])
		part.CFrame = at * CFrame.new(p[1], p[2], p[3])
		if piece == "Mist" then
			-- the curtain behind the bars of the gate, dark until client/TowerGate lights it
			local dark = TowerGate.colour.closed
			part.TextureID, part.Material = "", Enum.Material.Neon
			part.Color = Color3.fromRGB(dark[1], dark[2], dark[3])
			part.CanQuery, part.CastShadow = false, false
		elseif glows then
			part.TextureID, part.Color, part.Material = "", lamp, Enum.Material.Neon
			for i, l in data.lights do
				-- a point in the lamp: a light sits in the middle of what it is put on
				local spot = Instance.new("Attachment")
				spot.Name = `Lamp{i}`
				spot.CFrame = CFrame.new(l[1] - p[1], l[2] - p[2], l[3] - p[3])
				local light = Instance.new("PointLight")
				light.Color, light.Range, light.Brightness, light.Shadows = lamp, l[4], 0.8, false
				light.Parent = spot
				spot.Parent = part
			end
		else
			part.Color, part.Material = Color3.new(1, 1, 1), Enum.Material.Plastic
			if kit.map ~= 0 then
				part.TextureID = `rbxassetid://{kit.map}`
			end
		end
		part.Parent = folder
	end
	for _, s in data.solids do
		local part = Instance.new("Part")
		part.Name = "Solid"
		local drum = s[1] == "drum"
		if drum then
			part.Shape = Enum.PartType.Cylinder
		end
		part.Anchored, part.Transparency = true, 1
		part.CanTouch, part.CastShadow = false, false
		part.Material = Enum.Material.Rock
		part.Size = if drum then Vector3.new(s[6], s[5], s[7]) else Vector3.new(s[5], s[6], s[7])
		local place = CFrame.new(s[2], s[3], s[4], s[8], s[9], s[10], s[11], s[12], s[13], s[14], s[15], s[16])
		-- a cylinder lies along its x, the drum of a tower along its y
		part.CFrame = at * place * (if drum then CFrame.Angles(0, 0, math.pi / 2) else CFrame.identity)
		part.Parent = folder
	end
	folder.Parent = parent
end

-- the trees that would stand in the fight wait in ServerStorage, where no player ever gets them
local function clear(hidden: { { any } })
	local root = workspace:FindFirstChild("ElderVibe")
	local store = ServerStorage:FindFirstChild("ArenaHidden") or Instance.new("Folder")
	store.Name = "ArenaHidden"
	store.Parent = ServerStorage
	local wanted: { [string]: { { any } } } = {}
	for _, h in hidden do
		wanted[h[1]] = wanted[h[1]] or {}
		table.insert(wanted[h[1]], h)
	end
	for name, list in wanted do
		local folder = root and root:FindFirstChild(name)
		local left = #list
		for _, child in if folder then folder:GetChildren() else {} do
			if left == 0 then
				break
			elseif not child:IsA("Model") then
				continue
			end
			local at = child:GetPivot().Position
			for _, h in list do
				if child.Name == h[2] and math.abs(at.X - h[3]) < 0.6 and math.abs(at.Z - h[4]) < 0.6 then
					child.Parent = store
					left -= 1
					break
				end
			end
		end
		if left > 0 then
			warn(`arenas: {left} of {#list} in ElderVibe.{name} are not where Data/Arenas says`)
		end
	end
end

local function place(root: Instance, name: string, kits: { [string]: Arenas.Kit }, hidden: { { any } }, lamp: Color3)
	local folder = Instance.new("Folder")
	folder.Name = name
	local middle = ArenaData.middles[name]
	local at = CFrame.new(middle[1], middle[2], middle[3])
	local any = false
	for kitName, kit in kits do
		local pieces = load(kitName, kit)
		if pieces then
			dress(kitName, kit, pieces, at, folder, lamp)
			any = true
		end
	end
	if any then
		clear(hidden)
		folder.Parent = root
	end
end

-- it arrives in one piece or not at all: client/TowerGate moves its leaves from where the server says they rest
local function gate()
	local kit = TowerGate.kits.TowerGate
	local pieces = load("TowerGate", kit)
	if not pieces then
		return
	end
	local model = Instance.new("Model")
	model.Name, model.ModelStreamingMode = "TowerGate", Enum.ModelStreamingMode.Atomic
	local at = CFrame.new(TowerGate.at[1], TowerGate.at[2], TowerGate.at[3])
	dress("TowerGate", kit, pieces, at * CFrame.Angles(0, math.rad(TowerGate.yaw), 0), model, LAMP)
	for _, part in pieces do
		part:SetAttribute("Rest", part.CFrame)
	end
	model.Parent = workspace
end

-- the models load in the background, every place appears when it is complete
function ArenaBuild.build()
	if workspace:FindFirstChild("BossArenas") or not workspace:FindFirstChild("ElderVibe") then
		return
	end
	local bosses, homes = Instance.new("Folder"), Instance.new("Folder")
	bosses.Name, homes.Name = "BossArenas", "MobHomes"
	bosses.Parent, homes.Parent = workspace, workspace
	for _, arena in Arenas.list do
		task.spawn(place, bosses, arena.area, arena.kits, arena.hidden, LAMP)
	end
	task.spawn(gate)
	for kind, home in Arenas.homes do
		-- the cloister stands for the oni's old den (Map/CloisterHome); MobService waits for a folder of its name
		if kind == "oni" and CloisterHome.den then
			CloisterHome.den.Parent = homes
			continue
		end
		-- the same for the boars' wallow (Map/BoarHome)
		if kind == "boar" and BoarHome.den then
			BoarHome.den.Parent = homes
			continue
		end
		local glow = home.glow
		local lamp = if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else LAMP
		task.spawn(place, homes, kind, home.kits, home.hidden, lamp)
	end
end

return ArenaBuild
