--!strict
-- takes the game's own screen away for a scene (the ferry, the last blow on a boss) and gives it back. Whoever shows or
-- hides his part meanwhile is remembered and gets his way at the end. One scene at a time: the first one keeps it
local Players = game:GetService("Players")

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
local ScreenClear = {}

type Away = { want: boolean, link: RBXScriptConnection }
local away: { [ScreenGui]: Away } = {}
local holder: string? = nil
local coming: RBXScriptConnection? = nil

-- keep: names of the screens that stay
function ScreenClear.hide(who: string, keep: { [string]: boolean })
	if holder then
		return
	end
	holder = who
	local function one(gui: Instance)
		if not gui:IsA("ScreenGui") or keep[gui.Name] or away[gui] then
			return
		end
		local entry: any = { want = gui.Enabled }
		away[gui] = entry
		gui.Enabled = false
		entry.link = gui:GetPropertyChangedSignal("Enabled"):Connect(function()
			if away[gui] == entry and gui.Enabled then
				entry.want = true
				gui.Enabled = false
			end
		end)
	end
	for _, gui in playerGui:GetChildren() do
		one(gui)
	end
	coming = playerGui.ChildAdded:Connect(one)
end

-- how the owner of a screen shows and hides it. Off while it is away gives no signal, it is off already, so without this
-- it would come back at the end of the scene
function ScreenClear.set(gui: ScreenGui, on: boolean)
	local entry = away[gui]
	if entry then
		entry.want = on
	else
		gui.Enabled = on
	end
end

-- while a scene has the screen nobody would see what is said on it
function ScreenClear.busy(): boolean
	return holder ~= nil
end

function ScreenClear.show(who: string)
	if holder ~= who then
		return
	end
	holder = nil
	if coming then
		coming:Disconnect()
		coming = nil
	end
	local back = away
	away = {}
	for gui, entry in back do
		entry.link:Disconnect()
		-- somebody may have shown it in this very frame, and his signal is still on its way
		gui.Enabled = entry.want or gui.Enabled
	end
end

return ScreenClear
