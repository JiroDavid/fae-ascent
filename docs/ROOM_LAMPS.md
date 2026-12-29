# Light in the rooms

A scan of the place (2026-12-29) walked into every room of the four islands and measured the light at head height: 659
rooms, of which 413 had next to none in most of their floor. 397 of them now have more, 16 are left as they are (below).

| Island | Rooms with new light | of them without any lamp before | Lamps added | Rooms where the old lamps reach further | Dark floor before / after |
|---|---|---|---|---|---|
| Aster | 195 | 185 | 300 | 4 | 99 % / 5 % |
| Elderwood | 46 | 2 | 11 | 40 | 73 % / 13 % |
| Forge | 145 | 74 | 245 | 9 | 86 % / 11 % |
| Moonmere | 11 | 10 | 11 | 0 | 97 % / 5 % |

"Dark" is a sum over the lamps of brightness x (1 - distance / range)^2 below 0.12. That is a model, not a picture: the
guild hall, which looks right, has 0.38 on average. Daylight through windows is not in it.

## How it works
- `src/shared/Data/RoomLampData.luau`: for each room its box and its lamps. Generated, see below.
- `src/shared/Data/RoomLamps.luau`: colours per island and the limits. `on = false` takes all of it away.
- `src/client/RoomLamps.luau`: hangs the lamps up when the player or the camera enters the room, fades them in and takes
  them down after. At most two rooms at once. Nothing in the saved place is changed.
- `src/client/LightShadows.client.luau` leaves these lamps alone and hands over the lamps of the place that a room widens.

## Rules (tests/roomlamps.spec.luau)
- At most three lamps in a room, together with those it had. A room that has three already gets no more: its own reach 1.5
  times as far while somebody is in it.
- A lamp sits just off a hearth, a lantern, a chandelier or a window that is there. Where that does
  not reach there are 83 small lanterns on rods, in the metal of the island, too high to bump into.
- Range 14 to 32, brightness 0.7 to 1. The colours are those the islands' room lamps have already.
- Only the first lamp of a room in Aster casts shadows, none at Graphics Low. In the homelands the merged walls can shut
  a shadowed lamp in (see LightShadows).

## Left as they are
The Moonmere teahouse at 3112, 24, 4208 has four lamps, but they are not in the room that is dark. The covered gallery of
the Sword Academy yard and alcoves of less than 75 square studs are open enough or too small.

## Again after a rebuild
Run the six parts of `tools/roomlamps_studio.luau` one after another in Edit, save what the last one returns, then
`python3 tools/roomlamps.py <file>` and stylua. Run it with the lamps of the place as they are saved.
