--!nonstrict
local RunService = game:GetService("RunService")
local frogs = workspace:WaitForChild("SakuraDojo"):WaitForChild("Frogs")

local function live(frog: MeshPart)
	local home = frog.Position
	local size = frog.Size
	local yaw = math.random() * math.pi * 2
	local function animate(duration: number, step: (number) -> ())
		local t = 0
		while t < duration do
			t += RunService.Heartbeat:Wait()
			step(math.min(t / duration, 1))
		end
	end
	local function hop(to: Vector3, height: number)
		local from = frog.Position
		local flat = (to - from) * Vector3.new(1, 0, 1)
		if flat.Magnitude > 0.05 then
			yaw = math.atan2(-flat.X, -flat.Z)
		end
		animate(0.34, function(a)
			frog.CFrame = CFrame.new(from:Lerp(to, a) + Vector3.new(0, math.sin(a * math.pi) * height, 0))
				* CFrame.Angles(0, yaw, 0)
				* CFrame.Angles(math.cos(a * math.pi) * 0.35, 0, 0)
		end)
	end
	while frog.Parent do
		task.wait(math.random(8, 35) / 10)
		local roll = math.random()
		if roll < 0.55 then
			local target = home + Vector3.new(math.random(-40, 40) / 10, 0, math.random(-40, 40) / 10)
			local start = frog.Position
			for i = 1, 3 do
				hop(start:Lerp(target, i / 3), 0.9)
				task.wait(0.08)
			end
		elseif roll < 0.75 then
			animate(0.5, function(a)
				local s = math.sin(a * math.pi * 3) * 0.18 * (1 - a)
				frog.Size = size * Vector3.new(1 + s, 1 - s, 1 + s)
			end)
			frog.Size = size
		elseif roll < 0.9 then
			local from = frog.Position
			animate(0.6, function(a)
				frog.CFrame = CFrame.new(from + Vector3.new(0, math.sin(a * math.pi) * 3, 0))
					* CFrame.Angles(0, yaw + a * math.pi * 2, 0)
			end)
		else
			local from = frog.CFrame
			animate(1.2, function(a)
				frog.CFrame = from * CFrame.Angles(0, 0, math.sin(a * math.pi * 4) * 0.25)
			end)
		end
	end
end

for _, frog in frogs:GetChildren() do
	task.spawn(live, frog :: MeshPart)
end
