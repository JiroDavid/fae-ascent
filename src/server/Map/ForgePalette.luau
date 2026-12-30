--!strict
-- the Forge burns in its own ember and copper. The baked place still holds violet runes and crystals from an older
-- build of the kit, so they are recoloured as the server starts (the builders themselves no longer make any)
local ForgePalette = {}

local ROOTS = { "ForgeVibe", "ForgeDock" }
local EMBER = Color3.fromRGB(240, 118, 44)
local COPPER = Color3.fromRGB(214, 128, 72)
local GLOW = Color3.fromRGB(255, 150, 80)

function ForgePalette.violet(c: Color3): boolean
	local hue, saturation, value = c:ToHSV()
	return hue >= 245 / 360 and hue <= 330 / 360 and saturation > 0.25 and value > 0.35
end

local function recolour(d: Instance): boolean
	if d:IsA("BasePart") then
		if d.Material == Enum.Material.Neon and ForgePalette.violet(d.Color) then
			d.Color = if d.Name == "Crystal" then COPPER else EMBER
			return true
		end
	elseif d:IsA("PointLight") or d:IsA("SpotLight") or d:IsA("SurfaceLight") then
		if ForgePalette.violet(d.Color) then
			d.Color = GLOW
			return true
		end
	elseif d:IsA("ParticleEmitter") or d:IsA("Beam") then
		if ForgePalette.violet(d.Color.Keypoints[1].Value) then
			d.Color = ColorSequence.new(GLOW, COPPER)
			return true
		end
	end
	return false
end

function ForgePalette.run(): number
	local changed = 0
	for _, name in ROOTS do
		local root = workspace:FindFirstChild(name)
		if root then
			for i, d in root:GetDescendants() do
				if recolour(d) then
					changed += 1
				end
				if i % 20000 == 0 then
					task.wait()
				end
			end
		end
	end
	return changed
end

return ForgePalette
