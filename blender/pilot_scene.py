"""Pilot 3D/2.5D bedtime scene, built 100% from code.

Painted Gemini backdrop + a code-modelled Tinku (turtle) + Chamku (firefly) + drifting fireflies
+ twinkling moon sparkles on the water + a slow camera push (real parallax).

Run:  blender -b -P pilot_scene.py -- --bg backdrop.jpg --out frames/ [--res 1920x1080] [--frames 720]
      [--samples 48] [--engine CYCLES|EEVEE] [--start 1] [--end 720]
or with the bpy module:  python pilot_scene.py -- ...
Frames already rendered are skipped, so a Colab disconnect just resumes.
"""
import bpy, math, os, sys, random
from mathutils import Vector, noise

# ---------------- args ----------------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default
BG = arg("--bg", "backdrop.jpg")
OUT = arg("--out", "frames")
RES = [int(x) for x in arg("--res", "1920x1080").split("x")]
FRAMES = int(arg("--frames", "726"))
SAMPLES = int(arg("--samples", "96"))
ENGINE = arg("--engine", "CYCLES").upper()
START = int(arg("--start", "1"))
END = int(arg("--end", str(FRAMES)))
GLARE = arg("--glare", "1") == "1"
DEVICE = arg("--device", "OPTIX,CUDA").upper().split(",")
LAYER = arg("--layer", "all")   # all | chars (characters only, transparent, cropped box)
DENOISE = arg("--denoise", "0") == "1"   # denoisers crash/stall on Colab T4; 96 samples instead
import time
FPS = 24
random.seed(7)

# ---------------- clean scene ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
T_BUILD = __import__("time").time()
sc.render.resolution_x, sc.render.resolution_y = RES
sc.render.resolution_percentage = 100
try:
    sc.view_settings.view_transform = "Standard"   # keep the painting's colours
except Exception:
    pass
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.03, 0.08, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.3


