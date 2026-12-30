-- client side of a filming session in the lab. Put into ReplicatedStorage.LabSession (a ModuleScript) in Edit, then
-- after Play has started, on the client: require(game.ReplicatedStorage.LabSession)(_G). Gives press, near, face,
-- unface and goto, and fires a race change when workspace.NextRace is set
return function(G)
	task.wait(5)
	local RunService = game:GetService("RunService")
	local player = game.Players.LocalPlayer
	local Net = require(game.ReplicatedStorage.Shared:FindFirstChild("Net", true))
	Net.event("LabRace"):FireServer("cindren")
	task.wait(3)
	Net.event("LabWeapon"):FireServer("training_greatsword", "iron")
	Net.event("LabFree"):FireServer(true)
	for _, gui in player.PlayerGui:GetChildren() do
		if gui.Name:find("^Lab") then
			gui.Enabled = false
		end
	end
	workspace:SetAttribute("LabTurn", true)
	workspace:SetAttribute("LabFight", false)
	local keys = player.PlayerScripts.Client.Combat.InputContext
	G.press = function(name, time)
		local action = keys:FindFirstChild(name)
		action:Fire(true)
		task.wait(time or 0.05)
		action:Fire(false)
	end
	G.near = function(kind)
		local root = player.Character.HumanoidRootPart
		local best, least = nil, math.huge
		for _, mob in workspace.Mobs:GetChildren() do
			if mob:GetAttribute("Kind") == kind then
				local far = (mob:GetPivot().Position - root.Position).Magnitude
				if far < least then
					best, least = mob, far
				end
			end
		end
		return best, least
	end
	G.unface = function()
		pcall(function()
			RunService:UnbindFromRenderStep("Face")
		end)
	end
	G.face = function(kind, back)
		G.unface()
		back = back or 11
		RunService:BindToRenderStep("Face", 3000, function()
			local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
			local mob = root and G.near(kind)
			if not mob then
				return
			end
			local dir = ((mob:GetPivot().Position - root.Position) * Vector3.new(1, 0, 1)).Unit
			local at = root.Position - dir * back + dir:Cross(Vector3.yAxis) * 4 + Vector3.new(0, back * 0.45, 0)
			workspace.CurrentCamera.CFrame = CFrame.lookAt(at, root.Position + dir * 6 + Vector3.yAxis)
		end)
	end
	G.goto = function(kind, dist, time)
		local human = player.Character.Humanoid
		for _ = 1, (time or 8) * 5 do
			local mob, far = G.near(kind)
			if not mob then
				return
			end
			if far < dist then
				human:MoveTo(player.Character:GetPivot().Position)
				return
			end
			human:MoveTo(mob:GetPivot().Position)
			task.wait(0.2)
		end
	end
	workspace:GetAttributeChangedSignal("NextRace"):Connect(function()
		local race = workspace:GetAttribute("NextRace")
		if race then
			Net.event("LabRace"):FireServer(race)
			task.wait(3.5)
			G.press("Attack")
			task.wait(0.5)
			G.press("Attack")
		end
	end)
	return "ok"
end
