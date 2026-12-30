"""Render the README artwork: python scenes/scenes.py <scene> <output.png> [width] [samples]"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import detective
import kit
from kit import AMBER, CYAN, LILAC, RED, VIOLET, aim, ball, camera, cube, cylinder, lathe, light, material, mesh, parent, text, torus, tube

NEON = os.path.join(HERE, "fonts", "TiltNeon.ttf")
DECO = os.path.join(HERE, "fonts", "Limelight.ttf")
with open(os.path.join(HERE, "..", "panels", "icons.json")) as source:
    ICONS = json.load(source)
TYPE = os.path.join(HERE, "fonts", "SpecialElite.ttf")


def glow(color, strength):
    return material(color, rough=0.4, emit=strength, emit_color=color)


def building(x, y, width, depth, height, random, face, lit=0.35):
    """A block with a grid of windows on the side facing the street. `face` is +1 or -1 along X, or 0 for -Y."""
    wall = material((0.022, 0.016, 0.036), rough=0.75, bump=0.3, bump_scale=6)
    cube((width, depth, height), (x, y, height / 2), wall)
    trim = material((0.035, 0.026, 0.055), rough=0.6)
    panes = {"dark": ([], []), "warm": ([], []), "cool": ([], [])}
    span = width if face == 0 else depth
    columns, floors = max(2, int(span / 1.05)), int((height - 1.2) / 1.35)
    for floor in range(floors):
        z = 1.9 + floor * 1.35
        for column in range(columns):
            along = -span / 2 + (column + 0.5) * span / columns
            roll = random.random()
            kind = "warm" if roll < lit * 0.72 else "cool" if roll < lit else "dark"
            verts, faces = panes[kind]
            base = len(verts)
            for da, dz in ((-0.27, -0.42), (0.27, -0.42), (0.27, 0.42), (-0.27, 0.42)):
                if face == 0:
                    verts.append((x + along + da, y - depth / 2 - 0.02, z + dz))
                else:
                    verts.append((x + face * (width / 2 + 0.02), y + along + da, z + dz))
            faces.append((base, base + 1, base + 2, base + 3))
        if face == 0:
            cube((width + 0.16, 0.16, 0.08), (x, y - depth / 2, z - 0.62), trim)
        else:
            cube((0.16, depth + 0.1, 0.08), (x + face * width / 2, y, z - 0.62), trim)
    looks = {"dark": material((0.01, 0.01, 0.02), rough=0.08, coat=0.5), "warm": glow((1.0, 0.45, 0.13), 1.1), "cool": glow((0.42, 0.16, 1.0), 0.8)}
    for kind, (verts, faces) in panes.items():
        if faces:
            mesh("windows", verts, faces, looks[kind], smooth=False)


def street_lamp(x, y, power):
    iron = material((0.02, 0.018, 0.028), rough=0.35, metal=0.9)
    lathe([(0.16, 0), (0.16, 0.12), (0.09, 0.22), (0.055, 0.5), (0.045, 3.6), (0.06, 3.7), (0.04, 3.8)], iron, (x, y, 0), 32)
    tube([(x, y, 3.7), (x - 0.15, y, 4.05), (x - 0.6, y, 4.15), (x - 0.85, y, 4.0)], 0.03, iron)
    lathe([(0.03, 0.16), (0.10, 0.12), (0.24, 0.0), (0.22, 0.0)], iron, (x - 0.85, y, 3.86), 32)
    ball(0.10, (x - 0.85, y, 3.85), glow((1.0, 0.68, 0.36), 60))
    light("SPOT", (x - 0.85, y, 3.70), (x - 0.85, y, 0), power, (1.0, 0.62, 0.30), 0.10, 95, 0.7)


def auto_rickshaw(location, turn):
    """The three-wheeled taxi of every Chennai street."""
    body = material((0.80, 0.42, 0.02), rough=0.25, coat=0.6)
    black = material((0.012, 0.010, 0.016), rough=0.4)
    glass = material((0.03, 0.03, 0.05), rough=0.03, coat=1.0)
    chrome = material((0.8, 0.8, 0.85), rough=0.15, metal=1)
    parts = [
        cube((1.24, 1.55, 0.62), (0, 0.55, 0.62), body, 0.12),
        cube((0.98, 0.75, 0.70), (0, -0.52, 0.62), body, 0.20),
        cube((1.24, 1.95, 0.16), (0, 0.32, 1.72), body, 0.07),
        cube((1.02, 0.05, 0.56), (0, -0.62, 1.29), glass, 0.02, (math.radians(-14), 0, 0)),
        cube((1.10, 1.2, 0.5), (0, 0.72, 1.32), black, 0.05),
        cube((0.42, 0.06, 0.12), (0, -0.62, 1.88), glow((1.0, 0.75, 0.35), 5), 0.02),
    ]
    for x in (-0.55, 0.55):
        parts.append(cylinder(0.24, 0.13, (x, 0.95, 0.24), black, (0, math.pi / 2, 0), 0.03))
        parts.append(tube([(x * 0.93, -0.50, 0.95), (x * 0.98, -0.62, 1.66)], 0.025, black))
    parts.append(cylinder(0.22, 0.12, (0, -0.72, 0.22), black, (0, math.pi / 2, 0), 0.03))
    parts.append(torus(0.115, 0.018, (0, -0.91, 0.80), chrome, (math.pi / 2, 0, 0)))
    parts.append(ball(0.10, (0, -0.90, 0.80), glow((1.0, 0.88, 0.66), 26), (1, 0.4, 1)))
    return parent(parts, location, (0, 0, turn))


def neon_sign(body, size, font, color, location, rotation=(math.pi / 2, 0, 0), strength=16, on=True):
    lit = glow(color, strength) if on else material(tuple(0.10 + 0.12 * c for c in color), rough=0.25, coat=0.6)
    return text(body, size, font, lit, location, rotation, extrude=0.012, bevel=0.010)


def street(width, samples, neon):
    kit.reset(width, int(width * 0.62), samples, 0.15)
    kit.world_color((0.08, 0.03, 0.22), 0.05)
    kit.wet_ground()
    random = kit.rng(11)
    y = 1.0
    while y < 46:
        deep = random.uniform(4, 6.5)
        building(-7.4, y + deep / 2, 5.0, deep, random.uniform(7, 15), random, 1, 0.30)
        y += deep + 0.25
    y = -2.0
    while y < 46:
        deep = random.uniform(4, 6.5)
        building(8.6, y + deep / 2, 5.0, deep, random.uniform(7, 16), random, -1, 0.34)
        y += deep + 0.25
    for x, h in ((-9, 20), (-4, 15), (0.5, 24), (4.6, 17), (10, 22)):
        building(x, 52, 4.4, 3, h, random, 0, 0.42)
    kerb = material((0.05, 0.045, 0.07), rough=0.5)
    cube((1.0, 90, 0.16), (-4.4, 40, 0.08), kerb)
    cube((1.0, 90, 0.16), (5.6, 40, 0.08), kerb)

    sign = material((0.012, 0.008, 0.022), rough=0.4, metal=0.6)
    cube((4.5, 0.14, 1.55), (-2.18, 1.62, 2.72), sign, 0.05)
    for x in (-3.9, -0.45):
        tube([(x, 1.70, 3.4), (x, 1.70, 9)], 0.022, sign)
    neon_sign("VISHNU", 1.36, NEON, (0.52, 0.13, 1.0), (-2.18, 1.50, 2.70), strength=5.5, on=neon)
    frame = glow((1.0, 0.07, 0.42), 4.5) if neon else material((0.15, 0.03, 0.09), rough=0.3)
    outline = [(-4.31, 1.50, 2.04), (-0.05, 1.50, 2.04), (-0.05, 1.50, 3.40), (-4.31, 1.50, 3.40)]
    tube(outline, 0.018, frame, straight=True, cyclic=True)
    if neon:
        light("AREA", (-2.42, 1.2, 2.7), (-1.6, -4, 0.2), 210, (0.55, 0.18, 1.0), 3.2)

    neon_sign("CHENNAI", 0.72, NEON, (1.0, 0.03, 0.30), (3.55, 6.0, 5.15), (math.pi / 2, 0, math.radians(-30)), 5)
    neon_sign("TEA", 0.62, NEON, (0.05, 0.55, 1.0), (4.9, 14.0, 3.1), (math.pi / 2, 0, math.radians(-25)), 6)
    neon_sign("OPEN", 0.60, NEON, (1.0, 0.30, 0.04), (-4.15, 15.0, 2.1), (math.pi / 2, 0, math.radians(25)), 6)

    auto_rickshaw((0.75, 8.5, 0), math.radians(6))
    light("SPOT", (0.82, 7.4, 0.8), (0.6, 0, 0.1), 420, (1.0, 0.80, 0.55), 0.05, 40, 0.8)
    street_lamp(4.95, 2.4, 1100)
    detective.standing((1.72, -2.35, 0), math.radians(-14), math.radians(-6))
    light("AREA", (0.1, -5.6, 2.2), (1.72, -2.35, 1.45), 34, (1.0, 0.78, 0.70), 1.0)
    light("AREA", (-0.6, -2.0, 2.0), (1.72, -2.35, 1.4), 38, (0.55, 0.18, 1.0), 1.0)
    light("AREA", (3.2, -0.6, 2.6), (1.72, -2.35, 1.4), 120, (1.0, 0.58, 0.28), 0.5)
    light("AREA", (0.0, 34, 8), (0, 6, 1), 2600, (0.40, 0.12, 1.0), 10)
    kit.fog(0.011, size=(40, 70, 26), center=(0, 30, 10))
    camera((0.12, -7.6, 1.10), (0.12, 3, 1.72), 35, focus=(1.72, -2.35, 1.5), fstop=3.2)


def hero(width, samples):
    street(width, samples, True)


def hero_dark(width, samples):
    street(width, samples, False)


def blinds(center, target, power, color, slats=13, spacing=0.115, width=2.6):
    """A hard light behind venetian blinds: the oldest trick in noir."""
    lamp = light("SPOT", center, target, power, color, 0.012, 50, 0.3)
    direction = (kit.Vector(target) - kit.Vector(center)).normalized()
    parts = [cube((width, 0.004, spacing * 0.56), (0, 0, (i - slats / 2) * spacing), material((0, 0, 0))) for i in range(slats)]
    root = parent(parts, kit.Vector(center) + direction * 1.1)
    root.rotation_euler = direction.to_track_quat("Y", "Z").to_euler()
    return lamp


def portrait(width, samples):
    kit.reset(width, int(width * 1.18), samples, 0.75)
    kit.world_color((0.10, 0.04, 0.25), 0.05)
    mats = detective.wardrobe()
    parts = detective.coat(mats) + [detective.head(mats, (math.radians(2), math.radians(-4), math.radians(9)))]
    parts += [ball(0.075, (x, 0, 1.385), mats["coat"]) for x in (-0.205, 0.205)]
    parts.append(detective.sleeve(mats, (0.215, 0, 1.385), (0.33, 0.02, 1.13), (0.24, -0.08, 0.93)))
    parts.append(detective.sleeve(mats, (-0.215, 0, 1.385), (-0.285, -0.20, 1.205), (-0.006, -0.200, 1.440)))
    parts.append(detective.hand(mats, (-0.006, -0.198, 1.478), (0, math.radians(5), math.radians(62)), curl=1.45, thumb=1.2, scale=1.05, point=True, mirror=True))
    parent(parts)
    wall = material((0.055, 0.030, 0.11), rough=0.8, bump=0.25, bump_scale=9)
    cube((12, 0.1, 8), (0, 1.5, 2), wall)
    blinds((-2.6, -2.4, 2.9), (0.15, 0.3, 1.52), 900, (1.0, 0.62, 0.36), 15, 0.085)
    light("AREA", (1.5, 0.7, 2.0), (0, 0, 1.5), 60, LILAC, 0.6)
    light("AREA", (-1.4, 0.9, 1.7), (0, 0, 1.45), 32, (1.0, 0.08, 0.40), 0.5)
    light("AREA", (0.5, -2.4, 1.3), (0, 0, 1.5), 5, (0.7, 0.55, 1.0), 1.4)
    camera((0.10, -2.35, 1.58), (-0.005, 0, 1.565), 78, focus=(0, -0.12, 1.65), fstop=2.4)


def desk(width, samples, exposure=0.75, ratio=0.70):
    kit.reset(width, int(width * ratio), samples, exposure)
    kit.world_color((0.10, 0.04, 0.25), 0.06)
    wood = material((0.045, 0.018, 0.022), rough=0.28, coat=0.5)
    tree = wood.node_tree
    coords, grain, ramp, stretch = (tree.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeMapping"))
    stretch.inputs["Scale"].default_value = (1.0, 9.0, 1.0)
    grain.inputs["Scale"].default_value = 3.0
    grain.inputs["Detail"].default_value = 8
    ramp.color_ramp.elements[0].color = (0.010, 0.005, 0.010, 1)
    ramp.color_ramp.elements[1].color = (0.095, 0.036, 0.040, 1)
    link = tree.links.new
    link(coords.outputs["Object"], stretch.inputs["Vector"])
    link(stretch.outputs["Vector"], grain.inputs["Vector"])
    link(grain.outputs["Fac"], ramp.inputs["Fac"])
    link(ramp.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])
    cube((9, 4.4, 0.1), (0, 0.6, -0.05), wood, 0.02)
    cube((14, 0.1, 8), (0, 3.4, 2), material((0.05, 0.026, 0.105), rough=0.85, bump=0.25, bump_scale=6))
    blinds((-3.6, -0.4, 3.7), (1.3, 3.4, 1.3), 900, (0.62, 0.17, 0.95), 15, 0.11, 3.0)
    light("AREA", (2.2, 2.4, 3.3), (0, 0, 0.4), 190, LILAC, 0.9)
    light("AREA", (-2.6, 1.6, 2.9), (0, 0, 0.5), 60, (1.0, 0.08, 0.42), 0.7)
    light("SPOT", (-0.9, -1.2, 3.0), (0, 0, 0.2), 330, (1.0, 0.68, 0.40), 0.12, 42, 0.8)
    light("AREA", (0.6, -2.8, 1.4), (0, 0, 0.5), 14, (0.85, 0.65, 0.9), 1.5)


def sheet(body, location, turn, size=(0.62, 0.86), stamp=None, tint=(0.80, 0.72, 0.58), scale=0.062):
    paper = cube((*size, 0.004), (0, 0, 0), material(tint, rough=0.85, bump=0.05, bump_scale=30))
    parts = [paper, text(body, scale, TYPE, material((0.03, 0.02, 0.03), rough=0.9), (-size[0] * 0.42, size[1] * 0.30, 0.003), (0, 0, 0), 0.0005, align="LEFT")]
    if stamp:
        ink = material((0.62, 0.01, 0.05), rough=0.6)
        parts.append(text(stamp, 0.125, TYPE, ink, (0.0, -0.22, 0.0035), (0, 0, math.radians(14)), 0.0005))
        w, h = 0.036 * len(stamp) + 0.03, 0.085
        c, s = math.cos(math.radians(14)), math.sin(math.radians(14))
        border = [(x * c - y * s, -0.215 + x * s + y * c, 0.004) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))]
        parts.append(tube(border, 0.004, ink, straight=True, cyclic=True))
    return parent(parts, location, (0, 0, turn))


def coin_stack(x, y, z, count, metal, random, radius=0.095):
    parts = []
    for i in range(count):
        parts.append(cylinder(radius, 0.022, (x + random.uniform(-0.008, 0.008), y + random.uniform(-0.008, 0.008), z + 0.011 + i * 0.0235), metal, bevel=0.004))
        parts.append(torus(radius * 0.80, 0.0035, (x, y, z + 0.022 + i * 0.0235), metal))
    return parts


def balance(tilt, random, brass, violet):
    """A pair of scales. Returns the stand, the beam, and each pan with the point it hangs from."""
    stand = lathe([(0, 0), (0.36, 0), (0.37, 0.03), (0.33, 0.07), (0.20, 0.10), (0.09, 0.15), (0.045, 0.22), (0.032, 0.40), (0.060, 0.44), (0.032, 0.48), (0.026, 1.18), (0.055, 1.22), (0.050, 1.28), (0.018, 1.32), (0.030, 1.36), (0.0, 1.41)], brass)
    reach = 0.72
    pivot = (0, 0, 1.25)
    ends = [(-reach * math.cos(tilt), 0, 1.25 + reach * math.sin(tilt)), (reach * math.cos(tilt), 0, 1.25 - reach * math.sin(tilt))]
    beam = [tube([ends[0], (-0.36, 0, 1.25 + 0.36 * math.sin(tilt) + 0.045), pivot, (0.36, 0, 1.25 - 0.36 * math.sin(tilt) + 0.045), ends[1]], 0.020, brass, radii=[0.7, 1, 1.5, 1, 0.7])]
    pans = []
    for (x, y, z), metal, count in zip(ends, (violet, brass), (3, 6)):
        beam.append(ball(0.030, (x, y, z), brass))
        drop, pan = 0.66, []
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.5
            pan.append(tube([(x, y, z), (x + 0.27 * math.cos(a), y + 0.27 * math.sin(a), z - drop)], 0.0045, brass, straight=True))
        pan.append(lathe([(0, -0.055), (0.12, -0.048), (0.22, -0.020), (0.285, 0.018), (0.290, 0.022), (0.283, 0.024), (0.21, -0.010), (0.11, -0.036), (0, -0.042)], brass, (x, y, z - drop)))
        pan += coin_stack(x - 0.07, y - 0.05, z - drop - 0.036, count, metal, random)
        pan += coin_stack(x + 0.10, y + 0.05, z - drop - 0.032, max(1, count - 2), metal, random)
        pans.append(((x, y, z), pan))
    return stand, beam, pans


def scales(width, samples):
    """Tuladhara: "one who holds the balance"."""
    desk(width, samples)
    brass = material((0.90, 0.56, 0.20), rough=0.18, metal=1.0)
    violet = material((0.36, 0.12, 0.95), rough=0.2, metal=0.9, coat=0.6)
    balance(math.radians(9), kit.rng(4), brass, violet)
    for x, y in ((-0.62, -0.55), (-0.42, -0.66), (0.58, -0.62)):
        cylinder(0.095, 0.022, (x, y, 0.012), violet if x < 0 else brass, bevel=0.004)
    camera((0.55, -4.0, 1.25), (0, 0, 0.67), 54, focus=(0, 0, 0.8), fstop=2.0)


def crystal_ball(brass):
    glass = material((0.97, 0.95, 1.0), rough=0.0, glass=1.0, ior=1.20)
    globe = ball(0.56, (0, 0, 0.80), glass)
    return globe, lathe([(0, 0), (0.44, 0), (0.45, 0.04), (0.38, 0.08), (0.24, 0.13), (0.22, 0.20), (0.30, 0.27), (0.36, 0.33), (0.34, 0.35), (0.20, 0.28), (0, 0.26)], brass)


def oracle(width, samples):
    """Fever Oracle: an outbreak seen in a crystal ball."""
    desk(width, samples)
    random = kit.rng(9)
    brass = material((0.90, 0.56, 0.20), rough=0.2, metal=1.0)
    crystal_ball(brass)
    hot, warm, cool = glow((1.0, 0.01, 0.06), 3.2), glow((1.0, 0.20, 0.02), 2.2), glow((0.36, 0.08, 1.0), 2.4)
    nodes = []
    for i in range(74):
        a, b = random.uniform(0, 2 * math.pi), math.acos(random.uniform(-1, 1))
        r = 0.41 * random.random() ** 0.45
        point = (r * math.sin(b) * math.cos(a), r * math.sin(b) * math.sin(a), 0.80 + r * math.cos(b))
        nodes.append(point)
        near = math.dist(point, (0.08, -0.1, 0.82))
        ball(0.030 if near < 0.2 else 0.017, point, hot if near < 0.2 else warm if near < 0.32 else cool)
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if math.dist(a, b) < 0.165:
                tube([a, b], 0.0028, warm if math.dist(a, (0.08, -0.1, 0.82)) < 0.3 else cool, straight=True)
    core = light("POINT", (0.08, -0.1, 0.82), (0, 0, 0), 10, (1.0, 0.06, 0.16), 0.05)
    core.visible_camera = core.visible_transmission = core.visible_glossy = False
    tube_glass = material((0.95, 0.95, 1.0), rough=0.02, glass=1.0, ior=1.1)
    parent([cylinder(0.040, 0.80, (0, 0, 0), tube_glass), ball(0.060, (0, 0, -0.42), glow((1.0, 0.02, 0.06), 2)), cylinder(0.014, 0.52, (0, 0, -0.14), glow((1.0, 0.02, 0.06), 2))], (0.86, -0.42, 0.062), (0, math.radians(-90), math.radians(24)))
    sheet("WARD 7\n\n39.4 C\n39.8 C\n40.1 C", (-0.80, -0.22, 0.004), math.radians(18))
    camera((0.35, -4.0, 1.35), (0, 0, 0.60), 56, focus=(0, -0.4, 0.8), fstop=2.2)


def bill_pile(random):
    pile = []
    for i in range(26):
        pile.append(cube((0.72, 0.98, 0.006), (-0.58 + random.uniform(-0.05, 0.05), 0.02 + random.uniform(-0.05, 0.05), 0.004 + i * 0.0105), material((0.62 + random.uniform(-0.1, 0.1), 0.55, 0.46), rough=0.9), rotation=(0, 0, random.uniform(-0.22, 0.22))))
    pile.append(sheet("INVOICE\n\nBalance due\n30 days late", (-0.60, -0.02, 0.284), math.radians(7), (0.72, 0.98), "OVERDUE"))
    return pile


def alarm_clock():
    """Returns the clock and its three hands, all centred on the dial."""
    enamel = material((0.30, 0.08, 0.80), rough=0.2, coat=0.8)
    brass = material((0.90, 0.56, 0.20), rough=0.2, metal=1.0)
    ink = material((0.02, 0.015, 0.03), rough=0.4)
    face = [cylinder(0.44, 0.24, (0, 0, 0), enamel, (math.pi / 2, 0, 0), 0.03), torus(0.42, 0.030, (0, -0.12, 0), brass, (math.pi / 2, 0, 0)),
            cylinder(0.395, 0.02, (0, -0.122, 0), material((0.92, 0.86, 0.76), rough=0.5, emit=0.12), (math.pi / 2, 0, 0))]
    for hour in range(12):
        a = math.pi / 6 * hour
        long = 0.075 if hour % 3 == 0 else 0.040
        face.append(cube((0.016 if hour % 3 == 0 else 0.010, 0.008, long), (0.335 * math.sin(a), -0.136, 0.335 * math.cos(a)), ink, rotation=(0, a, 0)))
    hands = []
    for angle, length, thick in ((math.radians(-32), 0.20, 0.026), (math.radians(-6), 0.30, 0.018)):
        hands.append(cube((thick, 0.010, length), (math.sin(angle) * length / 2, -0.142, math.cos(angle) * length / 2), ink, 0.004, (0, angle, 0)))
    hands.append(cube((0.008, 0.008, 0.30), (0.10, -0.150, -0.11), material((0.9, 0.02, 0.08), rough=0.3), rotation=(0, math.radians(138), 0)))
    face.append(ball(0.026, (0, -0.146, 0), brass))
    for side in (-1, 1):
        face.append(lathe([(0.0, 0.11), (0.08, 0.10), (0.135, 0.05), (0.150, 0.0), (0.140, 0.0), (0.0, 0.08)], brass, (side * 0.24, 0, 0.42), rotation=(0, side * math.radians(28), 0)))
        face.append(tube([(side * 0.18, 0, 0.36), (side * 0.24, 0, 0.44)], 0.018, brass, straight=True))
        face.append(tube([(side * 0.22, 0, -0.36), (side * 0.30, 0, -0.50)], 0.026, brass, straight=True))
    face.append(torus(0.075, 0.012, (0, 0, 0.60), brass, (math.pi / 2, 0, 0)))
    return face, hands


def invoices(width, samples):
    """DuePilot: a pile of unpaid bills and a clock."""
    desk(width, samples)
    bill_pile(kit.rng(21))
    face, hands = alarm_clock()
    parent(face + hands, (0.52, 0.10, 0.52), (0, 0, math.radians(-12)))
    camera((0.25, -3.7, 1.85), (-0.02, 0, 0.43), 58, focus=(0.4, -0.1, 0.5), fstop=2.2)


def ledger(brass):
    leather = material((0.10, 0.03, 0.22), rough=0.45, coat=0.2, bump=0.2, bump_scale=70)
    paper = material((0.78, 0.70, 0.56), rough=0.9)
    book = [cube((1.55, 1.15, 0.03), (0, 0, 0.018), leather, 0.01), cube((1.46, 1.08, 0.15), (0.02, 0, 0.108), paper), cube((1.55, 1.15, 0.03), (0, 0, 0.198), leather, 0.01),
            tube([(-0.775, -0.56, 0.108), (-0.775, 0.56, 0.108)], 0.105, leather, straight=True)]
    for x in (-0.66, 0.66):
        for y in (-0.46, 0.46):
            book.append(cube((0.17, 0.17, 0.036), (x, y, 0.200), brass, 0.012))
    return book


def lock_parts(brass):
    """Returns the body, the glowing ring around the keyhole, and the shackle."""
    steel = material((0.55, 0.52, 0.62), rough=0.18, metal=1.0)
    ink = material((0.01, 0.008, 0.015), rough=0.4)
    lock = [cube((0.66, 0.24, 0.56), (0, 0, 0.28), brass, 0.07), cube((0.50, 0.012, 0.40), (0, -0.122, 0.28), material((0.75, 0.42, 0.13), rough=0.35, metal=1.0), 0.03)]
    shackle = tube([(-0.20, 0, 0.50), (-0.20, 0, 0.78), (-0.115, 0, 0.93), (0.0, 0, 0.975), (0.115, 0, 0.93), (0.20, 0, 0.78), (0.20, 0, 0.50)], 0.048, steel)
    lock.append(cylinder(0.060, 0.02, (0, -0.130, 0.32), ink, (math.pi / 2, 0, 0)))
    lock.append(cube((0.045, 0.02, 0.16), (0, -0.130, 0.22), ink, 0.008))
    ring = torus(0.075, 0.010, (0, -0.132, 0.32), glow((0.50, 0.08, 1.0), 3), (math.pi / 2, 0, 0))
    return lock, ring, shackle


def padlock(width, samples):
    """Credora: a claim stays locked until the evidence opens it."""
    desk(width, samples)
    brass = material((0.92, 0.56, 0.18), rough=0.2, metal=1.0)
    parent(ledger(brass), (0, 0.05, 0), (0, 0, math.radians(7)))
    lock, ring, shackle = lock_parts(brass)
    parent([*lock, ring, shackle], (0.02, 0.05, 0.215), (0, 0, math.radians(-14)))
    key = [torus(0.10, 0.022, (0, 0, 0), brass), cylinder(0.018, 0.40, (0.29, 0, 0), brass, (0, math.pi / 2, 0)), cube((0.05, 0.10, 0.020), (0.43, 0.05, 0), brass, 0.004), cube((0.04, 0.075, 0.020), (0.36, 0.04, 0), brass, 0.004)]
    parent(key, (0.62, -0.74, 0.024), (0, 0, math.radians(20)))
    sheet("Already paid.\nPlease check.", (-0.70, -0.86, 0.004), math.radians(10), (0.74, 0.50), None, scale=0.078)
    camera((0.35, -4.0, 1.75), (-0.03, -0.1, 0.46), 52, focus=(0, -0.1, 0.6), fstop=2.2)


def heart_mesh(size, location, mat, rows=90, columns=120):
    """Walk outward from the centre until the classic heart surface is reached."""
    def outside(x, y, z):
        return (x * x + 2.25 * y * y + z * z - 1) ** 3 - x * x * z ** 3 - 0.1125 * y * y * z ** 3 > 0

    verts, faces = [], []
    for r in range(rows + 1):
        polar = math.pi * r / rows
        for c in range(columns):
            around = 2 * math.pi * c / columns
            x, y, z = math.sin(polar) * math.cos(around), math.sin(polar) * math.sin(around), math.cos(polar)
            low, high = 0.0, 2.0
            for _ in range(26):
                middle = (low + high) / 2
                low, high = (low, middle) if outside(x * middle, y * middle, z * middle) else (middle, high)
            verts.append((x * low * size, y * low * size, z * low * size))
    for r in range(rows):
        for c in range(columns):
            d = (c + 1) % columns
            faces.append((r * columns + c, (r + 1) * columns + c, (r + 1) * columns + d, r * columns + d))
    obj = mesh("heart", verts, faces, mat)
    obj.location = location
    return obj


def heart_on_stand():
    flesh = material((0.75, 0.004, 0.035), rough=0.14, coat=1.0, emit=0.06, emit_color=(1.0, 0.005, 0.05), subsurface=0.15)
    brass = material((0.90, 0.56, 0.20), rough=0.2, metal=1.0)
    return heart_mesh(0.40, (0, 0, 0.94), flesh), lathe([(0, 0), (0.34, 0), (0.35, 0.04), (0.24, 0.09), (0.06, 0.14), (0.035, 0.24), (0.035, 0.40), (0.075, 0.50), (0.12, 0.60), (0.0, 0.55)], brass)


def heart(width, samples):
    """REV: a pulse kept going by strangers."""
    desk(width, samples)
    heart_on_stand()
    beat = [(-2.6, 0), (-0.95, 0), (-0.86, 0.10), (-0.77, 0), (-0.66, 0), (-0.58, -0.12), (-0.46, 0.52), (-0.34, -0.26), (-0.26, 0), (0.42, 0), (0.52, 0.10), (0.62, 0), (0.72, 0), (0.78, -0.12), (0.90, 0.52), (1.02, -0.26), (1.10, 0), (2.8, 0)]
    tube([(x, 0.75, 0.92 + z) for x, z in beat], 0.016, glow((1.0, 0.01, 0.12), 3.2), straight=True)
    light("AREA", (0, 0.72, 1.0), (0, 0, 0.9), 16, (1.0, 0.03, 0.15), 1.2)
    slab = [cube((0.44, 0.88, 0.045), (0, 0, 0), material((0.02, 0.018, 0.03), rough=0.2, metal=0.6), 0.02), cube((0.40, 0.82, 0.004), (0, 0, 0.024), glow((0.10, 0.03, 0.26), 1.0))]
    slab.append(text("110", 0.17, NEON, glow((0.80, 0.55, 1.0), 2.2), (0, 0.10, 0.028), (0, 0, 0), 0.001))
    slab.append(text("BPM", 0.07, NEON, glow((1.0, 0.05, 0.22), 5), (0, -0.05, 0.028), (0, 0, 0), 0.001))
    parent(slab, (0.72, -0.30, 0.03), (0, 0, math.radians(-18)))
    camera((0.3, -4.0, 1.55), (0.06, 0, 0.62), 52, focus=(0, -0.2, 0.9), fstop=2.2)


def domino(random, ivory, pip):
    """A standing tile that pivots on its leading bottom edge."""
    w, d, h = 0.26, 0.070, 0.52
    tile = [cube((d, w, h), (-d / 2, 0, h / 2), ivory, 0.014), cube((0.004, w * 0.78, 0.008), (-d - 0.001, 0, h / 2), pip), cube((0.004, w * 0.78, 0.008), (0.001, 0, h / 2), pip)]
    for half in (0.27, 0.73):
        for dy, dz in random.choice([[(0, 0)], [(-0.06, 0.06), (0.06, -0.06)], [(-0.06, 0.06), (0, 0), (0.06, -0.06)], [(-0.06, 0.06), (0.06, 0.06), (-0.06, -0.06), (0.06, -0.06)]]):
            tile.append(ball(0.021, (-d, dy, h * half + dz), pip, (0.35, 1, 1)))
    return tile


def breaker(x, y):
    """The glass shield that stops the fall."""
    shield = material((0.45, 0.14, 1.0), rough=0.03, emit=0.28, emit_color=(0.42, 0.06, 1.0), glass=0.85, ior=1.1)
    corners = [(x - 0.01, y - 0.43, 0.012), (x - 0.01, y + 0.43, 0.012), (x - 0.01, y + 0.43, 0.95), (x - 0.01, y - 0.43, 0.95)]
    return [cube((0.045, 0.86, 0.94), (x - 0.01, y, 0.48), shield, 0.015), tube(corners, 0.014, glow((0.48, 0.07, 1.0), 4), straight=True, cyclic=True)]


def dominoes(width, samples):
    """AEGIS: a chain reaction, stopped at the breaker."""
    desk(width, samples)
    ivory, pip = material((0.85, 0.80, 0.90), rough=0.25, coat=0.6), material((0.02, 0.01, 0.04), rough=0.3)
    random = kit.rng(3)
    count, wall = 15, 9
    for i in range(count):
        x = -1.75 + i * 0.245
        y = 0.42 - 0.035 * (i - 7) ** 2 * 0.22
        if i == wall:
            breaker(x, y)
            light("POINT", (x + 0.1, y - 0.3, 0.6), (0, 0, 0), 10, (0.5, 0.15, 1.0), 0.2)
            continue
        lean = 0.0 if i > wall else math.radians(62 - 3.4 * i) if i < wall - 1 else math.radians(27)
        parent(domino(random, ivory, pip), (x, y, 0), (0, lean, 0))
    camera((-1.65, -3.5, 1.55), (0.12, 0.2, 0.30), 50, focus=(0.35, 0.2, 0.4), fstop=2.2)


def interrogation(width, samples):
    kit.reset(width, int(width * 0.52), samples, 0.55)
    kit.world_color((0.08, 0.03, 0.22), 0.03)
    floor = material((0.03, 0.022, 0.045), rough=0.22, bump=0.15, bump_scale=8)
    cube((16, 12, 0.1), (0, 2, -0.05), floor)
    cube((16, 0.1, 6), (0, 3.6, 3), material((0.055, 0.032, 0.11), rough=0.8, bump=0.3, bump_scale=5))
    steel = material((0.10, 0.09, 0.14), rough=0.25, metal=0.9)
    dark = material((0.015, 0.012, 0.022), rough=0.4)
    cube((2.3, 1.05, 0.06), (0.9, 0, 0.80), steel, 0.015)
    for x in (-0.12, 1.92):
        for y in (-0.42, 0.42):
            cylinder(0.030, 0.78, (x, y, 0.39), dark)
    lathe([(0.03, 0.30), (0.09, 0.27), (0.40, 0.0), (0.385, 0.0), (0.08, 0.24)], dark, (0.9, 0, 2.42))
    tube([(0.9, 0, 2.70), (0.9, 0, 6)], 0.012, dark, straight=True)
    ball(0.085, (0.9, 0, 2.47), glow((1.0, 0.62, 0.30), 14))
    light("SPOT", (0.9, 0, 2.34), (0.9, 0.1, 0), 400, (1.0, 0.70, 0.40), 0.06, 98, 0.5)
    detective.standing((0.9, 0.86, 0), 0, math.radians(8), with_umbrella=False)
    sheet("STATEMENT\n\nHe said it\nwas paid.", (0.55, -0.12, 0.834), math.radians(12), (0.42, 0.56), scale=0.045)
    cube((0.46, 0.60, 0.02), (1.32, -0.05, 0.842), material((0.42, 0.24, 0.10), rough=0.8), rotation=(0, 0, -0.2))
    seat = [cube((0.46, 0.44, 0.04), (0, 0, 0.47), dark, 0.01), cube((0.46, 0.04, 0.50), (0, -0.22, 0.78), dark, 0.02)]
    seat += [cylinder(0.018, 0.47, (x, y, 0.235), steel) for x in (-0.2, 0.2) for y in (-0.19, 0.19)]
    parent(seat, (0.15, -1.15, 0), (0, 0, math.radians(-22)))
    blinds((-4.6, -2.2, 3.4), (-1.6, 3.6, 1.8), 1300, (0.45, 0.16, 1.0), 17, 0.11, 3.2)
    light("AREA", (4.4, 2.9, 3.0), (0.9, 0.9, 1.4), 150, (0.50, 0.18, 1.0), 0.8)
    light("AREA", (-1.9, -2.6, 1.9), (0.9, 0.9, 1.5), 26, (1.0, 0.70, 0.60), 0.8)
    kit.fog(0.016, size=(16, 12, 7), center=(0, 1.5, 3.3))
    camera((0.0, -5.0, 1.62), (-0.05, 1, 1.36), 40, focus=(0.9, 0.9, 1.6), fstop=2.8)


def speckle(mat):
    tree = mat.node_tree
    coords, grain, ramp = (tree.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB"))
    grain.inputs["Scale"].default_value = 17
    grain.inputs["Detail"].default_value = 10
    grain.inputs["Roughness"].default_value = 0.75
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.38, 0.62
    ramp.color_ramp.elements[0].color = (0.055, 0.022, 0.020, 1)
    ramp.color_ramp.elements[1].color = (0.36, 0.20, 0.13, 1)
    link = tree.links.new
    link(coords.outputs["Object"], grain.inputs["Vector"])
    link(grain.outputs["Fac"], ramp.inputs["Fac"])
    link(ramp.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])


def corkboard(width, samples):
    kit.reset(width, int(width * 0.66), samples, 0.6)
    kit.world_color((0.10, 0.04, 0.25), 0.10)
    cork = material((0.20, 0.10, 0.075), rough=0.95, bump=1.0, bump_scale=26)
    speckle(cork)
    wood = material((0.030, 0.012, 0.016), rough=0.3, coat=0.5)
    cube((6.0, 0.1, 3.96), (0, 0, 0), cork)
    for z in (-1.98, 1.98):
        cube((6.2, 0.22, 0.16), (0, -0.05, z), wood, 0.03)
    for x in (-3.0, 3.0):
        cube((0.16, 0.22, 4.1), (x, -0.05, 0), wood, 0.03)
    light("SPOT", (-0.4, -2.9, 2.7), (0, 0, 0.0), 520, (1.0, 0.66, 0.42), 0.3, 82, 1.0)
    light("AREA", (3.4, -1.6, 0.6), (0.8, 0, 0), 80, (0.45, 0.15, 1.0), 1.0)
    light("AREA", (-3.4, -1.6, -0.8), (-0.8, 0, 0), 60, (0.45, 0.15, 1.0), 1.0)
    camera((0, -8.8, 0), (0, 0, 0), 50)


def gopuram(x, y, scale):
    """Tiered temple tower, floodlit from below."""
    stone = material((0.34, 0.20, 0.22), rough=0.7, bump=0.8, bump_scale=9)
    niche = glow((1.0, 0.50, 0.16), 1.6)
    parts, z, half = [], 0.0, 1.45
    for tier in range(9):
        tall = 1.10 - tier * 0.065
        parts.append(cube((half * 2, half * 1.5, tall * 0.80), (0, 0, z + tall * 0.40), stone, 0.05))
        parts.append(cube((half * 2.12, half * 1.62, tall * 0.18), (0, 0, z + tall * 0.88), stone, 0.05))
        openings = max(3, 7 - tier // 2)
        for k in range(openings):
            parts.append(cube((half * 0.16, 0.04, tall * 0.42), ((k - (openings - 1) / 2) * half * 2 / openings, -half * 0.75 - 0.01, z + tall * 0.42), niche))
        z += tall
        half *= 0.875
    parts.append(tube([(-half * 0.95, 0, z + 0.05), (0, 0, z + 0.42), (half * 0.95, 0, z + 0.05)], 0.22, stone))
    for k in range(5):
        parts.append(lathe([(0.0, 0.34), (0.04, 0.20), (0.075, 0.10), (0.03, 0.0)], material((0.9, 0.55, 0.2), rough=0.2, metal=1), ((k - 2) * half * 0.42, 0, z + 0.40 - 0.05 * abs(k - 2)), 24))
    parent(parts, (x, y, 0), (0, 0, 0), scale)


def skyline():
    """Chennai at night: tower blocks, a floodlit temple, the lighthouse and a full moon."""
    random = kit.rng(8)
    for x in range(-15, 17):
        if -4 < x < 2:
            continue
        depth = random.uniform(20, 34)
        building(x * 1.9, depth, random.uniform(1.7, 2.6), 2.4, random.uniform(2.6, 7.2), random, 0, 0.40)
    for x in range(-14, 15):
        building(x * 3.0, random.uniform(44, 54), random.uniform(2.6, 4.2), 2.4, random.uniform(7, 14.0), random, 0, 0.34)
    gopuram(-2.6, 19, 1.12)
    light("SPOT", (-5.6, 13, 1.0), (-2.6, 19, 6), 2600, (1.0, 0.50, 0.20), 0.4, 70, 0.8)
    light("SPOT", (0.6, 13, 1.0), (-2.6, 19, 6), 1500, (0.75, 0.22, 1.0), 0.4, 70, 0.8)
    white, band = material((0.70, 0.64, 0.80), rough=0.6), material((0.55, 0.03, 0.08), rough=0.6)
    for i in range(8):
        cylinder(0.52 - i * 0.022, 1.22, (3.6, 30, 0.6 + i * 1.22), band if i % 2 else white)
    cylinder(0.62, 0.12, (3.6, 30, 10.2), white)
    ball(0.40, (3.6, 30, 10.62), glow((1.0, 0.86, 0.60), 12))
    lathe([(0.48, 0), (0.0, 0.45)], band, (3.6, 30, 10.95))
    ball(13.5, (33.5, 90, 27.5), glow((0.62, 0.42, 1.0), 0.85))


def city_view(width, samples):
    """What the detective sees from his window."""
    kit.reset(width, int(width * 0.5625), samples, 0.35)
    kit.world_color((0.07, 0.025, 0.24), 0.16)
    skyline()
    kit.fog(0.0065, size=(110, 90, 34), center=(0, 51, 14))
    light("AREA", (0, 60, 6), (0, 20, 4), 6000, (0.42, 0.14, 1.0), 22)
    camera((3.4, -9.0, 6.0), (4.9, 12, 7.9), 40)


def rooftop(width, samples):
    kit.reset(width, int(width * 0.56), samples, 0.45)
    kit.world_color((0.07, 0.025, 0.24), 0.16)
    skyline()
    slab = material((0.030, 0.022, 0.048), rough=0.22, bump=0.2, bump_scale=10)
    cube((30, 7, 0.4), (0, -0.4, 4.0), slab)
    cube((30, 0.28, 0.42), (0, 3.0, 4.38), slab, 0.03)
    tank = material((0.012, 0.010, 0.02), rough=0.5)
    lathe([(0, 0), (0.62, 0), (0.66, 0.1), (0.66, 1.15), (0.5, 1.32), (0.18, 1.42), (0.18, 1.5), (0, 1.5)], tank, (-5.0, 2.0, 4.75), 40)
    detective.standing((2.35, 1.15, 4.2), math.radians(172), math.radians(10))
    light("AREA", (6.0, 6.5, 8.0), (2.35, 1.15, 5.4), 620, (0.62, 0.36, 1.0), 1.2)
    light("AREA", (-1.5, 4.8, 5.8), (2.35, 1.15, 5.2), 240, (1.0, 0.42, 0.18), 0.8)
    light("AREA", (1.0, -4.0, 7.2), (2.35, 1.15, 5.2), 150, (0.55, 0.30, 1.0), 1.6)
    light("AREA", (0, 60, 6), (0, 20, 4), 6000, (0.42, 0.14, 1.0), 22)
    kit.fog(0.0065, size=(110, 90, 34), center=(0, 51, 14))
    camera((0.62, -4.3, 5.45), (0.62, 12, 6.95), 34, focus=(2.35, 1.15, 5.4), fstop=5.6)


NETWORKS = [  # icon, colour
    ("bnbchain", (1.0, 0.42, 0.02)), ("stellar", (0.10, 0.45, 1.0)), ("moon", (0.95, 0.10, 0.55)), ("polygon", (0.45, 0.08, 1.0)),
]


def block(icon, color, location, turn):
    """A glass block with a neon frame and the network's mark sealed inside."""
    half = 0.5
    parts = [cube((0.97, 0.97, 0.97), (0, 0, 0), material((0.90, 0.86, 1.0), rough=0.02, glass=1.0, ior=1.08, coat=0.4), 0.03)]
    frame = glow(color, 1.7)
    corners = [(x, y, z) for x in (-half, half) for y in (-half, half) for z in (-half, half)]
    for i, a in enumerate(corners):
        parts.append(ball(0.020, a, frame))
        for b in corners[i + 1:]:
            if sum(p != q for p, q in zip(a, b)) == 1:
                parts.append(tube([a, b], 0.013, frame, straight=True))
    parts.append(kit.emblem(ICONS[icon], 0.56, glow(color, 2.3), 0.07))
    root = parent(parts, location, (0, 0, turn))
    x, y, z = location
    light("POINT", (x, y - 0.1, z - 0.15), (0, 0, 0), 26, color, 0.2).visible_transmission = False
    return root


