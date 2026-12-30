--!strict
-- lab only: every creature of Data/Creatures that has its templates stands here in its rest pose, with its name, on a
-- plain floor with a warm and a cool light. workspace:SetAttribute("LabGoTo", "gallery") is not needed: walk east
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Creatures = require(ReplicatedStorage.Shared.Data.Creatures)

-- the stage for one creature and its clips is drawn by client/LabStage. Its switches are set here so that they show
-- among the properties of Workspace
for name, value in { LabStage = "", LabClip = "", LabStageSpeed = 1, LabRepeat = false, LabPhase = 1, LabHide = "" } do
	if workspace:GetAttribute(name) == nil then
		workspace:SetAttribute(name, value)
	end
end

local AT = CFrame.new(190, 0, -40)
local GAP = 24

local function plain(name: string, size: Vector3, at: CFrame, color: Color3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name, part.Size, part.CFrame, part.Color = name, size, at, color
	part.Anchored, part.Material = true, Enum.Material.Slate
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

local function at3(c: { number }): CFrame
	return CFrame.new(c[1], c[2], c[3]) * CFrame.Angles(math.rad(c[4] or 0), math.rad(c[5] or 0), math.rad(c[6] or 0))
end

-- spots: from the floor up, front to -Z
local function stand(kind: string, stands: number, mobs: Instance, foot: CFrame, parent: Instance): boolean
	local module = ReplicatedStorage.Shared.Data.MobRigs:FindFirstChild(kind)
	if not (module and module:IsA("ModuleScript")) then
		return false
	end
	local rig = (require :: any)(module)
	local places: { [string]: CFrame } = { HumanoidRootPart = foot * CFrame.new(0, stands, 0) }
	-- a joint may come before the one it hangs on
	for _ = 1, #rig.joints do
		local open = false
		for _, joint in rig.joints do
			if places[joint.part0] and not places[joint.part1] then
				places[joint.part1] = places[joint.part0] * at3(joint.c0) * at3(joint.c1):Inverse()
			elseif not places[joint.part1] then
				open = true
			end
		end
		if not open then
			break
		end
	end
	local model = Instance.new("Model")
	model.Name = kind
	for _, spec in rig.parts do
		local source = spec.mesh and mobs:FindFirstChild(spec.mesh)
		local place = places[spec.name]
		if source and source:IsA("MeshPart") and place then
			local part = source:Clone()
			part.Anchored, part.CFrame = true, place
			part.Parent = model
		end
	end
	model.Parent = parent
	return #model:GetChildren() > 0
end

local meshes = ReplicatedStorage:WaitForChild("Meshes")
local mobs = meshes:WaitForChild("Mobs")
local kinds: { string } = {}
for kind, creature in Creatures do
	if creature.model ~= 0 then
		table.insert(kinds, kind)
	end
end
table.sort(kinds, function(a, b)
	return Creatures[a].stand < Creatures[b].stand
end)
if #kinds > 0 then
	local folder = Instance.new("Folder")
	folder.Name = "Gallery"
	local long = #kinds * GAP
	plain("Floor", Vector3.new(44, 1, long + 12), AT * CFrame.new(0, -0.4, 0), Color3.fromRGB(112, 108, 102), folder)
	for i, kind in kinds do
		-- they look west, towards whoever comes from the lab
		local foot = AT * CFrame.new(6, 0.1, (i - (#kinds + 1) / 2) * GAP) * CFrame.Angles(0, math.rad(90), 0)
		if not stand(kind, Creatures[kind].stand, mobs, foot, folder) then
			warn(`Gallery: {kind} has no templates or no rig`)
			continue
		end
		local post =
			plain("Sign", Vector3.new(0.4, 2.4, 0.4), foot * CFrame.new(7, 1.2, -6), Color3.fromRGB(70, 56, 44), folder)
		local gui = Instance.new("BillboardGui")
		gui.Size, gui.StudsOffset, gui.MaxDistance = UDim2.fromScale(9, 1.8), Vector3.new(0, 2.2, 0), 70
		local text = Instance.new("TextLabel")
		text.Size, text.BackgroundTransparency = UDim2.fromScale(1, 1), 1
		text.TextScaled, text.Text = true, Creatures[kind].name
		text.Font, text.TextColor3 = Enum.Font.Oswald, Color3.fromRGB(238, 230, 212)
		text.TextStrokeTransparency = 0.4
		text.Parent = gui
		gui.Parent = post
		-- one the size of a player beside it
		plain("Player", Vector3.new(2, 5, 1), foot * CFrame.new(-7, 2.5, -4), Color3.fromRGB(150, 152, 160), folder)
	end
	folder.Parent = workspace
end
