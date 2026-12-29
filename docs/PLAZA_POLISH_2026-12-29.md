# Aster plaza polish, 2026-12-29

Jiro's brief is in the vault note "Jiro Feedback 2026-12-29". No new models; nothing removed.

## In the place (saved, not published)
- Fountain x1.3 about its foot. Ring wall taller: NE x1.22, NW x1.16, SW x1.26, SE x1.12 (the arcade climb in Data/Perches is on SE and needs hops under 16 studs).
- 22 banner lamps along the four paths and 2 at the gate, copies of AsterThemeCity.BannerPole_07, in AsterUnity.PlazaLamps.
- Stalls moved to the ends of the north and south paths, the monument off the west path, one bench out of the middle.
- Plaza field and steps 35 percent lighter. AsterPaving.GateWay is the way to the gate; two orchard trees moved aside.
- SpawnLocation on the ground, invisible (it was a red plate 16 studs up).

## In the code
- client/PlazaLights: fixed lights without shadows. AsterLife leaves the plaza alone.
- LookZones.ASTER night values: brighter blue moon fill, softer bloom. This is the whole city, not only the plaza.
- Ambience: fireflies in the city few, small, dim. NightGlow: golden fountain star.
- Data/TowerGate, MapLayout, NpcCast: gate and Olwen at the round wall tower below the north steps.

## Undo
- Code: git tag `plaza-before-2026-12-29`.
- Place: version 935, or ServerStorage.PlazaBackup_2026_12_29 (AsterPlaza, AsterUnity, the plaza pieces of AsterPaving, SpawnLocation). The two orchard trees and AsterPaving.GateWay are not in it.
