"""Modelling, material, light and camera helpers shared by every scene."""
import math
import random

import bpy
from mathutils import Euler, Vector

VIOLET = (0.42, 0.12, 0.95)
LILAC = (0.62, 0.36, 1.0)
AMBER = (1.0, 0.50, 0.16)
RED = (1.0, 0.05, 0.10)
CYAN = (0.12, 0.55, 1.0)


def reset(width, height, samples, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 7
    scene.cycles.sample_clamp_indirect = 4
    scene.cycles.volume_bounces = 0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = exposure
    world = bpy.data.worlds.new("world")
    scene.world = world
    world.use_nodes = True
    return scene


def world_color(color, strength):
    background = bpy.context.scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (*color, 1)
    background.inputs["Strength"].default_value = strength


def fog(density, color=(0.75, 0.65, 1.0), size=(60, 60, 14), center=(0, 0, 6), anisotropy=0.45):
    box = cube(size, center)
    mat = bpy.data.materials.new("fog")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    scatter = tree.nodes.new("ShaderNodeVolumeScatter")
    scatter.inputs["Color"].default_value = (*color, 1)
    scatter.inputs["Density"].default_value = density
    scatter.inputs["Anisotropy"].default_value = anisotropy
    tree.links.new(scatter.outputs[0], out.inputs["Volume"])
    box.data.materials.append(mat)
    return box


def material(color, rough=0.5, metal=0.0, emit=0.0, emit_color=None, coat=0.0, sheen=0.0,
             glass=0.0, ior=1.45, subsurface=0.0, bump=0.0, bump_scale=40.0):
    mat = bpy.data.materials.new("material")
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    values = {
        "Base Color": (*color, 1), "Roughness": rough, "Metallic": metal, "IOR": ior,
        "Coat Weight": coat, "Sheen Weight": sheen, "Transmission Weight": glass,
        "Subsurface Weight": subsurface, "Emission Strength": emit,
        "Emission Color": (*(emit_color or color), 1),
    }
    for name, value in values.items():
        shader.inputs[name].default_value = value
    if bump:
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6
        node = tree.nodes.new("ShaderNodeBump")
        node.inputs["Strength"].default_value = bump
        node.inputs["Distance"].default_value = 0.02
        coords = tree.nodes.new("ShaderNodeTexCoord")
        tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        tree.links.new(noise.outputs["Fac"], node.inputs["Height"])
        tree.links.new(node.outputs["Normal"], shader.inputs["Normal"])
    return mat


def paint(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def mesh(name, verts, faces, mat=None, smooth=True, subdiv=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    if smooth:
        data.shade_smooth()
    if subdiv:
        mod = obj.modifiers.new("subdivide", "SUBSURF")
        mod.levels = mod.render_levels = subdiv
    if mat:
        paint(obj, mat)
    return obj


def cube(size, location=(0, 0, 0), mat=None, bevel=0.0, rotation=(0, 0, 0)):
    x, y, z = (v / 2 for v in size)
    verts = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    obj = mesh("cube", verts, faces, mat, smooth=False)
    obj.location = location
    obj.rotation_euler = rotation
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 4
    return obj


def lathe(profile, mat=None, location=(0, 0, 0), segments=64, squash=1.0, rotation=(0, 0, 0), subdiv=0):
    """Spin a list of (radius, height) points around Z."""
    verts, faces = [], []
    for radius, height in profile:
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            verts.append((radius * math.cos(angle), radius * math.sin(angle) * squash, height))
    for row in range(len(profile) - 1):
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((row * segments + i, row * segments + j, (row + 1) * segments + j, (row + 1) * segments + i))
    obj = mesh("lathe", verts, faces, mat, subdiv=subdiv)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def cylinder(radius, depth, location=(0, 0, 0), mat=None, rotation=(0, 0, 0), bevel=0.0, segments=64):
    h = depth / 2
    b = bevel or min(radius, depth) * 0.02
    profile = [(0, -h), (radius - b, -h), (radius, -h + b), (radius, h - b), (radius - b, h), (0, h)]
    obj = lathe(profile, mat, location, segments, rotation=rotation)
    mod = obj.modifiers.new("edges", "EDGE_SPLIT")
    mod.split_angle = math.radians(50)
    return obj


def ball(radius, location=(0, 0, 0), mat=None, scale=(1, 1, 1), rotation=(0, 0, 0)):
    steps = 32
    profile = [(max(1e-5, radius * math.sin(math.pi * i / steps)), -radius * math.cos(math.pi * i / steps)) for i in range(steps + 1)]
    obj = lathe(profile, mat, location, 48, rotation=rotation)
    obj.scale = scale
    return obj


def torus(major, minor, location=(0, 0, 0), mat=None, rotation=(0, 0, 0)):
    points = [(major + minor * math.cos(a), minor * math.sin(a)) for a in [2 * math.pi * i / 20 for i in range(21)]]
    return lathe(points, mat, location, 72, rotation=rotation)


def tube(points, radius, mat=None, radii=None, cyclic=False, straight=False):
    curve = bpy.data.curves.new("tube", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 6
    curve.resolution_u = 16
    curve.use_fill_caps = True
    if straight:
        spline = curve.splines.new("POLY")
        spline.points.add(len(points) - 1)
        for i, point in enumerate(points):
            spline.points[i].co = (*point, 1)
            spline.points[i].radius = radii[i] if radii else 1
    else:
        spline = curve.splines.new("BEZIER")
        spline.bezier_points.add(len(points) - 1)
        for i, point in enumerate(points):
            node = spline.bezier_points[i]
            node.co = point
            node.handle_left_type = node.handle_right_type = "AUTO"
            node.radius = radii[i] if radii else 1
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new("tube", curve)
    bpy.context.collection.objects.link(obj)
    if mat:
        curve.materials.append(mat)
    return obj


def text(body, size, font, mat, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0), extrude=0.01, bevel=0.0,
         outline=False, align="CENTER"):
    curve = bpy.data.curves.new("text", "FONT")
    curve.body = body
    curve.size = size
    curve.font = bpy.data.fonts.load(font, check_existing=True)
    curve.align_x = align
    curve.align_y = "CENTER"
    curve.extrude = extrude
    curve.bevel_depth = bevel
    if outline:
        curve.fill_mode = "NONE"
        curve.extrude = 0
    obj = bpy.data.objects.new("text", curve)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    curve.materials.append(mat)
    return obj


def emblem(path, size, mat, depth=0.03):
    """Extrude a 24 x 24 SVG icon, centred, standing in the XZ plane."""
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.svgLib.path import parse_path

    pen = RecordingPen()
    parse_path(path, pen)
    outlines = []
    for command, points in pen.value:
        if command == "moveTo":
            outlines.append([points[0]])
        elif command == "lineTo":
            outlines[-1].append(points[0])
        elif command == "curveTo":
            (ax, ay), (bx, by), (cx, cy), (dx, dy) = outlines[-1][-1], *points
            for i in range(1, 11):
                t, u = i / 10, 1 - i / 10
                outlines[-1].append((u**3 * ax + 3 * u * u * t * bx + 3 * u * t * t * cx + t**3 * dx,
                                     u**3 * ay + 3 * u * u * t * by + 3 * u * t * t * cy + t**3 * dy))
    curve = bpy.data.curves.new("emblem", "CURVE")
    curve.dimensions = "2D"
    curve.fill_mode = "BOTH"
    curve.extrude = depth / 2
    curve.bevel_depth = 0.004
    for outline in outlines:
        spline = curve.splines.new("POLY")
        spline.points.add(len(outline) - 1)
        spline.use_cyclic_u = True
        for node, (x, y) in zip(spline.points, outline):
            node.co = ((x - 12) / 24 * size, (12 - y) / 24 * size, 0, 1)
    obj = bpy.data.objects.new("emblem", curve)
    bpy.context.collection.objects.link(obj)
    obj.rotation_euler = (math.pi / 2, 0, 0)
    curve.materials.append(mat)
    return obj


def fuse(objects, voxel, mat, smooth=8):
    """Melt overlapping shapes into a single soft surface."""
    bpy.ops.object.select_all(action="DESELECT")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    verts, faces = [], []
    for obj in objects:
        evaluated = obj.evaluated_get(depsgraph)
        data = evaluated.to_mesh()
        offset = len(verts)
        verts += [obj.matrix_world @ v.co for v in data.vertices]
        faces += [[offset + i for i in p.vertices] for p in data.polygons]
        evaluated.to_mesh_clear()
    for obj in objects:
        bpy.data.objects.remove(obj)
    result = mesh("fused", verts, faces, mat)
    remesh = result.modifiers.new("remesh", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = voxel
    remesh.use_smooth_shade = True
    soften = result.modifiers.new("soften", "SMOOTH")
    soften.iterations = smooth
    return result


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - Vector(obj.location)).to_track_quat("-Z", "Y").to_euler()


def light(kind, location, target, power, color, size=1.0, angle=45, blend=0.4):
    data = bpy.data.lights.new("light", kind)
    data.energy = power
    data.color = color
    if kind == "AREA":
        data.size = size
    else:
        data.shadow_soft_size = size
    if kind == "SPOT":
        data.spot_size = math.radians(angle)
        data.spot_blend = blend
    obj = bpy.data.objects.new("light", data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj


def camera(location, target, lens=50, focus=None, fstop=2.8, shift=(0, 0)):
    data = bpy.data.cameras.new("camera")
    data.lens = lens
    data.shift_x, data.shift_y = shift
    obj = bpy.data.objects.new("camera", data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    aim(obj, target)
    if focus:
        data.dof.use_dof = True
        data.dof.focus_distance = (Vector(focus) - Vector(location)).length
        data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = obj
    return obj


def parent(objects, location=(0, 0, 0), rotation=(0, 0, 0), scale=1.0):
    root = bpy.data.objects.new("root", None)
    bpy.context.collection.objects.link(root)
    for obj in objects:
        if obj.parent is None:
            obj.parent = root
    root.location = location
    root.rotation_euler = rotation
    root.scale = (scale,) * 3
    return root


def wet_ground(size=80, puddles=0.5):
    """Dark asphalt with mirror-like puddles."""
    obj = mesh("ground", [(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [(0, 1, 2, 3)], smooth=False)
    mat = material((0.012, 0.010, 0.018), rough=0.3)
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    coords = tree.nodes.new("ShaderNodeTexCoord")
    wide = tree.nodes.new("ShaderNodeTexNoise")
    wide.inputs["Scale"].default_value = 0.55
    wide.inputs["Detail"].default_value = 5
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = puddles - 0.05
    ramp.color_ramp.elements[0].color = (0.03, 0.03, 0.03, 1)
    ramp.color_ramp.elements[1].position = puddles + 0.12
    ramp.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1)
    grit = tree.nodes.new("ShaderNodeTexNoise")
    grit.inputs["Scale"].default_value = 28
    grit.inputs["Detail"].default_value = 8
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.012
    link = tree.links.new
    link(coords.outputs["Object"], wide.inputs["Vector"])
    link(coords.outputs["Object"], grit.inputs["Vector"])
    link(wide.outputs["Fac"], ramp.inputs["Fac"])
    link(ramp.outputs["Color"], shader.inputs["Roughness"])
    link(ramp.outputs["Color"], bump.inputs["Strength"])
    link(grit.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], shader.inputs["Normal"])
    return paint(obj, mat)


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def rng(seed):
    return random.Random(seed)
