--!nonstrict
--[[
	Flash: the anime layer for fast weapons. Client only, visuals only.

	Flash.afterimage(character, color)          -- call every 2 to 3 frames during a dash
	Flash.streak(fromPosition, toPosition, color)
	Flash.vanish(character, 0.05)               -- hide for a blink, then reappear
	Flash.impactFrame(4)                        -- black and white freeze. One per move at most
	Flash.punch(8, 0.18)                        -- quick FOV zoom, then back

	Flash.run(character, attack, frame, color)  -- or let this read ghosts, blink and impact
	                                               from a Flashy.lua move, once per frame

	Flash.reduced = true turns off impact frames and FOV punches. Put it in settings:
	hard flashes can affect people with photosensitive epilepsy.
]]
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")

local Flash = { reduced = false }

local LIMBS = { "Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }
local hiddenUntil = setmetatable({}, { __mode = "k" })

function Flash.afterimage(character, color, life)
	life = life or 0.28
	for _, name in LIMBS do
		local limb = character:FindFirstChild(name)
		if limb then
			local p = Instance.new("Part")
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			p.CastShadow = false
			p.Material = Enum.Material.Neon
			p.Color = color
			p.Transparency = 0.55
			p.Size = limb.Size
			p.CFrame = limb.CFrame
			p.Parent = workspace
			TweenService:Create(p, TweenInfo.new(life, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
				{ Transparency = 1, Size = limb.Size * 0.85 }):Play()
			Debris:AddItem(p, life + 0.05)
		end
	end
end

function Flash.streak(from, to, color, count)
	local path = to - from
	local length = path.Magnitude
	if length < 0.5 then
		return
	end
	for _ = 1, count or 14 do
		local off = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 3
		local size = length * (0.5 + math.random() * 0.6)
		local start = from + off + path * math.random() * 0.4
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		p.CastShadow = false
		p.Material = Enum.Material.Neon
		p.Color = color
		p.Transparency = 0.25
		p.Size = Vector3.new(0.06, 0.06, size)
		p.CFrame = CFrame.lookAt(start, start + path) * CFrame.new(0, 0, -size / 2)
		p.Parent = workspace
		TweenService:Create(p, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Transparency = 1,
			Size = Vector3.new(0.02, 0.02, size * 0.2),
			CFrame = p.CFrame * CFrame.new(0, 0, -size * 0.4),
		}):Play()
		Debris:AddItem(p, 0.25)
	end
end

function Flash.vanish(character, seconds)
	local until_ = os.clock() + seconds
	local already = hiddenUntil[character]
	hiddenUntil[character] = math.max(already or 0, until_)
	if already then
		return
	end
	local function set(value)
		for _, d in character:GetDescendants() do
			if d:IsA("BasePart") or d:IsA("Decal") then
				d.LocalTransparencyModifier = value
			end
		end
	end
	set(1)
	task.spawn(function()
		while os.clock() < hiddenUntil[character] do
			task.wait()
		end
		hiddenUntil[character] = nil
		set(0)
	end)
end

function Flash.impactFrame(frames)
	if Flash.reduced then
		return
	end
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Saturation, cc.Contrast, cc.Brightness = -1, 6, 0.25
	cc.Parent = Lighting
	task.delay((frames or 4) / 60, function()
		cc:Destroy()
	end)
end

local baseFov
function Flash.punch(amount, seconds)
	if Flash.reduced then
		return
	end
	local camera = workspace.CurrentCamera
	baseFov = baseFov or camera.FieldOfView
	camera.FieldOfView = baseFov - amount
	TweenService:Create(camera, TweenInfo.new(seconds or 0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ FieldOfView = baseFov }):Play()
end

local function inside(ranges, frame)
	for _, r in ranges or {} do
		if frame >= r[1] and frame <= r[2] then
			return true
		end
	end
	return false
end

-- state is a table you keep for the length of one attack: local state = {}
function Flash.run(character, attack, frame, color, state)
	local root = character:FindFirstChild("HumanoidRootPart")
	local torso = character:FindFirstChild("Torso") or root
	local hidden = inside(attack.blink, frame)
	if hidden then
		Flash.vanish(character, 0.03)
	end
	if state.at and (torso.Position - state.at).Magnitude > 1.6 then
		Flash.streak(state.at, torso.Position, color, 8)
	end
	state.at = torso.Position
	if not hidden and inside(attack.ghosts, frame) and frame - (state.ghost or -9) >= 2.5 then
		state.ghost = frame
		Flash.afterimage(character, color)
	end
	for _, f in attack.impact or {} do
		if frame >= f and not state[f] then
			state[f] = true
			Flash.impactFrame(4)
			Flash.punch(9, 0.22)
		end
	end
end

return Flash
