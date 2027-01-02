--!nonstrict
--[[
	Combo: left click logic. Click, click, click gives hit 1, 2, 3... Stop clicking and
	it goes back to hit 1.

	local combo = Combo.new(PoseKit, M1, rig, "katana", {
		speed = 1,                       -- the weapon's attack speed stat
		onMove = function(offset) end,   -- feed this to the game's attack movement
		onHit = function(step, index, frame) end, -- tell the server, play marks and impacts
		onEvent = function(name) end,    -- "open", "close", "drag", "land"
	})
	combo:click()    -- on MouseButton1. Holding the button: call it every frame
	combo:cancel()   -- dodge, block, skill, stun
	combo:destroy()

	The client only plays visuals. The server must check timing and damage itself.
]]
local Combo = {}
Combo.__index = Combo

local BUFFER = 12 -- a click this many frames early still counts

function Combo.new(PoseKit, M1, rig, weapon, opts)
	local self = setmetatable({
		PoseKit = PoseKit, M1 = M1, rig = rig, weapon = weapon, opts = opts or {},
		set = assert(M1[weapon], "Combo: no M1 chain for " .. tostring(weapon)),
		index = 0, queued = false, idle = math.huge,
	}, Combo)
	self.conn = game:GetService("RunService").PostSimulation:Connect(function(dt)
		self:_update(dt)
	end)
	return self
end

function Combo:click()
	if not self.attack then
		self:_next()
	elseif self.handle:frame() >= self.attack.cancel - BUFFER then
		self.queued = true
	end
end

function Combo:_next()
	local o = self.opts
	self.queued = false
	self.index = self.index % #self.set.steps + 1
	local index = self.index
	local attack = self.M1.attack(self.weapon, index)
	local from = self.handle and self.handle.transforms
	local active = self.handle and self.handle.isPlaying()
	if active then
		self.handle:stop()
	end
	self.attack, self.idle = attack, 0
	self.handle = self.PoseKit.play(self.rig, attack, {
		speed = o.speed,
		onMove = o.onMove,
		from = if active then from else nil, -- continue from the exact pose on screen
		onEvent = function(name)
			if name == "hit" then
				if o.onHit then
					o.onHit(attack.step, index, self.handle:frame())
				end
			elseif o.onEvent then
				o.onEvent(name)
			end
		end,
	})
end

function Combo:_update(dt)
	if not self.attack then
		return
	end
	if self.handle:frame() >= self.attack.cancel then
		self.idle += dt
		if self.queued then
			self:_next()
			return
		end
	end
	-- Waited too long: the next click is hit 1. Until then the chain carries on, even
	-- if the character has already drifted back to guard.
	if self.idle >= (self.set.reset or 1) then
		self.index = 0
		if not self.handle.isPlaying() then
			self.attack = nil
		end
	end
end

function Combo:cancel()
	if self.handle and self.handle.isPlaying() then
		self.handle:stop()
	end
	self.attack, self.index, self.queued = nil, 0, false
end

function Combo:destroy()
	self:cancel()
	self.conn:Disconnect()
end

return Combo
