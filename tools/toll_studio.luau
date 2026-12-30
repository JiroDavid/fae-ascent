-- Run in Studio's command bar in the game place, after the ids are typed into src/shared/Data/TollKit.luau.
-- Makes ServerStorage.TollKit, the road band's camp pieces with their SurfaceAppearance, then save the place.
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")
local Data = require(game:GetService("ReplicatedStorage").Shared.Data.TollKit)

local function id(n: number): string
	return "rbxassetid://" .. n
end

assert(Data.model ~= 0 and Data.maps.color ~= 0, "type the ids into Data/TollKit first")
local loaded = InsertService:LoadAsset(Data.model)
local old = ServerStorage:FindFirstChild("TollKit")
if old then
	old:Destroy()
end
local stash = Instance.new("Folder")
stash.Name = "TollKit"
local count = 0
for _, d in loaded:GetDescendants() do
	local data = if d:IsA("MeshPart") then (Data.pieces :: any)[d.Name] else nil
	if not data then
		continue
	end
	local part = d:Clone() :: MeshPart
	part.Anchored, part.CanCollide = true, false
	part.Size = data.size
	for _, child in part:GetChildren() do
		child:Destroy()
	end
	if part.Name == "TLampGlow" then
		part.TextureID, part.Material, part.Color = "", Enum.Material.Neon, Color3.fromRGB(240, 172, 100)
	else
		local look = Instance.new("SurfaceAppearance")
		look.ColorMap, look.NormalMap = id(Data.maps.color), id(Data.maps.normal)
		look.RoughnessMap, look.MetalnessMap = id(Data.maps.rough), id(Data.maps.metal)
		look.Parent = part
	end
	part.Parent = stash
	count += 1
end
loaded:Destroy()
stash.Parent = ServerStorage
print(`TollKit: {count} pieces`)
