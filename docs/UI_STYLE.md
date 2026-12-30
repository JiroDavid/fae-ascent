# UI style: drawn blade and surveyor's sheet

Two materials, no third one.

- **Steel**, for everything over the world. Health, mana and stamina are the edges of one sword. The stone of the
  race sits in its pommel with the level inside. Skills are dark stones on their corner with icons drawn in code.
- **The survey sheet**, for every window. Limestone paper from Aster, bark ink, a double hairline with round corners,
  numbered plates, and the title on a thin blade. The skill tree is the slate-blue back of the same sheet.

One detail belongs to this game alone: whatever acts ends in a sword point. The health bar, the "go" button, the
line under a title, a progress bar and a news slip are all one shape (`Theme.point`).

## Colours (`Theme.luau`)

| Name | Use |
|---|---|
| `panel`, `light`, `well`, `line` | paper: sheet, raised row, sunk well, hairline |
| `ink`, `soft` | text, second text |
| `night`, `deep`, `chart` | stones over the world, their shade, dark hairlines, the skill tree |
| `steel`, `white` | rims and text over the world, the piece of health that was just lost |
| `accent` | wax red, only for what you press |
| `gold` | only for what is earned or aimed at: goal, level, finished quest, ready ultimate |
| `good`, `danger` | yes and no, always together with a word or a shape |
| `health`, `mana`, `stamina` | the three edges |

The colour of the race shows on the pommel, the rims of ready skills and the fifth hit of a combo. Nowhere else.

## Type

Oswald Bold for names, numbers and buttons. Oswald Regular for labels. Merriweather for sentences, and its italic for what
somebody says. Smallest size 14 px, or 12 px bold with an outline or on a plate. Titles are in capitals, nothing else is.
Size and stroke are never tweened.

## Shapes and spacing

- Round corners since 2026-12-29 (Jiro: "less squary"): `Theme.round` with `WINDOW` 18, `CARD` 12 (cards, rows, buttons),
  `PICTURE` and `TAG` 8. Diamonds, sword bars and the maps keep their shape. No gradient buttons, no glass, no emoji, no icon packs.
- Icons come from `UiGlyph` (24 px grid, filled shapes, one colour) or from `SkillArt`.
- Rows are 6 px apart, sheets have 20 px at the sides. Everything that is pressed is 44 px, the drawing may be smaller.
  Two exceptions on a phone, 38 to 42 px high because the sheet is 272 px tall: buttons in a title line and in the tree.

## Motion

| What | How |
|---|---|
| Press | 0.93 for 0.07 s, back in 0.16 s |
| Sheet opens | from 0.94 in 0.18 s, closes at once |
| Lost health | white piece waits 0.2 s, drains in 0.6 s (`Flinch.chunk`), the number stands at the break for 0.9 s |
| Combo hit | number from 1.16, every fifth from 1.35, back in 0.16 s |

Reduced Motion: `Theme.tween` sets the end value at once and pulses stand still. Nothing that carries meaning is lost.

## States

- **Skill**: ready (rim in race colour), resting (the number takes the place of the icon, the shade runs out), too dear (dark
  icon, no number), shut (`Lv 7`, slate rim), ultimate ready (gold rim).
- **Low health**, under 30%: red blade, chips cut out of the steel, red rim, a tint that stays at the edges of the screen.
- **Button that cannot be used**: flat paper, and the text says why.
- **Boss**: its blade replaces the objective. A stone at each phase turns dark once passed. The stance grows from the
  middle and turns gold over 80%.
- **A boss wakes or falls** (`BossTitle`, `BossScene.client`): its name large in the lower third with no box, a blade
  under it, the epithet (`Data/Creatures`) in italic. Fallen: a line strikes it out, the world goes quiet, then the card.

## Where things are

| | Phone | Tablet | Desktop, gamepad |
|---|---|---|---|
| Sword | top strip | bottom centre | bottom centre |
| Map | top left, 66 px, the name of a place for 5 s | top left | bottom left |
| Skills | rows of three above the jump button, attack and aim left of it | same, further apart | chain at bottom right |
| Combo | right, under the strip | same | above the chain |
| Objective, notices, boss | one line at the top centre | two lines | two lines |
| Windows | top strip, right | same | same |

What works on yourself for a while stands in small stones over the sword, on a phone beside the small map (`Lasting.client`,
rule `Rules/Lasting`): the drink with the enemies that are left, then strength, haste, armour, swiftness, guard and shield
with their seconds. Hover or tap says what it does. A new lasting effect gets its line in the rule, nowhere else.

