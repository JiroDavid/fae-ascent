--!strict
-- the one owner of the sky and grade: time of day from the server clock, a grade per homeland blended by distance,
-- then the weather on top. Other scripts read Lighting attributes Night, Dark, Rain, Spring and W<Zone> instead of writing light.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Rules = ReplicatedStorage:WaitForChild("Shared").Rules
local DayCycle = require(Rules.DayCycle)
local Weather = require(Rules.Weather)
local Film = require(Rules.Film)
local Polish = require(Rules.Polish)
local LookBlend = require(script.Parent:WaitForChild("LookBlend"))

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- one of each effect; extra copies left in the place (DojoBloom, DojoDOF...) are switched off so they never stack
local function own(class: string, parent: Instance): any
	local keep: Instance? = nil
	for _, child in parent:GetChildren() do
		if child.ClassName == class then
			if not keep then
				keep = child
			elseif child:IsA("PostEffect") then
				child.Enabled = false
			end
		end
	end
	if not keep then
		local made = Instance.new(class)
		made.Parent = parent
		keep = made
	end
	return keep
end
local air = own("Atmosphere", Lighting)
local bloom = own("BloomEffect", Lighting)
local grade = own("ColorCorrectionEffect", Lighting)
local rays = own("SunRaysEffect", Lighting)
local focus = own("DepthOfFieldEffect", Lighting)
local clouds = own("Clouds", workspace.Terrain)
local sky = Lighting:FindFirstChildOfClass("Sky")
focus.Enabled = false
bloom.Enabled, grade.Enabled, rays.Enabled = true, true, true
if sky then
	sky.MoonAngularSize = 13
end

local last: { [Instance]: { [string]: any } } = {}
local function put(target: any, name: string, value: any)
	local seen = last[target]
	if not seen then
		seen = {}
		last[target] = seen
	end
	local old = seen[name]
	if old ~= nil then
		if typeof(value) == "number" then
			if math.abs(old - value) < 1e-4 then
				return
			end
		elseif typeof(value) == "Color3" then
			if math.abs(old.R - value.R) + math.abs(old.G - value.G) + math.abs(old.B - value.B) < 1 / 900 then
				return
			end
		elseif old == value then
			return
		end
	end
	seen[name] = value
	target[name] = value
end

local lampsOn: boolean? = nil
local function light(instance: Instance, on: boolean)
	if instance:IsA("PointLight") then
		instance.Enabled = on
	elseif instance:IsA("BasePart") then
		instance.Material = if on then Enum.Material.Neon else Enum.Material.Glass
		local warm = instance:GetAttribute("NightColor") or rgb(255, 206, 128)
		instance.Color = if on then warm :: Color3 else rgb(122, 168, 206)
	end
end
CollectionService:GetInstanceAddedSignal("NightLight"):Connect(function(instance)
	light(instance, lampsOn == true)
end)

local function clockAt(): number
	local override = workspace:GetAttribute("ClockOverride")
	return if typeof(override) == "number" then override else DayCycle.read(workspace:GetServerTimeNow()).clock
end

local targets = {
	lighting = Lighting,
	air = air,
	bloom = bloom,
	grade = grade,
	rays = rays,
	clouds = clouds,
	terrain = workspace.Terrain,
	sky = sky,
}

-- Lighting attributes are written only when the value changes; other scripts listen to them
local said: { [string]: any } = {}
local function say(name: string, value: any)
	if said[name] ~= value then
		said[name] = value
		Lighting:SetAttribute(name, value)
	end
end
local weightName: { [string]: string } = {}

local function apply()
	local camera = workspace.CurrentCamera
	local at = if camera then camera.CFrame.Position else Vector3.zero
	local now = workspace:GetServerTimeNow()
	local weather = Weather.sky(now, workspace:GetAttribute("WeatherOverride"))
	local rain, spring = weather.rain, weather.spring
	local flash = Weather.flash(now, rain)
	local hour = clockAt()
	local final, night, clock, named = LookBlend.compute(hour, at, { rain = rain, spring = spring, flash = flash })
	local polished = Polish.on(workspace:GetAttribute(Polish.ATTRIBUTE))
	if polished then
		-- the dockside sample is held at its own hour
		Film.apply(final, if (named.Sample or 0) > 0.5 then clock else hour, named, rain)
	end
	local places: { LookBlend.Place } = {}
	for _, part in CollectionService:GetTagged("LookPlace") do
		if part:IsA("BasePart") then
			table.insert(places, { name = part:GetAttribute("Look") :: string, cframe = part.CFrame, size = part.Size })
		end
	end
	clock = LookBlend.place(final, clock, at, places)
	for name, w in named do
		local key = weightName[name]
		if not key then
			key = "W" .. name
			weightName[name] = key
		end
		say(key, w)
	end
	LookBlend.write(final, clock, targets, put)
	pcall(put, air, "StartDistance", if polished then math.floor(final.AirStart) else 0)
	say("Night", math.floor(night * 100 + 0.5) / 100)
	say("Dark", math.floor(LookBlend.dark(night) * 100 + 0.5) / 100)
	say("Rain", math.floor(rain * 100 + 0.5) / 100)
	say("Spring", math.floor(spring * 100 + 0.5) / 100)
	say("Motes", final.Motes)

	local on = night > 0.5
	if on ~= lampsOn then
		lampsOn = on
		for _, instance in CollectionService:GetTagged("NightLight") do
			light(instance, on)
		end
	end
end

RunService:BindToRenderStep("DayCycle", Enum.RenderPriority.Camera.Value + 2, apply)
