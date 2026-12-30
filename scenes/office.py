"""Build the detective's office for the website: python scenes/office.py light|models|reflections <size> <samples>

"models" writes docs/office.glb (moving props) and docs/room.glb (walls and desk); "light" bakes the
light for the room; "reflections" writes the panorama that metal and glass mirror.
After "models", run scenes/shrink.sh. docs/skyline.webp is the city_view scene from scenes.py.
Light is baked twice, once for the lamp and once for the moon and neon, so the page can switch the lamp off.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "panels")]

import bpy

import detective
import kit
import scenes
from kit import ball, cube, cylinder, lathe, light, material, text, torus, tube
from panels import BOARD
from scenes import DECO, NEON, NETWORKS, TYPE, glow

PRINT = os.path.join(HERE, "fonts", "Inter-SemiBold.ttf")
DOCS = os.path.join(HERE, "..", "docs")
DESK = 0.78  # height of the desk top


# ---------- turning modelled parts into clean meshes ----------

def solid(objects):
    """Every mesh, curve and text below the given objects; empties and lights are left out."""
    found = []
    for obj in objects:
        found += solid(obj.children)
        if obj.type in {"MESH", "CURVE", "FONT"}:
            found.append(obj)
    return found


def merge(name, objects, pivot=(0, 0, 0)):
    """Join the parts into one named mesh that turns around `pivot`."""
    bpy.context.view_layer.update()
    parts = solid(objects)
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.select_set(True)
        if part.type == "FONT":
            part.data.resolution_u = 1 if part.data.font.filepath == TYPE else 4  # the typewriter face is all corners
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.make_single_user(object=True, obdata=True)
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.context.scene.cursor.location = pivot
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    joined = bpy.context.view_layer.objects.active
    joined.name = joined.data.name = name
    return joined


def joint(name, objects, pivot=(0, 0, 0)):
    """A named pivot holding one mesh. File compression may shift a mesh, but never the pivot above it."""
    skin = merge(f"{name}_mesh", objects, pivot)
    holder = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(holder)
    holder.location = pivot
    skin.location = (0, 0, 0)
    skin.parent = holder
    return holder


def place(name, meshes, location, scale=1.0, turn=0.0):
    root = kit.parent(meshes, location, (0, 0, turn), scale)
    root.name = name
    return root


# ---------- the props ----------

def props():
    brass = material((0.90, 0.56, 0.20), rough=0.2, metal=1.0)
    violet = material((0.36, 0.12, 0.95), rough=0.2, metal=0.9)

    stand, beam, pans = scenes.balance(0, kit.rng(4), brass, violet)
    parts = [joint("scales_stand", [stand]), joint("scales_beam", beam, (0, 0, 1.25))]
    parts += [joint(f"scales_pan_{i}", pan, point) for i, (point, pan) in enumerate(pans)]
    place("tuladhara", parts, (-1.06, -0.10, DESK), 0.40)

    globe, base = scenes.crystal_ball(brass)
    place("fever", [joint("globe", [globe], (0, 0, 0.80)), joint("globe_stand", [base])], (-0.42, 0.0, DESK), 0.36)

    body, ring, shackle = scenes.lock_parts(brass)
    book = joint("ledger", scenes.ledger(brass), (0, 0, 0))
    lock = place("lock", [joint("lock_body", body), joint("lock_ring", [ring]), joint("lock_shackle", [shackle], (0.20, 0, 0.50))], (0, 0, 0.215), 1.0, math.radians(-14))
    place("credora", [book, lock], (0.18, 0.0, DESK), 0.30, math.radians(7))

    face, hands = scenes.alarm_clock()
    clock = place("clock", [joint("clock_body", face)] + [joint(f"clock_hand_{i}", [hand]) for i, hand in enumerate(hands)], (0.52, 0.10, 0.52), 1.0, math.radians(-12))
    place("duepilot", [joint("bills", scenes.bill_pile(kit.rng(21))), clock], (0.80, 0.04, DESK), 0.30)

    pulse, stand = scenes.heart_on_stand()
    place("rev", [joint("heart", [pulse], (0, 0, 0.94)), joint("heart_stand", [stand])], (1.28, 0.06, DESK), 0.32)

    ivory, pip = material((0.85, 0.80, 0.90), rough=0.25), material((0.02, 0.01, 0.04), rough=0.3)
    random = kit.rng(3)
    row = []
    for i in range(15):
        spot = (-1.75 + i * 0.245, 0.10 * math.sin(i * 0.45), 0)
        if i == 9:
            row.append(joint("shield", scenes.breaker(spot[0], spot[1])))
            continue
        tile = joint(f"domino_{i:02d}", scenes.domino(random, ivory, pip))
        tile.location = spot
        row.append(tile)
    place("aegis", row, (-0.32, -0.70, DESK), 0.42)

    place("phone", [telephone(brass)], (1.10, -0.62, DESK), 1.0, math.radians(-20))
    chain_of_blocks()
    evidence_board()
    neon()

    figure = detective.standing((0, 0, 0), 0, 0, with_umbrella=False)
    head, hat = bpy.data.objects["head"], bpy.data.objects["hat"]
    for part in (hat, head):
        bpy.context.view_layer.update()
        world = part.matrix_world.copy()
        part.parent = None
        part.matrix_world = world
    pivots = [part.matrix_world.translation.copy() for part in (hat, head)]
    hat, head = joint("detective_hat", [hat], pivots[0]), joint("detective_head", [head], pivots[1])
    hat.parent = head
    hat.location = pivots[0] - pivots[1]
    place("detective", [joint("detective_body", [figure]), head], (1.78, 0.98, 0), 1.0, math.radians(-14))


def telephone(brass):
    red, dark = material((0.42, 0.006, 0.05), rough=0.18), material((0.015, 0.010, 0.02), rough=0.3)
    parts = [lathe([(0.0, 0), (0.150, 0), (0.155, 0.012), (0.140, 0.035), (0.095, 0.085), (0.070, 0.105), (0, 0.108)], red, segments=40, squash=0.86)]
    tilt = (math.radians(48), 0, 0)
    plate = [cylinder(0.070, 0.012, (0, 0, 0), brass), cylinder(0.024, 0.018, (0, 0, 0.002), red)]
    plate += [cylinder(0.0088, 0.006, (0.050 * math.cos(a), 0.050 * math.sin(a), 0.006), dark, segments=16) for a in [math.radians(20 + 30 * i) for i in range(10)]]
    parts.append(kit.parent(plate, (0, -0.092, 0.070), tilt))
    parts += [tube([(x, 0.02, 0.09), (x, 0.02, 0.135)], 0.012, red, straight=True) for x in (-0.052, 0.052)]
    parts.append(tube([(-0.115, 0.02, 0.150), (-0.06, 0.02, 0.172), (0.06, 0.02, 0.172), (0.115, 0.02, 0.150)], 0.016, red))
    parts += [lathe([(0, 0.018), (0.024, 0.016), (0.034, -0.016), (0.030, -0.022), (0, -0.022)], red, (x, 0.02, 0.140), 32) for x in (-0.120, 0.120)]
    return joint("phone_body", parts)


def chain_of_blocks():
    steel = material((0.62, 0.58, 0.70), rough=0.2, metal=1.0)
    parts = []
    for i, (icon, color) in enumerate(NETWORKS):
        x = i * 1.62
        parts.append(joint(f"block_{i}", [scenes.block(icon, color, (0, 0, 0), 0.0)]))
        parts[-1].location = (x, 0, 0.5)
        if i:
            before = set(bpy.data.objects)
            scenes.links((x - 1.12, 0, 0.55), (x - 0.50, 0, 0.55), 5, steel)
            parts.append(joint(f"link_{i}", [obj for obj in bpy.data.objects if obj not in before], (x - 0.81, 0, 0.5)))
    place("chain", parts, (-2.80, 2.22, 0.86), 0.32)


def print_on(words, size, font, ink, spot):
    """Flat lettering with as few corners as it can have."""
    line = text(words, size, font, ink, spot, extrude=0, align="LEFT")
    line.data.resolution_u = 1
    return line


def evidence_board():
    paper, ink, red = material((0.80, 0.72, 0.58), rough=0.9), material((0.05, 0.015, 0.10), rough=0.9), material((0.55, 0.01, 0.06), rough=0.5)
    parts, pins = [], []
    spots = [(-0.70, 0.36, 3), (-0.24, 0.40, -3), (0.24, 0.38, 2), (0.70, 0.40, -2), (-0.62, -0.16, -3)]
    for (group, items), (x, z, tilt) in zip(BOARD.items(), spots):
        high = 0.13 + 0.052 * len(items)
        card = [cube((0.40, 0.004, high), (0, 0, -high / 2), paper), print_on(group, 0.055, TYPE, red, (-0.17, -0.004, -0.055))]
        card += [print_on(name, 0.036, PRINT, ink, (-0.17, -0.004, -0.115 - 0.052 * i)) for i, (_, name) in enumerate(items)]
        parts.append(kit.parent(card, (x, 0, z), (0, math.radians(tilt), 0)))
        pins.append((x, -0.02, z - 0.012))
        parts.append(ball(0.014, pins[-1], red))
    parts += [tube([a, ((a[0] + b[0]) / 2, -0.02, (a[2] + b[2]) / 2 - 0.02), b], 0.0028, red) for a, b in [*zip(pins[:4], pins[1:4]), (pins[0], pins[4])]]
    parts.append(text("Who is Vishnu?", 0.115, DECO, material((0.80, 0.66, 0.95), rough=0.8), (0.22, -0.006, -0.42), extrude=0.001))
    place("board", [joint("board_papers", parts)], (0.42, 2.525, 1.86), 1.0)


def neon():
    letters = text("VISHNU", 0.56, NEON, glow((0.52, 0.13, 1.0), 3.2), (0, 0, 0), extrude=0.006, bevel=0.006)
    w, h = 0.86, 0.27
    frame = tube([(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], 0.009, glow((1.0, 0.07, 0.42), 2.6), straight=True, cyclic=True)
    place("neon", [joint("neon_letters", [letters]), joint("neon_frame", [frame])], (2.28, 2.50, 2.62), 0.92)


def clues():
    ultraviolet = glow((0.15, 1.0, 0.75), 2.0)
    for i, (words, spot, turn) in enumerate([("he hides", (-0.86, 2.535, 2.52), (math.pi / 2, 0, 0)), ("nothing", (0.0, -1.02, 0.42), (math.pi / 2, 0, 0)), ("up his sleeve", (2.84, 1.835, 1.02), (math.pi / 2, 0, 0))]):
        joint(f"clue_{i}", [text(words, (0.13, 0.17, 0.066)[i], TYPE, ultraviolet, spot, turn, extrude=0.0006)], spot)


# ---------- the room ----------

def patterned(low, high, scale, stretch, detail=6.0, rough=0.5):
    """Procedural colour variation; it only has to survive until the light is baked."""
    mat = material(low, rough=rough)
    tree = mat.node_tree
    coords, mapping, noise, ramp = (tree.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeValToRGB"))
    mapping.inputs["Scale"].default_value = stretch
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = scale, detail
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.68
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*low, 1), (*high, 1)
    link = tree.links.new
    link(coords.outputs["Object"], mapping.inputs["Vector"])
    link(mapping.outputs["Vector"], noise.inputs["Vector"])
    link(noise.outputs["Fac"], ramp.inputs["Fac"])
    link(ramp.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])
    return mat


def room():
    wall = patterned((0.10, 0.052, 0.20), (0.135, 0.075, 0.26), 2.2, (1, 1, 0.25))
    wood = patterned((0.040, 0.016, 0.022), (0.115, 0.048, 0.050), 3.0, (9, 1, 1))
    dark = patterned((0.030, 0.012, 0.020), (0.080, 0.034, 0.042), 3.0, (1, 1, 7))
    parts = [cube((0.158, 7.4, 0.04), (-3.24 + i * 0.162, -1.1, -0.02), wood, 0.004) for i in range(41)]
    left, right, low, high = -2.95, -1.05, 1.36, 2.66  # window opening
    parts += [cube((left + 3.3, 0.12, 3.3), ((left - 3.3) / 2, 2.66, 1.65), wall), cube((3.3 - right, 0.12, 3.3), ((3.3 + right) / 2, 2.66, 1.65), wall),
              cube((right - left, 0.12, low), ((left + right) / 2, 2.66, low / 2), wall), cube((right - left, 0.12, 3.3 - high), ((left + right) / 2, 2.66, (3.3 + high) / 2), wall)]
    parts += [cube((0.12, 7.4, 3.3), (x, -1.1, 1.65), wall) for x in (-3.36, 3.36)]
    parts.append(cube((6.9, 7.4, 0.1), (0, -1.1, 3.35), material((0.035, 0.022, 0.06), rough=0.9)))
    for y, deep in ((2.585, 0.03),):
        parts += [cube((6.6, deep, 0.95), (0, y, 0.475), dark), cube((6.6, 0.07, 0.05), (0, y - 0.01, 0.97), dark, 0.01), cube((6.6, 0.06, 0.12), (0, y - 0.01, 0.06), dark, 0.01), cube((6.6, 0.07, 0.10), (0, y, 3.22), dark, 0.01)]
        parts += [cube((0.52, 0.02, 0.62), (-3.0 + i * 0.6, y - 0.022, 0.52), dark, 0.012) for i in range(11)]
    for x in (-3.285, 3.285):
        parts += [cube((0.03, 7.4, 0.95), (x, -1.1, 0.475), dark), cube((0.07, 7.4, 0.05), (x, -1.1, 0.97), dark, 0.01)]
    middle = (left + right) / 2
    parts += [cube((right - left + 0.16, 0.20, 0.07), (middle, 2.58, low - 0.02), dark, 0.01), cube((right - left + 0.16, 0.12, 0.08), (middle, 2.60, high + 0.02), dark, 0.01)]
    parts += [cube((0.07, 0.14, high - low), (x, 2.61, (low + high) / 2), dark, 0.01) for x in (left, right)]
    parts += [cube((0.035, 0.05, high - low), (middle, 2.66, (low + high) / 2), dark), cube((right - left, 0.05, 0.035), (middle, 2.66, 1.92), dark)]
    slat = material((0.16, 0.10, 0.26), rough=0.5)
    parts += [cube((right - left - 0.10, 0.045, 0.004), (middle, 2.56, high - 0.05 - i * 0.052), slat, rotation=(math.radians(38), 0, 0)) for i in range(10)]
    cork = material((0.20, 0.10, 0.075), rough=0.95)
    scenes.speckle(cork)
    parts.append(cube((2.02, 0.03, 1.22), (0.42, 2.555, 1.86), cork))
    parts += [cube((2.12, 0.06, 0.06), (0.42, 2.55, 1.86 + s * 0.62), dark, 0.01) for s in (-1, 1)] + [cube((0.06, 0.06, 1.30), (0.42 + s * 1.03, 2.55, 1.86), dark, 0.01) for s in (-1, 1)]
    parts += [cube((2.06, 0.50, 0.84), (-2.07, 2.28, 0.42), dark, 0.012), cube((2.12, 0.55, 0.03), (-2.07, 2.27, 0.845), dark, 0.008)]
    parts += [cube((0.46, 0.02, 0.62), (-2.82 + i * 0.5, 2.025, 0.44), dark, 0.012) for i in range(4)]
    metal = material((0.16, 0.10, 0.27), rough=0.5)
    handle = material((0.8, 0.5, 0.2), rough=0.3, metal=0.8)
    parts.append(cube((0.52, 0.62, 1.30), (2.84, 2.16, 0.65), metal, 0.012))
    for i in range(3):
        parts += [cube((0.46, 0.02, 0.38), (2.84, 1.845, 0.24 + i * 0.41), metal, 0.01), cube((0.14, 0.025, 0.02), (2.84, 1.825, 0.30 + i * 0.41), handle, 0.004)]
    rug = patterned((0.12, 0.012, 0.07), (0.20, 0.03, 0.13), 30, (1, 1, 1), rough=1.0)
    parts += [cube((4.0, 2.7, 0.012), (0, -0.45, 0.006), rug, 0.004), cube((3.7, 2.4, 0.014), (0, -0.45, 0.007), patterned((0.055, 0.02, 0.12), (0.09, 0.035, 0.18), 30, (1, 1, 1), rough=1.0), 0.004)]
    return merge("room", parts)


def desk():
    wood = patterned((0.055, 0.020, 0.024), (0.17, 0.066, 0.058), 3.0, (1, 9, 9), rough=0.35)
    leather = patterned((0.055, 0.018, 0.115), (0.075, 0.028, 0.150), 40, (1, 1, 1), rough=0.6)
    trim = material((0.75, 0.46, 0.18), rough=0.3, metal=0.7)
    parts = [cube((3.10, 1.34, 0.06), (0, -0.33, DESK - 0.031), wood, 0.014), cube((2.86, 1.12, 0.003), (0, -0.33, DESK - 0.001), leather)]
    parts += [cube((2.88, 0.006, 0.0036), (0, -0.33 + s * 0.563, DESK - 0.001), trim) for s in (-1, 1)] + [cube((0.006, 1.13, 0.0036), (s * 1.437, -0.33, DESK - 0.001), trim) for s in (-1, 1)]
    parts += [cube((0.62, 1.16, 0.72), (s * 1.16, -0.33, 0.36), wood, 0.012) for s in (-1, 1)]
    parts.append(cube((1.74, 0.04, 0.56), (0, -0.86, 0.46), wood))
    parts += [cube((w, 0.016, h), (x, -0.915 if abs(x) > 0.9 else -0.885, z), wood, 0.012) for x, w, z, h in [(-1.16, 0.52, 0.52, 0.30), (1.16, 0.52, 0.52, 0.30), (-1.16, 0.52, 0.19, 0.28), (1.16, 0.52, 0.19, 0.28), (-0.43, 0.76, 0.46, 0.44), (0.43, 0.76, 0.46, 0.44)]]
    parts += [ball(0.018, (x, -0.935, z), trim) for x in (-1.16, 1.16) for z in (0.52, 0.19)]
    return merge("desk", parts)


def lamp():
    shade, inner = material((0.02, 0.015, 0.035), rough=0.35, metal=0.6), glow((1.0, 0.62, 0.30), 6)
    parts = [lathe([(0.02, 0.24), (0.07, 0.21), (0.33, 0.0), (0.322, -0.002), (0.066, 0.185)], shade, segments=48), tube([(0, 0, 0.23), (0, 0, 1.3)], 0.008, shade, straight=True)]
    place("lamp", [joint("lamp_shade", parts), joint("lamp_bulb", [ball(0.055, (0, 0, 0.045), inner)])], (0.05, -0.30, 2.28))


# ---------- light and export ----------

def lamp_light():
    return [light("SPOT", (0.05, -0.30, 2.22), (0.05, -0.28, 0), 1150, (1.0, 0.66, 0.38), 0.10, 128, 0.65), light("POINT", (0.05, -0.30, 2.18), (0, 0, 0), 60, (1.0, 0.66, 0.38), 0.12)]


def night_light():
    lights = [light("SPOT", (-3.6, 6.2, 4.6), (-0.7, 0.2, 0.4), 5200, (0.56, 0.30, 1.0), 0.05, 40, 0.3)]
    lights.append(light("AREA", (-2.0, 3.0, 2.0), (-1.6, 0, 0.9), 60, (0.42, 0.20, 1.0), 1.6))
    lights.append(light("AREA", (2.28, 2.36, 2.62), (1.8, -1.0, 0.8), 30, (0.62, 0.12, 1.0), 1.2))
    lights.append(light("AREA", (0.42, 2.0, 3.0), (0.42, 2.55, 1.8), 9, (1.0, 0.62, 0.42), 0.5))
    lights.append(light("AREA", (0, -5.2, 2.6), (0, 0.5, 0.9), 60, (0.55, 0.25, 0.9), 3.0))
    lights.append(light("AREA", (2.2, 0.6, 2.3), (2.84, 2.0, 0.8), 14, (1.0, 0.55, 0.32), 0.5))
    return lights


def bake(obj, name, size):
    image = bpy.data.images.new(name, size, size, float_buffer=True)
    for slot in obj.material_slots:
        nodes = slot.material.node_tree.nodes
        target = nodes.get("bake") or nodes.new("ShaderNodeTexImage")
        target.name, target.image = "bake", image
        nodes.active = target
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    settings = bpy.context.scene.render.bake
    settings.use_pass_glossy = settings.use_pass_transmission = False
    settings.margin = 6
    bpy.ops.object.bake(type="COMBINED")
    pixels = [0.0] * (size * size * 4)
    image.pixels.foreach_get(pixels)
    return pixels


def save(pixels, size, path):
    """Store square-rooted light, halved, so highlights up to 2.0 survive in 8 bits."""
    import numpy as np
    from PIL import Image
    grid = np.asarray(pixels, dtype=np.float32).reshape(size, size, 4)[::-1, :, :3]
    Image.fromarray((np.sqrt(np.clip(grid / 2, 0, 1)) * 255 + 0.5).astype(np.uint8)).save(path, quality=95, method=6)


def unwrap(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for layer in list(obj.data.uv_layers):
        obj.data.uv_layers.remove(layer)
    obj.data.uv_layers.new(name="light")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0015)
    bpy.ops.object.mode_set(mode="OBJECT")


def export(objects, path):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
        for child in obj.children_recursive:
            child.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_animations=False, export_lights=False, export_cameras=False)


def build(samples):
    kit.reset(1200, 760, samples, 0.0)
    kit.world_color((0.08, 0.03, 0.24), 0.05)
    props()
    for obj in list(bpy.context.scene.objects):
        if obj.type == "LIGHT" or obj.type == "EMPTY" and not obj.children:  # left over from modelling
            bpy.data.objects.remove(obj)
    movable = [obj for obj in bpy.context.scene.objects if obj.parent is None]
    walls, table = room(), desk()
    lamp()
    movable.append(bpy.data.objects["lamp"])
    return movable, walls, table


def bake_all(walls, table, size):
    bpy.data.objects["lamp_bulb_mesh"].hide_render = True
    for state, lights, sky in (("lamp", lamp_light, 0), ("night", night_light, 0.05)):
        made = lights()
        bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = sky
        for obj, pixels in ((walls, size), (table, size // 2)):
            save(bake(obj, f"{obj.name}-{state}", pixels), pixels, os.path.join(DOCS, f"{obj.name}-{state}.webp"))
        for item in made:
            bpy.data.objects.remove(item)


def reflections(walls, table):
    """A panorama from above the desk, which the metal and glass reflect."""
    lamp_light(), night_light()
    scene = bpy.context.scene
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.05
    for obj in scene.objects:
        obj.hide_render = obj.type == "MESH" and obj not in (walls, table) and not obj.name.startswith(("neon", "lamp", "board"))
    scene.render.resolution_x, scene.render.resolution_y = 1024, 512
    scene.view_settings.view_transform, scene.view_settings.look = "Standard", "None"
    kit.camera((0.0, -0.45, 1.25), (0.0, 5, 1.25))
    lens = scene.camera.data
    lens.type, lens.panorama_type = "PANO", "EQUIRECTANGULAR"
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 88
    kit.render(os.path.join(DOCS, "reflections.webp"))


def export_all(movable, walls, table):
    clues()
    export(movable + [bpy.data.objects[f"clue_{i}"] for i in range(3)], os.path.join(DOCS, "office.glb"))
    plain = bpy.data.materials.new("baked")
    for obj in (walls, table):
        obj.data.materials.clear()
        obj.data.materials.append(plain)
    export([walls, table], os.path.join(DOCS, "room.glb"))


if __name__ == "__main__":
    step, size, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    movable, walls, table = build(samples)
    for obj in (walls, table):
        unwrap(obj)
    {"light": lambda: bake_all(walls, table, size), "models": lambda: export_all(movable, walls, table), "reflections": lambda: reflections(walls, table)}[step]()
