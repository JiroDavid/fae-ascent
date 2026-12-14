--!strict
-- shared look for every screen: pale glass panels, dark ink, amber accent
local Theme = {
	panel = Color3.fromRGB(244, 244, 240),
	ink = Color3.fromRGB(46, 48, 54),
	soft = Color3.fromRGB(120, 122, 128),
	accent = Color3.fromRGB(245, 160, 32),
	health = Color3.fromRGB(112, 196, 62),
	mana = Color3.fromRGB(58, 146, 232),
	stamina = Color3.fromRGB(240, 186, 40),
	danger = Color3.fromRGB(226, 66, 54),
}

function Theme.make(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class :: any) :: any
	for key, value in props do
		o[key] = value
	end
	o.Parent = parent
	return o
end

function Theme.panelFrame(parent: Instance, props: { [string]: any }): Frame
	props.BackgroundColor3 = props.BackgroundColor3 or Theme.panel
	props.BackgroundTransparency = props.BackgroundTransparency or 0.12
	props.BorderSizePixel = 0
	local frame = Theme.make("Frame", props, parent)
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 4) }, frame)
	Theme.make("UIStroke", { Color = Color3.new(1, 1, 1), Thickness = 1.5, Transparency = 0.2 }, frame)
	return frame
end

function Theme.text(parent: Instance, props: { [string]: any }): TextLabel
	local defaults = {
		BackgroundTransparency = 1,
		Font = Enum.Font.GothamBold,
		TextSize = 15,
		TextColor3 = Theme.ink,
		TextXAlignment = Enum.TextXAlignment.Left,
		Text = "",
	}
	for key, value in props do
		(defaults :: any)[key] = value
	end
	return Theme.make("TextLabel", defaults, parent)
end

-- shrinks a screen's contents on small displays
function Theme.fit(gui: ScreenGui)
	local scale = Theme.make("UIScale", {}, gui)
	local camera = workspace.CurrentCamera
	local function apply()
		local view = camera.ViewportSize
		-- narrow windows shrink by width too, or the status panel runs under the quest box
		scale.Scale = math.clamp(math.min(view.Y / 760, view.X / 1150), 0.55, 1)
	end
	camera:GetPropertyChangedSignal("ViewportSize"):Connect(apply)
	apply()
end

return Theme
