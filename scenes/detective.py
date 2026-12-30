"""The Silent Detective: a mime in a trench coat."""
import math

import kit
from kit import ball, cylinder, fuse, lathe, material, mesh, parent, torus, tube


def wardrobe():
    return {
        "coat": material((0.055, 0.032, 0.11), rough=0.62, sheen=0.35, bump=0.12, bump_scale=160),
        "dark": material((0.012, 0.010, 0.020), rough=0.55, sheen=0.2),
        "felt": material((0.035, 0.022, 0.075), rough=0.8, sheen=0.5, bump=0.1, bump_scale=220),
        "ribbon": material((0.50, 0.16, 0.95), rough=0.35, sheen=0.4),
        "skin": material((0.93, 0.90, 0.95), rough=0.38, subsurface=0.12, coat=0.15),
        "ink": material((0.006, 0.004, 0.010), rough=0.3, coat=0.3),
        "glove": material((0.92, 0.90, 0.96), rough=0.6, sheen=0.3),
        "stripe": striped(),
        "brass": material((0.85, 0.55, 0.22), rough=0.25, metal=1.0),
        "lips": material((0.32, 0.02, 0.10), rough=0.3, coat=0.4),
    }


def striped():
    mat = material((1, 1, 1), rough=0.7)
    mat.name = "stripes"
    tree = mat.node_tree
    coords = tree.nodes.new("ShaderNodeTexCoord")
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    wave = tree.nodes.new("ShaderNodeMath")
    wave.operation = "MULTIPLY"
    wave.inputs[1].default_value = 150
    sine = tree.nodes.new("ShaderNodeMath")
    sine.operation = "SINE"
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (0.01, 0.008, 0.016, 1)
    ramp.color_ramp.elements[1].position = 0.02
    ramp.color_ramp.elements[1].color = (0.85, 0.83, 0.9, 1)
    link = tree.links.new
    link(coords.outputs["Object"], split.inputs[0])
    link(split.outputs["Z"], wave.inputs[0])
    link(wave.outputs[0], sine.inputs[0])
    link(sine.outputs[0], ramp.inputs["Fac"])
    link(ramp.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])
    return mat


