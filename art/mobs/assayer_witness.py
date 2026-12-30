"""A Witness of the Assayer (docs/combat/CREATURES.md, boss 16): a stone clerk 8 studs tall that stands by the wall of the
weighing hall and holds one thing. One body, six held things; in the game a Witness shows the one that is its own.

    python3 art/mobs/pbr.py assayer_witness
    python3 art/mobs/pbr.py assayer_witness_cracked       the one that breaks in phase 2: same parts, same joints

Blender space: x its left, -y its front, z up, the floor at 0."""
import math

import numpy as np

import parts_kit as K
from assayer_lib import (Face, arrises, bite, block, chain, coin, cowl, crack_line, drape, hand, ramp, segments, sleeve,
                         surfaces, torus, weather, along)
from pbr import Creature, rgb
from shapes import at, curve, join, lathe, rot, turned

THINGS = ("Bell", "Lamp", "Balance", "Hammer", "Bowl", "Tablet")
NECK, ARMS = (0, .10, 6.45), (0, .10, 5.85)
HOLD = (0, -1.72, 4.45)                                     # where the two hands meet
HEAD = (0, -.24, 7.10)
FACE_ = Face(HEAD, (.50, .48, .68), crack_line([(.05, 1.0), (.28, .55), (.30, .05), (.44, -.35), (.36, -.95)], 9, .05, .2))

# what breaks off the cracked one: (part, a point inside it, the way out, how far round)
BITES = (("Head", (.62, -.10, 7.62), (.75, -.35, .65), .95), ("Head", (-.10, -.55, 6.80), (-.65, -.60, -.45), .62),
         ("Body", (-1.00, -.28, 5.80), (-.55, -.75, .35), 1.15), ("Body", (.55, -.62, 2.80), (.35, -1.0, .10), 1.05),
         ("Body", (.80, .10, 1.55), (1.0, -.25, .15), .80), ("Arm", (1.22, -.55, 4.55), (.8, -.45, .25), .80))


def body(c):
    c.mesh("Body", "base", lathe([(0, 0), (1.75, 0), (1.75, .42), (1.50, .55), (1.45, .80), (0, .80)], 8, math.pi / 8), 34)
    c.mesh("Body", "stone", drape([(.72, 0, 0, 1.30, 1.10, .24), (1.5, 0, 0, 1.14, .96, .26), (2.4, 0, 0, 1.04, .88, .24), (3.4, 0, 0, .96, .80, .20),
                                   (4.3, 0, .02, .92, .74, .13), (5.2, 0, .05, 1.14, .80, .08), (5.9, 0, .08, 1.32, .82, .04), (6.45, 0, .12, .70, .55, 0)], 30, 8, .3, .7, 4.0, .10), 34)
    c.mesh("Body", "stone", drape([(5.05, 0, .18, 1.56, 1.02, .16), (5.6, 0, .18, 1.55, 1.00, .13), (6.10, 0, .18, 1.15, .82, .05), (6.40, 0, .18, .55, .50, 0)], 30, 8, 1.4, .5, 5.0, .26), 34)
    c.mesh("Body", "stone", K.taper([(0, .14, 6.1), (0, -.02, 6.8)], [.34, .28], K.circle(8), tip=False), 55)


def head(c):
    c.mesh("Head", "stone", cowl((0, -.02, 7.22), .70, 18, 2.0), 45)
    c.mesh("Head", "face", FACE_.mesh(17, 20), 50)


def arms(c):
    for sx in (1, -1):
        sh, el, wr = (sx * 1.05, .08, 5.90), (sx * 1.45, -.45, 4.55), (sx * .50, -1.24, 4.76)
        c.mesh("Arm", "stone", sleeve([sh, (sx * 1.38, -.14, 5.20), el], (.46, .42, .40), 14, 5, .13, .5, steps=5), 34, flow=along([sh, el]))
        c.mesh("Arm", "stone", sleeve([el, (sx * 1.0, -.90, 4.52), (sx * .62, -1.14, 4.72)], (.42, .46, .40), 14, 6, .15, 1.5, steps=4), 34, flow=along([el, wr]))
        c.mesh("Arm", "stone", K.taper([(sx * .82, -1.00, 4.64), wr], [.22, .19], K.circle(7, .8), tip=False), 55)
        c.mesh("Arm", "stone", hand(wr, (-sx * .08, -1, -.02), (0, 0, -1), .66, (38, 72, 66), -sx), 40)


