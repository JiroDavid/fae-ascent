"""Second half of art/ferry.py: checks, preview renders, the FBX and the Luau data."""
scene = bpy.context.scene

# loose things on the boat: piece, x, y, z, turn
ON_BOAT = [("FerryLantern", x * 4.9, -AFT - 0.5 - 1.05, HIGH + 2.2 + 2.85, 0.0) for x in (-1, 1)] + [
    ("FerryBarrel", -5.1, -12.4, DECK, 0.4), ("FerryBarrel", -3.3, -13.9, DECK, 1.3), ("FerryCrate", 5.3, -12.2, DECK, 0.25),
    ("FerryCoil", 3.2, -16.2, DECK, 0.9), ("FerryBarrel", 5.6, 25.2, HIGH, 0.0), ("FerryCoil", -5.0, 24.6, HIGH, 2.2)]
BOAT_PIECES = ["FerryHull", "FerryDeck", "FerryBench", "FerrySword", "FerryMast", "FerrySail", "FerryWheel", "FerryPennant", "FerrySternLamp"]
SEATS = [(-x, z) for x, z in ((4, 3), (-4, 3), (4, 7), (-4, 7), (4, 11), (-4, 11))]


def tris(name):
    return sum(len(me.polygons) for me in MESHES[name].values())


def place(name, home, at):
    made = []
    for mat, me in MESHES[name].items():
        colour, kind = PALETTES[home][mat]
        ob = bpy.data.objects.new(me.name, me.copy())
        ob.data.materials.append(material(mat, colour, kind))
        ob.matrix_world = at
        scene.collection.objects.link(ob)
        made.append(ob)
    return made


def spot(x, y, z, a=0.0):
    return Matrix.Translation((x, y, z)) @ turn(rz=a)


def place_boat(at):
    for n in BOAT_PIECES:
        place(n, "boat", at)
    for n, x, y, z, a in ON_BOAT:
        place(n, "boat", at @ spot(x, y, z, a))


