--!nonstrict
--[[
	HitFeel: weight for heavy hits. Client only.

	HitFeel.shake(0.35, 0.25)            -- studs, seconds
	HitFeel.freeze({ track1, track2 }, 6) -- hitstop on AnimationTracks, in 60 fps frames
	HitFeel.slam(hitPosition, 6)         -- ring of ground chunks plus dust, radius in studs
	For attacks played with PoseKit.play use handle:hitstop(frames) instead of freeze.
]]
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local HitFeel = {}
local shakeId = 0

function HitFeel.shake(amount, seconds)
	shakeId += 1
	local name, t = "HitFeelShake" .. shakeId, 0
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 1, function(dt)
		t += dt
		if t >= seconds then
			RunService:UnbindFromRenderStep(name)
			return
		end
		local k = amount * (1 - t / seconds) ^ 2
		workspace.CurrentCamera.CFrame *= CFrame.new(
			math.noise(t * 28, 0.5) * 2 * k, math.noise(0.5, t * 28) * 2 * k, 0)
	end)
end

function HitFeel.freeze(tracks, frames)
	local speeds = {}
	for _, track in tracks do
		speeds[track] = track.Speed
		track:AdjustSpeed(0.05)
	end
	task.delay(frames / 60, function()
		for track, speed in speeds do
			if track.IsPlaying then
				track:AdjustSpeed(speed)
			end
		end
	end)
end

-- rayParams should ignore characters and other effects.
function HitFeel.slam(position, radius, rayParams)
	local down = Vector3.new(0, -12, 0)
	local centre = workspace:Raycast(position + Vector3.new(0, 4, 0), down, rayParams)
	if not centre then
		return
	end
	local count = 12
	for i = 1, count do
		local a = i / count * math.pi * 2 + (math.random() - 0.5) * 0.3
		local out = Vector3.new(math.cos(a), 0, math.sin(a))
		local spot = centre.Position + out * radius * (0.75 + math.random() * 0.3)
		local hit = workspace:Raycast(spot + Vector3.new(0, 4, 0), down, rayParams)
		if hit then
			local size = 0.7 + math.random() * 0.8
			local rock = Instance.new("Part")
			rock.Anchored, rock.CanCollide, rock.CanQuery, rock.CanTouch = true, false, false, false
			rock.Size = Vector3.new(size * 1.4, size * 1.6, size)
			rock.Material = hit.Material
			rock.Color = if hit.Instance:IsA("Terrain")
				then hit.Instance:GetMaterialColor(hit.Material)
				else hit.Instance.Color
			-- leaning outward, starting below the surface
			local up = CFrame.lookAt(hit.Position, hit.Position + out)
				* CFrame.Angles(-math.rad(25 + math.random() * 20), 0, 0)
			rock.CFrame = up * CFrame.new(0, -size, 0)
			rock.Parent = workspace
			TweenService:Create(rock, TweenInfo.new(0.07, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
				{ CFrame = up }):Play()
			task.delay(0.9 + math.random() * 0.3, function()
				TweenService:Create(rock, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
					{ CFrame = up * CFrame.new(0, -size * 2, 0) }):Play()
			end)
			Debris:AddItem(rock, 2)
		end
	end

	local anchor = Instance.new("Attachment")
	anchor.WorldPosition = centre.Position
	anchor.Parent = workspace.Terrain
	local dust = Instance.new("ParticleEmitter")
	dust.Texture = "rbxasset://textures/particles/smoke_main.dds"
	dust.Color = ColorSequence.new(Color3.fromRGB(170, 160, 145))
	dust.Transparency = NumberSequence.new(0.55, 1)
	dust.Size = NumberSequence.new(1.5, 5)
	dust.Lifetime = NumberRange.new(0.4, 0.8)
	dust.Speed = NumberRange.new(14, 22)
	dust.Drag = 6
	dust.SpreadAngle = Vector2.new(180, 8)
	dust.EmissionDirection = Enum.NormalId.Front
	dust.Rate = 0
	dust.Parent = anchor
	dust:Emit(26)
	Debris:AddItem(anchor, 1.5)
end

return HitFeel
