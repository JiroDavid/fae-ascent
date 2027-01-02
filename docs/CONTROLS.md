# Controls

Every key, mouse button, pad button and prompt of the game, written 2026-12-29. The table lives in
`src/shared/Data/Controls.luau`; `tests/controls.spec.luau` fails when this page, the list and the scripts differ, when
two actions of the same moment share a key, or when one uses a key Roblox keeps. Change the list first, then the script.

`CombatMode` and `LabMode` turn combat on, `QuestsMode` the quests. Quiet: the pad button does nothing while a prompt or
a window has it. Nothing here has been pressed on a real gamepad yet: **not verified**, see the end.

| Action | Keyboard and mouse | Gamepad | Active | Quiet |
|---|---|---|---|---|
| Attack | MouseLeftButton, J | ButtonR2 | combat on | yes |
| Four skills | Q, E, R, C | ButtonX, ButtonY, ButtonB, ButtonR1 | combat on; E and Y strike while aiming | yes |
| Ultimate | X | DPadUp | combat on | yes |
| Block | MouseRightButton | ButtonL2 | combat on, every weapon (Rules/Guard) | yes |
| Aim | LeftAlt, MouseMiddleButton | - | combat on | yes |
| Finish | E | ButtonY | combat on, next to a boss that is down (the E skill stands back meanwhile) | yes |
| Skip the training | Zero | DPadRight | only while the training in the homeland runs, held for a moment | |
| Jump | Space | ButtonA | always | yes |
| Sprint | LeftShift | ButtonL3 | always, held | |
| Dash | F | - | always; on a pad L1 while L3 is held in | |
| Roll | LeftControl, Z | ButtonL1 | always; held on after the roll it stays in a crouch | yes |
| Crouch, hold to crawl | CapsLock | - | always; a tap crouches until the next tap, held it crawls | |
| Lock the camera | V | ButtonR3 | always; the mouse wheel zooms, one step closer than the closest is first person | |
| Talk, gather, ferry | T | DPadUp | next to it | |
| Sit | L | ButtonX | combat on, next to it. **E** without combat | |
| Drink | Five | ButtonY | at a counter | |
| Bag | B | DPadLeft | always | yes |
| Tally | Six | - | combat on | |
| Attributes | U | - | combat on | |
| Skill tree | K | - | combat on | |
| Move the skill tree | W, A, S, D | Thumbstick2 | the skill tree is open; nobody walks then | |
| Quests | Y | - | quests on | |
| Map | M | - | always | |
| Menu | G | DPadRight | always | yes |
| Next window | - | ButtonL1, ButtonR1 | a window is open | |
| Next page | - | ButtonL2, ButtonR2 | a window with tabs is open | |
| Close a window | - | ButtonB | a window is open; on a keyboard its own key, or a click outside | |
| Change race | N | - | Studio only | |
| Whole skill tree | P | - | combat on, Studio only | |
| Fly, places, speed | LeftBracket, One, Two, Three, Four, Equals, Minus | - | Studio only | |
| Up, down, faster | Space, E, LeftControl, Q, LeftShift | - | while flying, Studio only; the fight does not get these keys then | |
| Test panel | RightBracket | - | lab only | |
| Sound board | Semicolon | - | lab only | |
| Kit moves, last one again | Quote, Comma | - |

## A pad has too few buttons

Prompts borrow three buttons of the fight: D-pad up, X and Y. `client/PadKeys.luau` decides whose turn it is
(`Rules/PadTurns.luau` holds the rule):

- **A fight runs** while an enemy is within 30 studs, or one that is after somebody within 60, or the player strikes,
  blocks or is hurt, and for 3 seconds after. All prompts are off then and every button belongs to the fight.
- **No fight:** the prompt that is on the screen has its button, and the skill on it stays silent. With no prompt on the
  screen the skill works.
- **A window is open:** prompts are off and the fight, the jump and the roll are silent. The D-pad moves the selection.

A keyboard and a phone borrow nothing: their prompts stay up in a fight, so on a keyboard each needs a key of its own.

The bag and the menu have a button; the skill tree, attributes, quests and map are reached from there with L1 and R1.

## Walking while a window is open

- The bag, attributes, quests, map, menu, a talk, a shop, a counter and the ferry leave the world visible: keys and stick
  keep walking. On touch the stick is gone while any window is open.
- The skill tree and the choice of a race hide the world, so nobody walks: keys, stick and touch all stop. In the skill
  tree W, A, S, D and the right stick move the tree instead, the left stick and the D-pad move from skill to skill.
- The tree can also be dragged with the mouse or a finger. Where it does not fit as a whole, two stones or two fingers
  bring it closer and further.
- A blow closes the skill tree, with "You were hit, the window closed" at the top. The first choice of a race stays open.

## Sprint on a phone

There is no button for it: the thumbstick pushed all the way (95%) for 0.35 seconds is a sprint, until it comes back
under 80%. It costs the same stamina and ends the same way when that runs out. The rule is `Rules/Sprint.luau`.

## Keys that Roblox keeps

| Key | What Roblox does | In the game |
|---|---|---|
| Escape, ButtonStart | its own menu, cannot be taken over | unused |
| ButtonSelect, BackSlash | selecting on the screen without a mouse | unused |
| Tab, Slash, Backquote, Period | player list, chat, backpack, kept free | unused |
| I, O, Left, Right | zoom and turn the camera | unused |
| Up, Down, PageUp, PageDown, Home, End, Return, Backspace | move, scroll and press on the screen | unused |
| F9, F11, F12, Print | console, full screen, recording, picture | unused |
| DPad, ButtonA, ButtonB | move and press in an open window | silent for the fight while a window is open |
| ButtonR3 | zoom | the camera lock. The zoom has nowhere to go, nearest and furthest are the same |
| Shift | mouse lock | sprint. `StarterPlayer.EnableMouseLockOption` is off in the place, leave it off |
| 0 to 9 | pick a tool | 5 drinks. The game has no tools; the day it gets one, 5 has to move |
| Right mouse button | turn the camera | block. The camera turns without it |

## What was changed on 2026-12-29

- Drinks: G to 5, and D-pad right to Y. G is the menu.
- Chairs: on a pad back to X, which D-pad up shared with talking and the ultimate.
- Menu: ButtonStart to D-pad right. Map: ButtonSelect to none. Skill tree: D-pad right to none.
- Test panel of the lab: L to `]`, L is the chair there. Flying in Studio: F to `[`, F is the dash.

## Not verified

Only a gamepad in hand can show these; the tests check the rule and the lists, not the feel:

1. That a press on a prompt never sets off the skill as well, in either order (0.15 seconds of care on both sides).
2. That X, Y and D-pad up show the right picture on the prompt.
3. That closing a window with B does not cast the skill on B.
4. That nobody walks behind the skill tree in the real game with keys, stick and thumb, and that a blow closes it.
5. That two fingers on the tree bring it closer without choosing a skill.
6. That a thumb on a real phone reaches 95% without trying, and does not sprint when it only wants to walk.