def things(c):
    hx, hy, hz = HOLD
    put = lambda part, mat, shape, hard=40: c.mesh(part, mat, shape, hard)
    # each has a bar the fingers close round
    for name, mat in (("Bell", "wood"), ("Lamp", "iron"), ("Balance", "iron"), ("Hammer", "wood"), ("Bowl", "brass"), ("Tablet", "iron")):
        put(name, mat, K.loft([(hx - .86, hy, hz), (hx + .86, hy, hz)], [K.rect(.21, .21, .06)] * 2), 40)
    # the bell of silence hangs from its bar
    put("Bell", "brass", turned(lathe([(0, -.10), (.20, -.14), (.46, -.34), (.52, -.82), (.66, -1.12), (.82, -1.34), (.74, -1.40), (.55, -1.22), (0, -1.0)], 14), at(hx, hy, hz - .18)))
    put("Bell", "iron", torus((hx, hy, hz - .14), .17, .07, rot(90), 9, 4), 50)
    put("Bell", "iron", turned(lathe([(0, 0), (.15, .08), (.14, .30), (.05, .36), (.05, 1.1), (0, 1.12)], 6), at(hx, hy, hz - 1.72)), 45)
    # the lamp, the one thing in the hall that is still lit
    y = hy - .02
    put("Lamp", "iron", torus((hx, y, hz - .20), .18, .06, rot(90), 9, 4), 50)
    put("Lamp", "iron", block((hx, y, hz - 1.62), (.46, .46, .09), 2, .06, .01))
    for sx in (1, -1):
        for sy in (1, -1):
            put("Lamp", "iron", block((hx + sx * .37, y + sy * .37, hz - 1.04), (.055, .055, .52), 3, .02, .0))
    put("Lamp", "glass", block((hx, y, hz - 1.06), (.27, .27, .44), 4, .12, .01))
    put("Lamp", "flame", turned(lathe([(0, -.34), (.14, -.24), (.17, -.08), (.07, .16), (0, .34)], 6), at(hx, y - .30, hz - 1.14)), 60)
    put("Lamp", "iron", turned(lathe([(.62, 0), (.60, .08), (.24, .34), (0, .38)], 4, math.pi / 4), at(hx, y, hz - .60)), 34)
    # the small balance, tipped
    put("Balance", "iron", K.loft([(hx - 1.25, hy, hz - .78), (hx, hy, hz - .50), (hx + 1.25, hy, hz - .22)], [K.rect(.12, .12, .03), K.rect(.20, .22, .05), K.rect(.12, .12, .03)]), 40)
    put("Balance", "iron", torus((hx, hy, hz - .26), .22, .07, rot(90), 9, 4), 50)
    for sx in (1, -1):
        end = (hx + sx * 1.22, hy, hz - .50 + sx * .27)
        low = (end[0], end[1], end[2] - 1.05)
        for a in (-1, 1):
            put("Balance", "iron", K.taper([end, (low[0] + a * .40, low[1], low[2] + .05)], [.05, .05], K.circle(4), tip=False), 60)
        put("Balance", "brass", turned(lathe([(0, -.22), (.36, -.12), (.50, .06), (.42, .06), (0, -.06)], 10), at(*low)))
    # the hammer that struck its coin
    put("Hammer", "wood", K.loft([(hx - .95, hy, hz), (hx + 1.25, hy, hz + .02)], [K.rect(.19, .19, .06)] * 2), 40)
    put("Hammer", "iron", block((hx + 1.30, hy, hz + .02), (.34, .38, .76), 5, .10, .015))
    put("Hammer", "iron", block((hx + 1.30, hy, hz + .02), (.38, .42, .12), 6, .04, .005))
    # the bowl of coin, held by the rod under its lip
    put("Bowl", "brass", turned(lathe([(0, -.42), (.44, -.34), (.78, -.06), (.88, .18), (.78, .18), (.60, -.06), (0, -.18)], 14), at(hx, hy - .50, hz - .02)))
    put("Bowl", "brass", turned(lathe([(.66, -.02), (.42, .20), (0, .32)], 9, .3), at(hx, hy - .50, hz - .02)), 30)
    put("Bowl", "brass", join(*[coin((hx + math.cos(i * 2.4) * .40, hy - .50 + math.sin(i * 2.4) * .40, hz + .20 + (i % 3) * .06), .16, .3 * (i % 3 - 1), i) for i in range(5)]), 40)
    # the law, cut in a slab
    ty = hy - .28
    put("Tablet", "slab", block((hx, ty, hz - .05), (.95, .16, 1.20), 7, .09, .012))
    put("Tablet", "slab", K.loft([(hx, ty, hz + 1.10), (hx, ty, hz + 1.38), (hx, ty, hz + 1.50)], [K.rect(1.80, .32, .08), K.rect(1.20, .32, .08), K.rect(.40, .28, .06)], up=(0, 1, 0)), 40)
    for k, w in enumerate((.62, .70, .50, .66, .40)):
        put("Tablet", "iron", block((hx - (.70 - w) * .5, ty - .17, hz + .82 - k * .34), (w, .03, .045), 8 + k, .012, .003))


