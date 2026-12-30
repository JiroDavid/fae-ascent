--!strict
-- the throne of a boss who has one (Aurel). It stands behind him while he sleeps. As he rises a line of light opens
-- across its back, it breaks from its footing, sinks and stays leaning there for the whole fight. MobView asks once a
-- frame. It stays in one piece: its mesh is many stones pushed into each other, and the engine's solid modelling turns
-- that into a plain block
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BossKeep = require(ReplicatedStorage:WaitForChild("Shared").Rules.BossKeep)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local MobBeats = require(script.Parent:WaitForChild("MobBeats"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

export type Seat = {
	whole: BasePart,
	-- the dark joint the blade has left across the back
	scar: BasePart,
	-- nobody walks into the stones, where the lens would stand in the dark with him. A plain box, the hull of the mesh
	-- has corners to hang on
	block: BasePart,
	-- where it stands, on the ground, facing his way
	home: CFrame?,
	landed: boolean,
	lit: boolean,
}

local BossSeat = {}

-- he stands this far before it
local BEHIND = 1.6
-- the cut across the back, from the middle of the mesh, and how it leans
local CUT = CFrame.new(0, 0.55, 1.05) * CFrame.Angles(0, 0, math.rad(24))
local WIDE = 2.4
-- seconds after the line: it gives way, it lies as it stays
local GIVES, LIES = 0.3, 0.95
-- how it stays: sunk, leaning back and to the side the cut runs down to
local SUNK, BACK, OVER = 0.75, math.rad(9), math.rad(15)
local LINE, DUST = Color3.fromRGB(236, 240, 246), Color3.fromRGB(172, 162, 144)

-- not in the body of its owner: what stands across the hall must not count as a part of him, for the camera or a blow
local function folder(): Instance
	local found = workspace:FindFirstChild("BossSeats")
	if not found then
		found = Instance.new("Folder")
		found.Name = "BossSeats"
		found.Parent = workspace
	end
	return found :: Instance
end

function BossSeat.new(kind: string): Seat?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local mobs = meshes and meshes:FindFirstChild("Mobs")
	local template = mobs and mobs:FindFirstChild(`{kind}_Seat`)
	if not template or not template:IsA("BasePart") then
		return nil
	end
	local whole = template:Clone()
	whole.Name = "Seat"
	whole.Anchored, whole.CanCollide, whole.CanQuery, whole.CanTouch = true, false, false, false
	local scar = Instance.new("Part")
	scar.Name, scar.Size = "SeatCut", Vector3.new(WIDE, 0.07, 0.42)
	scar.Color, scar.Material = Color3.fromRGB(16, 18, 18), Enum.Material.Slate
	scar.Anchored, scar.CanCollide, scar.CanQuery, scar.CanTouch, scar.CastShadow = true, false, false, false, false
	local box = BossKeep.seat(BEHIND, whole.Size.X, whole.Size.Y, whole.Size.Z)
	local block = Instance.new("Part")
	block.Name, block.Size, block.Transparency = "BossKeep", Vector3.new(box.wide, box.tall, box.deep), 1
	block.Anchored, block.CanTouch, block.CastShadow = true, false, false
	block.CustomPhysicalProperties = PhysicalProperties.new(1, 0, 0, 100, 1)
	block:AddTag("NoClimb")
	-- CameraClear finds the block with its rays and fades what it is a part of
	block.Parent = whole
	return { block = block, whole = whole, scar = scar, home = nil, landed = false, lit = false }
end

-- he is at home or waking. foot: where he stands
function BossSeat.stand(seat: Seat, foot: CFrame)
	local home = foot * CFrame.new(0, 0, BEHIND)
	seat.home = home
	seat.whole.CFrame = home * CFrame.new(0, seat.whole.Size.Y / 2, 0)
	seat.block.CFrame = seat.whole.CFrame
	if not seat.whole.Parent then
		seat.whole.Parent = folder()
	end
end

-- since: seconds after the cut
function BossSeat.cut(seat: Seat, since: number)
	local home = seat.home
	if not home or seat.landed then
		return
	end
	local whole = seat.whole
	local size = whole.Size
	if not seat.lit then
		seat.lit = true
		seat.scar.Parent = folder()
		if since < 0.5 then
			local cut = whole.CFrame * CUT
			-- one before the back and one behind it, so the light is seen from both sides
			for _, z in { -0.35, 0.35 } do
				local a, b = cut * CFrame.new(-WIDE / 2 - 0.3, 0, z), cut * CFrame.new(WIDE / 2 + 0.3, 0, z)
				Fx.line(a.Position, b.Position, 0.16, LINE, 0.7)
			end
			Fx.wisps(cut.Position, DUST, 6, 0.8, 0.5)
			Sfx.play("block_perfect", { at = cut.Position, volume = 0.45 })
		end
	end
	local x = math.clamp((since - GIVES) / (LIES - GIVES), 0, 1)
	-- slowly out of its place, then all at once
	local e = x ^ 2.4
	whole.CFrame = home
		* CFrame.new(-0.35 * e, -SUNK * e, 0.3 * e)
		* CFrame.Angles(BACK * e, 0, OVER * e)
		* CFrame.new(0, size.Y / 2, 0)
	seat.scar.CFrame = whole.CFrame * CUT
	if x >= 1 then
		seat.landed = true
		if since < LIES + 0.5 then
			for _, side in { -1.5, 1.5 } do
				MobBeats.puff((home * CFrame.new(side, 0, 0.3)).Position, 3.4, 7)
			end
			Fx.wisps((whole.CFrame * CUT).Position, DUST, 8, 1, -1)
			Sfx.play("slam", { at = home.Position, volume = 0.7, pitch = 0.85 })
		end
	end
end

-- it goes with him
function BossSeat.fade(seat: Seat, x: number)
	seat.whole.Transparency, seat.scar.Transparency = math.clamp(x, 0, 1), math.clamp(x, 0, 1)
	seat.block.CanCollide = x < 1
end

function BossSeat.forget(seat: Seat)
	seat.whole:Destroy()
	seat.scar:Destroy()
end

return BossSeat
