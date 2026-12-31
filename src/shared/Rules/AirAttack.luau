--!strict
-- the jump attack on the block body: which clip a move is drawn with, and the spin of its first blow
-- (docs/combat/BLOCK_AIR.md)
local KitIndex = require("../Data/KitIndex")

local AirAttack = {}

-- what the clips of a race are called before the name of the move
local BEFORE: { [string]: string } = { cindren = "" }

-- kit is a race or a shared weapon type. Nothing when the move is not drawn
function AirAttack.clip(clips: { [string]: any }, kit: string?, name: string?): string?
	if not kit or not name then
		return nil
	end
	local full = (BEFORE[kit] or kit .. "_") .. name
	-- a borrowed kit moves like the one it borrows from until a clip of its own is here, see Data/Kits/borrow
	local shared = KitIndex.extra[kit]
	if not clips[full] and shared and shared.stand then
		full = (BEFORE[shared.stand] or shared.stand .. "_") .. name
	end
	return if clips[full] then full else nil
end

-- flip: head over heels, forwards. turn: round to the right. From `from` seconds until `past` after the blow lands,
-- never shorter than `least`. A clip that turns by itself (umbral, felyn) is not named here
type Spin = { flip: boolean, from: number, past: number, least: number }
local FLIP: Spin = { flip = true, from = 0.1, past = 0.1, least = 0.32 }
local TURN: Spin = { flip = false, from = 0.04, past = 0, least = 0.26 }
AirAttack.spins = { cindren = FLIP, light_greatsword = FLIP, undra = TURN, spear = TURN } :: { [string]: Spin }

-- radians of pitch and yaw the whole body is turned by at t seconds, on top of the clip. hit: when the blow lands
function AirAttack.spin(kit: string?, name: string?, t: number, hit: number?): (number, number)
	local spin = AirAttack.spins[kit or ""]
	if not spin or name ~= "air1" then
		return 0, 0
	end
	local till = math.max((hit or 0) + spin.past, spin.from + spin.least)
	local x = math.clamp((t - spin.from) / (till - spin.from), 0, 1)
	local angle = -2 * math.pi * x * x * (3 - 2 * x)
	return if spin.flip then angle else 0, if spin.flip then 0 else angle
end

return AirAttack
