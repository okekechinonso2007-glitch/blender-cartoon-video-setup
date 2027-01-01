"""Builds the basement in 3D and renders it. Run with Blender:
  blender -b --factory-startup -P basement.py -- OUT.exr [width height samples]
For a camera move, put ## in the name and add how far back the camera stands (metres) for each picture:
  ... -- plate_##.exr 1080 1920 10 1.25 1.0 0.5 0
Saves colour, light, distance and object-number layers; scene.py turns them into the inked cartoon look.
"""
import bpy, math, os, random, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(args[0]); W, H, SPP = [int(a) for a in (args[1:4] + ['1080', '1920', '24'][len(args[1:4]):])]
R = random.Random(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
count = [0]
mats = {}


def lin(h):
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (1,)


def mat(col, image=None, emit=0):
    key = (col, image, emit)
    if key in mats: return mats[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n.get('Principled BSDF'); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    b.inputs['Base Color'].default_value = lin(col)
    if image:
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(image); l.new(t.outputs['Color'], b.inputs['Base Color'])
    if emit:
        b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
    mats[key] = m; return m


def add(ob, m, bevel=0):
    count[0] += 1; ob.pass_index = count[0]; ob.data.materials.clear(); ob.data.materials.append(m)
    if bevel:
        b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    return ob


def box(x, y, z, sx, sy, sz, col, rot=(0, 0, 0), bevel=0):
    """Box with its middle at x, y, z."""
    v = [(i * sx / 2, j * sy / 2, k * sz / 2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    me = bpy.data.meshes.new('b')
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = bpy.data.objects.new('b', me); o.location = (x, y, z); o.rotation_euler = rot; sc.collection.objects.link(o)
    return add(o, mat(col), bevel)


def tube(x, y, z, r, d, col, rot=(0, 0, 0), r2=None, emit=0, sides=24):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r, radius2=r if r2 is None else r2, depth=d, location=(x, y, z), rotation=rot)
    return add(bpy.context.object, mat(col, emit=emit))


def ball(x, y, z, r, col, emit=0, image=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=32, ring_count=20)
    o = add(bpy.context.object, mat(col, image, emit)); bpy.ops.object.shade_smooth(); return o


def picture(image, x, z, w, h, tilt=0, y=2.55, rot=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z), rotation=rot or (math.pi / 2, tilt, 0)); o = bpy.context.object
    o.scale = (w, h, 1); return add(o, mat('#ffffff', os.path.join(HERE, 'textures', image + '.png')))


def bricks(wall, u0, u1, z0, z1, at):
    """Real separate bricks, so each one gets its own ink line."""
    bw, bh = .36, .145; row = 0; z = z0
    while z < z1:
        u = u0 - (bw / 2 if row % 2 else 0)
        while u < u1:
            a, b = max(u, u0), min(u + bw, u1)
            if b - a > .05 and R.random() > .012:
                col = R.choice(['#6b3f30', '#623a2d', '#734635', '#5a352b', '#684234'])
                d = R.uniform(0, .018); cx = (a + b) / 2
                if wall == 'back': box(cx, at - d, z + bh / 2, b - a - .016, .06, bh - .016, col)
                else: box(at - d * (1 if at > 0 else -1), cx, z + bh / 2, .06, b - a - .016, bh - .016, col)
            u += bw
        z += bh; row += 1


TOP = 3.15
# ---- walls, floor, ceiling ----
box(0, 2.68, 1.5, 5, .1, 4, '#2a1a15'); bricks('back', -1.9, 1.9, 0, TOP, 2.62)
for s in (-1, 1):
    box(s * 1.98, 0, 1.5, .1, 6, 4, '#2a1a15'); bricks('side', -1.2, 2.6, 0, TOP, s * 1.92)
for i in range(16): box(-1.9 + i * .25, 0, -.03, .24, 6, .05, R.choice(['#4b3122', '#442c1f', '#523626']))
for i in range(12): box(-1.9 + i * .345, 0, TOP + .05, .335, 6, .05, R.choice(['#3a2519', '#33211a']))
for y in (-.4, .7, 1.8): box(0, y, TOP - .09, 4, .17, .2, '#4a2e1d', bevel=.01)

# ---- map, flags, notes ----
box(0, 2.56, 2.0, 1.42, .03, .86, '#3c2416', bevel=.008); picture('map', 0, 2.0, 1.34, .78, y=2.535)
for name, x, z, t in (('SOUTH_AFRICA', -.76, 2.68, .05), ('USA', -.26, 2.72, -.03), ('NIGERIA', .25, 2.71, .04), ('CHINA', .76, 2.68, -.05),
                      ('JAPAN', -.74, 1.28, -.06), ('GHANA', .74, 1.27, .05)):
    picture(name, x, z, .45, .28, t, y=2.54)
for x, z, t in ((-.84, 1.74, .12), (.86, 2.26, -.1), (.84, 1.72, .15), (-.86, 2.28, -.06)):
    box(x, 2.54, z, .15, .006, .2, '#c0ae84', (0, t, 0)); tube(x, 2.52, z + .08, .012, .02, '#b0352a', (math.pi / 2, 0, 0))

# ---- bookshelves on both sides ----
BOOKS = ['#6e2f2a', '#2f4a4a', '#73602f', '#3c3a55', '#5a3a24', '#3d5236', '#7a4b2c', '#4a2633']
for s in (-1, 1):
    x = s * 1.24
    for y in (.5, 1.5, 2.5): box(x, y, 1.25, .42, .05, 2.5, '#46291a', bevel=.006)
    for k in range(6):
        z = .1 + k * .48; box(x, 1.5, z, .42, 2.0, .045, '#54331f', bevel=.006)
        if k == 5: continue
        y = .55
        while y < 2.4:
            t = R.uniform(.035, .085); h = R.uniform(.25, .4)
            if R.random() < .1:
                y += R.uniform(.08, .2); continue
            if 1.46 < y + t and y < 1.54: y = 1.54
            lean = R.uniform(.1, .22) if R.random() < .12 else 0
            box(x - s * R.uniform(0, .03), y + t / 2, z + .022 + h / 2, .27, t - .006, h, R.choice(BOOKS), (lean, 0, 0), .004)
            y += t + (.07 if lean else 0)
ball(-1.16, 1.55, 2.75, .18, '#3d6068'); tube(-1.16, 1.55, 2.55, .09, .06, '#8a6232')
box(1.22, 1.75, 2.58, .32, .44, .11, '#5a3a24', (0, 0, .2), .01)
ball(1.15, 1.68, 2.76, .13, '#c9b98c'); box(1.13, 1.6, 2.67, .13, .12, .09, '#c9b98c', bevel=.02)                     # a skull on a book
for dx in (-.05, .055): ball(1.13 + dx, 1.56, 2.76, .034, '#140d0b')

# ---- pipes ----
tube(.98, 2.45, 1.6, .035, 3.3, '#4d4a42'); tube(0, 2.42, 3.0, .04, 3.4, '#4d4a42', (0, math.pi / 2, 0))

# ---- desk and the things on it ----
DY, DZ = -.55, .88
for i in range(5): box(0, DY - .5 + i * .25, DZ, 2.5, .244, .06, R.choice(['#6a4127', '#744a2d', '#63402a']), bevel=.005)
box(0, DY - .57, DZ - .17, 2.4, .05, .27, '#4d2e1c', bevel=.006); box(0, DY - .5, .38, 2.3, .05, .66, '#341f15')   # front of the desk
for x in (-.62, .62): box(x, DY - .605, DZ - .17, .74, .03, .2, '#63402a', bevel=.008); ball(x, DY - .635, DZ - .17, .025, '#a8793a')
LX, LY = -.60, -.22
box(LX, LY, DZ + .05, .28, .2, .05, '#6e2f2a', (0, 0, .2), .006); box(LX, LY, DZ + .095, .24, .18, .04, '#2f4a4a', (0, 0, -.1), .006)
tube(LX, LY, DZ + .13, .09, .03, '#7b5a2c'); tube(LX, LY, DZ + .38, .014, .5, '#8a6232')                   # lamp
tube(LX, LY - .02, DZ + .70, .15, .17, '#2f5a48', (.12, .1, 0), .065); ball(LX, LY - .03, DZ + .62, .055, '#ffd890', 9)
CX = .61
for i, k in enumerate(('#73602f', '#3c3a55', '#6e2f2a')): box(CX, -.2, DZ + .055 + i * .05, .25 - i * .015, .19, .046, k, (0, 0, .25 - i * .22), .006)
tube(CX, -.2, DZ + .185, .065, .014, '#8a6232'); tube(CX, -.2, DZ + .28, .032, .19, '#d6c79d')              # candle
tube(CX, -.2, DZ + .41, .017, .07, '#ffca70', r2=.002, emit=14)
for i in range(3): box(-.42 + i * .1, -.72 - i * .05, DZ + .034 + i * .003, .2, .27, .003, '#c8b78c', (0, 0, .5 - i * .5))

# ---- lights: the lamp does the work, the blue only lifts the shadows ----
def light(kind, loc, power, col, size=.1, target=None):
    d = bpy.data.lights.new('l', kind); d.energy = power; d.color = lin(col)[:3]
    if kind == 'AREA': d.size = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new('l', d); o.location = loc; sc.collection.objects.link(o)
    if target: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


light('POINT', (-.52, .12, 1.50), 40, '#ffb765', .05)
light('POINT', (.58, -.12, 1.36), 7, '#ff9440', .03)
light('AREA', (0, -2.6, 2.6), 7, '#5f7fa8', 2.5, (0, 1, 1.2))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.01, .012, .02, 1)

cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -2.75, 1.72); cam.sensor_fit = 'VERTICAL'; cam.angle = math.radians(54)
co.rotation_euler = (Vector((0, 2.5, 1.55)) - co.location).to_track_quat('-Z', 'Y').to_euler()

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.cycles.pixel_filter_type = 'BOX'
vl = sc.view_layers[0]
for p in ('z', 'diffuse_color', 'diffuse_direct', 'diffuse_indirect', 'emit', 'object_index', 'normal'): setattr(vl, 'use_pass_' + p, True)
try: sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth = '32'
backs = [float(a) for a in args[4:]] or [0.0]
sc.render.use_persistent_data = True; home = co.location.y
for i, b in enumerate(backs):
    co.location.y = home - b; sc.render.filepath = OUT.replace('##', '%02d' % i); bpy.ops.render.render(write_still=True)
