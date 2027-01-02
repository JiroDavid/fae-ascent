--!strict
-- draft NPC text awaiting Jiro's approval; the lead wires this in
export type Townsfolk = { name: string, barks: { string } }

local NpcLines: {
	named: { [string]: { string } },
	quest: { [string]: { string } },
	townsfolk: { [string]: Townsfolk },
} =
	{
		named = {
			broker = {
				"Nice alley. Quiet. I would keep walking, if I were you.",
				"Everything here was carried down by somebody. I do not ask who, or why they stopped.",
				"The merchants call this stealing. They mean that I am cheaper.",
				"Forty went up alone. I have thirty-nine of their belts.",
			},
			hilda = {
				"Mind the sparks. Every blade on this street was quenched in the mountain's own fire.",
				"Cindren blood runs hot. I teach Ember Cleave: put the forge's heat into the edge, then let it go.",
				"Who bent this tong? No, don't tell me. I'll only shout, and then I'll have to shout twice.",
				"Aster's mages call fire refined. Ha! Let them stand by the crucible for one shift.",
				"A sword never asked anyone for their rank. It only asks if you're holding it right.",
				"The lava lake is my bellows and my clock. When it spits, you duck. When it glows white, you work.",
				"Stop gawping at the flame and watch your wrist. The heat is easy. Holding it back is the craft.",
			},
			brannoc = {
				"The Ember Gate has never fallen. I teach Iron Plating: bolt it on, plant your feet and let the blow break on you.",
				"Up the stair lies the caldera. Keep your blade drawn and your feet off the slag.",
				"Off the boat? Mind the quay, watch the stair, and don't argue with anyone holding a hammer.",
				"I've stood this gate through ash storms. A polite traveller is no trouble at all.",
				"Mages fly over walls and call us old-fashioned. Walls are still here. So are we.",
				"Wear your armour buckled. Loose plate is just a very heavy hat.",
				"The mountain rumbles most nights. If the wardens don't flinch, neither should you.",
			},
			tamsin = {
				"Nails, hinges, rivets, rune-pins. If it is iron, I have it or I can get it.",
				"I teach smithing to anyone with patience: mending, tempering, setting a rune-pin true.",
				"The young ones want glowing swords. Glow is easy. Balance is the hard part.",
				"I've outlived three anvils and most of my patience. Speak up.",
				"A rune-pin set crooked will hum at you all night. Ask me how I know.",
				"Magic folk send their staves here to be mended. They use the back door. Funny, that.",
				"They say a blade can hold a spell, if the smith listens. Few smiths do. Fewer swordsmen.",
				"Cool it slow, dear. Everything worth keeping was cooled slow.",
			},
			grenmar = {
				"Feel that? The mountain already listens to you. You just have not asked it anything yet.",
				"I teach Raise the Ramparts. Stamp, lift, hold. A wall of living rock between you and whatever comes.",
				"Step into the ring when you are ready. We start with one stone and end with a rampart.",
				"No hurry. The mountain took an age to stand. You may take an afternoon.",
				"Deep under the caldera the rock is warm as bread. Good place to sit and think.",
				"A wall is not anger. A wall is a promise to whoever stands behind it.",
				"Sword or spell, both want good footing. The ground does not care which you carry.",
			},
			selune = {
				"Sit, traveller. Moon-leaf tea steadies the hand that casts.",
				"When the lanterns float on the lake, the old spells listen closer.",
				"A mage who cannot hold a blade is half a guardian. A blade without a spell, the other half.",
				"Leave your boots and your quarrels by the door. Both track mud.",
				"Scholars from the library drink here to remember. Ronin drink here to forget.",
				"The violet nights are longest over the water. Stay for a second cup.",
				"I have poured for archmages and dockhands. The kettle does not bow to either.",
			},
			ondo = {
				"Shh. The silverfin only bite when the water holds the moon still.",
				"My grandmother fished a sword out of this lake once. Still humming when she cleaned it.",
				"Past the sea stacks the lake goes deep. Deeper than my line. Deeper than talk.",
				"Lantern light draws the small fish. The small fish draw the big ones.",
				"I row between the stacks. Quieter than the streets.",
				"Some nights something glows down there. I do not fish those nights.",
				"The mages read the moon from the observatory. I read it off the water. Same moon.",
			},
			kaida = {
				"This dojo keeps the shadow arts. Step lightly on the boards.",
				"Umbral learn to vanish before they learn to strike. I teach Blackglass Rush: one breath in the dark, then straight through them.",
				"The moon-blade in the stone chooses its bearer. It has not chosen in a long while.",
				"You were loud on the stair.",
				"One cut. No speeches.",
				"Magic hides you from eyes. Discipline hides you from ears.",
				"Blade and shadow together. Call it irregular. I call it finished.",
				"Watch the lanterns. Where their light ends, you begin.",
			},
			fennick = {
				"Talk to the roots and they grow straighter. Sounds silly. Works.",
				"Every potion in the herb halls starts in a bed like this one.",
				"Morning! Or evening. Under Sylvareth it's all lovely green either way.",
				"A good breeze does half my sowing. I just say thank you and point.",
				"Don't step on the mint! Well. Step on it a bit. It smells wonderful.",
				"One leaf fell off the world tree last spring. Took four of us to carry it.",
				"I tried pruning with a sword once. The hedge won.",
			},
			lyra = {
				"Gold-leaf draughts mend cuts, moss tonics mend spirits. Choose wisely.",
				"Swordsmen come for salves, mages for focus. Everyone leaves smelling of mint.",
				"Hold still. No, stiller. My ears can hear you fidgeting.",
				"The apothecary shelves are sorted by smell. Please do not alphabetise them.",
				"Mages pay well for focus drops. Swordsmen say thank you. I know which I like better.",
				"Sylvareth's shade grows things that sulk anywhere else.",
				"Tea House for gossip, Pet Lodge for cuddles, me for everything that stings.",
			},
			sylvan = {
				"Welcome to Elderwood. Every path into the forest starts at this dock, and I watch them all.",
				"Zephyrin feet barely touch the ground. I teach Skylark Thrust: ride the wind for three strides, point first.",
				"The world tree keeps its blade-leaves sharp. Do not climb carelessly.",
				"Listen before you move. The canopy tells you where the wind will be.",
				"Sylvareth was old when Aster's first stone was laid. Walk under it politely.",
				"A rapier and a bow. One for close manners, one for distant ones.",
				"The leaf shrine is quiet for a reason. Keep it that way.",
			},
			varro = {
				"Feet first, then the blade. A swing without footing is a gift to your enemy.",
				"Aster stands because sword and spell stand together. Train both.",
				"Orange roofs for the sword academy, teal for the magic one. Guess which gets the new tiles.",
				"Let them sneer at steel. Sneering has never once parried anything.",
				"Magic starts fast. A sword starts slow and keeps climbing. Keep climbing.",
				"A blade that carries a spell? Irregular, they call it. Hardest road there is. I'd salute it.",
				"Tired? Good. Again.",
			},
			mirelle = {
				"Runes are only words. It is the will behind them that cuts.",
				"Our founders etched their spells onto blades so the two could never be parted.",
				"Lower your voice. Some of these books are light sleepers.",
				"The Academy teaches that magic stands above steel. The oldest pages are less certain.",
				"A magic swordsman? Highly irregular. I have three shelves on them and I want a fourth.",
				"Moonmere's scroll library has copies of ours. They insist it is the other way round.",
				"Teal tiles mean mana is at work beneath them. Also that someone could afford teal tiles.",
			},
			osric = {
				"Welcome to the high quarter. Keep the peace and the peace keeps you.",
				"Forge, wood and moon, they all pass this gate. They used to come to trade. Now they come to climb.",
				"Gold and white banners up there mean the castle. Stand a bit straighter near them.",
				"Stone walls, steady gate, sore knees. Two out of three are by design.",
				"Mages get a bow from the guard. Swordsmen get a nod. I give everyone the nod.",
				"The mountain raised me and the city employs me. I miss the warm rock.",
				"Lost? Red roofs sell things, teal roofs cast things, orange roofs hit things.",
			},
			corin = {
				"Ring the bell on the longsword and I'll bring her in. No fare. Aster pays me in rune-rolls.",
				"That's a blade on the bow, not a figurehead. Mist won't move for wood.",
				"Four marks on her stem: star, leaf, hammer, crescent. The star's ours. I polish it first.",
				"New sword? Slime Meadow's behind you. Learn there before you ask me for Elderwood.",
				"The mages offered to blow the mist off by spell. It came back by supper. The blade still works.",
				"Hilda's lot forged the edge, Moonmere set the lights in it. Neither will ride with the other.",
				"Bessa sends a warm one down with the first boat. That's the crumbs on the ledger. Don't tell her.",
			},
			wenna = {
				"The post grew around the blade, not the other way. We only hung the bell on it.",
				"Mind the moss. It was here before the dock, and it will tell you so.",
				"When Sylvareth drops a leaf upstream, I moor early. It needs the whole channel.",
				"Boars first, then the ridge. If you hear wolves from my dock, the wind is wrong or you are late.",
				"The Cloister bell and mine used to answer each other. Now only mine rings.",
				"Fennick talks to his roots. I talk to the hull. It was a tree once. It remembers.",
				"Off to the Forge? Leave your green cloak with me. Sparks love moss.",
			},
			dorrik = {
				"Hammer's head down because it's finished working. I'm not. Where to?",
				"Bell's square. Round ones crack in this heat. Ask me how I know.",
				"The edge on her bow gets reground here every ash storm. Mist dulls it. Strange stuff, mist.",
				"Brannoc keeps the gate. I keep the boat. He gets the statue, I get the breeze.",
				"Quarry's up past the landing. Come back with copper on your boots and I'll know you worked.",
				"Don't lean on the brazier. The last one who did rings the bell for me now, out of shame.",
				"Moonmere folk ask if the lava lake has a ferry too. It had one. Once.",
			},
			shiori = {
				"New moon, half moon, full moon. Walk my pier to its end and a month has passed.",
				"The bell hangs from a moon-blade. It was drawn once. The tide has not come as high since.",
				"Selune's shop is up the steps. She will pour tea before she sells you anything.",
				"I light the crescent on the bow last. The mist is shy of it.",
				"No beasts on these streets. You may put your hand down from your sword.",
				"For the north village, ask for Mirror Lake. The hills do not let you walk there.",
				"Please bow to the rock. It is holding the rope that holds the blade that holds the bell.",
			},
			nerin = {
				"Look down. The lake shows the boat before the mist shows it to you.",
				"Ondo and I share this water. He takes the fish. I take whoever scares them.",
				"Shiori has the harbour and the lanterns. I have frogs. I got the better pier.",
				"Bell sounds twice here. Once from the blade, once from the lake. Answer the first.",
				"I have rowed this shore since the sword on the bow was still a sword. It cut slower then.",
				"The north village forgets the harbour is there. The harbour returns the favour.",
				"Ripples with no wind? Then we wait. She likes to turn over before noon.",
			},
			bessa = {
				"Fresh rune-rolls, still warm from the hearth stone.",
				"Even heroes need breakfast. Especially heroes.",
				"The rune on top is just for show, love. Mostly.",
				"Academy students queue at dawn. Teal robes push in, sword trainees hold the door.",
				"Flour on my ears again, isn't there? Don't laugh.",
				"I left Elderwood for a good oven. Don't tell my mother it was only the oven.",
				"Take the burnt one. No charge. It has character.",
			},
		},
		quest = {
			guide = {
				"I know every lane in Aster. Well, every lane I've been lost in.",
				"Two academies, one city, and they still argue about who got the better view.",
				"Swords are honest. Don't let anyone's fancy hat tell you otherwise.",
				"Homesick for the big tree? A little. The wind here smells of bread, though.",
			},
			blacksmith = {
				"City coal. Burns politely. I miss a fire with a temper.",
				"Mages say steel is crude. Then they ask me to sharpen their letter knives.",
				"Hear that ring? That's a good edge. Hear a clunk, bring it here.",
				"My beard's been on fire twice this week. Neither time was my fault.",
			},
			cook = {
				"Stir in time and the stew behaves. Lose the beat and it sticks.",
				"I hum while I cook. The carrots seem to like it.",
				"Mage or swordsman, everyone gets the same ladle.",
				"Salt, a little thyme, and no arguing academy business at my pot.",
			},
			tower_keeper = {
				"Old locks have moods. This one is sulking.",
				"Thirty years I watched this gate for nobody. Then the Tower fell behind it.",
				"Rune or blade, the dark is not impressed by either on its own.",
				"Keep your lantern trimmed. Shadows are very patient.",
			},
			elf_elder = {
				"Sylvareth drops a leaf when something changes. I have been sweeping often.",
				"The young hurry to the city. The roots remain, and so do I.",
				"Magic is loud in Aster. Here it only breathes.",
				"I once loved a swordsman who could sing to the wind. They called him strange.",
			},
			flight_master = {
				"Feel that updraught? No? Then stay on the ground a while longer.",
				"Everyone wants the sky. Few want to practise falling.",
				"From the high boughs you can almost see Aster's towers.",
				"Wind doesn't care for rank. It tips mages and swordsmen alike.",
			},
			elf_weaver = {
				"Three strands for a rope, a song to keep the count.",
				"A bridge should sway a little. If it doesn't, it's only a plank with ideas.",
				"I weave charm knots into the rails. Magic, but the modest kind.",
				"My grandmother's knots still hold. Mine are getting there.",
				"Dunmar hits a blade until it is sharp. I ask a leaf, and I say please.",
			},
		},
		townsfolk = {
			tf_forge_1 = {
				name = "Durrin",
				barks = {
					"Heavy one. Mind your toes.",
					"If it clinks, don't drop it.",
					"Quay to Foundry, all day long.",
				},
			},
			tf_forge_2 = {
				name = "Kesta",
				barks = {
					"Strike while she's orange!",
					"Quench. Hiss. Lovely.",
					"Who needs a wand with arms like these?",
				},
			},
			tf_forge_3 = {
				name = "Bram",
				barks = {
					"Good seam under the east face.",
					"The rock was chatty today.",
					"Dust in my boots. Dust in my soup.",
				},
			},
			tf_forge_4 = {
				name = "Orrik",
				barks = {
					"All quiet by the Ember Gate.",
					"Keep clear of the slag, please.",
					"Armour's warm. Armour's always warm.",
				},
			},
			tf_forge_5 = {
				name = "Cinna",
				barks = {
					"Sweep it up, it falls again.",
					"Ash in my horns. Again.",
					"The mountain never tidies after itself.",
				},
			},
			tf_forge_6 = {
				name = "Falla",
				barks = {
					"Rivets! Buckles! Honest weights!",
					"Best iron this side of the caldera.",
					"Mages pay extra. I let them.",
				},
			},
			tf_forge_7 = {
				name = "Ruk",
				barks = {
					"Fetch this, pump that. Yes, master.",
					"One day my own hammer.",
					"Only burnt one eyebrow today.",
				},
			},
			tf_forge_8 = {
				name = "Maud",
				barks = {
					"Stone-baked flatbread, still hot.",
					"Sit a while, the bench is solid.",
					"No rush. The stew isn't ready.",
				},
			},
			tf_moon_1 = {
				name = "Suzu",
				barks = { "One wick, one wish.", "The lake likes them lit.", "Dusk comes early on the water." },
			},
			tf_moon_2 = {
				name = "Marel",
				barks = {
					"Nets mended, tide gentle.",
					"Silverfin were shy last night.",
					"Something tugged. Something big.",
				},
			},
			tf_moon_3 = {
				name = "Vesper",
				barks = {
					"Moon-leaf, two cups. Careful, hot.",
					"A dab of shadow honey? House secret.",
					"Mind my horns, low doorway.",
				},
			},
			tf_moon_4 = {
				name = "Sen",
				barks = { "Sweep. Breathe. Sweep.", "The leaves return. So do I.", "Quiet steps on the shrine path." },
			},
			tf_moon_5 = {
				name = "Ilvane",
				barks = {
					"This scroll argues with me.",
					"Third rune, fourth line... no.",
					"Back to the library before moonrise.",
				},
			},
			tf_moon_6 = {
				name = "Rei",
				barks = {
					"No master. Good boots.",
					"A blade is company enough.",
					"Keep your hands where the moon sees.",
				},
			},
			tf_moon_7 = {
				name = "Coraline",
				barks = { "Charms, inks, river pearls.", "A lantern for the walk home?", "Prices rise with the moon." },
			},
			tf_moon_8 = {
				name = "Dusk",
				barks = {
					"Scrolls weigh more than they look.",
					"Mind the bridge, coming through.",
					"I should have learned levitation.",
				},
			},
			tf_elder_1 = {
				name = "Wren",
				barks = { "Water first, chat after.", "The ferns are showing off again.", "Good breeze for seeding." },
			},
			tf_elder_2 = {
				name = "Tansy",
				barks = {
					"Mushrooms! The nice kind.",
					"My nose says berries, that way.",
					"Basket's full, tail's tired.",
				},
			},
			tf_elder_3 = {
				name = "Liri",
				barks = {
					"Hmm, that string's gone flat.",
					"The leaves keep perfect time.",
					"One more verse for the tree.",
				},
			},
			tf_elder_4 = {
				name = "Aelo",
				barks = { "Paths clear to the dock.", "Wind's shifting from the sea.", "I saw you before you saw me." },
			},
			tf_elder_5 = {
				name = "Sorrel",
				barks = { "Lyra wants these fresh.", "Mint, moss, gold-leaf. Sneeze.", "Don't nibble the delivery." },
			},
			tf_elder_6 = {
				name = "Linnet",
				barks = {
					"Over, under, over.",
					"This thread came down on the wind.",
					"A bridge line needs a fresh splice.",
				},
			},
			tf_elder_7 = {
				name = "Bracken",
				barks = {
					"Tracks by the roots. Small ones.",
					"Claws sharp, belly empty.",
					"Take what you need, no more.",
				},
			},
			tf_elder_8 = {
				name = "Poppy",
				barks = { "Five, six, spin!", "My ears keep the rhythm.", "The boughs sway, so do I." },
			},
			tf_aster_1 = {
				name = "Hobb",
				barks = { "Move along, nicely.", "Peace in the high quarter.", "My feet know this route by heart." },
			},
			tf_aster_2 = {
				name = "Selwyn",
				barks = {
					"Exam tomorrow. Runes everywhere.",
					"Was it circle first, or sigil?",
					"This tome is heavier than my future.",
				},
			},
			tf_aster_3 = {
				name = "Pim",
				barks = {
					"Warm rolls, coming through!",
					"Bessa counts them. I checked.",
					"Don't sniff, you'll want one.",
				},
			},
			tf_aster_4 = {
				name = "Gilly",
				barks = {
					"Who drops rune chalk everywhere?",
					"Clean cobbles, clear head.",
					"Parade last week, confetti forever.",
				},
			},
			tf_aster_5 = {
				name = "Ambra",
				barks = {
					"Ribbons, strings, fine paper!",
					"A song with every sale.",
					"Harbour goods, fresh off the ship.",
				},
			},
			tf_aster_6 = {
				name = "Lord Caspian",
				barks = {
					"Magic is breeding, you understand.",
					"A sword? How very rustic.",
					"My carriage is late. Again.",
				},
			},
			tf_aster_7 = {
				name = "Ren",
				barks = {
					"A hundred swings before lunch.",
					"They laughed. I kept practising.",
					"Sword first. One rune later, maybe.",
				},
			},
			tf_aster_8 = {
				name = "Jory",
				barks = {
					"Hear ye! Fresh bread in the square!",
					"News! Another climber back from the Tower!",
					"Hear ye! Lost cat, answers to Sir.",
				},
			},
		},
	}

return NpcLines