The stamina bar beside the body (`StaminaBar`, rule `Rules/BarView`) shows only while stamina is spent or comes back, and
not in first person, where the edge of the sword is enough.

In a fight only health, mana, stamina, skills, combo, map and one objective show. Nothing opens over the middle by itself.
A phone in a fight covers 11% of the screen at most and nothing of the middle half (measured on 800 x 360). The runes stand
49 px apart, so no two 44 px targets touch each other, the jump button or the stick.
A phone gets its own arrangement of every sheet (`sheet.compact`), not a shrunken one.

## Any window

With a keyboard or a gamepad `Rules/HudLayout` places every piece of the HUD, for windows from 640 x 480 to 3440 x 1440. The
map and the skills hold the lower corners, the sword gets what is between: first it leaves the middle, then it gets shorter.
Everything shrinks evenly down to 0.86, under that the letters on the stones could not be read. The lines at the top stand in
one column, and the news takes the place of the objective when both would reach the middle third of the window.
A new piece gets its box there and joins the list in `tests/hudlayout.spec.luau`, which walks through all sizes with
everything on. Windows under 760 px wide use the arrangement of a phone (`Theme.small`), chosen when the player joins.

## Windows that belong to somebody

`Screens.show(window, false, whose)` with the part of a person or a place: the window closes by itself once the player is more
than 14 studs away (at the ferry 4 more than where it was opened), is hit, falls for 0.7 s, or the other one is gone. The
rules are in `Rules/Leave`. Bag, attributes, skills, quests, map and menu belong to nobody and stay.
Only `Screens` sets the player attribute `UIOpen`, always true or false: no jump, roll, dash or attack starts while it is true.
Walking goes on behind a window. Behind the skill tree and the choice of a race it does not (`Screens.still`), they hide the
world. A blow closes the skill tree and a line at the top says so. On touch the stick is gone while any window is open.

## Keys

All of them stand in `src/shared/Data/Controls.luau`, with `docs/CONTROLS.md` for people and `tests/controls.spec.luau` to
keep them true. The Controls tab reads the same list. A new key goes in there first.

| | Keyboard | Gamepad | Touch |
|---|---|---|---|
| Attack | click, J | R2 | sword stone, hold |
| Skills, ultimate | Q E R C, X | X Y B R1, D-pad up | stones above jump |
| Block or aim | right click, Alt only aims | L2 | shield stone, crosshair stone |
| Sprint | Shift | L3 | none yet |
| Dash, roll | F, Ctrl or Z | L3 with L1, L1 | arrows, bent arrow |
| Finish | H | D-pad down | the stone on the enemy |
| Lock the camera | V | R3 | |
| Talk, sit, drink | T, L, 5 | D-pad up, X, Y | tap the prompt |
| Bag, attributes, skills | B, U, K | D-pad left, then L1 and R1 | stones at the top |
| Quests, map, menu | Y, M, G | D-pad right is the menu, L1 and R1 the rest | stones at the top |

I and O belong to the zoom of Roblox's camera and never arrive. Start and Select belong to Roblox as well. In an open window
the D-pad moves the selection, L1 and R1 go to the window before and after, and B closes.

## First steps

`FirstSteps.client` teaches eight things, one line at a time in the place of the objective: walk, sprint, vault, strike,
roll through a warning, skill, aim, finisher. A line comes when its moment is there (an enemy is near, the ground is red),
shows the key of the device in hand and leaves with a gold tick once the thing is done. Doing it without the line counts.
`Rules/Lessons` picks the next one. What is learned and the switch in the menu are saved in `Account.settings`; switching it
on again after everything is learned starts over. Whoever already had a level or a finished quest starts with all of them learned. A new lesson goes to the end of
`Lessons.ORDER`, its place there is its bit in the save attribute.

## Minimap and map

- Both are drawn from data of the built place: `Rules/Chart` knows the ground every 8 studs, every tree
  crown and every roof. `docs/WORLDGRID.md` says how to renew it.
- The land itself is painted offline: `tools/mapsheet.sh [ids]` writes `art/out/maps/<id>.png` (the inked sheet) and
  `<id>_ground.png` (bare ground for the minimap). Upload them and put the ids in `Data/MapSheets.pictures`. Paint and
  upload again after the world, the colours or a view in `MapSheets.views` changed, or signs and land drift apart.
