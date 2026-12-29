--!strict
-- the coins in the title line of a counter. They run to their new number instead of jumping
local RunService = game:GetService("RunService")
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local Purse = {}
-- seconds, as long as a button gives its answer
Purse.TIME = 0.38

function Purse.new(sheet: Screens.Sheet): (coins: number) -> ()
	local label = Theme.text(sheet.head, {
		Name = "Purse",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -40, 0, 0),
		Size = UDim2.new(0, 100, 1, -8),
		TextColor3 = Theme.soft,
		TextSize = 16,
		TextXAlignment = Enum.TextXAlignment.Right,
	})
	local shown: number? = nil
	local goal: number? = nil
	local running: RBXScriptConnection? = nil
	local function write(coins: number)
		shown, label.Text = coins, `{coins} coins`
	end
	local function stop()
		if running then
			running:Disconnect()
			running = nil
		end
	end
	return function(coins: number)
		if coins == goal then
			return
		end
		goal = coins
		stop()
		local from = shown
		if from == nil or Theme.calm() or not sheet.window.Visible then
			write(coins)
			return
		end
		local start = os.clock()
		running = RunService.PreRender:Connect(function()
			local done = math.min(1, (os.clock() - start) / Purse.TIME)
			write(math.floor(from + (coins - from) * done + 0.5))
			if done == 1 then
				stop()
			end
		end)
	end
end

return Purse
