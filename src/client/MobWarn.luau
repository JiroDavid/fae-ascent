--!strict
-- how an attack announces itself: its shape on the ground, a red diamond over the head that also shows at the edge of
-- the screen when the enemy is out of view, and a sound. Red always means the same: get out, roll or block. A gold diamond
-- means: strike it now, before it is done
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Mobs = require(Shared.Data.Mobs)
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local BossVoice = require(script.Parent:WaitForChild("BossVoice"))
local BossFight = require(Shared.Rules.BossFight)
local WarnShape = require(Shared.Rules.WarnShape)
local GroundMark = require(script.Parent:WaitForChild("GroundMark"))

local RED = GroundMark.RIM
local DARK = Color3.fromRGB(60, 6, 12)
local EDGE, MOST, ARROW = 54, 3, 70
-- an arm's attack from further off than this is not meant for you
local NEAR = 40

export type Warning = {
	attack: Mobs.Attack,
	folder: Folder,
	mark: GroundMark.Mark?,
	length: number,
	-- which of its blows is drawn
	index: number,
	diamond: BillboardGui,
	gem: Frame,
	blow: number,
	til: number,
	head: Vector3,
}

local MobWarn = {}
local holder: Folder
local screen: ScreenGui
local arrows: { Frame } = {}

local function gem(parent: Instance, size: UDim2): Frame
	local frame = Instance.new("Frame")
	frame.AnchorPoint, frame.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	frame.Size, frame.Rotation = size, 45
	frame.BackgroundColor3, frame.BorderSizePixel = RED, 0
	local edge = Instance.new("UIStroke")
	edge.Color, edge.Thickness = DARK, 2
	edge.Parent = frame
	frame.Parent = parent
	return frame
end

function MobWarn.start()
	holder = Instance.new("Folder")
	holder.Name = "MobWarnings"
	holder.Parent = workspace
	screen = Instance.new("ScreenGui")
	screen.Name = "MobWarnings"
	screen.ResetOnSpawn, screen.IgnoreGuiInset, screen.DisplayOrder = false, true, 5
	screen.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	for i = 1, MOST do
		arrows[i] = gem(screen, UDim2.fromOffset(20, 20))
		arrows[i].Visible = false
	end
end

-- length: how far the body will travel, known once it has aimed
local function draw(warning: Warning, length: number, blow: number)
	if warning.attack.plain then
		return
	end
	if warning.mark then
		GroundMark.remove(warning.mark)
		warning.mark = nil
	end
	warning.length, warning.index = length, blow
	local loops = WarnShape.loops(warning.attack, length, blow)
	if #loops > 0 then
		warning.mark = GroundMark.new(warning.folder, loops, WarnShape.faces(warning.attack, length, blow))
	end
end