- Id 0, or a picture that does not come in 8 seconds: the land is drawn out of gradients, coarser. The engine shows only
  about a thousand different gradients and leaves the rest white, so one sheet stays under 700 and is dropped when its tab closes.
  The published place does not allow editable images, so nothing may need them.
- Live on top of the pictures: trails, Aster's wall and signs, on the minimap also crowns and roofs, so they stay sharp.
  Giants are nearly clear, people live under them.
- The colours of an island are in `Data/MapSheets`, `paper` for the big map and `ground` for the minimap. Path is always the
  lightest tone, crowns the darkest green, roofs the colour of the race.
- `Rules/Marks` is the one list of places for both: fields with a border (red hunts, two lines for a boss, green gathers),
  ferry and camp signs, halls, and a gold stone for whoever has a quest (`!`) or owes a pay (tick). `MapStamp` draws them.
  A new sort of place goes there, never into only one of the two.
- A ferry sign turns gold when the quest leads there.

## Roblox's own interface

- The player list and the chat lie above everything of ours and catch the clicks. `Screens` takes them away while a window
  is open and the ferry while it sails, both through `CoreScreen` (rule: `Rules/CoreUi`). A new thing that fills the
  screen without `Screens` calls `CoreScreen.hold(name)` and `CoreScreen.release(name)`.
- Health, Backpack, EmotesMenu and Captures are off for good, `CoreUi.NEVER`. The Roblox menu button stays.
- Studio's screen_capture and the preview do not show Roblox's interface: click in Play.
- What can be pressed without a window stands in the top strip or at the bottom, never under the bar in the upper corners.

## Modules

- `Theme` colours, faces and shapes. `UiGlyph` icons. `Screens` sheets and tabs, one open at a time.
- `MenuBar.add(name, glyph, action, key)` and `MenuBar.badge(name, text)` for the stones at the top right.
- `sheet.resize(height)` makes a sheet as tall as its contents, the title stays where it is. Phones ignore it.
- `Screens.stop(name, window)` puts a window in the row that L1 and R1 step through.
- `TopLine.step(caps, text, learned)` is the line of the first steps, `nil` takes it away.
- `TopLine.objective(text, finished)`, `TopLine.say(text, colour, seconds)`, `TopLine.fight(on)`.
- `Rows.add(list, order, row)` for anything with a name, a line and one button. `ItemPicture` for models of items:
  a mesh of `art/items` for materials, meals, drinks and story items (docs/ITEMS.md), a weapon, an outfit, armour or belt piece on the player's own body, a temper on the weapon in his hand. Lists show still pictures;
  only the selected item gets `turns = true`, and a new one stops the one before it.
- A row with `pick` opens on a press (`open`): large picture, all of its text. What a thing costs is never cut off, open or not.
- `Rules/TreeView` places the skill tree for a window of any size: the whole height, the panel beside it or below it, and
  the zoom at which its names can be read. `tests/treeview.spec.luau` walks through the sizes.
- `SkillBar`, `BossBar`, `FerryMenu`, `IslandMap`: how to use each stands in its first lines.

## The Tally (lab only, `Features.Book`)

On in the lab, in the main game with `CombatMode` and `BookMode`. Rules `Rules/Book` and `Rules/Relic`, the relics
`Data/Relics`, server `Services/BookService` and `Services/RelicService`, screen `client/Book.client` (window on 6, the
hunt at the right edge) and `client/Slips`.

- A slip is a small sheet with a wax seal: level, new skill, relic, new page, finished hunt. It waits in the queue of
  `TopLine` and never comes within 4 s of your own blow, while something struck you, or over a window.
- A relic is felt first (one soft shaft of light over the body, one sound), then its slip shows the weapon turning.
  Common drops stay as they were.
