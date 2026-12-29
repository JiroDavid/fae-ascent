# puts the calls of client/Sfx into the files that make sounds today. Every place is found by its text, so it still fits
# when the lines have moved; a place that has changed is named and left alone, a file that already has the calls is skipped
#   python3 art/sfx/hook.py          only says what fits
#   python3 art/sfx/hook.py --write  changes the files
import os
import sys

CLIENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "client")
write = "--write" in sys.argv


def edit(name, *pairs):
    path = os.path.join(CLIENT, name)
    with open(path, newline="") as file:
        text = file.read()
    if 'WaitForChild("Sfx")' in text:
        print(f"{name}: has it already")
        return
    fits = 0
    for old, new in pairs:
        if text.count(old) == 1:
            text = text.replace(old, new)
            fits += 1
        else:
            print(f"{name}: found {text.count(old)} times, do it by hand: {old.strip().splitlines()[0]}")
    print(f"{name}: {fits} of {len(pairs)}")
    if write:
        with open(path, "w", newline="") as file:
            file.write(text)


WHOOSH = '''local audio = Instance.new("AudioDeviceOutput")
audio.Parent = script
local function whoosh(speed: number, volume: number)
	local p = Instance.new("AudioPlayer")
	p.Asset = "rbxassetid://7118966167"
	p.PlaybackSpeed, p.Volume = speed, volume
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance, w.Parent = p, audio, p
	p.Parent = script
	p:Play()
	Debris:AddItem(p, 3)
end
'''

