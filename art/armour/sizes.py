"""The blocky body of a player in Blender space: middle and half size of every body part (Data/NpcKitData, rest)."""
REST = {
    "Head": ((0, 0, 4.867), (.58, .58, .591)), "UpperTorso": ((0, 0, 3.442), (.972, .502, .849)), "LowerTorso": ((0, 0, 2.393), (.996, .502, .2)),
    "LeftUpperArm": ((1.472, 0, 3.621), (.5, .501, .621)), "LeftLowerArm": ((1.472, 0, 2.991), (.5, .501, .559)), "LeftHand": ((1.472, 0, 2.327), (.492, .514, .158)),
    "LeftUpperLeg": ((.498, 0, 1.721), (.497, .487, .682)), "LeftLowerLeg": ((.498, 0, .858), (.497, .487, .65)), "LeftFoot": ((.498, 0, .156), (.505, .5, .156)),
}
for k in [k for k in REST if k.startswith("Left")]:
    (x, y, z), h = REST[k]
    REST["Right" + k[4:]] = ((-x, y, z), h)
