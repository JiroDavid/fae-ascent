"""Slime: a mound of dew jelly that has swallowed a climber's sword up to the hilt. The hilt stands out of its crown and
the blade shows through. Opaque: the light inside is painted, so thirty of them cost no blending on a phone.

Design units are studs."""
import numpy as np
from mathutils import Matrix

from kit import Body, mix, noise, ramp, rgb
from shapes import Soft, at, box, curve, join, lathe, rot, tube, turned

SCALE, STAND, ATLAS = 1.0, 1.5, 512
WAIST, SWORD = (0, 0.05, 0.95), (0.10, 0.42, 2.38)
EYE = (0.54, -1.10, 1.72)
TILT = rot(-24, 10, 0) @ Matrix.Scale(1.28, 4)

LIGHT, MILK, MID, DEEP, FOOT = rgb("BDF3CF"), rgb("E9FFF0"), rgb("5CCB9C"), rgb("268B84"), rgb("17565F")
INK, GOLD, GOLD_DEEP, STEEL = rgb("14303A"), rgb("D2A24C"), rgb("7E5528"), rgb("DDF6EE")
WINE, WINE_DEEP = rgb("8C2F3A"), rgb("541B2A")


def body():
    b = Body("Slime", SCALE)
    b.root, b.face = (0, 0, STAND), (0, -1.0, 1.55)
    b.flinch = ["Root", "Top"]
    b.dense = {"RightEye": 1.6, "LeftEye": 1.6, "Core": 1.3}

    # the foot of the mound: wide, with slow lobes where it creeps
    s = Soft()
    s.ball((0, 0.05, 0.62), (1.50, 1.42, 0.78), 0.1)
    s.ball((0, 0.05, 0.22), (1.52, 1.44, 0.42), 0.35)
    for a, r, far in ((12, .46, 1.32), (64, .36, 1.40), (118, .48, 1.30), (171, .38, 1.38), (222, .50, 1.28), (268, .34, 1.42), (318, .44, 1.34)):
        x, y = far * np.cos(np.radians(a)), far * np.sin(np.radians(a))
        s.ball((x, y + 0.05, 0.16), (r, r, 0.26), 0.34)
    s.box((0, 0, -1), (4, 4, 1), 0.02, 0.10, cut=True)
    b.add("Body", "jelly", s.mesh(0.085, 460), 180)

    # the dome, drawn up a little where it clings to the sword
    s = Soft()
    s.ball((0, 0.02, 1.36), (1.42, 1.33, 1.06), 0.1)
    s.bone((0.02, 0.18, 2.0), (0.10, 0.41, 2.42), 0.52, 0.20, 0.42)
    s.ball((0, -0.42, 1.22), (1.10, 0.98, 0.50), 0.3)
    b.add("Top", "jelly", s.mesh(0.08, 620), 180)

    # eyes that roll shut: the back of each ball is painted as its lid
    for sx, part in ((1, "LeftEye"), (-1, "RightEye")):
        ball = lathe([(0, -0.29), (0.15, -0.245), (0.245, -0.09), (0.245, 0.09), (0.15, 0.245), (0, 0.29)], 12)
        b.add(part, "eye", turned(ball, at(sx * EYE[0], EYE[1], EYE[2], rot(0, sx * 10, sx * 26) @ Matrix.Scale(1.22, 4))), 180)

    # the hilt, standing where the blade went in
    up = at(*SWORD, TILT)
    grip = lathe([(0.085, 0.22), (0.105, 0.36), (0.085, 0.50), (0.10, 0.64), (0.08, 0.78)], 7)
    b.add("Core", "grip", turned(grip, up), 50)
    b.add("Core", "gold", turned(lathe([(0, 0.74), (0.12, 0.80), (0.165, 0.90), (0.12, 1.01), (0, 1.06)], 7), up), 30)
    wing = curve([(-0.52, 0, 0.36), (-0.34, 0, 0.21), (0, 0, 0.17), (0.34, 0, 0.21), (0.52, 0, 0.36)], 7)
    b.add("Core", "gold", turned(tube(wing, [0.045, 0.085, 0.10, 0.125, 0.10, 0.085, 0.045], 5, 0.8, up=(0, 1, 0)), up), 35)
    b.add("Core", "steel", turned(box((0.20, 0.07, 0.62), 0.0), up @ at(0, 0, -0.12)), 20)

    b.joint("Root", "HumanoidRootPart", "Body", (0, 0, 0))
    b.joint("Top", "Body", "Top", WAIST)
    b.joint("Core", "Top", "Core", SWORD)
    b.joint("RightEye", "Top", "RightEye", (-EYE[0], EYE[1], EYE[2]))
    b.joint("LeftEye", "Top", "LeftEye", EYE)
    return b


