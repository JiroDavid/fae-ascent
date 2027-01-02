--!strict
-- a small picture of the real model of an item: weapons from the side with the tip up, outfits, armour and what hangs
-- on a belt on the player's own body, the light of a blade on the weapon in his hand.
-- Pictures are drawn once. With `turn` one goes round slowly, and the one that turned before it stands still
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Items = require(Shared.Data.Items)
local Keepsakes = require(Shared.Data.Keepsakes)
local Relics = require(game:GetService("ReplicatedStorage").Shared.Data.Relics)
local KitData = require(Shared.Data.NpcKitData) :: any
local Races = require(Shared.Data.Races)
local ArmourDress = require(Shared.ArmourDress)
local ItemModel = require(Shared.ItemModel)
local KitDress = require(Shared.KitDress)
local PictureFit = require(Shared.Rules.PictureFit)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local GLYPHS: { [string]: string } = {
	armour = "coat",
	quest = "scroll",
	food = "health",
	material = "star",
	outfit = "coat",
	belt = "bag",
	temper = "phoenix",
}

local LIGHT = Vector3.new(-1, -0.6, 0.4)
local FIELD = 20
-- seconds for one time round
local ROUND = 9

local player = Players.LocalPlayer

-- where the camera stands, and the line it goes round
type Shot = { camera: Camera, at: CFrame, middle: Vector3, axis: Vector3 }

---------------------------------------------------------------- the one that turns
type Turning = { view: ViewportFrame, shot: Shot, light: Vector3, angle: number }
local turning: Turning? = nil
local beat: RBXScriptConnection? = nil

local function seen(view: Instance): boolean
	local at: Instance? = view
	while at and not at:IsA("ScreenGui") do
		if at:IsA("GuiObject") and not at.Visible then
			return false
		end
		at = at.Parent
	end
	return at ~= nil and (at :: ScreenGui).Enabled
end

local function turn(view: ViewportFrame, shot: Shot)
	turning = { view = view, shot = shot, light = view.LightDirection, angle = 0 }
	if beat or GuiService.ReducedMotionEnabled then
		return
	end
	beat = RunService.PreRender:Connect(function(dt: number)
		local now = turning
		if not now or not now.view.Parent then
			turning = nil
			if beat then
				beat:Disconnect()
				beat = nil
			end
			return
		elseif not seen(now.view) then
			return
		end
		now.angle = (now.angle + dt * 2 * math.pi / ROUND) % (2 * math.pi)
		local spin = CFrame.fromAxisAngle(now.shot.axis, now.angle)
		now.shot.camera.CFrame = CFrame.new(now.shot.middle) * spin * CFrame.new(-now.shot.middle) * now.shot.at
		-- the lamp goes with the eye, or the back would be dark
		now.view.LightDirection = spin * now.light
	end)
end

---------------------------------------------------------------- the player's own body
local FACE = {
	[Enum.AccessoryType.Hair] = true,
	[Enum.AccessoryType.Face] = true,
	[Enum.AccessoryType.Eyelash] = true,
	[Enum.AccessoryType.Eyebrow] = true,
}
-- what makes up the look of a body. Joints, scripts, sounds, sparks and tags stay behind
local LOOKS = {
	"BasePart",
	"Accessory",
	"Humanoid",
	"Decal",
	"DataModelMesh",
	"Folder",
}
local WRAPS = { "BaseWrap", "SurfaceAppearance" }

local function isOne(o: Instance, classes: { string }): boolean
	for _, class in classes do
		if o:IsA(class) then
			return true
		end
	end
	return false
end