def links(start, end, count, metal):
    """Steel chain hanging between two points."""
    a, b = kit.Vector(start), kit.Vector(end)
    along = (b - a).normalized()
    for i in range(count):
        t = (i + 0.5) / count
        spot = a.lerp(b, t) - kit.Vector((0, 0, 0.10 * math.sin(math.pi * t)))
        long, wide = (b - a).length / count * 0.74, 0.062
        path = [(math.cos(k * math.pi / 8) * wide, 0, math.sin(k * math.pi / 8) * wide + (long - wide) * (1 if math.sin(k * math.pi / 8) >= 0 else -1)) for k in range(16)]
        ring = tube(path, 0.021, metal, cyclic=True)
        ring.rotation_mode = "QUATERNION"
        ring.rotation_quaternion = along.to_track_quat("Z", "Y") @ kit.Euler((0, 0, math.pi / 2 * (i % 2))).to_quaternion()
        ring.location = spot


def vault(samples, width, ratio):
    """Lay the chain of blocks out on a wet floor and return the block positions."""
    kit.reset(width, int(width * ratio), samples, 0.35)
    kit.world_color((0.08, 0.03, 0.24), 0.10)
    kit.wet_ground(puddles=0.58)
    cube((40, 0.1, 14), (0, 9.5, 5), material((0.05, 0.026, 0.105), rough=0.8, bump=0.25, bump_scale=5))
    steel = material((0.62, 0.58, 0.70), rough=0.18, metal=1.0)
    spots = [(3.05 - i * 1.72, -0.55 + i * 1.02, 0.62) for i in range(4)]
    for (icon, color), spot in zip(NETWORKS, spots):
        block(icon, color, spot, math.radians(24))
    for a, b in zip(spots, spots[1:]):
        links((a[0] - 0.60, a[1] + 0.20, a[2] + 0.06), (b[0] + 0.60, b[1] - 0.22, b[2] + 0.06), 5, steel)
    links((spots[0][0] + 0.60, spots[0][1] - 0.22, 0.68), (spots[0][0] + 2.6, spots[0][1] - 1.5, 0.75), 9, steel)
    links((spots[3][0] - 0.60, spots[3][1] + 0.22, 0.68), (spots[3][0] - 3.2, spots[3][1] + 2.0, 0.8), 9, steel)
    blinds((-6.5, 1.5, 6.0), (2.0, 9.5, 3.4), 5200, (0.62, 0.17, 0.95), 15, 0.12, 3.4)
    light("AREA", (0.5, -4.5, 5.0), (0.5, 0.8, 0.5), 170, (0.80, 0.66, 1.0), 2.4)
    light("AREA", (5.5, 4.5, 3.6), (1.0, 0.5, 0.6), 260, (1.0, 0.10, 0.45), 1.2)
    kit.fog(0.012, size=(30, 16, 9), center=(0, 1.4, 4.4))
    return spots


def chain(width, samples):
    spots = vault(samples, width, 0.54)
    camera((1.35, -7.6, 2.15), (0.42, 1.0, 1.28), 36, focus=spots[1], fstop=3.2)


def close_up(index):
    def scene(width, samples):
        x, y, z = vault(samples, width, 0.62)[index]
        camera((x + 0.35, y - 4.3, z + 0.90), (x, y, z - 0.06), 58, focus=(x, y - 0.3, z), fstop=2.4)
    return scene


block_bnb, block_stellar, block_midnight, block_polygon = (close_up(i) for i in range(4))


if __name__ == "__main__":
    name, output = sys.argv[1], os.path.abspath(sys.argv[2])
    pixels = int(sys.argv[3]) if len(sys.argv) > 3 else 1700
    quality = int(sys.argv[4]) if len(sys.argv) > 4 else 160
    globals()[name](pixels, quality)
    kit.render(output)