def interpolate(table, z):
    for (z0, *a), (z1, *b) in zip(table, table[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            t = t * t * (3 - 2 * t)
            return [p + (q - p) * t for p, q in zip(a, b)]
    raise ValueError(f"height {z} is outside the table")


COAT = [  # height, half width, half depth, fold depth
    (0.42, 0.315, 0.265, 0.060), (0.70, 0.275, 0.225, 0.040), (0.98, 0.205, 0.160, 0.010),
    (1.04, 0.200, 0.155, 0.006), (1.22, 0.240, 0.165, 0.004), (1.38, 0.255, 0.150, 0.0),
    (1.45, 0.200, 0.125, 0.0), (1.51, 0.095, 0.090, 0.0),
]


def coat_point(z, angle, lift=0.0):
    width, depth, fold = interpolate(COAT, z)
    ripple = 1 + fold * (math.sin(9 * angle + 0.6) + 0.6 * math.sin(14 * angle + 2.1)) + lift
    return (width * ripple * math.cos(angle), depth * ripple * math.sin(angle), z)


def coat(mats):
    """Front of the figure faces -Y; the coat opens there in a V at the chest and a slit at the hem."""
    rows, columns = 60, 120
    verts, faces = [], []
    for r in range(rows + 1):
        z = 0.42 + (1.50 - 0.42) * r / rows
        if z > 1.12:
            gap = 0.62 * ((z - 1.12) / 0.38) ** 0.8
        elif z < 0.92:
            gap = 0.30 * ((0.92 - z) / 0.5) ** 1.2
        else:
            gap = 0.0
        for c in range(columns + 1):
            angle = -math.pi / 2 + gap + (2 * math.pi - 2 * gap) * c / columns
            verts.append(coat_point(z, angle))
    for r in range(rows):
        for c in range(columns):
            i = r * (columns + 1) + c
            faces.append((i, i + 1, i + columns + 2, i + columns + 1))
    body = mesh("coat", verts, faces, mats["coat"], subdiv=1)
    solid = body.modifiers.new("thickness", "SOLIDIFY")
    solid.thickness = 0.012
    parts = [body]

    shirt = lathe([(0.185, 1.05), (0.215, 1.22), (0.215, 1.36), (0.155, 1.44), (0.075, 1.49), (0.062, 1.56)],
                  mats["stripe"], squash=0.62, subdiv=1)
    parts.append(shirt)

    belt = lathe([(0.212, 0.985), (0.219, 0.99), (0.219, 1.035), (0.212, 1.04)], mats["dark"], squash=0.78)
    parts.append(belt)
    buckle = kit.cube((0.062, 0.014, 0.058), (0, -0.176, 1.012), mats["brass"], bevel=0.006)
    parts.append(buckle)

    for side in (-1, 1):
        # lapels follow the V of the coat
        front, rear = [], []
        for i in range(15):
            t = i / 14
            z = 1.10 + 0.375 * t
            gap = 0.62 * (max(0, z - 1.12) / 0.38) ** 0.8
            width = 0.52 * math.sin(math.pi * min(1, t * 0.78 + 0.06)) + 0.05
            front.append(coat_point(z, -math.pi / 2 + side * (gap - 0.035), 0.075))
            rear.append(coat_point(z - 0.03 * (1 - t), -math.pi / 2 + side * (gap + width), 0.075))
        lapel = mesh("lapel", front + rear, [(i, i + 1, i + 16, i + 15) for i in range(14)], mats["coat"], subdiv=2)
        lapel.modifiers.new("thickness", "SOLIDIFY").thickness = 0.010
        parts.append(lapel)
        for z in (0.90, 1.09):
            x, y, _ = coat_point(z, -math.pi / 2 + side * 0.33, 0.03)
            parts.append(cylinder(0.014, 0.012, (x, y, z), mats["brass"], (math.pi / 2, 0, 0)))

    # raised collar, open at the throat
    low, high = [], []
    for i in range(41):
        angle = -math.pi / 2 + 0.55 + (2 * math.pi - 1.1) * i / 40
        back = 0.5 + 0.5 * math.sin(angle)
        low.append((0.105 * math.cos(angle), 0.098 * math.sin(angle) + 0.005, 1.455))
        high.append((0.150 * math.cos(angle), 0.140 * math.sin(angle) + 0.012, 1.545 + 0.050 * back))
    collar = mesh("collar", low + high, [(i, i + 1, i + 42, i + 41) for i in range(40)], mats["coat"], subdiv=2)
    collar.modifiers.new("thickness", "SOLIDIFY").thickness = 0.012
    parts.append(collar)
    return parts


def legs(mats):
    parts = []
    for side in (-1, 1):
        x = side * 0.092
        parts.append(tube([(x, 0, 0.62), (x * 1.05, 0, 0.32), (x * 1.08, 0.005, 0.07)], 0.075, mats["dark"], radii=[1.15, 1, 0.92]))
        shoe = ball(0.1, (x * 1.12, -0.055, 0.045), mats["ink"], scale=(0.62, 1.45, 0.52))
        parts.append(shoe)
    return parts


def hand(mats, location, rotation, curl, thumb=0.6, scale=1.0, point=False, mirror=False):
    """Glove modelled along +Z with the palm facing -Y."""
    shapes = [ball(0.040, (0, 0, 0.036), scale=(1.0, 0.52, 1.12)), cylinder(0.031, 0.05, (0, 0, -0.012))]
    for i, (x, length) in enumerate([(-0.030, 0.88), (-0.010, 1.0), (0.011, 0.95), (0.030, 0.78)]):
        bend = 0.12 if point and i == 0 else curl
        path, angle, point_at = [(x * 0.85, 0, 0.055)], 0.0, [x, 0.0, 0.075]
        path.append(tuple(point_at))
        for segment in (0.034, 0.026, 0.020):
            angle += bend
            point_at[1] -= math.sin(angle) * segment * length
            point_at[2] += math.cos(angle) * segment * length
            path.append(tuple(point_at))
        shapes.append(tube(path, 0.0118, radii=[1.05, 1.05, 1.0, 0.95, 0.85]))
        shapes.append(ball(0.0102, path[-1]))
    tip = (-0.052, -0.045 * thumb, 0.062)
    shapes.append(tube([(-0.022, -0.004, 0.012), (-0.046, -0.018 * thumb, 0.038), tip], 0.0130, radii=[1.15, 1.0, 0.85]))
    shapes.append(ball(0.0112, tip))
    kit.bpy.context.view_layer.update()
    glove = fuse(shapes, 0.0028, mats["glove"], smooth=6)
    cuff = torus(0.033, 0.008, (0, 0, -0.030), mats["glove"])
    root = parent([glove, cuff], location, rotation, scale)
    if mirror:
        root.scale.x *= -1
    return root


def sleeve(mats, shoulder, elbow, wrist):
    arm = tube([shoulder, elbow, wrist], 0.062, mats["coat"], radii=[1.12, 0.98, 0.80])
    return arm


def head(mats, tilt=(0, 0, 0), wink=False):
    parts = [ball(0.105, (0, 0, 0.115), mats["skin"], scale=(0.90, 0.98, 1.22))]
    parts.append(ball(0.016, (0, -0.103, 0.100), mats["skin"], scale=(0.85, 1.0, 1.35)))
    for side in (-1, 1):
        parts.append(ball(0.020, (side * 0.094, 0.005, 0.110), mats["skin"], scale=(0.45, 0.8, 1.35)))

    def on_face(x, z, lift=0.0015):
        nx, nz = x / (0.105 * 0.90), (z - 0.115) / (0.105 * 1.22)
        return (x, -0.105 * 0.98 * math.sqrt(1 - nx * nx - nz * nz) - lift, z)

    def patch(outline, mat, lift):
        cx = sum(p[0] for p in outline) / len(outline)
        cz = sum(p[1] for p in outline) / len(outline)
        rings = 6
        verts = [on_face(cx, cz, lift)]
        for r in range(1, rings + 1):
            verts += [on_face(cx + (x - cx) * r / rings, cz + (z - cz) * r / rings, lift) for x, z in outline]
        n = len(outline)
        faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        for r in range(rings - 1):
            faces += [(1 + r * n + i, 1 + (r + 1) * n + i, 1 + (r + 1) * n + (i + 1) % n, 1 + r * n + (i + 1) % n) for i in range(n)]
        return mesh("patch", verts, faces, mat)

    def diamond(cx, cz, w, h, steps=12, pinch=0.55):
        corners = [(0, h), (w, 0), (0, -h), (-w, 0)]
        points = []
        for (ax, az), (bx, bz) in zip(corners, corners[1:] + corners[:1]):
            for i in range(steps):
                t = i / steps
                x, z = ax + (bx - ax) * t, az + (bz - az) * t
                k = 1 - (1 - pinch) * math.sin(math.pi * t) * 0.6
                points.append((cx + x * k, cz + z * k))
        return points

    eye_z = 0.122
    for side in (-1, 1):
        parts.append(patch(diamond(side * 0.040, eye_z, 0.021, 0.046), mats["ink"], 0.0012))
        if wink and side == 1:
            parts.append(tube([on_face(side * 0.040 + dx, eye_z - 0.004 * math.cos(dx * 90), 0.004) for dx in (-0.016, 0, 0.016)], 0.0022, mats["skin"]))
        else:
            parts.append(ball(0.0145, on_face(side * 0.040, eye_z, -0.0110), mats["skin"], scale=(1.0, 1.0, 0.82)))
            x, y, z = on_face(side * 0.040, eye_z, 0.0022)
            parts.append(ball(0.0066, (x + 0.002, y, z), mats["ribbon"], scale=(1, 0.4, 1)))
            parts.append(ball(0.0036, (x + 0.002, y - 0.0022, z), mats["ink"], scale=(1, 0.4, 1)))
            x, y, z = on_face(side * 0.040, eye_z + 0.0062, -0.0092)
            parts.append(ball(0.0155, (x, y, z), mats["ink"], scale=(1.02, 1.0, 0.52)))
        brow = [on_face(side * (0.040 + dx), 0.176 + dz, 0.002) for dx, dz in ((-0.020, -0.004), (0, 0.007), (0.020, 0.001))]
        parts.append(tube(brow, 0.0030, mats["ink"], radii=[0.7, 1.2, 0.5]))
    mouth = [on_face(x, 0.058 + z, 0.002) for x, z in ((-0.020, 0.002), (-0.010, -0.001), (0, 0.000), (0.011, 0.001), (0.024, 0.008))]
    parts.append(tube(mouth, 0.0042, mats["lips"], radii=[0.4, 1, 1.15, 1, 0.3]))
    parts.append(patch(diamond(-0.052, 0.077, 0.0045, 0.009), mats["ink"], 0.0014))
    parts += fedora(mats)
    neck = cylinder(0.046, 0.12, (0, 0.010, -0.015), mats["skin"])
    parts.append(neck)
    face = parent(parts, (0, -0.012, 1.545), tilt, 1.12)
    face.name = "head"
    return face


def fedora(mats):
    segments = 96
    verts, faces = [], []
    crown = [(0.1080, 0.0), (0.1075, 0.02), (0.1050, 0.05), (0.1000, 0.085), (0.0920, 0.108), (0.0760, 0.120), (0.0500, 0.118), (0.0250, 0.110), (0.0010, 0.106)]
    for radius, height in crown:
        for i in range(segments):
            a = 2 * math.pi * i / segments
            x, y = radius * 0.94 * math.cos(a), radius * 1.12 * math.sin(a)
            front = max(0, -math.sin(a)) ** 2 * (height / 0.12) ** 2
            pinch = 1 - 0.30 * front * (1 - math.exp(-((abs(x) - 0.0) / 0.03) ** 2)) * (1 if radius > 0.03 else 0)
            crease = -0.030 * math.exp(-(x / 0.026) ** 2) if height > 0.1 else 0
            verts.append((x * pinch, y, height + crease - 0.016 * front))
    for r in range(len(crown) - 1):
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((r * segments + i, r * segments + j, (r + 1) * segments + j, (r + 1) * segments + i))
    dome = mesh("crown", verts, faces, mats["felt"], subdiv=2)

    verts, faces, rows = [], [], 9
    for r in range(rows):
        t = r / (rows - 1)
        for i in range(segments):
            a = 2 * math.pi * i / segments
            radius_x, radius_y = 0.100 + 0.082 * t, 0.119 + 0.088 * t
            droop = -0.034 * max(0, -math.sin(a)) ** 1.5 + 0.030 * abs(math.cos(a)) ** 2 + 0.012 * max(0, math.sin(a))
            verts.append((radius_x * math.cos(a), radius_y * math.sin(a), 0.004 + droop * t ** 1.4))
    for r in range(rows - 1):
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((r * segments + i, r * segments + j, (r + 1) * segments + j, (r + 1) * segments + i))
    brim = mesh("brim", verts, faces, mats["felt"], subdiv=1)
    brim.modifiers.new("thickness", "SOLIDIFY").thickness = 0.005
    band = lathe([(0.1085, 0.002), (0.1115, 0.004), (0.1105, 0.034), (0.1070, 0.036)], mats["ribbon"], squash=1.19)
    band.scale = (0.945, 0.945, 1)
    hat = parent([dome, brim, band], (0, 0.004, 0.180), (math.radians(-3), math.radians(4), 0))
    hat.name = "hat"
    return [hat]


def umbrella(mats, grip, lean=(0, 0, 0), radius=0.62):
    """Open umbrella whose handle passes through `grip`."""
    canopy = material((0.16, 0.045, 0.36), rough=0.42, sheen=0.4, coat=0.25)
    ribs, segments, rows = 8, 96, 14
    verts, faces = [], []
    for r in range(rows + 1):
        t = r / rows
        for i in range(segments):
            a = 2 * math.pi * i / segments
            between = 0.5 - 0.5 * math.cos(ribs * a)
            reach = radius * math.sin(t * 1.32) / math.sin(1.32) * (1 - 0.075 * between * t ** 2)
            drop = 0.26 * (1 - math.cos(t * 1.32)) / (1 - math.cos(1.32))
            verts.append((reach * math.cos(a), reach * math.sin(a), 0.98 - drop - 0.012 * between * t * (1 - t) * 4 + 0.018 * between * t ** 4))
    for r in range(rows):
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((r * segments + i, r * segments + j, (r + 1) * segments + j, (r + 1) * segments + i))
    dome = mesh("canopy", verts, faces, canopy)
    dome.modifiers.new("thickness", "SOLIDIFY").thickness = 0.003
    parts = [dome, cylinder(0.008, 1.12, (0, 0, 0.44), mats["brass"]), ball(0.012, (0, 0, 1.03), mats["brass"])]
    for i in range(ribs):
        a = 2 * math.pi * i / ribs
        path = []
        for t in (0.05, 0.35, 0.7, 1.0):
            reach = radius * math.sin(t * 1.32) / math.sin(1.32)
            path.append((reach * math.cos(a), reach * math.sin(a), 0.972 - 0.26 * (1 - math.cos(t * 1.32)) / (1 - math.cos(1.32))))
        parts.append(tube(path, 0.0028, mats["brass"]))
        parts.append(ball(0.007, path[-1], mats["brass"]))
    hook = [(0, 0, -0.10), (0, 0, -0.17), (0.022, 0, -0.205), (0.055, 0, -0.195), (0.062, 0, -0.165)]
    parts.append(tube(hook, 0.013, mats["ink"]))
    return parent(parts, grip, lean)


def standing(location=(0, 0, 0), turn=0.0, look=0.0, with_umbrella=True):
    """Full figure: left hand in pocket, right hand raised around the umbrella."""
    mats = wardrobe()
    parts = coat(mats) + legs(mats)
    parts.append(head(mats, (0, 0, look)))
    parts.append(sleeve(mats, (0.215, 0.0, 1.385), (0.325, 0.02, 1.13), (0.235, -0.075, 0.93)))
    parts.append(ball(0.075, (0.205, 0.0, 1.385), mats["coat"]))
    parts.append(ball(0.075, (-0.205, 0.0, 1.385), mats["coat"]))
    if with_umbrella:
        parts.append(sleeve(mats, (-0.215, 0.0, 1.385), (-0.330, -0.06, 1.14), (-0.255, -0.235, 1.215)))
        parts.append(hand(mats, (-0.248, -0.262, 1.235), (math.radians(28), 0, math.radians(20)), curl=1.25, thumb=1.0, scale=1.12))
        parts.append(umbrella(mats, (-0.240, -0.300, 1.36), (math.radians(-9), math.radians(5), 0)))
    else:
        parts.append(sleeve(mats, (-0.215, 0.0, 1.385), (-0.325, 0.02, 1.13), (-0.235, -0.075, 0.93)))
    return parent(parts, location, (0, 0, turn))
