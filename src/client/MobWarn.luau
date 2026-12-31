--!strict
-- how an attack announces itself: its shape on the ground, a red diamond over the head that also shows at the edge of
-- the screen when the enemy is out of view, and a sound. Red always means the same: get out, roll or block. A gold diamond
-- means: strike it now, before it is done
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Mobs = require(Shared.Data.Mobs)
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local BossVoice = require(script.Parent:WaitForChild("BossVoice"))
local Enemy = require(Shared.Rules.Enemy)
local BossFight = require(Shared.Rules.BossFight)
local WarnShape = require(Shared.Rules.WarnShape)
local GroundMark = require(script.Parent:WaitForChild("GroundMark"))
local RootLane = require(script.Parent:WaitForChild("RootLane"))

local RED = GroundMark.RIM
local DARK = Color3.fromRGB(60, 6, 12)
local EDGE, MOST, ARROW = 54, 3, 70
-- seconds until the word of a turn or a jump behind him is surely here
local LATE = 0.08
-- an arm's attack from further off than this is not meant for you
local NEAR = 40

export type Warning = {
	attack: Mobs.Attack,
	folder: Folder,
	mark: GroundMark.Mark?,
	-- how far a body that runs into people goes in the drawn blow
	length: number,
	-- which of its blows is drawn, 0 for none
	index: number,
	diamond: BillboardGui,
	gem: Frame,
	blow: number,
	-- when the drawn blow began to show
	since: number,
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

-- no guard answers it: the diamond is large, black at its heart and ringed, and stays so for the whole attack
local function barred(attack: Mobs.Attack): boolean
	for _, blow in Enemy.blows(attack) do
		if BossFight.unparryable((blow :: any).answers, attack.guard) then
			return true
		end
	end
	return false
end

local function draw(warning: Warning, length: number, blow: number)
	if warning.attack.plain then
		return
	end
	if warning.mark then
		GroundMark.remove(warning.mark)
		warning.mark = nil
	end
	warning.length, warning.index = length, blow
	if blow == 0 or Enemy.blows(warning.attack)[blow].law then
		return
	end
	local attack = warning.attack
	-- the small ones a guard can throw back are read off the body
	if not BossFight.marked(attack, Enemy.blows(attack)[blow] :: any) then
		return
	end
	local loops = WarnShape.loops(attack, blow, length)
	if #loops > 0 then
		local form = WarnShape.form(attack, blow)
		warning.mark = GroundMark.new(
			warning.folder,
			loops,
			WarnShape.faces(attack, blow, length),
			form,
			if form == "out" then WarnShape.loops(attack, blow, length, WarnShape.double(attack, blow)) else nil,
			if form == "jump" then WarnShape.front(attack, blow, 1) else nil
		)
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
		index = 0,
		diamond = diamond,
		gem = gem(diamond, UDim2.fromScale(0.5, 0.5)),
		blow = blow,
		since = start,
		til = start + (if attack.sweep then attack.sweep.to else attack.hits[#attack.hits] or attack.release),
		head = root.Position,
	}
	-- his pose and the glint on his blade are the warning
	local bars = barred(attack)
	diamond.Enabled = not attack.plain or bars
	if bars then
		diamond.Size = UDim2.fromScale(3.6, 3.6)
		warning.gem.BackgroundColor3 = DARK
		local edge = warning.gem:FindFirstChildOfClass("UIStroke") :: UIStroke
		edge.Color, edge.Thickness = RED, 4
		local ring = gem(diamond, UDim2.fromScale(0.85, 0.85))
		ring.BackgroundTransparency = 1
		local line = ring:FindFirstChildOfClass("UIStroke") :: UIStroke
		line.Color, line.Thickness = RED, 2
	end
	if attack.open then
		warning.gem.BackgroundColor3 = GroundMark.GOLD
	end
	diamond.Parent = folder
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

-- the drawn blow has landed where its mark lies
local function landed(warning: Warning)
	local attack, mark = warning.attack, warning.mark
	if (attack :: any).roots and mark and mark.foot then
		RootLane.burst(attack, warning.index, mark.foot)
	end
end

-- a mark whose blow has landed stays for a blink. broken: it never came
local function leave(folder: Instance, mark: GroundMark.Mark, broken: boolean)
	local foot = mark.foot
	if not foot then
		folder:Destroy()
		return
	end
	local time = if broken then 0.08 else 0.16
	local shown = mark.shown
	task.spawn(function()
		local left = time
		while left > 0 do
			GroundMark.place(mark, foot :: CFrame, 1, shown * left / time)
			left -= task.wait()
		end
		folder:Destroy()
	end)
end

-- the place its next blow lands, on the ground and facing the way of the body, and how far it runs on from there. nil
-- while nobody can know: a leap that has not picked its place, a turn or a jump behind its target still to come
local function spot(attack: Mobs.Attack, from: CFrame, reach: number, aimed: boolean, t: number, blow: number)
	local settled = Enemy.blows(attack)[blow].settled
	if (attack.style == "leap" and not aimed) or (settled > 0 and t < settled + LATE) then
		return nil, 0
	end
	if not aimed and not (attack :: any).moves then
		reach = if attack.travel then attack.travel.distance else 0
	end
	local ahead, right, long = Enemy.landing(attack, blow, reach)
	if not aimed then
		-- the body has gone part of the way already
		local gone, aside = Enemy.moved(attack, t, reach)
		ahead, right = ahead - gone, right - aside
	end
	local at = from * CFrame.new(right, 0, -ahead)
	return at + (GroundMark.floor(at.Position) - at.Position), long
end

-- from: where the attack began once it has aimed, before that the body itself, on the ground and facing its way.
-- quiet: another ring of its own is still on the way to the player, that one comes first
function MobWarn.step(
	warning: Warning,
	from: CFrame,
	reach: number,
	aimed: boolean,
	head: Vector3,
	tall: number,
	now: number,
	start: number,
	quiet: boolean
)
	warning.head = head
	warning.diamond.StudsOffsetWorldSpace = Vector3.new(0, tall, 0)
	-- it swells in at once and beats right before the blow
	local size = 0.5 * math.min(1, (now - start) / 0.12) + (if warning.blow - now < 0.14 then 0.14 else 0)
	warning.gem.Size = UDim2.fromScale(size, size)
	local attack, t = warning.attack, now - start
	local blow = Enemy.nextBlow(attack, t)
	if attack.plain or not blow then
		return
	end
	local foot, long = spot(attack, from, reach, aimed, t, blow)
	local shown = if foot then blow else 0
	if shown ~= warning.index then
		-- the last blow has just landed there
		local old = warning.mark
		if old and warning.index > 0 and t >= Enemy.blows(attack)[warning.index].at then
			landed(warning)
			warning.mark = nil
			local rest = Instance.new("Folder")
			rest.Parent = holder
			old.folder.Parent = rest
			leave(rest, old, false)
		end
		warning.since = now
		draw(warning, long, shown)
	elseif math.abs(long - warning.length) > 0.1 then
		draw(warning, long, shown)
	end
	local mark = warning.mark
	if mark and foot then
		local share = WarnShape.filled(attack, t)
		GroundMark.place(
			mark,
			foot,
			share,
			math.clamp((now - warning.since) / 0.12, 0, 1) * (if quiet and mark.form == "jump" then 0.3 else 1),
			if mark.form == "jump" then WarnShape.front(attack, blow, share) else nil
		)
	end
end

function MobWarn.stop(warning: Warning, done: boolean)
	warning.diamond:Destroy()
	if done then
		landed(warning)
	end
	if warning.mark then
		leave(warning.folder, warning.mark, not done)
	else
		warning.folder:Destroy()
	end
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