def creature(kind="assayer_witness", crack=False):
    surfaces()
    c = Creature("AssayerWitness" + ("Cracked" if crack else ""), kind, (0, 0, 3.5), (0, -.7, 7.1))
    c.dense = {"Head": 1.45}
    c.flinch = ["Neck"]
    c.beds = .25
    for name, surface, colour in (("stone", "chisel", rgb(134, 125, 110)), ("base", "chisel", rgb(98, 93, 86)), ("slab", "chisel", rgb(110, 102, 92)),
                                  ("face", "polish", rgb(156, 146, 128)), ("iron", "iron", rgb(54, 50, 48)), ("brass", "gold", rgb(124, 94, 50)),
                                  ("wood", "wood", rgb(76, 54, 38)), ("glass", "horn", rgb(150, 100, 44)), ("flame", "skin", rgb(255, 214, 140))):
        c.material(name, surface, colour)
    body(c)
    head(c)
    arms(c)
    things(c)
    c.joint("Root", "HumanoidRootPart", "Body", (0, 0, 3.5))
    c.joint("Neck", "Body", "Head", NECK)
    c.joint("Arm", "Body", "Arm", ARMS)
    for name in THINGS:
        c.joint(name, "Arm", name, HOLD)
    if crack:
        c.breaks = [(centre, normal, radius) for _, centre, normal, radius in BITES]
        for k, (part, centre, normal, radius) in enumerate(BITES):
            bite(c, part, centre, normal, radius, k)
    edges = arrises(c, ("stone", "base", "slab"))
    c.paint = lambda ctx: paint(ctx, edges, crack)
    return c


def paint(c, edges, crack):
    P, N = c.P, c.N
    x, y, z = c.x, c.y, c.z

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(rgb(*colour)) * a

    stone = c.mat("stone", "base", "slab")
    weather(c, lay, stone, edges, 3, 14, .75, 3.0)
    n1 = c.noise(P, .8, 31, 3)
    n2 = c.noise(P, 3.2, 5, 3)
    face = c.mat("face")
    broad = c.noise(P, .75, 3, 3) - .5
    c.colour[face] = (c.colour / (1 + broad * .15)[:, None])[face]
    u, w = (x - HEAD[0]) / .50, (z - HEAD[2]) / .68
    lay((60, 54, 46), ramp(.90 - c.ao, 0, .30) * .7, face)
    lid = np.exp(-((w - .045 + .10 * (np.abs(u) - .40) ** 2) / .026) ** 2 - ((np.abs(u) - .40) / .17) ** 4)
    lay((44, 38, 32), np.clip(lid + np.exp(-((w + .52) / .022) ** 2 - (u / .26) ** 6), 0, 1) * .85, face)
    split = segments(u, w, FACE_.crack)
    lay((14, 12, 11), ramp(-split, -.06, -.025), face & (N[:, 1] < .2))
    if crack:
        any_ = stone | face
        rough = c.noise(P, 5.0, 71, 3)
        for part, centre, normal, radius in BITES:
            n = np.array(normal, float)
            n /= np.linalg.norm(n)
            d = (P - np.array(centre)) @ n
            near = any_ & c.on(part) & (np.linalg.norm(P - np.array(centre), axis=1) < radius) & (np.abs(d) < .17)
            grit = c.noise(P, 11.0, 73, 2)
            fresh = np.array(rgb(70, 62, 52))[None] * (.55 + 1.1 * (rough - .5) + .9 * (grit - .5) + .5 * c.ao)[:, None]
            c.colour[near] = fresh[near]
            c.rough[near] = .97
            lay((150, 134, 108), ramp(grit, .68, .76) * .35, near)
            lay((190, 178, 154), ramp(np.abs(d), .10, .14) * .85, near)                  # the pale lip of the break
            lay((16, 13, 11), ramp(c.noise(P, 3.0, 74, 3), .56, .66) * .8, near)
    iron = c.mat("iron")
    rust = ramp(n1 + (n2 - .5) * .9, .54, .72)
    lay((104, 62, 36), rust * .7, iron)
    c.metal[iron] = (.9 - .75 * rust)[iron]
    brass = c.mat("brass")
    tarn = ramp(n1 + (n2 - .5) * .7 + .35 * (1 - c.ao), .52, .76)
    lay((52, 40, 28), tarn * .85, brass)
    lay((64, 92, 76), ramp(c.noise(P, 1.7, 61, 3), .60, .72) * tarn * .8, brass)
    c.metal[brass] = (.95 - .55 * tarn)[brass]
    c.rough[brass] = (.34 + .40 * tarn)[brass]
    glass, flame = c.mat("glass"), c.mat("flame")
    heart = np.exp(-((z - (HOLD[2] - 1.10)) / .34) ** 2)
    c.glow[glass] = (np.array((1.0, .52, .16))[None] * (.25 + .65 * heart)[:, None])[glass]
    c.glow[flame] = (1.0, .78, .42)
