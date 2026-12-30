--!strict
-- builds every interactable NPC (NpcCast.named) once at start into workspace.Npcs: a blocky R15 body in the
-- character's colours, dressed from the NPC outfit kit (art/npc_kit.py, one upload), held and sheathed weapons from
-- the weapon kit, a few part-built race features (horns, coral crown, tail, lute), a name tag and a Talk prompt.
-- The ambient townsfolk (NpcTownsfolk) are built the same way into workspace.Townsfolk, without tags or prompts.
-- All motion (idles, gestures, facing the player, walking, work loops) is client side in NpcMotion.client.
-- NpcService handles the quest NPCs' prompts; NpcTalk.client shows the others' lines.
local InsertService = game:GetService("InsertService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cast = require(ReplicatedStorage.Shared.Data.NpcCast)
local Looks = require(ReplicatedStorage.Shared.Data.NpcLooks) :: any
local KitData = require(ReplicatedStorage.Shared.Data.NpcKitData) :: any
local KitDress = require(ReplicatedStorage.Shared.KitDress)
local Npcs = require(ReplicatedStorage.Shared.Data.Npcs)
local Features = require(ReplicatedStorage.Shared.Features)
local NpcBlocks = require(ReplicatedStorage.Shared.Rules.NpcBlocks)
local NpcTools = require(ReplicatedStorage.Shared.Data.NpcTools)
local SixBody = require(script.Parent.SixBody)
local NpcPlaces = require(script.Parent.NpcPlaces)
local Townsfolk = require(ReplicatedStorage.Shared.Data.NpcTownsfolk)
local Weapons = require(script.Parent.Parent.Map.Weapons)
local retry = require(script.Parent.Retry)

local KIT = 135390085925536

local NpcRigService = {}

local positions: { [string]: Vector3 } = {}
local talkHandler: ((string, Player) -> ())? = nil

-- studs from which somebody can be talked to
NpcRigService.TALK = 10

function NpcRigService.position(id: string): Vector3?
	return positions[id]
end

-- NpcService registers this before start so quest NPC prompts reach it
function NpcRigService.onTalk(fn: (string, Player) -> ())
	talkHandler = fn
end

local HOME_ROOT: { [string]: string } = { forge = "ForgeVibe", moon = "MoonVibe", elder = "ElderVibe" }

-- the pieces of the outfit kit by name. Whoever asks while they are on their way waits for the same ones
local kit: { [string]: MeshPart }? = nil
local loading = false
-- without it people go on undressed, and whoever asks this many seconds later tries again
local AGAIN = 60
local nextTry = -math.huge
local function loadKit(): { [string]: MeshPart }
	while loading do
		task.wait()
	end
	if kit then
		return kit
	elseif os.clock() < nextTry then
		return {}
	end
	loading = true
	local model = retry("NpcRig: the outfit kit", function()
		return InsertService:LoadAsset(KIT)
	end)
	local found: { [string]: MeshPart } = {}
	if model then
		for _, d in model:GetDescendants() do
			if d:IsA("MeshPart") then
				found[d.Name] = d
			end
		end
		kit = found
		-- whatever goes wrong here, those who wait must be let go
		local ok, problem = pcall(KitDress.publish, found)
		if not ok then
			warn("NpcRig: the outfit kit is not there for the pictures: " .. tostring(problem))
		end
	else
		nextTry = os.clock() + AGAIN
	end
	loading = false
	return found
end
NpcRigService.kit = loadKit

local quiet, weld, restRatio = KitDress.quiet, KitDress.weld, KitDress.restRatio

local function dressPiece(model: Model, folder: Instance, piece: string, colours: { [string]: Color3 }): boolean
	return KitDress.piece(loadKit(), model, folder, piece, colours)
end

local function rad3(a: { number }): CFrame
	return CFrame.Angles(math.rad(a[1]), math.rad(a[2]), math.rad(a[3]))
end

local function arm(model: Model, folder: Instance, w: any, faction: string)
	local P = model:FindFirstChild(w.part) :: BasePart?
	if not P then
		return
	end
	local _, ratio = restRatio(P, w.part)
	local pos = Vector3.new(w.pos[1], w.pos[2], w.pos[3]) * ratio
	local s = w.s * (ratio.X + ratio.Y + ratio.Z) / 3
	local ok, placed = pcall(Weapons.place, w.kit, P.CFrame * CFrame.new(pos) * rad3(w.ang), s, faction, folder)
	if not ok then
		warn("NpcRig: weapon " .. tostring(w.kit) .. " failed: " .. tostring(placed))
		return
	end
	for _, d in (placed :: Model):GetDescendants() do
		if d:IsA("BasePart") then
			quiet(d)
			weld(P, d)
		end
	end
end

-- part-built race features the outfit kit does not carry; points are in the part's rest frame, scaled with it
local function seg(
	folder: Instance,
	P: BasePart,
	ratio: Vector3,
	a: Vector3,
	b: Vector3,
	r: number,
	colour: Color3,
	material: Enum.Material?
)
	local pa, pb = P.CFrame:PointToWorldSpace(a * ratio), P.CFrame:PointToWorldSpace(b * ratio)
	local p = Instance.new("Part")
	p.Name = "Feature"
	p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new((pb - pa).Magnitude + r * 0.6, r * 2, r * 2)
	p.CFrame = CFrame.lookAt((pa + pb) / 2, pb) * CFrame.Angles(0, math.rad(90), 0)
	p.Color = colour
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	quiet(p)
	weld(P, p)
	p.Parent = folder
end

local function ball(
	folder: Instance,
	P: BasePart,
	ratio: Vector3,
	at: Vector3,
	r: number,
	colour: Color3,
	material: Enum.Material?
)
	local p = Instance.new("Part")
	p.Name = "Feature"
	p.Shape = Enum.PartType.Ball
	p.Size = Vector3.one * r * 2
	p.CFrame = P.CFrame * CFrame.new(at * ratio)
	p.Color = colour
	p.Material = material or Enum.Material.SmoothPlastic
	p.CastShadow = material ~= Enum.Material.Neon
	quiet(p)
	weld(P, p)
	p.Parent = folder
end

local function chain(
	folder: Instance,
	P: BasePart,
	ratio: Vector3,
	pts: { Vector3 },
	r0: number,
	r1: number,
	colour: Color3,
	material: Enum.Material?
)
	for i = 1, #pts - 1 do
		local t = (i - 1) / math.max(1, #pts - 2)
		seg(folder, P, ratio, pts[i], pts[i + 1], r0 + (r1 - r0) * t, colour, material)
	end
end

-- race features come from kit v2 meshes (art/npc_kit.py); the part-built shapes below stay as a fallback for an old kit
local EXTRA_PIECE: { [string]: string } =
	{ horns = "HornsSweep", coral = "CoralCrown", tail = "TailCat", lute = "LuteBack" }

local function extra(model: Model, folder: Instance, e: any)
	local piece = e.piece or EXTRA_PIECE[e.kind]
	if piece and KitData.pieces[piece] then
		local cols: { [string]: Color3 } = {}
		if e.colour then
			cols.Horn, cols.Coral, cols.Hair = e.colour, e.colour, e.colour
		end
		cols.Glow, cols.Fur, cols.Wood, cols.Trim, cols.Leather = e.glow, e.tip, e.wood, e.trim, e.strap
		if dressPiece(model, folder, piece, cols) then
			return
		end
	end
	local head = model:FindFirstChild("Head") :: BasePart
	local _, hr = restRatio(head, "Head")
	if e.kind == "horns" then
		local k = e.size or 1
		local lift = if e.on == "helm" then 0.12 else 0
		for _, s in { -1, 1 } do
			local pts = {}
			for i = 0, 4 do
				local t = i / 4
				table.insert(
					pts,
					Vector3.new(
						s * (0.52 + 0.5 * t * k),
						0.18 + lift + (0.75 * t - 0.15 * t * t) * k,
						0.05 + 0.3 * t * t * k
					)
				)
			end
			pts[5] = pts[5] + Vector3.new(-s * 0.14 * k, 0.1 * k, 0)
			chain(folder, head, hr, pts, 0.13 * k, 0.03, e.colour)
		end
	elseif e.kind == "coral" then
		for _, s in { -1, 1 } do
			local base = Vector3.new(s * 0.3, 0.55, 0.05)
			local tip = base + Vector3.new(s * 0.32, 0.6, 0.1)
			chain(folder, head, hr, { base, base + Vector3.new(s * 0.12, 0.3, 0.05), tip }, 0.06, 0.03, e.colour)
			seg(
				folder,
				head,
				hr,
				base + Vector3.new(s * 0.12, 0.3, 0.05),
				base + Vector3.new(s * 0.42, 0.35, -0.05),
				0.03,
				e.colour
			)
			seg(
				folder,
				head,
				hr,
				base + Vector3.new(s * 0.2, 0.45, 0.07),
				base + Vector3.new(s * 0.06, 0.75, 0.02),
				0.025,
				e.colour
			)
			ball(folder, head, hr, tip, 0.06, e.glow, Enum.Material.Neon)
			ball(folder, head, hr, base + Vector3.new(s * 0.42, 0.35, -0.05), 0.045, e.glow, Enum.Material.Neon)
		end
	elseif e.kind == "tail" then
		local lt = model:FindFirstChild("LowerTorso") :: BasePart
		local _, lr = restRatio(lt, "LowerTorso")
		local pts = {}
		for i = 0, 7 do
			local t = i / 7
			table.insert(pts, Vector3.new(0.35 * math.sin(t * 2.2), -0.15 - 1.1 * t + 1.5 * t * t, 0.55 + 0.75 * t))
		end
		chain(folder, lt, lr, pts, 0.14, 0.11, e.colour, Enum.Material.Fabric)
		ball(folder, lt, lr, pts[#pts], 0.13, e.colour, Enum.Material.Fabric)
	elseif e.kind == "lute" then
		local ut = model:FindFirstChild("UpperTorso") :: BasePart
		local _, ur = restRatio(ut, "UpperTorso")
		local body = Instance.new("Part")
		body.Name = "Lute"
		body.Shape = Enum.PartType.Cylinder
		body.Size = Vector3.new(0.3, 1.5, 1.5)
		local at = CFrame.new(Vector3.new(0.25, -0.35, 0.72) * ur)
			* CFrame.Angles(0, math.rad(90), 0)
			* CFrame.Angles(math.rad(30), 0, 0)
		body.CFrame = ut.CFrame * at
		body.Color, body.Material = e.wood, Enum.Material.Wood
		quiet(body)
		weld(ut, body)
		body.Parent = folder
		ball(folder, ut, ur, Vector3.new(0.25, -0.35, 0.89), 0.18, e.trim, Enum.Material.Metal)
		seg(
			folder,
			ut,
			ur,
			Vector3.new(0.05, 0.1, 0.8),
			Vector3.new(-0.55, 1.25, 0.8),
			0.09,
			e.wood,
			Enum.Material.Wood
		)
		seg(
			folder,
			ut,
			ur,
			Vector3.new(-0.55, 1.25, 0.8),
			Vector3.new(-0.7, 1.55, 0.86),
			0.12,
			e.trim,
			Enum.Material.Metal
		)
	end
end

local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Exclude
groundParams.RespectCanCollide = true

local function nameTag(head: BasePart, name: string, title: string)
	local tag = Instance.new("BillboardGui")
	tag.Name = "NameTag"
	tag.Size = UDim2.fromOffset(180, 36)
	tag.StudsOffsetWorldSpace = Vector3.new(0, 2.6, 0)
	tag.MaxDistance = 30
	tag.LightInfluence = 0
	tag.Adornee = head
	local function label(text: string, y: number, h: number, size: number, colour: Color3, weight: Enum.FontWeight)
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency = 1
		l.Position = UDim2.fromOffset(0, y)
		l.Size = UDim2.new(1, 0, 0, h)
		l.Text = text
		l.TextSize = size
		l.FontFace = Font.new("rbxasset://fonts/families/Oswald.json", weight)
		l.TextColor3 = colour
		l.TextStrokeTransparency = 0.45
		l.Parent = tag
	end
	label(name, 0, 19, 17, Color3.fromRGB(250, 246, 236), Enum.FontWeight.Bold)
	label(title, 19, 16, 13, Color3.fromRGB(236, 214, 160), Enum.FontWeight.Regular)
	tag.Parent = head
end

type Spec = {
	id: string,
	home: string,
	pos: Vector3,
	yaw: number,
	post: string?,
	postOffset: Vector3?,
	faceToward: Vector3?,
	named: Cast.Named?,
	town: Townsfolk.Townsfolk?,
	-- on the six block body, and what he does with it
	six: boolean?,
	activity: string?,
	-- one of the lab's row: not the person of that name the quests and camps go by
	lab: string?,
}

-- what he works with: a piece of the outfit kit or a few plain parts (Data/NpcTools), on a grip the clips move
local function give(model: Model, folder: Instance, on: string, rows: { any }, colours: { [string]: Color3 })
	local grip = model:FindFirstChild(on) :: BasePart
	local function hang(p: BasePart, local_: CFrame)
		p.CFrame = grip.CFrame * local_
		quiet(p)
		weld(grip, p)
		p.Parent = folder
	end
	for _, row in rows do
		local turn = row.turn or { 0, 0, 0 }
		if row.kit then
			local anchor = Vector3.new(row.anchor[1], row.anchor[2], row.anchor[3])
			local placed = CFrame.new(row.at[1], row.at[2], row.at[3]) * rad3(turn)
			local parts = loadKit()
			for _, m in KitData.pieces[row.kit] do
				local source = parts[row.kit .. "__" .. m[1] .. "__" .. m[2]]
				if not source then
					continue
				end
				local p = source:Clone()
				p:ClearAllChildren()
				p.Name, p.TextureID = "Tool", ""
				p.Size = Vector3.new(m[6], m[7], m[8]) * row.scale
				p.Color = colours[m[1]] or KitDress.colour(m[1])
				p.Material = KitDress.material(m[1])
				hang(p, placed * CFrame.new((Vector3.new(m[3], m[4], m[5]) - anchor) * row.scale))
			end
		else
			local p = Instance.new("Part")
			p.Name = "Tool"
			p.Size = Vector3.new(row.size[1], row.size[2], row.size[3])
			if row.shape == "Cylinder" then
				p.Shape = Enum.PartType.Cylinder
			end
			p.Color = Color3.fromRGB(row.colour[1], row.colour[2], row.colour[3])
			p.Material = Enum.Material.SmoothPlastic
			p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			hang(p, CFrame.new(row.at[1], row.at[2], row.at[3]) * rad3(turn))
		end
	end
end

-- a guard's own spear or halberd on the grip, its butt where the clip stands it
local function shoulder(model: Model, folder: Instance, pole: any, faction: string)
	local grip = model:FindFirstChild("RightGrip") :: BasePart
	local ok, problem = pcall(function()
		local low = Weapons.data(pole.kit).lo[2] * pole.s
		local at = grip.CFrame * CFrame.new(0, 0, low + NpcTools.spearButt) * CFrame.Angles(math.rad(-90), 0, 0)
		local placed = Weapons.place(pole.kit, at, pole.s, faction, folder)
		for _, d in placed:GetDescendants() do
			if d:IsA("BasePart") then
				quiet(d)
				weld(grip, d)
			end
		end
	end)
	if not ok then
		warn("NpcRig: spear " .. tostring(pole.kit) .. " failed: " .. tostring(problem))
	end
end

-- townsfolk whose look is not authored yet borrow a plain outfit in their home's colours
local function fallbackLook(spec: Spec): any
	for _, n in Cast.named do
		local l = Looks[n.id]
		if n.home == spec.home and l then
			return {
				race = l.race,
				faction = l.faction,
				width = 1,
				height = 0.98,
				bareArms = false,
				bareTorso = false,
				skin = l.skin,
				shirt = l.shirt,
				pants = l.pants,
				wear = { "FaceSoft", "HairMessy", "Vest", "Sash", "Boots" },
				colours = l.colours,
				weapons = {},
				extras = {},
			}
		end
	end
	return nil
end

-- what a ray for the floor goes through
local function bodies(folder: Folder): { Instance }
	local ignore: { Instance } = { folder }
	for _, name in { "Npcs", "Townsfolk", "LabNpcs" } do
		local other = workspace:FindFirstChild(name)
		if other then
			table.insert(ignore, other)
		end
	end
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(ignore, p.Character)
		end
	end
	return ignore
end

local function ground(spec: Spec, folder: Folder): (Vector3, number)
	-- the post: a marker part when the map has one, else the roster position, snapped to the ground
	local feet, yaw = spec.pos, spec.yaw
	local groundY: number? = nil
	-- marker names repeat across homelands (each has a TrainerPost_QuestBoard), so look inside the NPC's own
	local scope = workspace:FindFirstChild(HOME_ROOT[spec.home] or "") or workspace
	local marker = spec.post and scope:FindFirstChild(spec.post, true)
	if marker and marker:IsA("BasePart") then
		feet = marker.Position
		if spec.postOffset then
			feet += marker.CFrame:VectorToWorldSpace(spec.postOffset)
		end
		local lv = marker.CFrame.LookVector
		if math.abs(lv.Y) < 0.9 then
			yaw = math.atan2(-lv.X, -lv.Z)
		end
		local g = marker:GetAttribute("GroundY")
		if typeof(g) == "number" then
			groundY = g
		end
	end
	if spec.faceToward then
		local d = spec.faceToward - feet
		yaw = math.atan2(-d.X, -d.Z)
	end
	local ignore = bodies(folder)
	table.insert(ignore, marker or folder)
	groundParams.FilterDescendantsInstances = ignore
	local hit = workspace:Raycast(feet + Vector3.new(0, 4, 0), Vector3.new(0, -14, 0), groundParams)
		or workspace:Raycast(feet + Vector3.new(0, 25, 0), Vector3.new(0, -40, 0), groundParams)
	-- a hit well off the post's surveyed ground is a prop (anvil, brazier), not the floor
	if hit and (not groundY or math.abs(hit.Position.Y - groundY) < 1.5) then
		feet = hit.Position
	elseif groundY then
		feet = Vector3.new(feet.X, groundY, feet.Z)
	end
	return feet, yaw
end

local function rows(entry: any): { any }
	return if entry.kit then { entry } else entry
end

local function build(spec: Spec, folder: Folder)
	local look = Looks[spec.id] or (spec.town and fallbackLook(spec))
	if not look then
		warn("NpcRig: no look for " .. spec.id)
		return
	end
	local activity = spec.activity
	local spot: any = nil
	local job = spec.town and spec.town.job
	if spec.six then
		activity = activity or NpcBlocks.activity(spec.id, job)
		local need = NpcBlocks.need(activity :: string)
		-- somebody who walks has no post: at a stop on his round he does nothing that wants a thing under his hands
		local walks = spec.town ~= nil and spec.town.route ~= nil
		if need and not walks then
			spot = NpcPlaces.take(need, (ground(spec, folder)), bodies(folder))
			-- only the running place can say who found something
			print(`NpcRig: {spec.id} {if spot then "at a" else "found no"} {need}`)
		end
		if need and not spot then
			activity = NpcBlocks.without(activity :: string, job)
		end
		look = NpcBlocks.look(look, activity :: string)
	end
	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor = look.skin
	desc.TorsoColor = if look.bareTorso then look.skin else look.shirt
	desc.LeftArmColor = if look.bareArms then look.skin else look.shirt
	desc.RightArmColor = desc.LeftArmColor
	desc.LeftLegColor, desc.RightLegColor = look.pants, look.pants
	desc.BodyTypeScale, desc.ProportionScale = 0, 0
	desc.HeightScale = look.height
	desc.WidthScale, desc.DepthScale = look.width, look.width
	desc.HeadScale = 1
	local model: Model? = nil
	for _ = 1, 3 do
		local ok, result = pcall(function()
			return Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R15)
		end)
		if ok then
			model = result
			break
		end
		task.wait(1)
	end
	if not model then
		warn("NpcRig: could not build " .. spec.id)
		return
	end
	local m = model :: Model
	m.Name = spec.id
	local root = m:FindFirstChild("HumanoidRootPart") :: BasePart
	local hum = m:FindFirstChildOfClass("Humanoid") :: Humanoid
	local head = m:FindFirstChild("Head") :: BasePart
	-- the rig is built at rest facing -Z: dress it there, then move it to its post
	m:PivotTo(CFrame.new(0, 500, 0))
	for _, d in m:GetDescendants() do
		-- the kit's modelled face replaces the classic decal
		if d:IsA("Script") or d:IsA("LocalScript") or (d:IsA("Decal") and d.Parent == head) then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			d.Anchored = false
		end
	end
	for _, side in { "LeftHand", "RightHand" } do
		(m:FindFirstChild(side) :: BasePart).Color = look.skin
	end
	(m:FindFirstChild("LowerTorso") :: BasePart).Color = look.pants
	local outfit = Instance.new("Folder")
	outfit.Name = "Outfit"
	outfit.Parent = m
	for _, piece in look.wear do
		dressPiece(m, outfit, piece, look.colours)
	end
	for _, e in look.extras do
		extra(m, outfit, e)
	end
	if (spec.town and spec.town.job == "musician" and not spec.six) or activity == "lute" then
		-- the kit lute is slung on the back; a player strums it held across the chest
		local ut = m:FindFirstChild("UpperTorso") :: BasePart?
		if ut then
			local turn = ut.CFrame
				* CFrame.new(0, -0.2, -0.3)
				* CFrame.Angles(0, 0, math.rad(50))
				* CFrame.Angles(0, math.pi, 0)
			for _, p in outfit:GetChildren() do
				if p:IsA("BasePart") and p.Name:sub(1, 9) == "LuteBack_" then
					p.CFrame = turn * ut.CFrame:ToObjectSpace(p.CFrame)
					local w = p:FindFirstChildOfClass("Weld")
					if w then
						w.C0 = ut.CFrame:ToObjectSpace(p.CFrame)
					end
				end
			end
		end
	end
	for _, w in look.weapons do
		arm(m, outfit, w, look.faction)
	end
	if spec.six then
		-- the same joints and grips as a player's block body (client/Body6), drawn only when NpcMotion says so
		SixBody.fit(m, "lock")
		local does = activity :: string
		local tool = NpcBlocks.TOOL[does]
		if tool then
			give(m, outfit, "RightGrip", rows(NpcTools.tools[tool]), look.colours)
		end
		local also = NpcBlocks.ALSO[does]
		if also then
			give(m, outfit, "LeftGrip", rows(NpcTools.tools[also]), look.colours)
		end
		local worn = NpcBlocks.WORN[does]
		if worn then
			give(m, outfit, "UpperTorso", rows(NpcTools.worn[worn]), look.colours)
		end
		if look.pole then
			shoulder(m, outfit, look.pole, look.faction)
		end
		m:SetAttribute("NpcClip", activity)
		m:SetAttribute("NpcArmed", NpcBlocks.armed(look))
		m:SetAttribute("Stage6", true)
	end

	local feet, yaw = ground(spec, folder)
	if spot then
		feet, yaw = spot.stand, spot.yaw
		m:SetAttribute("NpcRise", spot.rise)
		m:SetAttribute("NpcPlaced", true)
	end
	if not spec.lab then
		positions[spec.id] = feet
	end
	root.Anchored = true
	root.CanCollide = spec.named ~= nil
	local lift = hum.HipHeight + root.Size.Y / 2
	m:PivotTo(CFrame.new(feet + Vector3.new(0, lift, 0)) * CFrame.Angles(0, yaw, 0))

	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	hum.BreakJointsOnDeath = false
	pcall(function()
		(hum :: any).EvaluateStateMachine = false
	end)
	local n = spec.named
	if n then
		local display = if n.role == "quest" and Npcs[n.id] then Npcs[n.id].name else n.name
		nameTag(head, display, if n.teaches then n.title .. "  -  " .. n.teaches else n.title)
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "TalkPrompt"
		prompt.ActionText = "Talk"
		prompt.ObjectText = display
		prompt.MaxActivationDistance = NpcRigService.TALK
		prompt.RequiresLineOfSight = false
		prompt.KeyboardKeyCode, prompt.GamepadKeyCode = Enum.KeyCode.T, Enum.KeyCode.DPadUp
		prompt:SetAttribute("NpcId", n.id)
		prompt.Triggered:Connect(function(player)
			if talkHandler then
				talkHandler(n.id, player)
			end
		end)
		prompt.Parent = root
		m:SetAttribute("Role", n.role)
		m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	else
		-- walkers are moved by each client far from where the server put them, so they must not stream out
		m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		m:SetAttribute("Job", spec.town and spec.town.job or "")
	end
	if spec.lab then
		m:SetAttribute("NpcLab", true)
		if not n then
			nameTag(head, spec.lab, look.race)
		end
	end
	m:SetAttribute("NpcId", spec.id)
	m:SetAttribute("Yaw", yaw)
	m:SetAttribute("Lift", lift)
	m.Parent = folder
end

local function folderNamed(name: string): Folder
	local f = workspace:FindFirstChild(name) :: Folder?
	if f then
		f:ClearAllChildren() -- a preview left in the saved place must not double up
		return f
	end
	local nf = Instance.new("Folder")
	nf.Name = name
	nf.Parent = workspace
	return nf
end

-- lab only: that person on the six block body, standing at `at` (the floor) and doing `activity`. role: for the tag
function NpcRigService.lab(id: string, at: CFrame, activity: string?, role: string, folder: Folder)
	local named: Cast.Named? = nil
	for _, n in Cast.named do
		if n.id == id then
			named = n
		end
	end
	local town: Townsfolk.Townsfolk? = nil
	for _, t in Townsfolk do
		if t.id == id then
			town = t
		end
	end
	assert(named or town, id)
	local look = at.LookVector
	build({
		id = id,
		home = if named then named.home else (town :: Townsfolk.Townsfolk).home,
		pos = at.Position,
		yaw = math.atan2(-look.X, -look.Z),
		named = named,
		town = town,
		six = true,
		activity = activity,
		lab = role,
	}, folder)
end

function NpcRigService.start()
	local folder = folderNamed("Npcs")
	local town = folderNamed("Townsfolk")
	task.spawn(function()
		loadKit()
		for _, n in Cast.named do
			task.spawn(
				build,
				{
					id = n.id,
					home = n.home,
					pos = n.pos,
					yaw = n.yaw,
					post = n.post,
					postOffset = n.postOffset,
					faceToward = n.faceToward,
					named = n,
					six = Features.NpcBlocks,
				} :: Spec,
				folder
			)
		end
		for i, t in Townsfolk do
			local route = t.route
			local first = route and route[1]
			local pos = t.pos or (first and Vector3.new(first[1], first[2], first[3])) or Vector3.zero
			task.spawn(
				build,
				{ id = t.id, home = t.home, pos = pos, yaw = t.yaw or 0, town = t, six = Features.NpcBlocks } :: Spec,
				town
			)
			if i % 8 == 0 then
				task.wait(0.2)
			end
		end
	end)
end

return NpcRigService
