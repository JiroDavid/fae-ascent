--!strict
-- the clips of every enemy, decoded the first time one is asked for. Which clip fits a moment: Rules/MobClip.luau
local MobClip = require("../Rules/MobClip")
local MobKinds = require("./MobKinds")
local MobLooks = require("./MobLooks")

local raw: { [string]: { [string]: MobClip.Raw } } = {
	slime = require("./MobClips/slime") :: any,
	oni = require("./MobClips/oni") :: any,
	boar = require("./MobClips/boar") :: any,
	wolf = require("./MobClips/wolf") :: any,
	wendigo = require("./MobClips/wendigo") :: any,
	spitter = require("./MobClips/spitter") :: any,
	bramble_witch = require("./MobClips/bramble_witch") :: any,
	bandit = require("./MobClips/bandit") :: any,
	thorn_golem = require("./MobClips/thorn_golem") :: any,
}

local function soft(path: string): any
	local ok, got = pcall(function()
		return (require :: any)(path)
	end)
	return if ok then got else nil
end

for _, kind in MobKinds do
	-- its first file brings the others with it. While that one is missing, whatever parts there are do
	local clips = soft(`./MobClips/{kind}`)
	if not clips then
		clips = {}
		for i = 2, 9 do
			for name, clip in soft(`./MobClips/{kind}_{i}`) or {} do
				clips[name] = clip
			end
		end
	end
	raw[kind] = clips
end

for kind, art in MobLooks do
	raw[kind] = if raw[art] and next(raw[art]) then raw[art] else raw[kind]
end

local decoded: { [MobClip.Raw]: MobClip.Clip } = {}

local MobClipIndex = { raw = raw }

function MobClipIndex.has(kind: string, name: string): boolean
	return raw[kind] ~= nil and raw[kind][name] ~= nil
end

function MobClipIndex.get(kind: string, name: string): MobClip.Clip?
	local found = raw[kind] and raw[kind][name]
	if not found then
		return nil
	end
	local clip = decoded[found]
	if not clip then
		clip = MobClip.decode(found)
		decoded[found] = clip
	end
	return clip
end

return MobClipIndex