function MobWarn.new(attack: Mobs.Attack, start: number, root: BasePart): Warning
	local folder = Instance.new("Folder")
	folder.Parent = holder
	local diamond = Instance.new("BillboardGui")
	diamond.Size, diamond.AlwaysOnTop, diamond.LightInfluence = UDim2.fromScale(2.4, 2.4), true, 0
	diamond.MaxDistance = 140
	diamond.Adornee = root
	local blow = start + (attack.hits[1] or attack.release)
	local warning: Warning = {
		attack = attack,
		folder = folder,
		mark = nil,
		length = 0,
		index = 1,
		diamond = diamond,
		gem = gem(diamond, UDim2.fromScale(0.5, 0.5)),
		blow = blow,
		til = start + (if attack.sweep then attack.sweep.to else attack.hits[#attack.hits] or attack.release),
		head = root.Position,
	}
	-- his pose and the glint on his blade are the warning
	diamond.Enabled = not attack.plain
	if attack.open then
		warning.gem.BackgroundColor3 = GroundMark.GOLD
	end
	diamond.Parent = folder
	-- a leap only shows where it comes down once it has picked the place
	if attack.style ~= "leap" then
		local moves = (attack :: any).moves
		local far = if moves
			then BossFight.offset(moves, attack.duration, 1)
			elseif attack.travel then attack.travel.distance
			else 0
		draw(warning, far, 1)
	end
	local owner = Mobs[(root.Parent :: Instance):GetAttribute("Kind") :: any]
	local what = if attack.style == "ranged" then "ranged" else attack.blow
	-- a creature with sounds of its own warns with them (client/BossVoice)
	if not BossVoice.covers((root.Parent :: Instance):GetAttribute("Kind") :: any or "") then
		Sfx.play(if owner and owner.boss and what == "heavy" then "warn_boss" else `warn_{what}`, { at = root })
	end
	local camera = workspace.CurrentCamera
	local char = Players.LocalPlayer.Character
	local me = if char then char:GetPivot().Position else camera.CFrame.Position
	local _, seen = camera:WorldToViewportPoint(root.Position)
	local reach = if what == "ranged" then ARROW else NEAR
	if not seen and (root.Position - me).Magnitude < reach then
		Sfx.play("warn_behind", { at = root, pitch = 1.3 })
	end
	return warning
end

-- it has aimed: the place on the ground is final
function MobWarn.aimed(warning: Warning, length: number)
	draw(warning, length, warning.index)
end

-- foot: where the attack starts from, on the ground, facing its way
function MobWarn.step(warning: Warning, foot: CFrame, head: Vector3, tall: number, now: number, start: number)
	warning.head = head
	warning.diamond.StudsOffsetWorldSpace = Vector3.new(0, tall, 0)
	-- it swells in at once and beats right before the blow
	local size = 0.5 * math.min(1, (now - start) / 0.12) + (if warning.blow - now < 0.14 then 0.14 else 0)
	warning.gem.Size = UDim2.fromScale(size, size)
	local shape = warning.attack.shape
	if (shape.kind == "strip" and shape.turn) or (warning.attack :: any).strikes then
		-- the next lanes lie where the gaps were
		local blow = 1
		for i, hit in warning.attack.hits do
			if now - start > hit then
				blow = math.min(i + 1, #warning.attack.hits)
			end
		end
		if blow ~= warning.index then
			draw(warning, warning.length, blow)
		end
	end
	local mark = warning.mark
	if mark then
		local share = WarnShape.filled(warning.attack, now - start)
		GroundMark.place(mark, foot, share, math.clamp((now - start) / 0.12, 0, 1))
	end
end

function MobWarn.stop(warning: Warning, landed: boolean)
	warning.diamond:Destroy()
	local mark = warning.mark
	if not mark or not mark.foot then
		warning.folder:Destroy()
		return
	end
	local foot, time = mark.foot :: CFrame, if landed then 0.16 else 0.08
	task.spawn(function()
		local left = time
		while left > 0 do
			GroundMark.place(mark, foot, 1, left / time)
			left -= task.wait()
		end
		warning.folder:Destroy()
	end)
end

-- diamonds at the edge of the screen for attackers out of view, the next blow first
function MobWarn.edges(list: { Warning }, now: number)
	local camera = workspace.CurrentCamera
	local view = camera.ViewportSize
	local char = Players.LocalPlayer.Character
	local me = if char then char:GetPivot().Position else camera.CFrame.Position
	local hidden: { Warning } = {}
	for _, warning in list do
		local _, seen = camera:WorldToViewportPoint(warning.head)
		if not seen and now < warning.til and (warning.head - me).Magnitude < ARROW then
			table.insert(hidden, warning)
		end
	end
	table.sort(hidden, function(a, b)
		return (a.blow :: number) < (b.blow :: number)
	end)
	for i, arrow in arrows do
		local warning = hidden[i]
		arrow.Visible = warning ~= nil
		if warning then
			-- from the space of the camera: a point behind it comes back mirrored from WorldToViewportPoint
			local rel = camera.CFrame:PointToObjectSpace(warning.head)
			local x, y = rel.X, -rel.Y
			if math.abs(x) < 1e-3 and math.abs(y) < 1e-3 then
				y = 1
			end
			local wide, high = view.X / 2 - EDGE, view.Y / 2 - EDGE
			if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
				-- most likely a television, which may hide 5% on every side. 22 is half of a large diamond
				wide = math.min(wide, view.X * 0.45 - 22)
				high = math.min(high, view.Y * 0.45 - 22)
			end
			local k = math.min(wide / math.max(math.abs(x), 1e-6), high / math.max(math.abs(y), 1e-6))
			arrow.Position = UDim2.fromOffset(view.X / 2 + x * k, view.Y / 2 + y * k)
			local beat = if warning.blow - now < 0.2 then 30 else 20
			arrow.Size = UDim2.fromOffset(beat, beat)
		end
	end
end

return MobWarn
