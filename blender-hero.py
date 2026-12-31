"""Secret Island Castaway - low-poly Blender hero diorama (procedural, no assets).
Run: blender -b --python blender-hero.py
Renders blender-hero.jpg (1200x750, Cycles CPU, 16 samples) + saves blender-hero.blend
Palette matches the game: sand #f2ddab, grass #7fbc62, lagoon #4fc3c9, palms #46b364.
"""
import bpy, math, os, random
from mathutils import Vector

random.seed(7)
OUT = os.path.dirname(os.path.abspath(__file__))

# ---- clean scene ----
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for coll in (bpy.data.meshes, bpy.data.cameras, bpy.data.lights):
    pass

def srgb(hexcol):
    h = hexcol.lstrip('#')
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4 for v in c) + (1.0,)

MATS = {}
def mat(name, hexcol, rough=0.95, emit=None, emit_strength=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = srgb(hexcol)
    bsdf.inputs['Roughness'].default_value = rough
    if emit:
        bsdf.inputs['Emission Color'].default_value = srgb(emit)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    MATS[name] = m
    return m

SAND   = mat('sand',   '#f2ddab')
SAND_D = mat('sand_d', '#e6c98c')
GRASS  = mat('grass',  '#7fbc62')
GRASS_D= mat('grass_d','#5da34c')
LAGOON = mat('lagoon', '#4fc3c9', rough=0.35)
REEF   = mat('reef',   '#a8e6dd', rough=0.6)
OCEAN  = mat('ocean',  '#1f7a8c', rough=0.4)
PALM   = mat('palm',   '#46b364')
PALM_D = mat('palm_d', '#2f8f4e')
TRUNK  = mat('trunk',  '#8a6844')
WOOD   = mat('wood',   '#a67c52')
WOOD_D = mat('wood_d', '#7d5a3a')
THATCH = mat('thatch', '#c9a959')
THATCH_D = mat('thatch_d', '#a8893f')
ROCK   = mat('rock',   '#9aa3a8')
ROCK_D = mat('rock_d', '#767f85')
RIDGE  = mat('ridge',  '#4a8a6d')
RIDGE_D= mat('ridge_d','#356854')
RIDGE_F= mat('ridge_f','#7fb59a')
WHITE  = mat('white',  '#fff4e0')
CORAL  = mat('coral',  '#ff8c69')
FLAME  = mat('flame',  '#ff7b24', emit='#ff6a00', emit_strength=3.0)
FLAME_Y= mat('flame_y','#ffd23f', emit='#ffc400', emit_strength=4.0)
SUN_M  = mat('sun',    '#ffb347', emit='#ff9e2c', emit_strength=2.2)

def finish(obj, material):
    if material:
        obj.data.materials.append(material)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj

def cube(name, loc, scale, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    return finish(o, material)

def cyl(name, loc, radius, depth, material, verts=24, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    return finish(o, material)

def cone(name, loc, r1, r2, depth, material, verts=10, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth,
                                    location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    return finish(o, material)

def ico(name, loc, radius, material, scale=(1, 1, 1), subdiv=1, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius,
                                          location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    return finish(o, material)

def beam(name, p1, p2, radius, material, verts=8):
    """Cylinder between two points (trunks, logs, posts)."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=d.length,
                                        location=(p1 + p2) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return finish(o, material)

# ---- water / island discs ----
cyl('ocean',  (0, 6, -0.55), 34, 0.5, OCEAN, verts=48)
cyl('lagoon', (0, 0, -0.28), 12.2, 0.5, LAGOON, verts=48)
cyl('reef',   (0, 0, -0.12), 10.4, 0.45, REEF, verts=48)
# reef speckle rocks poking through lagoon ring
for i in range(26):
    a = random.uniform(0, math.tau); r = random.uniform(9.6, 11.6)
    ico(f'reefrock{i}', (r*math.cos(a), r*math.sin(a), 0.02),
        random.uniform(0.18, 0.42), REEF if i % 3 else CORAL,
        scale=(1, 1, 0.45), rot=(0, 0, random.uniform(0, 3)))
cyl('sand',  (0, 0, 0.0), 8.6, 0.7, SAND, verts=40)
cyl('sand_rim', (0, 0, 0.18), 7.9, 0.45, SAND_D, verts=40)
cyl('grass', (-0.4, 0.9, 0.42), 6.7, 0.5, GRASS, verts=36)
cyl('grass_top', (-0.6, 1.2, 0.62), 5.5, 0.4, GRASS_D, verts=32)
GROUND = 0.82  # top of grass dome approx

# scattered beach rocks + grass tufts
for i in range(14):
    a = random.uniform(0, math.tau); r = random.uniform(6.8, 8.1)
    ico(f'rock{i}', (r*math.cos(a), r*math.sin(a), 0.45),
        random.uniform(0.22, 0.55), ROCK if i % 2 else ROCK_D,
        scale=(1, 0.8, 0.6), rot=(0, 0, random.uniform(0, 3)))
for i in range(46):
    a = random.uniform(0, math.tau); r = random.uniform(1.5, 5.6)
    x, y = -0.5 + r*math.cos(a), 1.3 + r*math.sin(a)*0.9
    cone(f'tuft{i}', (x, y, GROUND + 0.12), 0.16, 0.0, 0.34,
         PALM if i % 3 else GRASS, verts=6)

# ---- palms ----
def palm(x, y, h=3.4, lean=0.5, lean_dir=0.0, s=1.0):
    base = Vector((x, y, GROUND - 0.15))
    pts = [base]
    for i in range(1, 5):
        t = i / 4
        pts.append(base + Vector((math.cos(lean_dir)*lean*t*t,
                                  math.sin(lean_dir)*lean*t*t, h*t)))
    for i in range(4):
        beam('trunk', pts[i], pts[i+1], (0.17 - 0.025*i)*s, TRUNK, verts=7)
    crown = pts[-1]
    for i in range(8):
        a = i / 8 * math.tau + random.uniform(-0.15, 0.15)
        droop = random.uniform(0.15, 0.55)
        d = Vector((math.cos(a), math.sin(a), 0.38 - droop)).normalized()
        length = random.uniform(1.7, 2.2) * s
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.38*s, radius2=0.02,
                                        depth=length, location=crown + d*length/2)
        o = bpy.context.active_object; o.name = 'frond'
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        o.scale = (1, 0.28, 1)  # flatten frond
        finish(o, PALM if i % 2 else PALM_D)
    for i in range(3):
        a = i / 3 * math.tau
        ico('coconut', crown + Vector((0.22*math.cos(a), 0.22*math.sin(a), -0.22)),
            0.16*s, WOOD_D)

palm(-4.6, 2.6, 3.8, 0.9, 2.6)
palm(-5.4, -0.6, 3.2, 0.8, 3.4)
palm(4.9, 2.9, 4.0, 1.0, 0.5)
palm(5.6, -0.4, 3.1, 0.9, -0.4)
palm(3.4, 4.6, 3.5, 0.7, 1.2)
palm(-2.9, 4.9, 3.6, 0.7, 2.0)
palm(6.3, -2.9, 2.7, 0.9, -0.9, s=0.85)
palm(-6.2, -3.0, 2.8, 0.9, 3.8, s=0.85)
palm(0.6, 5.6, 3.9, 0.6, 1.6)

# ---- shelter (center-left) ----
SX, SY = -2.1, 0.9
cube('floor', (SX, SY, GROUND + 0.28), (1.7, 1.35, 0.10), WOOD)
for dx, dy in ((-1.5, -1.15), (1.5, -1.15), (-1.5, 1.15), (1.5, 1.15)):
    beam('post', (SX+dx, SY+dy, GROUND-0.1), (SX+dx, SY+dy, GROUND+1.9), 0.11, WOOD_D)
cube('back_wall', (SX, SY+1.22, GROUND+1.05), (1.62, 0.07, 0.85), THATCH)
cube('side_wall_l', (SX-1.58, SY+0.4, GROUND+1.05), (0.07, 0.85, 0.85), THATCH_D)
cube('side_wall_r', (SX+1.58, SY+0.4, GROUND+1.05), (0.07, 0.85, 0.85), THATCH_D)
# pitched palm-thatch roof: two slabs + layered strips + ridge beam
for sign, m in ((-1, THATCH), (1, THATCH_D)):
    cube('roof', (SX, SY + sign*0.85, GROUND+2.35), (2.05, 1.20, 0.16), m,
         rot=(sign*math.radians(38), 0, 0))
beam('ridge', (SX-2.1, SY, GROUND+2.95), (SX+2.1, SY, GROUND+2.95), 0.10, WOOD_D)
# bedroll + crate + barrel props
cube('bedroll', (SX-0.7, SY+0.55, GROUND+0.48), (0.85, 0.42, 0.12), CORAL)
cube('crate', (SX+2.15, SY-0.9, GROUND+0.32), (0.36, 0.36, 0.36), WOOD, rot=(0, 0, 0.4))
cyl('barrel', (SX+2.35, SY+0.15, GROUND+0.42), 0.34, 0.85, WOOD_D, verts=12)

# surfboard leaning on shelter post
sb = ico('surfboard', (SX+1.95, SY-1.35, GROUND+0.95), 1.0, CORAL,
         scale=(0.36, 0.08, 1.08), subdiv=2, rot=(math.radians(-14), 0, math.radians(10)))

# ---- campfire (front-right) ----
FX, FY = 2.5, -2.3
cyl('ash', (FX, FY, 0.48), 0.85, 0.14, ROCK_D, verts=20)
for i in range(10):
    a = i / 10 * math.tau
    ico('firestone', (FX+0.85*math.cos(a), FY+0.85*math.sin(a), 0.55),
        0.20, ROCK, scale=(1, 0.85, 0.7), rot=(0, 0, a))
for i in range(5):
    a = i / 5 * math.tau + 0.3
    beam('log', (FX+0.55*math.cos(a), FY+0.55*math.sin(a), 0.52),
         (FX-0.15*math.cos(a), FY-0.15*math.sin(a), 0.95), 0.09, WOOD_D)
cone('flame_outer', (FX, FY, 1.30), 0.52, 0.02, 1.45, FLAME, verts=8)
cone('flame_inner', (FX+0.08, FY-0.05, 1.15), 0.30, 0.02, 1.0, FLAME_Y, verts=8)
# log bench
beam('bench', (FX-1.15, FY-1.25, 0.62), (FX+1.15, FY-1.25, 0.62), 0.20, TRUNK, verts=9)

# ---- Ko'olau ridge backdrop ----
ridge_specs = [(-24, 26, 7, RIDGE_F), (-16, 24, 10, RIDGE), (-8, 27, 12, RIDGE_D),
               (0, 25, 10.5, RIDGE), (8, 27, 13, RIDGE_D), (16, 24, 9.5, RIDGE),
               (24, 26, 7.5, RIDGE_F), (-12, 20, 6.5, RIDGE), (12, 20, 6, RIDGE),
               (-20, 20, 5, RIDGE_F), (20, 20, 5.5, RIDGE_F)]
for x, y, h, m in ridge_specs:
    cone('ridge', (x, y+5, h*0.36 - 0.6), h*0.85, 0.4, h*0.72, m, verts=7,
         scale=(1, 0.55, 1), rot=(0, 0, random.uniform(0, 1)))

# (sun disc/clouds omitted: cropped badly at this framing; warm world+sun light carry the sunset)

# ---- world, lights, camera ----
world = bpy.data.worlds['World']
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = srgb('#ffd9a8')   # warm sunset sky
bg.inputs[1].default_value = 0.85

bpy.ops.object.light_add(type='SUN', location=(-12, 8, 14))
sun = bpy.context.active_object
sun.data.energy = 3.2
sun.data.angle = math.radians(4)
sun.data.color = (1.0, 0.72, 0.45)
sun.rotation_euler = (math.radians(52), math.radians(-18), math.radians(-38))

bpy.ops.object.light_add(type='POINT', location=(FX, FY, 1.5))
fire = bpy.context.active_object
fire.data.energy = 90
fire.data.color = (1.0, 0.5, 0.15)
fire.data.shadow_soft_size = 0.4

bpy.ops.object.camera_add(location=(15.5, -19.5, 11.5))
cam = bpy.context.active_object
target = Vector((0, 1.8, 1.3))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 33
bpy.context.scene.camera = cam

# ---- render settings ----
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 16
scene.cycles.use_denoising = False  # apt build lacks OpenImageDenoiser
scene.cycles.device = 'CPU'
scene.cycles.sample_clamp_indirect = 3.0
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.render.resolution_x = 1200
scene.render.resolution_y = 750
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 92
scene.render.filepath = os.path.join(OUT, 'blender-hero.jpg')
scene.view_settings.view_transform = 'Standard'  # keep flat game colors saturated

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'blender-hero.blend'))
bpy.ops.render.render(write_still=True)
print('HERO_DONE', scene.render.filepath)