def paint(c):
    P, N, x, y, z = c.P, c.N, c.x, c.y, c.z
    out = np.zeros_like(P)
    top = N[:, 2]
    # light goes in at the crown and gathers low on the far side, the way it does in jelly
    body = mix(DEEP, MID, ramp(z, .15, 1.25))
    body = mix(body, LIGHT, ramp(z + top * .35, 1.35, 2.75) * .85)
    body = mix(body, FOOT, ramp(-z, -.42, -.02) * .75)
    pool = np.exp(-(((x - .35) / .85) ** 2 + ((z - .62) / .30) ** 2)) * ramp(-N[:, 1], .1, .8)
    body = mix(body, LIGHT, pool * .55)
    body = mix(body, LIGHT, np.exp(-(((x + .2) / .9) ** 2 + ((z - .7) / .30) ** 2)) * ramp(N[:, 1], .1, .8) * .45)
    # the blade inside: seen through the back and the left flank, blurred by the jelly
    way = np.array([np.sin(np.radians(10)) * np.cos(np.radians(24)), np.sin(np.radians(24)) * 1.0, np.cos(np.radians(24))])
    way /= np.linalg.norm(way)
    rel = P - np.array(SWORD)
    down = -(rel @ way)
    side = x - SWORD[0] + way[0] * down
    wide = .15 * ramp(-down, -2.0, -1.55)
    seen = ramp(-(np.abs(side) - wide), -.07, .05) * ramp(down, -.05, .2) * ramp(-down, -2.05, -1.9)
    behind = ramp(N[:, 1] + .2 * top, -.05, .35)
    belly = ramp(-N[:, 1], .1, .5) * ramp(-z, -.92, -.75) * .55
    body = mix(body, STEEL, seen * np.maximum(behind * .72, belly))
    body = mix(body, DEEP, ramp(-np.abs(np.abs(side) - wide - .10), -.09, 0) * behind * ramp(down, .1, .3) * ramp(-down, -2.0, -1.8) * .30)
    # bubbles
    for bx, by, bz, r in ((-.98, -.95, .60, .17), (-1.32, -.40, 1.42, .11), (-.70, -1.25, .42, .08), (1.05, -.95, .50, .12), (1.32, -.25, 1.50, .16), (1.15, -.55, 1.95, .09), (1.42, .1, .8, .14), (.75, .95, 1.6, .15),
                          (-.85, 1.15, .75, .15), (-1.1, .72, 1.55, .10), (-1.45, .15, .75, .12)):
        d = np.sqrt((x - bx) ** 2 + (y - by) ** 2 + (z - bz) ** 2)
        d = np.where(d < .45, d, 9)
        body = mix(body, MILK, np.maximum(ramp(-np.abs(d - r), -.034, -.012), ramp(-d, -r, -r + .02) * .25) * .6)
    # one clean window of sky on the crown, and its small echo
    spot = ((x + .52) / .34) ** 2 + ((z - 2.03) / .17) ** 2 - (x + .52) * (z - 2.03) * 6
    body = mix(body, MILK, ramp(-spot, -1.15, -.85) * (y < 0) * .95)
    spot = ((x + .93) / .09) ** 2 + ((z - 1.72) / .09) ** 2
    body = mix(body, MILK, ramp(-spot, -1.2, -.8) * (y < 0) * .9)
    # the seam between the halves is its mouth: when the crown tips back it gapes, and inside it is dark
    crown, foot = c.on("Top"), c.on("Body")
    front = ramp(-(y + .35 * np.abs(x)), .05, .55)
    maw = np.maximum(crown * ramp(-z, -1.02, -.96), foot * ramp(z, 1.05, 1.11))
    body = mix(body, mix(INK, DEEP, .25), maw * front)
    lip = np.maximum(crown * np.exp(-((z - 1.12) / .07) ** 2), foot * np.exp(-((z - .95) / .07) ** 2))
    body = mix(body, LIGHT, lip * front * .5)
    out[c.mat("jelly")] = body[c.mat("jelly")]

    # eyes: the front is dark with a glint, over the top comes the lid
    side_ = np.where(x > 0, 1, -1)
    ex, ey, ez = (x - side_ * EYE[0]) / 1.22, (y - EYE[1]) / 1.22, (z - EYE[2]) / 1.22
    # cut low towards the middle: that is the whole scowl
    lid = ramp(ey * .55 + ez * .95 - side_ * ex * .55, .055, .07)
    eye = mix(INK, rgb("1F6B72"), ramp(-ez, .02, .22) * .8)
    eye = mix(eye, np.ones(3), ramp(-np.hypot(ex + side_ * -.05 , ez - .035), -.075, -.055) * (ey < 0))
    eye = mix(eye, rgb("9BE8D0"), ramp(-np.hypot(ex - .06, ez + .11), -.055, -.035) * (ey < 0))
    # closed, the crease is what is left of the eye
    skin = mix(MID, LIGHT, .42)
    crease = np.abs(np.degrees(np.arctan2(ez, -ey)) - 112 + 60 * np.abs(ex)) / 9
    skin = mix(skin, INK, ramp(-crease, -1.2, -.8) * (np.abs(ex) < .19))
    out[c.mat("eye")] = mix(eye, skin, lid)[c.mat("eye")]

    up = np.array(TILT.to_3x3().inverted())
    h = ((P - np.array(SWORD)) @ up.T)[:, 2]
    wrap = .5 + .5 * np.sin(h * 52 + np.arctan2(y - SWORD[1], x - SWORD[0]))
    out[c.mat("grip")] = mix(WINE, WINE_DEEP, wrap * .7)[c.mat("grip")]
    out[c.mat("gold")] = mix(mix(GOLD, GOLD_DEEP, ramp(-top, -.1, .8) * .7), rgb("F6DC98"), c.edge * .8)[c.mat("gold")]
    out[c.mat("steel")] = mix(STEEL * .8, STEEL, c.edge)[c.mat("steel")]
    jelly = c.mat("jelly")
    shade = np.where(jelly, 1, .55 + .45 * np.clip(c.ao, 0, 1))
    return out * shade[:, None] * np.where(c.mat("eye"), 1, .95 + .07 * top)[:, None]