# ---------------------------------------------------------------- checks
def check():
    bad = 0
    total = 0
    for name, group in MESHES.items():
        for mat, me in group.items():
            n = len(me.polygons)
            total += n
            open_edges = 0
            bm = bmesh.new()
            bm.from_mesh(me)
            open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
            tiny = sum(1 for f in bm.faces if f.calc_area() < 1e-6)
            bm.free()
            if n > 19000 or open_edges or tiny:
                bad += 1
                print("CHECK", me.name, "tris", n, "open edges", open_edges, "tiny", tiny)
        print("PIECE %-15s tris %5d  meshes %d  solids %d" % (name, tris(name), len(group), len(PIECES[name].solids)))
    print("TOTAL", total, "in", sum(len(g) for g in MESHES.values()), "meshes, faults", bad)
    everything = [me for n in BOAT_PIECES for me in MESHES[n].values()]
    pts = [v.co for me in everything for v in me.vertices]
    print("BOAT box x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % tuple(f(p[i] for p in pts) for i in range(3) for f in (min, max)))


def boat_solids():
    out = []
    for n in BOAT_PIECES:
        out += [(s, z, m) for s, z, m in PIECES[n].solids]
    for n, x, y, z, a in ON_BOAT:
        out += [(s, size, spot(x, y, z, a) @ m) for s, size, m in PIECES[n].solids]
    return out


def trapped():
    """a body 2 x 2 x 5 is put on every place of the boat it fits, then has to get to the water by steps and jumps"""
    solids = []
    for shape, size, m in boat_solids():
        if shape == "box":
            inv = m.inverted()
            solids.append((inv, Vector(size) / 2, [m @ Vector((x * size[0] / 2, y * size[1] / 2, z * size[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]))
    boxes = [(min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs), inv, h) for inv, h, cs in solids]
    rows = [(dx, dy) for dx in (-0.9, 0, 0.9) for dy in (-0.9, 0, 0.9)]

    def hit(x, y, z):
        for lx, hx, ly, hy, inv, h in boxes:
            if lx <= x <= hx and ly <= y <= hy:
                q = inv @ Vector((x, y, z))
                if abs(q.x) < h.x and abs(q.y) < h.y and abs(q.z) < h.z:
                    return True
        return False

    step = 0.7
    stands = {}
    for ix in range(-16, 17):
        for iy in range(-45, 45):
            x, y = ix * step, iy * step
            column = [any(hit(x + dx, y + dy, -1 + k * 0.4) for dx, dy in rows) for k in range(40)]
            free, levels = 0, []
            for k in range(39, -1, -1):
                if column[k]:
                    if free >= 13:
                        levels.append(-1 + k * 0.4 + 0.2)
                    free = 0
                else:
                    free += 1
            if free >= 13:
                levels.append(-3.0)
            stands[(ix, iy)] = (levels, column)
    out = {(c, z) for c, (levels, _) in stands.items() for z in levels if z == -3.0}
    front = list(out)
    while front:
        (cx, cy), z = front.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = (cx + dx, cy + dy)
            for z2 in stands.get(c, ([], 0))[0]:
                # from z2 up to z: a jump of 6 at the most, any drop
                if (c, z2) not in out and z - z2 <= 6.0:
                    out.add((c, z2))
                    front.append((c, z2))
    left = [(c, z) for c, (levels, _) in stands.items() for z in levels if (c, z) not in out]
    print("TRAPPED", len(left), "of", sum(len(l) for l, _ in stands.values()), [(round(c[0] * step, 1), round(c[1] * step, 1), round(z, 1)) for c, z in left[:12]])
    for x, y in SEATS:
        floor = DECK
        clear = not any(hit(x + dx, y + dy, floor + 0.35 + k * 0.4) for dx, dy in rows for k in range(14))
        print("SEAT", x, y, "clear" if clear else "BLOCKED", "floor" if hit(x, y, floor - 0.1) else "NO FLOOR")


def covered():
    """how far a player could stand off a mesh because of its solid, measured on points spread over each solid's
    faces that no other solid or mesh of the same thing covers"""
    boat = {n: "boat" for n in BOAT_PIECES}
    groups = {}
    for name, p in PIECES.items():
        if p.solids:
            groups.setdefault(boat.get(name, name), []).append(name)
    for group, names in groups.items():
        verts, faces = [], []
        for name in names:
            for me in MESHES[name].values():
                base = len(verts)
                verts += [v.co.copy() for v in me.vertices]
                faces += [[i + base for i in f.vertices] for f in me.polygons]
        tree = BVHTree.FromPolygons(verts, faces)
        solids = [(size, m, m.inverted()) for name in names for shape, size, m in PIECES[name].solids if shape == "box"]
        far = []
        for size, m, inv in solids:
            for axis in range(3):
                for way in (-0.5, 0.5):
                    for i in range(7):
                        for j in range(7):
                            q = [0, 0, 0]
                            q[axis] = way * size[axis]
                            q[(axis + 1) % 3] = ((i + 0.5) / 7 - 0.5) * size[(axis + 1) % 3]
                            q[(axis + 2) % 3] = ((j + 0.5) / 7 - 0.5) * size[(axis + 2) % 3]
                            at = m @ Vector(q)
                            if group == "boat" and at.z < 0:
                                continue
                            if any(all(abs(c) < s / 2 - 0.02 for c, s in zip(other @ at, dims)) for dims, _, other in solids):
                                continue
                            far.append((tree.find_nearest(at)[3], tuple(round(c, 1) for c in at)))
        far.sort(reverse=True)
        n = len(far)
        print("SOLID %-11s points %4d  within 0.5: %3d%%  worst %s" % (group, n, 100 * sum(1 for d, _ in far if d <= 0.5) / n, [(round(d, 2), at) for d, at in far[:4]]))


# ---------------------------------------------------------------- renders
def light(home):
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    sky = {"boat": (0.5, 0.63, 0.78), "aster": (0.5, 0.63, 0.78), "elder": (0.62, 0.66, 0.5), "forge": (0.42, 0.33, 0.33), "moon": (0.16, 0.18, 0.34)}[home]
    bg.inputs["Color"].default_value = (*sky, 1)
    bg.inputs["Strength"].default_value = 0.85
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = {"moon": 1.6, "forge": 2.6}.get(home, 3.6)
    sun.color = {"moon": (0.72, 0.8, 1), "forge": (1, 0.76, 0.6), "elder": (1, 0.92, 0.72)}.get(home, (1, 0.95, 0.88))
    sun.angle = 0.03
    ob = bpy.data.objects.new("sun", sun)
    ob.rotation_euler = Vector((0.55, 0.62, -0.75)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(ob)


def slab(size, pos, colour, kind="smooth"):
    p = Piece("slab")
    p.box("x", size, pos)
    me = list(meshes(p).values())[0]
    me.materials.append(material("slab", colour, kind))
    ob = bpy.data.objects.new("slab", me)
    scene.collection.objects.link(ob)
    if colour == (40, 88, 110):
        b = next(n for n in me.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Roughness"].default_value = 0.12


def person(x, y, z, a=0.0, colour=(92, 104, 128)):
    p = Piece("person")
    p.box("a", (1.9, 1, 1.9), (0, 0, 3), bevel=0.1)
    p.box("b", (1.15, 1.15, 1.15), (0, 0, 4.7), bevel=0.2)
    for s in (-1, 1):
        p.box("a", (0.9, 0.95, 2), (s * 1.45, 0, 2.95), bevel=0.1)
        p.box("c", (0.94, 0.95, 2), (s * 0.49, 0, 1), bevel=0.1)
    for mat, me in meshes(p).items():
        me.materials.append(material("person", {"a": colour, "b": (222, 182, 150), "c": (56, 58, 70)}[mat], "smooth"))
        ob = bpy.data.objects.new("person", me)
        ob.matrix_world = spot(x, y, z, a)
        scene.collection.objects.link(ob)


def shot(name, eye, look, fov=62, size=(1280, 760)):
    cam = bpy.data.cameras.new(name)
    cam.sensor_fit = "VERTICAL"
    cam.angle = math.radians(fov)
    cam.clip_end = 2000
    ob = bpy.data.objects.new(name, cam)
    ob.location = eye
    ob.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(ob)
    scene.camera = ob
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", name)


def clear():
    for ob in list(scene.collection.objects):
        bpy.data.objects.remove(ob)


def dock_scene(home):
    """the shore end of a dock: the board is read from the land, the boat lies behind it"""
    light(home)
    slab((900, 900, 0.2), (0, 0, -0.1), (40, 88, 110))
    kind = {"aster": "aster", "elder": "elder", "forge": "forge", "moon": "moon"}[home]
    name = kind.capitalize()
    h = 4.5
    if home == "moon":
        for i, m in enumerate(("PierMoonNew", "PierMoonHalf", "PierMoonFull")):
            at = spot(0, i * TILE_LONG - 4, h)
            place("PierDeck", "moon", at)
            place(m, "moon", at)
        px, py = -5.0, 13.0
        slab((60, 30, 4.4), (0, -25, h - 2.25), (126, 122, 108), "slate")
    else:
        slab((64, 46, 5), (0, -12, h - 2.5), {"aster": (196, 186, 166), "elder": (150, 120, 86), "forge": (104, 98, 100)}[home], {"aster": "limestone", "elder": "wood", "forge": "slate"}[home])
        px, py = -5.0, 6.0
    at = spot(px, py, h)
    place("Post" + name, home, at)
    place("Bell" + name, home, at @ Matrix.Translation(HANGS["Bell" + name]))
    place("Sign" + name, home, at)
    # the same places as FerryBuild.kitStand, where Roblox x is minus x here
    stand = {"aster": 4.2, "elder": -4.2, "forge": 4.2, "moon": -4.8}[home]
    side = math.copysign(1, stand)
    d = at @ spot(-stand, 0.9, 0)
    place("FerryDesk", home, d)
    place("FerryLedger", home, d @ Matrix.Translation((-0.4, 0.05, 3.52)) @ turn(rx=0.2))
    c = d @ spot(-side * 2.15, 0.5, 0, math.pi if side > 0 else 0)
    place("FerryCrook", home, c)
    place("FerryLantern", home, c @ Matrix.Translation((1.2, 0, 7.38)))
    person(*(d @ Vector((-side * 3.7, 0.2, 0))), 0, (120, 74, 60))
    person(px + 3.6, py - 6.5, h, math.pi)
    place_boat(spot(3, (TILE_LONG * 3 - 2 if home == "moon" else 11) + 12.5, 0, math.pi / 2))
    return px, py, h


def render(which):
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"
    if which == "boat":
        light("boat")
        slab((900, 900, 0.2), (0, 0, -0.1), (40, 88, 110))
        place_boat(Matrix())
        for x, y in SEATS[:3]:
            person(x, y, DECK)
        shot("boat_bow", (-26, -52, 12), (0, -4, 10), 58)
        shot("boat_side", (-62, 2, 9), (0, 0, 12), 45)
        shot("boat_stern", (24, 52, 12), (0, 4, 9), 58)
        shot("boat_deck", (3.5, 15.6, DECK + 8), (0, -14, 7), 70)
        shot("boat_aft", (-3.5, -11, DECK + 6.5), (0.5, 20, 5.4), 70)
        shot("boat_sword", (-9, -37, 9), (0, -25, 8), 55)
        shot("boat_crossing", (20, -50, 13), (0, 0, 9), 60)
    else:
        px, py, h = dock_scene(which)
        shot("dock_" + which, (px + 6.5, py - 17, h + 6.5), (px + 2.6, py + 2, h + 5.6), 66)
        shot("post_" + which, (px - 1.5, py - 13.5, h + 6.5), (px, py, h + 6.6), 60, (900, 900))
    clear()


def pieces_sheet():
    light("aster")
    slab((400, 400, 0.2), (0, 0, -0.1), (150, 156, 160))
    x = 0
    for n, w in (("FerryCrate", 3), ("FerryBarrel", 3), ("FerryCoil", 4), ("FerryStool", 3), ("FerryDesk", 4.5)):
        place(n, "aster", spot(x + w / 2, 0, 0, 0.35))
        x += w
    place("FerryLedger", "aster", spot(x - 2.4, 0, 3.52) @ turn(rx=0.2))
    place("FerryCrook", "aster", spot(x + 1, 0, 0))
    place("FerryLantern", "aster", spot(x + 2.2, 0, 7.38))
    shot("loose", (x / 2, -17, 7), (x / 2 + 0.5, 0, 3), 40, (1280, 620))
    clear()


# ---------------------------------------------------------------- export
def swap(v):
    return Vector((-v[0], v[2], v[1]))


TURN = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))


def n3(values, digits=3):
    return ", ".join("%g" % (round(v, digits) + 0) for v in values)


def solid_line(shape, size, m):
    r = TURN @ m.to_3x3() @ TURN.inverted()
    p = swap(m.translation)
    plain = all(abs(r[i][j] - (1 if i == j else 0)) < 1e-5 for i in range(3) for j in range(3))
    turned = "" if plain else ", " + n3([r[i][j] for i in range(3) for j in range(3)], 5)
    return '{ "%s", %s, %s%s }' % (shape, n3((size[0], size[2], size[1])), n3(p), turned)


def export():
    scene.unit_settings.system = "NONE"
    lines = ["--!strict", "-- generated by art/ferry.py; edit that and rerun with --export", "-- meshes { material, centre x y z, size x y z }, solids { shape, size x y z, place x y z, rotation if turned }",
             "return {", "\tpieces = {"]
    count = 0
    made = []
    for name in sorted(PIECES):
        lines.append("\t\t%s = {" % name)
        lines.append("\t\t\tloose = %s," % ("true" if PIECES[name].loose else "false"))
        lines.append("\t\t\tmeshes = {")
        for mat, me in sorted(MESHES[name].items()):
            pts = [swap(v.co) for v in me.vertices]
            lo = [min(p[i] for p in pts) for i in range(3)]
            hi = [max(p[i] for p in pts) for i in range(3)]
            lines.append('\t\t\t\t{ "%s", %s, %s },' % (mat, n3([(a + b) / 2 for a, b in zip(lo, hi)]), n3([b - a for a, b in zip(lo, hi)])))
            ob = bpy.data.objects.new(me.name, me)
            scene.collection.objects.link(ob)
            made.append(ob)
            count += len(me.polygons)
        lines.append("\t\t\t},")
        lines.append("\t\t\tsolids = {")
        for s in PIECES[name].solids:
            lines.append("\t\t\t\t%s," % solid_line(*s))
        lines.append("\t\t\t},")
        lines.append("\t\t},")
    lines.append("\t},")
    lines.append("\tboat = { %s }," % ", ".join('"%s"' % n for n in BOAT_PIECES))
    lines.append("\t-- loose things aboard: piece, x, y, z, yaw")
    lines.append("\taboard = {")
    for n, x, y, z, a in ON_BOAT:
        lines.append('\t\t{ "%s", %s, %s },' % (n, n3(swap((x, y, z))), n3((a,), 4)))
    lines.append("\t},")
    lines.append("\t-- where each bell hangs, from the post's foot")
    lines.append("\thangs = {")
    for n, v in sorted(HANGS.items()):
        lines.append("\t\t%s = { %s }," % (n, n3(swap(v))))
    lines.append("\t},")
    lines.append("\t-- the middle of the words on each board")
    lines.append("\tboards = {")
    for n, v in sorted(BOARDS.items()):
        lines.append("\t\t%s = { %s }," % (n, n3(swap(v))))
    lines.append("\t},")
    lines.append("\t-- colour, material, material variant")
    lines.append("\tlooks = {")
    for home, table in PALETTES.items():
        lines.append("\t\t%s = {" % home)
        for mat, (c, kind) in sorted(table.items()):
            lines.append('\t\t\t%s = { %d, %d, %d, "%s", "%s" },' % (mat, *c, KINDS[kind][3], KINDS[kind][4]))
        lines.append("\t\t},")
    lines.append("\t},")
    lines.append("}")
    path = os.path.join(HERE, "..", "src", "server", "Map", "FerryData.luau")
    open(path, "w", newline="\n", encoding="utf-8").write("\n".join(lines) + "\n")
    bpy.ops.object.select_all(action="DESELECT")
    for ob in made:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    file = os.path.join(OUT, "FerryKit.fbx")
    bpy.ops.export_scene.fbx(filepath=file, use_selection=True, object_types={"MESH"}, global_scale=1.0, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                             use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE",
                             add_leaf_bones=False, bake_anim=False)
    print("EXPORTED", len(made), "meshes", count, "tris", os.path.getsize(file) // 1024, "KB")
    table = ["piece,mesh,triangles"] + ["%s,%s,%d" % (n, me.name, len(me.polygons)) for n in sorted(MESHES) for _, me in sorted(MESHES[n].items())]
    open(os.path.join(OUT, "triangles.csv"), "w", newline="\n").write("\n".join(table) + "\n")


for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
os.makedirs(OUT, exist_ok=True)
check()
if "--check" in ARGS or "--export" in ARGS:
    trapped()
    covered()
if "--render" in ARGS:
    want = ARGS[ARGS.index("--render") + 1]
    for which in ("boat", "aster", "elder", "forge", "moon"):
        if want == "all" or which in want.split(","):
            render(which)
    if want == "all" or "loose" in want:
        pieces_sheet()
if "--export" in ARGS:
    export()
