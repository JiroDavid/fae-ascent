--!strict
-- a seat only seats a player who asks: brushing past does nothing, the Sit prompt does
local ProximityPromptService = game:GetService("ProximityPromptService")

local Features = require(game:GetService("ReplicatedStorage").Shared.Features)

local SeatService = {}

-- E is a skill in a fight, a chair must not take it. The pad's X is one too, client/PadKeys shares it out
local function key(prompt: ProximityPrompt)
	if Features.Combat then
		prompt.KeyboardKeyCode = Enum.KeyCode.L
	end
	prompt.GamepadKeyCode = Enum.KeyCode.ButtonX
end

local function intent(seat: Instance)
	if not seat:IsA("Seat") then
		return
	end
	local old = seat:FindFirstChild("SitPrompt")
	if old then
		if old:IsA("ProximityPrompt") then
			key(old)
		end
		return
	end
	local s = seat :: Seat
	s.CanTouch = false
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "SitPrompt"
	prompt.ActionText = "Sit"
	prompt.MaxActivationDistance = 5
	prompt.RequiresLineOfSight = false
	key(prompt)
	prompt.Parent = seat
end

function SeatService.start()
	for _, d in workspace:GetDescendants() do
		intent(d)
	end
	workspace.DescendantAdded:Connect(intent)
	ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt, player: Player)
		if prompt.Name ~= "SitPrompt" then
			return
		end
		local seat = prompt.Parent
		if not seat or not seat:IsA("Seat") or seat.Occupant then
			return
		end
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not humanoid or humanoid.Health <= 0 or not root then
			return
		end
		-- written so that NaN fails it too
		if not ((root.Position - seat.Position).Magnitude <= prompt.MaxActivationDistance + 4) then
			return
		end
		seat:Sit(humanoid)
	end)
end

return SeatService