edit('Casts.luau',
('local ShoulderCamera = require(Client:WaitForChild("ShoulderCamera"))\n','local Sfx = require(Client:WaitForChild("Sfx"))\nlocal ShoulderCamera = require(Client:WaitForChild("ShoulderCamera"))\n'),
('''		Casts.sound(
			event.sound,
			(event.volume or 0.6) * (if missed and event.sound == "impact" then Impact.MISS else 1),
			(event.pitch or 1) * math.sqrt(cast.speed),
			if cast.mine then nil else root.Position
		)
''','''		local strike = cast.strikes[cast.struck + 1]
		local left = if strike then (strike - cast.shown) / cast.pace else nil
		Sfx.beat(event, cast.rule, beat.hit, left, cast.speed, if cast.mine then nil else root.Position)
'''))
edit('Combat.client.luau',
('local ShoulderCamera = require(','local Sfx = require(script.Parent:WaitForChild("Sfx"))\nlocal ShoulderCamera = require('),
('''local function thud(strength: Impact.Strength)
	sound(128314503038887, Impact.FEEL[strength].volume, math.random(95, 118) / 100)
	if strength ~= "light" then
		sound(128314503038887, Impact.FEEL[strength].volume * 0.7, math.random(52, 60) / 100)
	end
end''','''local function thud(strength: Impact.Strength)
	Sfx.play(`hit_{strength}`, { race = raceNow() })
end'''),
('''			sound(128314503038887, 0.3, math.random(95, 115) / 100)
''','''			Sfx.play(`hit_{strength}`, { at = position, race = by and by:GetAttribute("Race") :: string? })
'''),
('''	sound(128314503038887, 0.7, if perfect then 1.6 else 1.2)
''','''	Sfx.play(if perfect then "block_perfect" else "block")
'''),
('''				sound(8454586330, 0.35 + stage * 0.1, 1 + stage * 0.35)
''','''				Sfx.play(if stage >= 2 then "charge_two" else "charge_one")
'''),
('''				sound(7118966167, 0.4, 0.7)
''','''				Sfx.play("shield_up")
'''),
('''		sound(7118966167, 0.6, swing.pitch)
''','''		Sfx.beat({ sound = "whoosh", pitch = swing.pitch }, {}, 0, swing.hit - t, 1)
'''),
('''			SkillForms.mend(root)
			sound(8454586330, 0.5, 1.3)
''','''			SkillForms.mend(root)
			Sfx.play("heal")
'''))
edit('Movement.client.luau',
(WHOOSH, 'local Sfx = require(script.Parent:WaitForChild("Sfx"))\n'),
('''		whoosh(1.3, 0.5)
''','''		Sfx.play("wallkick")
'''),('''		whoosh(1.5, 0.5)
''',''),('''	whoosh(1.8, 0.7)
''',''),
('''	BodyPose.cut(0.03)
end

local function pressJump()''','''	BodyPose.cut(0.03)
	Sfx.play("jump")
end

local function pressJump()'''),
('''	local hard = airTime > 0.3 and fallSpeed < -70
''','''	local hard = airTime > 0.3 and fallSpeed < -70
	if airTime > 0.12 then
		Sfx.play(if hard then "land_hard" else "land", { ground = Sfx.ground(root.Parent :: Model, root.Position, 6) })
	end
'''))
edit('Traversal.luau',
('local remote = Net.event("Traverse")\n','local Sfx = require(script.Parent:WaitForChild("Sfx"))\nlocal remote = Net.event("Traverse")\n'),
('''	remote:FireServer(id, at, value)
end
Traversal.send''','''	remote:FireServer(id, at, value)
	Sfx.move(id)
end
Traversal.send'''))
edit('OtherPlayers.client.luau',
('''		change(body)
		if id == "stop" then
''','''		change(body)
		Sfx.move(id, (char :: Model):GetPivot().Position)
		if id == "stop" then
'''),('local me = Players.LocalPlayer\n','local me = Players.LocalPlayer\nlocal Sfx = require(script.Parent:WaitForChild("Sfx"))\n'))
edit('MobWarn.luau',
('local Mobs = require(Shared.Data.Mobs)\n','local Mobs = require(Shared.Data.Mobs)\nlocal Sfx = require(script.Parent:WaitForChild("Sfx"))\n'),
('local SOUND = { light = { 7118966167, 0.55 }, heavy = { 8454586330, 0.5 }, ranged = { 8454586330, 1.25 } }\n\n',''),
('''	local cue = SOUND[if attack.style == "ranged" then "ranged" else attack.blow]
	local sound = Instance.new("Sound")
	sound.SoundId = `rbxassetid://{cue[1]}`
	sound.PlaybackSpeed = cue[2] * (0.92 + math.random() * 0.16)
	sound.Volume = 0.6
	sound.RollOffMinDistance, sound.RollOffMaxDistance = 14, 110
	sound.Parent = root
	sound:Play()
	Debris:AddItem(sound, 3)
''','''	local owner = Mobs[(root.Parent :: Instance):GetAttribute("Kind") :: any]
	local what = if attack.style == "ranged" then "ranged" else attack.blow
	Sfx.play(if owner and owner.boss and what == "heavy" then "warn_boss" else `warn_{what}`, { at = root })
'''))
edit('MobView.luau',
('''		view.warning = MobWarn.new(attack, n.start, root)
''','''		view.warning = MobWarn.new(attack, n.start, root)
		Sfx.play("voice_attack", { at = root, kind = view.body.kind })
'''),
('''	local old = news[id]
	news[id] = {''','''	local old = news[id]
	if old and old.state ~= state then
		if state == "dead" then
			for _, view in views do
				if view.id == id then
					Sfx.play("voice_death", { at = at, kind = view.body.kind })
				end
			end
		elseif state == "kneel" or state == "stagger" then
			Sfx.play("stagger", { at = at })
		end
	end
	news[id] = {'''),
('''	local colour = MobBody.colour(kind):Lerp(''','''	Sfx.play("shot", { at = from })
	local colour = MobBody.colour(kind):Lerp('''),
('''		player:SetAttribute("HurtAt", os.clock())
''','''		player:SetAttribute("HurtAt", os.clock())
		Sfx.play(if blow == "heavy" then "hurt_heavy" else "hurt_light")
'''),
('local MobWarn = require(','local Sfx = require(script.Parent:WaitForChild("Sfx"))\nlocal MobWarn = require('))
edit('XpOrbs.client.luau',
('''	local colour = COLOURS[orb.kind]
	Fx.sparks(root.Position, colour, 5, 12)
''','''	local colour = COLOURS[orb.kind]
	Sfx.play("pickup")
	Fx.sparks(root.Position, colour, 5, 12)
'''),('local Theme = require(','local Sfx = require(script.Parent:WaitForChild("Sfx"))\nlocal Theme = require('))
edit('ComboView.luau',('''		lit = hot
''','''		if hot and not lit then
			Sfx.play("combo_lit")
		end
		lit = hot
'''),
('local Theme = require(','local Sfx = require(script.Parent:WaitForChild("Sfx"))\nlocal Theme = require('))
edit('Hud.client.luau',
('		flash(Theme.gold, 0.9)\n','		flash(Theme.gold, 0.9)\n		Sfx.play("level_up")\n'),
('-- the edges of the screen for low health and level ups.','local Sfx = require(script.Parent:WaitForChild("Sfx"))\n-- the edges of the screen for low health and level ups.'))
print("done" if write else "nothing was written, run it with --write")
