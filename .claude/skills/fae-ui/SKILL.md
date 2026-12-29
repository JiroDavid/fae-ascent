---
name: fae-ui
description: Use when adding or changing any window, HUD piece, message, prompt, key or button in Fae Ascent, when text must appear at the top of the screen, when a scene hides the screen, or when UI overlaps, is cut off or cannot be used on a phone or with a gamepad.
---

# Windows, lines, scenes, phone and gamepad

Full detail: `docs/UI_STYLE.md` (look and words), `docs/CONTROLS.md` (keys). Shared parts in `src/client`: `Theme.luau`, `Screens.luau`,
`TopLine.luau`, `ScreenClear.luau`, `CoreScreen.luau`, `MenuBar.luau`, `Rows.luau`, `PadSign.luau`, `ItemPicture.luau`, `UiGlyph.luau`. Use them; do not
build a second way.

## A window
1. `local gui = Theme.screen("Name", order)`, then `local sheet = Screens.sheet(gui, "Title", Vector2.new(w, h), night?)`.
2. Open and close only with `Screens.show(window, lock?, whose?)`, `Screens.hide(window)`, `Screens.toggle(window)`.
   One window is open at a time, and only `Screens` sets the player attribute `UIOpen`.
3. `whose` is the person or place it belongs to: walk 14 studs away and it closes. A hit closes it too (`src/shared/Rules/Leave.luau`).
4. `Screens.tabs(sheet, names, pick)` for tabs, `Theme.scroll` for lists, `Rows.add` for rows, `sheet.compact` for the small layout.
5. A button in the menu: `MenuBar.add`, with `MenuBar.badge` for a number on it.

## Words at the top: TopLine
Nothing else writes at the top of the screen.

| Call | For |
|---|---|
| `TopLine.objective(text, finished)` | the quest line; gold when somebody waits to pay; nil takes it away |
| `TopLine.step(caps, text, learned)` | a first step with the key on it, in place of the objective |
| `TopLine.say(text, colour, seconds)` | news and refusals |
| `TopLine.moment({ kind, key, till, text, colour, seconds, began, ended })` | everything that has to wait its turn |
| `TopLine.fight(on)` | a boss has the place at the top |
| `TopLine.great()` | true while a victory, a level or a skill is told or waits |

The order is in `src/shared/Rules/Moments.luau`: card (victory), level, skill, news. One at a time.
- Only news is cut short by something greater. If more than 2 s of it were left it comes back afterwards.
- News that has waited 15 s is dropped; a refusal (`Theme.danger`) after 4 s.
- The same `key` replaces the one that waits, so three gains become one line.
- A card is not shown while a window is open, and waits while a boss fight or a scene runs.
- `began` and `ended` may fail without silencing the line, but do not wait forever in them.

## Scenes: ScreenClear
`ScreenClear.hide("Who", { Keep = true })` takes all screens away but the named, `ScreenClear.show("Who")` gives them back.
- The first holder keeps it; a second `hide` does nothing. Always reach `show`, also when the scene breaks off.
- A screen that shows and hides itself uses `ScreenClear.set(gui, on)`, **never `gui.Enabled`**, or it is wrong after the scene.
- While `ScreenClear.busy()` nothing is said and no window opens.
- Roblox's own overlay: `CoreScreen.hold(name)` and `CoreScreen.release(name)`.

## HUD
`src/shared/Rules/HudLayout.luau` gives every piece its box. A new piece gets a box there and joins `tests/hudlayout.spec.luau`. It has to hold from
640x480 to 3440x1440. Do not place HUD pieces by eye with own offsets.

## Look
- Steel over the world, a survey sheet for windows, the sword point (`Theme.point`) as the shape. Square corners.
- No emoji, no gradients, no rounded cards. Fonts: Oswald and Merriweather. Colours only from `Theme`.
- Gold is for what is earned or ready to collect. It is not decoration.
- Motion goes through `Theme.tween`, which respects Reduced Motion. Nothing important is told by motion or colour alone.
- Words: short, plain, no em dashes. `tests/words.spec.luau` reads them.

## Phone
- HUD: `Theme.phone()`. Windows: `Theme.small()`, which is also true under 760 px wide. `Theme.onDevice(fn)` runs again when it
  changes. Do not ask for touch to decide a layout.
- Text at least 14 px (12 only bold with an outline). What is pressed is at least 44 px, smaller only for the exceptions in `docs/UI_STYLE.md`.
- Keep clear of the thumbstick, the jump button and the top bar.
- The top has one line on a phone: a message takes the place of the objective. Never count on both being seen.

## Gamepad and TV
- Everything can be reached and closed without a mouse: selection starts on something useful, B closes.
- Pictures of buttons come from `PadSign`, not from letters in the text.
- Prompts in the world that overlap are turned through with the pad: `src/client/PadKeys.luau`, `src/shared/Rules/PadTurns.luau`.
- Keep 5% from the edge on a TV: `Theme.screen` and `Theme.view` do it.
- Tried so far only with simulated input. Say "not verified on a real gamepad" until somebody has.

## A new key
1. `src/shared/Data/Controls.luau` first: a row with `keys`, `pad`, `when` and the `files` that bind it. Touch buttons are placed by the HUD.
2. The table in `docs/CONTROLS.md`.
3. `tests/controls.spec.luau` compares both with what the scripts really bind. Roblox keeps I, O, Escape, Tab and the pad's Start and Select.
4. On a phone the action needs a button of its own, on a pad a free one or a quiet row (`docs/CONTROLS.md`).

## See it without Studio
The scripts call `lune` by name, so `~/.rokit/bin` has to be in `PATH`. A new screen gets a scene in `tools/ui_preview/scenes.luau`.

```
tools/ui_preview/shots.sh "fight bag map" "phone tablet laptop gamepad"     # art/out/ui/<scene>_<device>.png
BACK=picture.jpg tools/ui_preview/shots.sh "fight" "phone"                  # over a picture of the game
tools/ui_preview/walk.sh "crowd dragged leave" "640x480 1000x700"           # prints only what overlaps or leaves the screen
```

The preview is a drawing, not the engine: fonts and Roblox's own buttons are only close.

## Checks that must pass
1. `~/.rokit/bin/lune run tests/run.luau`: 0 failed. Closest specs in `tests/`: `hudlayout controls words coreui leave lessons guide`.
2. `walk.sh` over the scenes you touched prints "nothing touches".
3. In Play: open, close with key, button, by walking away and by being hit; open during a boss fight; die with it open.
4. A phone preset, a small window and gamepad input (skill `fae-lab-test`).