- Buttons in the list are quiet (an outline in the page's ink); only what is pinned is filled red.
- An enemy never met gets no button, only the place. A relic never found is `???` and a black shape.
- For filming in the lab: `workspace:SetAttribute("LabPrize", true)` on the server makes the next relic certain.

### Relics

One per enemy, in the form of whatever weapon is in the hand, so its strength is that weapon's and it grows with the
player. The same enemy gives it again for rank 2 to 5; only the trait grows. Iron relics hit plain, fae ones carry the
element of the race. Traits answer to plain and charged blows, blocks and defeats, never to skills.

| Enemy | Relic | Hits | Trait, rank 1 to 5 |
|---|---|---|---|
| Slime | Dewglass | element | a defeat restores 2 to 4% health |
| Bristle Boar | Tuskwall | plain | closing and charged blows push 2 to 4 studs further |
| Briar Spitter | Briar Needle | plain | first blow on an unhurt enemy slows it 15 to 30% for 2 s |
| Ridge Wolf | Ridgefang | plain | every third blow in a row bleeds 12 to 24% of it over 3 s |
| Oni Warrior | Redhorn | plain | closing and charged blows: the enemy deals 6 to 10% less for 4 s |
| Wild Wendigo | Hollow Antler | element | closing blows: the enemy takes 4 to 8% more for 4 s |
| Road Bandit | Tollkeeper | plain | a defeat gives 8 to 16% speed for 4 s |
| Bramble Witch | Thornkiss | element | perfect block roots 0.5 to 0.8 s, once every 6 s per enemy |
| Thorn Golem | Heartroot | plain | perfect block gives 8 to 16% armour for 3 s |

## Testing in Studio

"Test" beside Roblox's buttons in the top bar unfolds the race swap (N) and the full skill tree (P). It starts folded and is
never there outside Studio.

## Looking at it without Studio

`BACK=picture.jpg tools/ui_preview/shots.sh "fight bag map" "phone tablet laptop gamepad"` runs the real client scripts
against a small stand-in of the engine and writes pictures to `art/out/ui`. It warns about cut-off text, small text and
default borders. It is no replacement for Studio: models in viewports, gamepad pictures, real touch and Roblox's own
line breaks are not in it. A size like
`683x764` works in the place of a device. Scenes are in `scenes.luau`. `guide` plays the first steps up to the first skill and reports a wrong line as a problem.
`tools/ui_preview/walk.sh "crowd dragged leave" "640x480 1000x700"` makes no pictures: it measures where the real scripts put the
pieces and names those that touch, leave the window or stand in the middle.

## Words

What the player reads is short and plain, checked by `tests/words.spec.luau`.

- enemies (not foes, prey, monsters), damage (not harder, softer), combo, health, mana, stamina, stance, shield, XP, coins
- a number says what it does: "deal 10% more damage", "a shield worth 20% of your health"
- a skill of the tree that only makes your five skills stronger is called TRAINING, its panel names the skills and by how much
- a quest has a `task`, one line that says what to do, and its reward stands under it. The people of the city speak in their own voice, the interface does not
- no long dashes, no name of a place or a god without what it is

## Fingers and gamepads

- a button is 44 px at least on a touch screen, letters 12 px. `tools/ui_preview/render.py` prints SMALL BUTTON, small text and UNDER stick or UNDER jump
- nothing lies over the tree: its - and + stand in the title line
- with a gamepad something always has the focus (`Screens`, `focus`): a list that is written anew passes it to the nearest button. The frame is `PlayerGui.SelectionImageObject`: ink on paper, gold in windows with the attribute `Night`
- lists go through `Theme.scroll`, so the focus lands on a card and never on the list
- B closes and stands on the cross, L1 and R1 go to the next window. L2 and R2 turn the pages of a window with tabs. The scene `pad` of the preview walks through all of it
- pictures and names of pad buttons come from `PadSign` (RB on Xbox, R1 on PlayStation), a finger gets none
- on a television (`GuiService:IsTenFootInterface`) `Theme.screen` keeps 5% free on every side and `Theme.view` is the size without it

## Counters

- each part of a price answers for itself (`Rules/Counter.costs`): tick and ink for what is there, cross and red for what is missing, missing first
- a counter answers: the button says Bought or Made for 0.38 s and can be pressed again meanwhile, the picture jumps, the coins run (`Purse`). With Effects off or Reduced Motion nothing moves, the word stays
- a picture of a weapon stands as far away as `Rules/PictureFit` says for its frame, also while it turns

## Great moments

- One voice at the top, `TopLine.moment`, in the order of `Rules/Moments`: victory card, level, new skill, then all news. Never two at once. News makes way and comes back when more than two seconds of it are left. The gold edges and the sound of a level belong to its line, and new badges wait until all of it is said
- `Victory.client` is the card after a boss: title, what this player got, who fought (five names, in the order of the alphabet). It ends above the middle third (`HudLayout.card`), stays 3.8 s, asks for nothing, goes when a window opens. The server sends `Victory` only to those who were paid and are still near the arena
- the blade of a boss runs empty and breaks before the card comes. With Effects off or Reduced Motion it only fades
- while a scene has the screen (`ScreenClear.busy`) nothing is said and no window opens. A screen that goes on and off by itself uses `ScreenClear.set(gui, on)`, never `gui.Enabled`