-- a copy that stands upright at the origin, whatever the player is doing, with his face and hair and none of his clothes.
-- lift: the side whose arm is held away from the body, -1 for the left one, so a thing on that hip can be seen
local function body(lift: number?): Model?
	local char = player.Character
	if not char then
		return nil
	end
	local before = char.Archivable
	char.Archivable = true
	local copy = char:Clone()
	char.Archivable = before
	local limbs: { [string]: BasePart } = {}
	for name in KitData.rest do
		local limb = copy:FindFirstChild(name)
		if not limb or not limb:IsA("BasePart") then
			copy:Destroy()
			return nil
		end
		limbs[name] = limb
	end
	for _, child in copy:GetChildren() do
		local name = child.Name
		if
			name == "Weapon"
			or name == "Blade"
			or name == "Belt"
			or name == "HumanoidRootPart"
			or name == "Kit"
			or child:IsA("Clothing")
			or child:IsA("ShirtGraphic")
			or child:IsA("BodyColors")
			or (child:IsA("Accessory") and not FACE[child.AccessoryType])
		then
			child:Destroy()
		end
	end
	-- hair and clothes keep their place on the limb they are fixed to. Roblox fixes accessories with a RigidConstraint
	-- between two attachments on new bodies and with a Weld on old ones, the kit is always welded
	local held: { { part: BasePart, limb: string, at: CFrame } } = {}
	local function hold(one: Instance?, other: Instance?, at: CFrame)
		if one and other and limbs[one.Name] == one then
			one, other, at = other, one, at:Inverse()
		end
		if one and other and one:IsA("BasePart") and limbs[other.Name] == other and limbs[one.Name] ~= one then
			table.insert(held, { part = one, limb = other.Name, at = at })
		end
	end
	for _, joint in copy:GetDescendants() do
		if joint:IsA("Weld") then
			hold(joint.Part1, joint.Part0, joint.C0 * joint.C1:Inverse())
		elseif joint:IsA("RigidConstraint") then
			local one, other = joint.Attachment0, joint.Attachment1
			if one and other then
				hold(one.Parent, other.Parent, other.CFrame * one.CFrame:Inverse())
			end
		end
	end
	for _, o in copy:GetDescendants() do
		if not isOne(o, LOOKS) and not isOne(o, WRAPS) and not o:IsA("Attachment") then
			o:Destroy()
		elseif o:IsA("BasePart") then
			o.Anchored = true
			o.LocalTransparencyModifier = 0
		elseif o:IsA("Humanoid") then
			o.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		end
	end
	for name, limb in limbs do
		local at = KitData.rest[name]
		limb.CFrame = CFrame.new(at[1], at[2], at[3])
	end
	if lift then
		local shoulder = CFrame.new(lift, 4.2, 0)
		local out = shoulder * CFrame.Angles(0, 0, lift * math.rad(45)) * shoulder:Inverse()
		for _, name in { "UpperArm", "LowerArm", "Hand" } do
			local limb = limbs[(if lift < 0 then "Left" else "Right") .. name]
			limb.CFrame = out * limb.CFrame
		end
	end
	for _, one in held do
		one.part.CFrame = limbs[one.limb].CFrame * one.at
	end
	return copy
end

local function still(folder: Instance)
	for _, part in folder:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = true
		end
	end
end

-- the eye looks at middle from this side. far: how far away it stands for a frame of this width by height, the field of
-- view only counts from below to above, so a narrow frame would cut off the sides
local function shootFrom(
	view: ViewportFrame,
	middle: Vector3,
	from: Vector3,
	up: Vector3,
	far: (aspect: number) -> number
): Shot
	local camera = Instance.new("Camera")
	camera.FieldOfView = FIELD
	local shot: Shot = { camera = camera, at = CFrame.identity, middle = middle, axis = Vector3.yAxis }
	local known: number? = nil
	local function stand()
		local size = view.AbsoluteSize
		local aspect = if size.X > 0 and size.Y > 0 then size.X / size.Y else 1
		if aspect ~= known then
			known = aspect
			shot.at = CFrame.lookAt(middle + from.Unit * far(aspect), middle, up)
			camera.CFrame = shot.at
		end
	end
	view:GetPropertyChangedSignal("AbsoluteSize"):Connect(stand)
	stand()
	camera.Parent = view
	view.CurrentCamera = camera
	return shot
end

-- wide and tall: what must be in the picture
local function shoot(view: ViewportFrame, middle: Vector3, from: Vector3, wide: number, tall: number, up: Vector3): Shot
	return shootFrom(view, middle, from, up, function(aspect)
		return math.max(tall, wide / aspect) / 2 / math.tan(math.rad(FIELD / 2))
	end)
end

-- his body in plain clothes of these colours, whatever he wears
local function plain(shirt: Color3, pants: Color3, lift: number?): (Model?, Folder)
	local folder = Instance.new("Folder")
	local copy = body(lift)
	if copy then
		local skin = (copy:FindFirstChild("Head") :: BasePart).Color
		for name in KitData.rest do
			local limb = copy:FindFirstChild(name) :: BasePart
			if string.find(name, "Hand") then
				limb.Color = skin
			elseif string.find(name, "Leg") or string.find(name, "Foot") then
				limb.Color = pants
			elseif name ~= "Head" then
				limb.Color = shirt
			end
		end
		folder.Parent = copy
	end
	return copy, folder
end

