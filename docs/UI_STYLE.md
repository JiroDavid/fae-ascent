# UI style: drawn blade and surveyor's sheet

Two materials, no third one.

- **Steel**, for everything over the world. Health, mana and stamina are the edges of one sword. The stone of the
  race sits in its pommel with the level inside. Skills are dark stones on their corner with icons drawn in code.
- **The survey sheet**, for every window. Limestone paper from Aster, bark ink, a double hairline with squared corners,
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

- Square corners and 45 degree cuts. No rounded cards, no gradient buttons, no glass, no emoji, no icon packs.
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

## Where things are

| | Phone | Tablet | Desktop, gamepad |
|---|---|---|---|
| Sword | top strip | bottom centre | bottom centre |
| Map | top left, 84 px | top left | bottom left |
| Skills | arc round the jump button | same | chain at bottom right |
| Combo | right, under the strip | same | above the chain |
| Objective, notices, boss | one line at the top centre | two lines | two lines |
| Windows | top strip, right | same | same |

In a fight only health, mana, stamina, skills, combo, map and one objective show. Nothing opens over the middle by itself.
A phone gets its own arrangement of every sheet (`sheet.compact`), not a shrunken one.

## Modules

- `Theme` colours, faces and shapes. `UiGlyph` icons. `Screens` sheets and tabs, one open at a time.
- `MenuBar.add(name, glyph, action, key)` and `MenuBar.badge(name, text)` for the stones at the top right.
- `TopLine.objective(text, finished)`, `TopLine.say(text, colour, seconds)`, `TopLine.fight(on)`.
- `Rows.add(list, order, row)` for anything with a name, a line and one button. `ItemPicture` for models of items.
- `SkillBar`, `BossBar`, `FerryMenu`, `IslandMap`: how to use each stands in its first lines.

## Looking at it without Studio

`BACK=picture.jpg tools/ui_preview/shots.sh "fight bag map" "phone tablet laptop gamepad"` runs the real client scripts
against a small stand-in of the engine and writes pictures to `art/out/ui`. It warns about cut-off text, small text and
default borders. It is no replacement for Studio: models in viewports, gamepad pictures, real touch and Roblox's own
line breaks are not in it. Scenes are in `scenes.luau`.