def mat_emit_image(path):
    m = bpy.data.materials.new("Backdrop"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    return m, tex.image


def mat_basic(name, color, rough=0.7, emit=None, emit_strength=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    for k in ("Specular IOR Level", "Specular"):
        if k in p.inputs:
            p.inputs[k].default_value = 0.15; break
    if emit is not None:
        key = "Emission Color" if "Emission Color" in p.inputs else "Emission"
        p.inputs[key].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    return m


def mat_flicker(name, color, peak):
    """Shared emissive material; brightness comes from each object's colour (red channel),
    so we animate obj.color instead of the material -> no shader rebuild every frame (fast on GPU)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = peak
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*color, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); add = nt.nodes.new("ShaderNodeAddShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(oi.outputs["Color"], sep.inputs[0]); nt.links.new(sep.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], em.inputs[1])
    nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0])   # dark = invisible, bright = glow
    return m


def mat_shell():
    """Green-brown shell with darker hexagon-ish plates (Voronoi edges)."""
    m = bpy.data.materials.new("Shell"); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 4.2
    try:
        vor.feature = "DISTANCE_TO_EDGE"
    except Exception:
        pass
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.16, 0.10, 0.04, 1)   # plate lines
    ramp.color_ramp.elements[1].position = 0.08
    ramp.color_ramp.elements[1].color = (0.30, 0.42, 0.13, 1)   # plate green
    mid = ramp.color_ramp.elements.new(0.25); mid.color = (0.45, 0.36, 0.14, 1)  # brownish centre
    nt.links.new(vor.outputs["Distance"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    return m


def sphere(name, loc, scale, mat, parent=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


# ---------------- camera ----------------
cam_data = bpy.data.cameras.new("Cam"); cam_data.lens = 50
cam = bpy.data.objects.new("Cam", cam_data); bpy.context.collection.objects.link(cam)
sc.camera = cam
cam.rotation_euler = (math.radians(90), 0, 0)
# slow push-in + slight drift = parallax between backdrop and characters
cam.location = (0.0, -20.0, 0.0); cam.keyframe_insert("location", frame=1)
cam.location = (-0.35, -18.6, -0.08); cam.keyframe_insert("location", frame=FRAMES)
for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
    for k in fc.keyframe_points:
        k.interpolation = "SINE"

# ---------------- backdrop (painted Gemini image) ----------------
bm, img = mat_emit_image(BG)
aspect = img.size[0] / img.size[1]
BW = 16.4; BH = BW / aspect
bpy.ops.mesh.primitive_plane_add(location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
bd = bpy.context.object; bd.name = "Backdrop"; bd.scale = (BW / 2, BH / 2, 1)
bd.data.materials.append(bm)


def on_backdrop(u, v, depth_y):
    """World point at depth y that lines up (from the start camera) with image coords u,v (0..1, v down)."""
    p = Vector(((u - 0.5) * BW, 0.0, (0.5 - v) * BH))
    c = Vector((0, -20, 0))
    t = (depth_y - c.y) / (p.y - c.y)
    return c + (p - c) * t

# ---------------- lights ----------------
sun_d = bpy.data.lights.new("Moon", "SUN"); sun_d.energy = 2.2; sun_d.color = (0.70, 0.78, 1.0)
sun = bpy.data.objects.new("Moon", sun_d); bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(55), math.radians(-20), math.radians(25))
fill_d = bpy.data.lights.new("Fill", "AREA"); fill_d.energy = 60; fill_d.size = 6; fill_d.color = (0.6, 0.7, 1.0)
fill = bpy.data.objects.new("Fill", fill_d); bpy.context.collection.objects.link(fill)
fill.location = (2, -17, 3); fill.rotation_euler = (math.radians(70), 0, math.radians(20))

# ---------------- Tinku the turtle (procedural model) ----------------
SKIN = mat_basic("Skin", (0.42, 0.62, 0.20), 0.6)
BELLY = mat_basic("Belly", (0.80, 0.72, 0.38), 0.7)
WHITE = mat_basic("EyeWhite", (0.95, 0.95, 0.92), 0.3)
BLACK = mat_basic("Pupil", (0.02, 0.02, 0.03), 0.2)
SHINE = mat_basic("Shine", (1, 1, 1), 0.1, emit=(1, 1, 1), emit_strength=3)
CHEEK = mat_basic("Cheek", (0.95, 0.45, 0.45), 0.8)
SHELL = mat_shell()

TPOS = on_backdrop(0.27, 0.775, -11.5)          # sits on the grassy bank, bottom-left
tinku = empty("Tinku", TPOS)
tinku.rotation_euler = (0, 0, math.radians(-128))  # 3/4 view: face toward camera-right
tinku.scale = (0.27, 0.27, 0.27)
shell = sphere("Shell", (0, 0, 0.75), (1.55, 1.85, 1.05), SHELL, tinku)
rim = sphere("ShellRim", (0, 0, 0.42), (1.70, 2.0, 0.28), mat_basic("Rim", (0.33, 0.24, 0.10), 0.6), tinku)
belly = sphere("Belly", (0, 0, 0.30), (1.45, 1.75, 0.35), BELLY, tinku)
for i, (x, y) in enumerate([(-1.1, 1.0), (1.1, 1.0), (-1.1, -1.0), (1.1, -1.0)]):
    sphere(f"Leg{i}", (x, y, 0.18), (0.42, 0.45, 0.30), SKIN, tinku)
sphere("Tail", (0, -1.95, 0.30), (0.18, 0.35, 0.14), SKIN, tinku)
neck = empty("Neck", (0, 1.65, 0.55), tinku)                # head pivots here
sphere("NeckMesh", (0, 0.35, 0.10), (0.42, 0.55, 0.40), SKIN, neck)
head = sphere("Head", (0, 0.95, 0.45), (0.78, 0.82, 0.70), SKIN, neck)
eyes = empty("Eyes", (0, 1.45, 0.78), neck)                  # blink = squash this empty
for s in (-1, 1):
    sphere(f"Eye{s}", (0.36 * s, 0.0, 0.0), (0.26, 0.20, 0.28), WHITE, eyes)
    sphere(f"Pupil{s}", (0.38 * s, 0.17, -0.02), (0.14, 0.08, 0.17), BLACK, eyes)
    sphere(f"Shine{s}", (0.42 * s, 0.24, 0.06), (0.05, 0.03, 0.05), SHINE, eyes, seg=12)
    sphere(f"Cheek{s}", (0.55 * s, 1.55, 0.22), (0.13, 0.05, 0.08), CHEEK, neck, seg=12)
# smile: a thin dark torus segment
bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.025, location=(0, 1.70, 0.30),
                                 rotation=(math.radians(90), 0, 0))
smile = bpy.context.object; smile.parent = neck; smile.data.materials.append(BLACK)
smile.scale = (1, 0.6, 1)
# soft contact shadow on the grass
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1, fill_type="NGON", location=(TPOS.x, TPOS.y, TPOS.z - 0.01))
shadow = bpy.context.object; shadow.scale = (0.85, 0.75, 1)
shadow.data.materials.append(mat_basic("Shadow", (0, 0, 0), 1, alpha=0.45))
shadow.rotation_euler = (0, 0, 0); shadow.scale = (0.5, 0.42, 1)

# ---------------- Chamku (the firefly friend) ----------------
GLOW = mat_basic("Glow", (1.0, 0.85, 0.3), 0.5, emit=(1.0, 0.70, 0.18), emit_strength=5)
BUG = mat_basic("Bug", (0.25, 0.18, 0.10), 0.6)
WING = mat_basic("Wing", (0.85, 0.92, 1.0), 0.2, emit=(0.8, 0.9, 1.0), emit_strength=0.6, alpha=0.55)
chamku = empty("Chamku", (0, 0, 0))
chamku.scale = (0.11, 0.11, 0.11)
sphere("CBody", (0, 0, 0), (0.45, 0.70, 0.45), BUG, chamku)
sphere("CHead", (0, 0.75, 0.15), (0.38, 0.38, 0.38), BUG, chamku)
sphere("CTail", (0, -0.75, -0.05), (0.55, 0.65, 0.55), GLOW, chamku)
for s in (-1, 1):
    sphere(f"CEye{s}", (0.16 * s, 1.05, 0.25), (0.10, 0.06, 0.10), WHITE, chamku, seg=12)
    w = empty(f"WingPivot{s}", (0.25 * s, 0.1, 0.35), chamku)
    wm = sphere(f"Wing{s}", (0.55 * s, -0.1, 0.0), (0.65, 0.35, 0.04), WING, w, seg=16)
    for f in range(1, FRAMES + 1, 2):                       # fast flutter
        w.rotation_euler = (0, math.radians(35 * s * math.sin(f * 1.9)), 0)
        w.keyframe_insert("rotation_euler", frame=f)
cl_d = bpy.data.lights.new("ChamkuLight", "POINT"); cl_d.energy = 10; cl_d.color = (1.0, 0.75, 0.3)
cl_d.shadow_soft_size = 0.2
clight = bpy.data.objects.new("ChamkuLight", cl_d); bpy.context.collection.objects.link(clight)
clight.parent = chamku; clight.location = (0, -0.8, 0)

# Chamku's path: comes in from the lake, loops gently, then hovers near Tinku's face
def chamku_pos(f):
    t = f / FPS
    near = TPOS + Vector((0.80, -0.65, 0.50))
    far = on_backdrop(0.55, 0.62, -9.0)
    k = min(1.0, max(0.0, (t - 1.0) / 9.0)); k = k * k * (3 - 2 * k)     # ease from far -> near
    base = far.lerp(near, k)
    wob = Vector((0.35 * math.sin(t * 0.9), 0.25 * math.sin(t * 0.6 + 1), 0.22 * math.sin(t * 1.3)))
    return base + wob * (1.0 - 0.4 * k)

prev = chamku_pos(1)
for f in range(1, FRAMES + 1, 3):
    p = chamku_pos(f); chamku.location = p; chamku.keyframe_insert("location", frame=f)
    d = p - prev; prev = p
    if d.length > 1e-4:
        chamku.rotation_euler = (0, 0, math.atan2(-d.x, d.y)); chamku.keyframe_insert("rotation_euler", frame=f)
    cl_d.energy = 8 + 5 * (0.5 + 0.5 * math.sin(f * 0.21)); cl_d.keyframe_insert("energy", frame=f)

# ---------------- Tinku's animation: breathing, looking at Chamku, blinking ----------------
for f in range(1, FRAMES + 1, 3):
    t = f / FPS
    shell.scale = (1.55, 1.85, 1.05 + 0.025 * math.sin(t * 1.6)); shell.keyframe_insert("scale", frame=f)
    # head turns toward Chamku (in Tinku's local frame), with soft limits
    target = tinku.matrix_world.inverted() @ chamku_pos(f) if False else None
    cp = chamku_pos(f) - (TPOS + Vector((0, 0, 0.3)))
    yaw_world = math.atan2(-cp.x, cp.y)
    yaw = yaw_world - tinku.rotation_euler.z
    yaw = max(-0.75, min(0.75, yaw))
    pitch = max(-0.15, min(0.45, math.atan2(cp.z, math.hypot(cp.x, cp.y))))
    neck.rotation_euler = (pitch + 0.04 * math.sin(t * 0.8), 0, yaw); neck.keyframe_insert("rotation_euler", frame=f)

blinks = [2.5, 6.0, 9.2, 12.8, 16.5, 19.0, 23.4, 27.0]
for b in blinks:
    f0 = int(b * FPS)
    for df, sz in [(0, 1.0), (2, 0.1), (4, 0.1), (6, 1.0)]:
        eyes.scale = (1, 1, sz); eyes.keyframe_insert("scale", frame=f0 + df)

# ---------------- drifting fireflies over the lake ----------------
FLY = mat_flicker("Fly", (1.0, 0.70, 0.15), 10.5)
for i in range(24):
    u, v = random.uniform(0.18, 0.86), random.uniform(0.45, 0.78)
    depth = random.uniform(-7.5, -0.6)
    base = on_backdrop(u, v, depth)
    r = 0.018
    o = sphere(f"Fly{i}", base, (r, r, r), FLY, seg=8)
    ph = random.uniform(0, 100); sp = random.uniform(0.6, 1.4)
    for f in range(1, FRAMES + 1, 4):
        t = f / FPS
        o.location = base + Vector((0.5 * noise.noise(Vector((t * 0.15, ph, 0))),
                                    0.3 * noise.noise(Vector((ph, t * 0.15, 1))),
                                    0.35 * noise.noise(Vector((2, ph, t * 0.15)))))
        o.keyframe_insert("location", frame=f)
        b = (1.5 + 9 * max(0.0, math.sin(t * sp + ph)) ** 3) / 10.5
        o.color = (b, b, b, 1); o.keyframe_insert("color", frame=f)

# ---------------- moon sparkles on the water ----------------
GLM = mat_flicker("Glint", (0.9, 0.95, 1.0), 2.2)
for i in range(36):
    u = random.gauss(0.515, 0.03); v = random.uniform(0.60, 0.74)
    p = on_backdrop(u, v, -0.05)
    o = sphere(f"Glint{i}", p, (0.03, 0.004, 0.006), GLM, seg=8)
    ph = random.uniform(0, 50); sp = random.uniform(1.2, 2.6)
    for f in range(1, FRAMES + 1, 3):
        b = max(0.0, math.sin(f / FPS * sp + ph)) ** 6
        o.color = (b, b, b, 1); o.keyframe_insert("color", frame=f)

# ---------------- render settings ----------------
if ENGINE == "EEVEE":
    for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = name; break
        except Exception:
            continue
else:
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = DENOISE
    sc.render.use_persistent_data = True   # keep BVH/kernels between frames
    sc.cycles.sample_clamp_indirect = 1.0; sc.cycles.max_bounces = 4
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in [d for d in DEVICE if d != "CPU"]:
            try:
                prefs.compute_device_type = kind; prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == kind]
                if gpus:
                    for d in prefs.devices:
                        d.use = d.type == kind
                    sc.cycles.device = "GPU"; print("GPU:", kind, [d.name for d in gpus])
                    if kind == "OPTIX":
                        try:
                            sc.cycles.denoiser = "OPTIX"   # OIDN here was ~40 s/frame on Colab; OptiX is GPU-fast
                        except Exception as e:
                            print("denoiser", e)
                    break
            except Exception:
                continue
    except Exception as e:
        print("GPU setup skipped:", e)
for m in bpy.data.materials:            # alpha for wings/shadow
    try:
        m.blend_method = "BLEND"
    except Exception:
        pass

# bloom-like glow via compositor Glare (Blender 4.x and 5.x APIs)
try:
    if not GLARE:
        raise RuntimeError("glare off")
    if hasattr(sc, "compositing_node_group"):
        tree = bpy.data.node_groups.new("Comp", "CompositorNodeTree"); sc.compositing_node_group = tree
        rl = tree.nodes.new("CompositorNodeRLayers")
        out = tree.nodes.new("NodeGroupOutput"); tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    else:
        sc.use_nodes = True; tree = sc.node_tree; tree.nodes.clear()
        rl = tree.nodes.new("CompositorNodeRLayers"); out = tree.nodes.new("CompositorNodeComposite")
    gl = tree.nodes.new("CompositorNodeGlare")
    for attr, val in (("glare_type", "FOG_GLOW"), ("quality", "HIGH"), ("threshold", 0.9), ("size", 8)):
        try:
            setattr(gl, attr, val)
        except Exception:
            pass
    for name, val in (("Type", "Fog Glow"), ("Threshold", 1.0), ("Strength", 0.6), ("Size", 0.5)):
        if name in gl.inputs:
            try:
                gl.inputs[name].default_value = val
            except Exception:
                pass
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
    tree.links.new(gl.outputs["Image"], out.inputs[0])
except Exception as e:
    print("glare skipped:", e)

sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93
if LAYER == "chars":
    for o in bpy.data.objects:
        if o.name.startswith(("Backdrop", "Fly", "Glint")):
            o.hide_render = True
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.use_border = True; sc.render.use_crop_to_border = False
    sc.render.border_min_x, sc.render.border_max_x = 0.05, 0.62   # box around Tinku + Chamku path
    sc.render.border_min_y, sc.render.border_max_y = 0.0, 0.55
os.makedirs(OUT, exist_ok=True)
print(f"scene built in {__import__('time').time() - T_BUILD:.1f}s", flush=True)
for f in range(START, END + 1):
    path = os.path.join(OUT, f"f{f:05d}." + ("png" if LAYER == "chars" else "jpg"))
    if os.path.exists(path) and os.path.getsize(path) > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"frame {f}/{END} {time.time() - t0:.1f}s", flush=True)
print("DONE")
