--!strict
-- the server's side of aim mode: whether somebody aims, whether the shot or the strike he asks for is possible, and
-- what it does. The client only names an enemy; reach, sight, time, stamina and damage are worked out here
-- (Rules/Aim). CombatService starts it and lends it what only it knows.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Features = require(Shared.Features)
local Items = require(Shared.Data.Items)
local Recipes = require(Shared.Data.Recipes)
local Aim = require(Shared.Rules.Aim)
local Combat = require(Shared.Rules.Combat)
local Progression = require(Shared.Rules.Progression)
local RateLimit = require(Shared.Rules.RateLimit)
local SkillTree = require(Shared.Rules.SkillTree)
local Stamina = require(Shared.Rules.Stamina)
local Stats = require(Shared.Rules.Stats)
local Weapon = require(Shared.Rules.Weapon)
local Net = require(Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local Walls = require(script.Parent.Walls)

local AimService = {}

-- requests a second; holding, letting go and shooting as fast as possible stays far below
local LIMIT = 12
-- how far away it is still drawn, the same as CombatService.show
local SEEN = 150
-- a strike that has not brought the body there after this long hits nothing
local LATE = 0.4

export type Foe = { model: Model, hum: Humanoid, at: Vector3 }
-- what belongs to the services of the fight, which are not there in a place without one
export type Lent = {
	-- everybody a blow can land on, and where they stand now
	foes: () -> { Foe },
	place: (Foe) -> Vector3,
	-- how much of a buff or a curse somebody has
	boost: (Model?, string) -> number,
	-- takes the health, or not when the enemy shrugs it off: react is what it does to the body, from where it came
	-- from, kind is shot or strike
	hit: (Model, Player, number, string, Vector3, string) -> (),
	-- the one count of stamina a player has
	ledger: (Player) -> Stamina.Ledger,
	-- true while a swing of his still runs
	busy: (Player) -> boolean,
	-- an attack ends the protection of a roll
	began: ((Player) -> ())?,
}

type Mind = { aim: Aim.State, times: { number } }
local minds: { [Player]: Mind } = {}
local release: ((Player) -> ())? = nil

local function of(player: Player): Mind
	local mind = minds[player]
	if not mind then
		mind = { aim = Aim.new(), times = {} }
		minds[player] = mind
	end
	return mind
end

local function bodyOf(player: Player): (Model?, BasePart?)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if char and root and root:IsA("BasePart") and hum and hum.Health > 0 then
		return char, root
	end
	return nil, nil
end

-- he does something else now: the aim is over and paid. Nothing when he was not aiming
function AimService.stop(player: Player)
	local mind = minds[player]
	if release and mind and mind.aim.since then
		release(player)
	end
end

function AimService.start(lent: Lent)
	local aim = Net.event("Aim")
	local seen = Net.event("AimSeen")
	local hitFx = Net.event("HitFx")

	local function free(player: Player): boolean
		return Features.Lab and player:GetAttribute("LabFree") == true
	end
	-- how fast the clock of the lab runs. The state counts in seconds of the game, so slow motion does not end it early
	local function pace(): number
		return if Features.Lab then math.max((workspace:GetAttribute("LabSpeed") :: number?) or 1, 0.01) else 1
	end
	local function clock(): number
		return os.clock() * pace()
	end
	local function price(player: Player, cost: number): number
		return if free(player) then 0 else cost * Stamina.effort((player:GetAttribute("Tireless") or 0) :: number)
	end
	local function letGo(player: Player)
		-- a strike ends after a wait, and by then he may have left
		local mind = minds[player]
		if not mind then
			return
		end
		local held = Aim.finish(mind.aim, clock())
		Stamina.spend(lent.ledger(player), price(player, held * Aim.DRAIN), os.clock())
	end

	release = letGo

	local function find(model: unknown): Foe?
		if typeof(model) ~= "Instance" then
			return nil
		end
		for _, foe in lent.foes() do
			if foe.model == model then
				return foe
			end
		end
		return nil
	end

	local function near(at: Vector3): { Player }
		local out = {}
		for _, other in Players:GetPlayers() do
			local eye = other.Character
			if eye and (eye:GetPivot().Position - at).Magnitude < SEEN then
				table.insert(out, other)
			end
		end
		return out
	end

	local function wound(player: Player, character: Progression.Profile, kind: string, foe: Foe)
		local _, root = bodyOf(player)
		if not root or foe.hum.Health <= 0 or not foe.model.Parent then
			return
		end
		local skills = character.skills
		local item = Items[character.weapon.id]
		local attack = (item and item.attack or 0) + character.weapon.upgrade * Recipes.sword_upgrade_1.attackPerUpgrade
		local crit =
			Combat.critical(SkillTree.bonus(skills, "critChance"), SkillTree.bonus(skills, "critDamage"), math.random())
		local bonus = SkillTree.bonus(skills, "damage") + lent.boost(player.Character, "damage")
		local scale = Weapon.mastery(character.race, character.weapon.id) * crit
		-- the lab's fair fight, as in CombatService
		local fair = if Features.Lab then player:GetAttribute("LabAttack") :: number? else nil
		if fair then
			attack, scale = fair, crit
		end
		local against = foe.model:GetAttribute("Kind") :: string?
		local power = Stats.of(character, against).power
		local exposed = 1 + lent.boost(foe.model, "expose")
		local damage = math.floor(Aim.damage(kind, power, attack, bonus, scale) * exposed)
		local at = lent.place(foe)
		local react = Aim.WAYS[kind].react
		local before = foe.hum.Health
		lent.hit(foe.model, player, damage, react, root.Position, kind)
		if foe.hum.Health >= before then
			-- it did nothing: MobService has told everybody that it glanced off, and no number may say otherwise
			return
		end
		for _, other in near(at) do
			hitFx:FireClient(other, at, damage, player.UserId, nil, foe.model, crit > 1, react)
		end
	end

	aim.OnServerEvent:Connect(function(player: Player, what: unknown, model: unknown)
		local mind = of(player)
		if what == "end" then
			-- letting go always counts, and does nothing when he was not aiming
			letGo(player)
			return
		end
		if type(what) ~= "string" or not RateLimit.allow(mind.times, os.clock(), LIMIT, 1) then
			return
		end
		local character = PlayerData.get(player) :: Progression.Profile?
		local char, root = bodyOf(player)
		if not character or character.weapon.id == "" or not char or not root then
			return
		end
		if what == "begin" then
			if Aim.expired(mind.aim, clock()) then
				letGo(player)
				return
			end
			if not lent.busy(player) and Stamina.can(lent.ledger(player), price(player, 1), os.clock()) then
				Aim.begin(mind.aim, clock(), 0.1)
				player:SetAttribute("BlockFrom", nil)
			end
			return
		end
		if lent.busy(player) then
			return
		end
		local way = Aim.WAYS[what]
		local foe = way and find(model)
		if not way or not foe then
			return
		end
		local here = root.Position
		local rel = root.CFrame:PointToObjectSpace(foe.at)
		-- both sides moved while the request was on its way
		local slack = 6 + math.min(player:GetNetworkPing(), 0.3) * 40
		if Aim.refuse(mind.aim, what, clock(), rel.X, rel.Y, rel.Z, slack) then
			return
		end
		local ledger, cost = lent.ledger(player), price(player, way.cost)
		if not Stamina.can(ledger, cost, os.clock()) or not Walls.clear(here, foe.at) then
			return
		end
		Aim.use(mind.aim, what, clock())
		Stamina.spend(ledger, cost, os.clock())
		if lent.began then
			lent.began(player)
		end
		for _, other in near(here) do
			if other ~= player then
				seen:FireClient(other, char, what, foe.model)
			end
		end
		task.wait(way.delay / pace())
		if what == "strike" then
			letGo(player)
			-- the body is moved by the player's own machine, so the blow waits until it is really there
			local til = os.clock() + LATE / pace()
			while true do
				local _, body = bodyOf(player)
				local at = lent.place(foe)
				if not body then
					return
				elseif (body.Position - at).Magnitude <= Aim.ARRIVED then
					break
				elseif os.clock() > til then
					return
				end
				task.wait()
			end
		end
		if player.Parent then
			wound(player, character, what, foe)
		end
	end)

	Players.PlayerRemoving:Connect(function(player)
		minds[player] = nil
	end)
end

return AimService
