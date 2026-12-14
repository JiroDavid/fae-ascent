# Movement and flight rebuild

## Why
Jiro dislikes the current movement: it feels stiff and the animation is too basic. Wanted: fluid, dynamic movement with a custom animation pack, and fairy flight like ALfheim Online.

## Goals
- Custom animations: idle, walk, run, sprint, jump, double jump, fall, land, roll, dash, climb, swim idle, swim, take-off, hover, fly, boost.
- Smooth acceleration, turning and blending; playback speed matched to ground speed.
- Flight: unlimited outside combat, a meter in combat, unlocked by a flight training quest.

## Not doing
- Wall run and glide (flight replaces them).
- Replacing players' avatars: everything plays on their own R15.

## Approaches
1. Patch the current Humanoid velocity code: fastest, keeps the stiffness.
2. Our own states on Roblox's ControllerManager (picked): smooth physics, no beta dependency.
3. Full Character Controller Library with custom abilities: needs a Studio beta.
Server Authority is left for a later anti-cheat pass; the server checks the flight unlock and speed.

## Parts
- `art/anims.py`: clips defined in Roblox joint space, previewed in Blender, written as KeyframeSequences and uploaded.
- Client: state machine, Input Action System, animation blending, lean and bank on top, camera feel.
- Server: unlock flag, combat timer, sanity checks.

## Order
Animations, then controller, then flight and the training quest, then wings. The 10,000 stud world follows.
