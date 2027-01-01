"""Builds and renders the ball scene.
blender -b --factory-startup -P make_ball.py -- --out DIR [--frames 1,20 | 1-120] [--samples 48] [--save]"""
import bpy, sys, os, math, time, argparse
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ball_motion as M
a = argparse.ArgumentParser(); a.add_argument("--out", required=True); a.add_argument("--frames", default="1-120")
a.add_argument("--samples", type=int, default=48); a.add_argument("--threshold", type=float, default=.03); a.add_argument("--save", action="store_true")
a = a.parse_args(sys.argv[sys.argv.index("--")+1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; D = bpy.data

def mat(name, rough, color=(1,1,1,1)):
    m = D.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough; b.inputs["Base Color"].default_value = color
    return m, m.node_tree, b
def node(t, kind, **inp):
    n = t.nodes.new(kind)
    for k, v in inp.items(): n.inputs[k.replace("_", " ")].default_value = v
    return n
def box(name, loc, size, m, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object
    o.name = name; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    if bevel: q = o.modifiers.new("b", "BEVEL"); q.width = bevel; q.segments = 3
    return o

# --- wooden floor: real planks, each with its own tone and grain
wood, t, b = mat("Wood", 0.42); L = t.links.new
info = t.nodes.new("ShaderNodeObjectInfo"); co = t.nodes.new("ShaderNodeTexCoord")
off = node(t, "ShaderNodeVectorMath"); off.operation = "SCALE"; off.inputs[0].default_value = (37, 19, 11)
L(info.outputs["Random"], off.inputs["Scale"])
add = t.nodes.new("ShaderNodeVectorMath"); L(co.outputs["Object"], add.inputs[0]); L(off.outputs[0], add.inputs[1])
mp = node(t, "ShaderNodeMapping", Scale=(0.9, 11, 1)); L(add.outputs[0], mp.inputs["Vector"])
grain = node(t, "ShaderNodeTexNoise", Scale=2.2, Detail=7.0, Roughness=0.6, Distortion=0.6); L(mp.outputs[0], grain.inputs["Vector"])
ramp = t.nodes.new("ShaderNodeValToRGB"); L(grain.outputs[0], ramp.inputs[0])
ramp.color_ramp.elements[0].position = .3; ramp.color_ramp.elements[0].color = (.20, .085, .032, 1)
ramp.color_ramp.elements[1].position = .7; ramp.color_ramp.elements[1].color = (.50, .27, .115, 1)
hsv = node(t, "ShaderNodeHueSaturation"); L(ramp.outputs[0], hsv.inputs["Color"])
rng = node(t, "ShaderNodeMapRange", To_Min=.68, To_Max=1.3); L(info.outputs["Random"], rng.inputs["Value"])
L(rng.outputs[0], hsv.inputs["Value"]); L(hsv.outputs[0], b.inputs["Base Color"])
bump = node(t, "ShaderNodeBump", Strength=.12, Distance=.01); L(grain.outputs[0], bump.inputs["Height"]); L(bump.outputs[0], b.inputs["Normal"])
import random; random.seed(4)
W = .24
for r in range(28):
    y = -4.6 + r*W; x = -5.5 - random.random()*2
    while x < 5.5:
        ln = random.uniform(1.7, 2.7)
        box("Plank", (x+ln/2, y, -.02), (ln-.008, W-.010, .04), wood, .005); x += ln
gap, _, _ = mat("Gap", .9, (.03, .014, .007, 1)); box("Under", (0, -1, -.06), (16, 9, .04), gap)
# --- wall and skirting board
wall, _, _ = mat("Wall", .9, (.42, .68, .70, 1)); box("Wall", (0, 2.1, 2.5), (16, .1, 5.2), wall)
white, _, _ = mat("White", .5, (.80, .77, .70, 1)); box("Skirting", (0, 2.02, .12), (16, .05, .24), white, .012)

# --- red rubber ball with a moulded groove so that you can see it turn
rub, t, b = mat("Rubber", .36, (.72, .018, .014, 1)); L = t.links.new
co = t.nodes.new("ShaderNodeTexCoord"); sep = t.nodes.new("ShaderNodeSeparateXYZ"); L(co.outputs["Object"], sep.inputs[0])
ab = t.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L(sep.outputs["X"], ab.inputs[0])
rg = node(t, "ShaderNodeMapRange", From_Min=.004, From_Max=.014); rg.interpolation_type = "SMOOTHSTEP"; L(ab.outputs[0], rg.inputs["Value"])
bp = node(t, "ShaderNodeBump", Strength=.8, Distance=.012); L(rg.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=M.R); ball = bpy.context.object; ball.name = "Ball"
bpy.ops.object.shade_smooth(); ball.data.materials.append(rub)
rig = D.objects.new("BallRig", None); S.collection.objects.link(rig); ball.parent = rig
ball.rotation_mode = "XYZ"
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
for i in range(-4, M.FRAMES*4 + 8):            # four keys per frame keeps impacts crisp
    f = 1 + i/4; x, z, sz = M.state(max(0, i/4/M.FPS)); w = 1/math.sqrt(sz)
    rig.location = (x, 0, z); rig.scale = (w, w, sz); ball.rotation_euler = (0, .5 + (x-M.X0)/M.R, .45)
    rig.keyframe_insert("location", frame=f); rig.keyframe_insert("scale", frame=f); ball.keyframe_insert("rotation_euler", frame=f)

# --- soft light: big warm window light, cool fill, gentle room light
def area(name, loc, target, size, power, col):
    l = D.lights.new(name, "AREA"); l.shape = "DISK"; l.size = size; l.energy = power; l.color = col
    o = D.objects.new(name, l); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area("Key", (-2.8, -2.6, 4.6), (0, .1, 0), 1.7, 270, (1, .90, .76))
area("Fill", (4, -4, 2.6), (0, 0, .7), 3.5, 60, (.78, .88, 1))
w = D.worlds.new("World"); S.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.85, .92, 1, 1); bg.inputs[1].default_value = .28
# --- camera
c = D.cameras.new("Cam"); c.lens = 37; cam = D.objects.new("Cam", c); S.collection.objects.link(cam); S.camera = cam
cam.location = (.15, -5.3, 1.55); cam.rotation_euler = (Vector((.05, 0, 1.08))-cam.location).to_track_quat("-Z", "Y").to_euler()

# --- render settings
bpy.ops.preferences.addon_enable(module="cycles")
r = S.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
r.fps = M.FPS; S.frame_start, S.frame_end = 1, M.FRAMES
S.cycles.device = "CPU"; S.cycles.samples = a.samples; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = a.threshold
S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False
r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .4
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .4
r.image_settings.file_format = "PNG"
if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "ball_scene.blend"))
fr = []
for part in a.frames.split(","):
    p = [int(v) for v in part.split("-")]; fr += range(p[0], p[-1]+1)
for f in fr:
    t0 = time.time(); S.frame_set(f); r.filepath = os.path.join(os.path.abspath(a.out), f"{f:04d}.png")
    bpy.ops.render.render(write_still=True); print(f"TIME {f} {time.time()-t0:.2f}", flush=True)