-- a body looks to -z
local function whole(view: ViewportFrame, copy: Model, folder: Folder): Shot
	still(folder)
	copy.Parent = view
	return shoot(view, Vector3.new(0, 3, 0), Vector3.new(-0.45, 0.12, -1), 4.4, 6.7, Vector3.yAxis)
end

local function outfit(view: ViewportFrame, id: string): Shot?
	local parts = KitDress.published()
	if not parts then
		return nil
	end
	local look = Keepsakes.outfits[id]
	local copy, folder = plain(KitDress.rgb(look.shirt), KitDress.rgb(look.pants))
	if not copy then
		return nil
	end
	KitDress.outfit(parts, copy, folder, id)
	return whole(view, copy, folder)
end

local function armour(view: ViewportFrame, id: string): Shot?
	local shirt, pants = ArmourDress.under(id)
	if not shirt or not pants then
		return nil
	end
	local copy, folder = plain(shirt, pants)
	if not copy or not ArmourDress.put(copy, folder, id) then
		return nil
	end
	return whole(view, copy, folder)
end

-- quiet cloth, so the thing on the belt is what one sees
local LINEN, WOOL = Color3.fromRGB(214, 206, 190), Color3.fromRGB(74, 70, 72)
-- the share of the picture the thing on the belt fills
local FILL = 0.72
local function belt(view: ViewportFrame, id: string): Shot?
	local parts = KitDress.published()
	if not parts then
		return nil
	end
	local hang = Keepsakes.belts[id].hang
	-- what goes all round the hips is seen from his right, that half of it fills the picture
	local round = not hang and KitData.pieces[Keepsakes.belts[id].piece][1][2] == "LowerTorso"
	local copy, folder = plain(LINEN, WOOL, if hang then math.sign(hang.at[1]) elseif round then -1 else nil)
	if not copy then
		return nil
	end
	KitDress.belt(parts, copy, folder, id)
	still(folder)
	-- from the side it hangs on, as near as its own size allows
	local side = if hang then math.sign(hang.at[1]) * 0.9 elseif round then -1.3 else -0.3
	local from = Vector3.new(side, 0.2, -1)
	local eye = CFrame.lookAt(from, Vector3.zero)
	local low: Vector3, high: Vector3 = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, part in folder:GetChildren() do
		if part:IsA("BasePart") then
			for i = 0, 7 do
				local corner = Vector3.new(i % 2 - 0.5, i // 2 % 2 - 0.5, i // 4 - 0.5)
				local at = part.CFrame:PointToWorldSpace(part.Size * corner)
				if round then
					at = Vector3.new(math.min(at.X, -0.4), at.Y, at.Z)
				end
				local p: Vector3 = eye:PointToObjectSpace(at)
				low, high = low:Min(p), high:Max(p)
			end
		end
	end
	if low.X == math.huge then
		copy:Destroy()
		return nil
	end
	copy.Parent = view
	local size: Vector3 = high - low
	return shoot(view, eye:PointToWorldSpace((low + high) / 2), from, size.X / FILL, size.Y / FILL, Vector3.yAxis)
end

---------------------------------------------------------------- weapons
-- what he holds. The server writes it on the body as race, weapon, tier and light
local function inHand(): string
	local char = player.Character
	local held = char and char:GetAttribute("Held")
	local id = if type(held) == "string" then string.split(held, ":")[2] else nil
	if id and Items[id] and Items[id].weaponType then
		return id
	end
	local race = Races[tostring(player:GetAttribute("Race"))]
	return if race then race.training else "training_greatsword"
end

-- the ribbon a cut leaves, as a fan of thin plates: beams are not drawn in a picture
local FAN, OPEN = 18, math.rad(80)
local function ribbon(view: ViewportFrame, id: string, hue: Color3)
	local look = ItemModel.look(id)
	local tip = if look and look.edge then look.edge[2] else 4.1
	local deep = tip * 0.4
	for i = 1, FAN do
		local plate = Instance.new("Part")
		plate.Anchored = true
		plate.Material = Enum.Material.Neon
		plate.Color = hue
		plate.Transparency = 0.25 + 0.7 * i / FAN
		plate.Size = Vector3.new(0.03, tip * OPEN / FAN, deep)
		plate.CFrame = CFrame.Angles(OPEN * i / FAN, 0, 0) * CFrame.new(0, 0, deep / 2 - tip)
		plate.Parent = view
	end
end

local function weapon(view: ViewportFrame, id: string, hue: Color3?, turns: boolean?, worn: string?): Shot?
	local item = Items[id]
	local tier = if worn then Relics[worn].side else nil
	for _, piece in ItemModel.build(id, tier, worn) do
		-- the off hand sits beside the main one so both can be seen
		local shift = CFrame.identity
		if piece.left and item.weaponType == "sword_shield" then
			-- turned half round: in the hand the shield's face looks away from the arm, so the camera saw its back
			shift = CFrame.new(0, -1.6, -1) * CFrame.Angles(0, math.pi, 0)
		elseif piece.left then
			shift = CFrame.new(0, -1.5, 0.3)
		end
		piece.part.CFrame = shift * piece.offset
		piece.part.Anchored = true
		if hue and not worn and piece.part.Material == Enum.Material.Neon then
			piece.part.Color = hue
		end
		piece.part.Parent = view
	end
	if hue then
		ribbon(view, id, hue)
	end
	local corners: { Vector3 } = {}
	local low: Vector3, high: Vector3 = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, part in view:GetChildren() do
		if part:IsA("BasePart") then
			for i = 0, 7 do
				local corner = Vector3.new(i % 2 - 0.5, i // 2 % 2 - 0.5, i // 4 - 0.5)
				local at = part.CFrame:PointToWorldSpace(part.Size * corner)
				low, high = low:Min(at), high:Max(at)
				table.insert(corners, at)
			end
		end
	end
	if #corners == 0 then
		return nil
	end
	local middle = low:Lerp(high :: Vector3, 0.5)
	local points: { PictureFit.Vec } = {}
	for i, at in corners do
		local p: Vector3 = at - middle
		points[i] = { p.X, p.Y, p.Z }
	end
	-- round its own length, so it never points at the eye
	local axis = if turns then { 0, 0, 1 } else nil
	local shot = shootFrom(view, middle, Vector3.new(1, 0.12, 0), Vector3.new(0, 1, -1), function(aspect)
		return PictureFit.distance(points, { 1, 0.12, 0 }, { 0, 1, -1 }, FIELD, aspect, axis)
	end)
	shot.axis = Vector3.zAxis
	return shot
end

---------------------------------------------------------------- everything else in a bag
-- a little from above and from the side; art/items/build.py takes its pictures with the same numbers
local FROM = Vector3.new(-0.42, 0.34, -1)
local function prop(view: ViewportFrame, id: string, turns: boolean?): Shot?
	local part = ItemModel.prop(id)
	if not part then
		return nil
	end
	part.CFrame = CFrame.identity
	part.Parent = view
	-- nothing cut off, seen from a little above and all the way round
	local points: { PictureFit.Vec } = {}
	for i = 0, 7 do
		local at = part.Size * Vector3.new(i % 2 - 0.5, i // 2 % 2 - 0.5, i // 4 - 0.5)
		points[i + 1] = { at.X, at.Y, at.Z }
	end
	local axis = if turns then { 0, 1, 0 } else nil
	return shootFrom(view, Vector3.zero, FROM, Vector3.yAxis, function(aspect)
		return PictureFit.distance(points, { FROM.X, FROM.Y, FROM.Z }, { 0, 1, 0 }, FIELD, aspect, axis)
	end)
end

return function(parent: Instance, id: string, props: { [string]: any }, turns: boolean?, worn: string?): ViewportFrame
	props.BackgroundTransparency = 1
	props.Ambient = Color3.fromRGB(170, 170, 185)
	props.LightColor = Color3.fromRGB(255, 246, 230)
	props.LightDirection = LIGHT
	local view = Theme.make("ViewportFrame", props, parent)
	local item = Items[id]
	local shot: Shot? = nil
	if item.kind ~= "weapon" and item.kind ~= "temper" then
		-- what looks at the eye is lit from the front
		view.LightDirection = Vector3.new(0.5, -0.7, 1)
	end
	if worn then
		-- the relic in the form of the weapon that id names
		shot = weapon(view, id, nil, turns, worn)
	elseif item.kind == "outfit" then
		shot = outfit(view, id)
	elseif item.kind == "belt" then
		shot = belt(view, id)
	elseif item.kind == "armour" then
		shot = armour(view, id)
	elseif item.kind == "temper" then
		shot = weapon(view, inHand(), KitDress.rgb(Keepsakes.tempers[id]), turns)
	elseif item.weaponType then
		shot = weapon(view, id, nil, turns)
	else
		shot = prop(view, id, turns)
	end
	if not shot then
		-- no model of its own, so the kind is drawn instead of an empty box
		Glyph.draw(view, GLYPHS[item.kind] or item.weaponType or "star", 34, Theme.soft, Theme.light)
	elseif turns then
		turn(view, shot)
	end
	return view
end
