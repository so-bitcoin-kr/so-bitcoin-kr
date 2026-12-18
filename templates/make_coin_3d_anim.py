import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/home/claude/w3/fri18/coin3d/coin.png'
RES = int(sys.argv[sys.argv.index('--') + 2]) if '--' in sys.argv else 1200
SPP = int(sys.argv[sys.argv.index('--') + 3]) if '--' in sys.argv else 96

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(11)

# ---------- materials ----------
def gold(name, rough, col=(1.0, 0.60, 0.20), noise=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough
    if noise > 0:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; n.inputs['Detail'].default_value = 4
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = noise; bp.inputs['Distance'].default_value = 0.002
        nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M_POL = gold('polished', 0.12, (1.0, 0.70, 0.26))
M_RIM = gold('rim', 0.18, (1.0, 0.68, 0.24))
M_FIELD = gold('field', 0.30, (0.95, 0.60, 0.18), noise=0.25)
M_SYM = gold('sym', 0.22, (1.0, 0.74, 0.30))
M_TRACE = gold('trace', 0.16, (1.0, 0.72, 0.28))

def link(obj):
    sc.collection.objects.link(obj); return obj

# ---------- lathe body (field recessed, raised rim) ----------
front = [(0.0, 0.050), (0.78, 0.050), (0.786, 0.058), (0.848, 0.058), (0.856, 0.080), (0.972, 0.083),
        (0.992, 0.076), (1.0, 0.062)]
prof = front + [(r, -z) for r, z in reversed(front)]
bm = bmesh.new(); STEPS = 320
rings = []
for i in range(STEPS):
    a = 2 * math.pi * i / STEPS; ca, sa = math.cos(a), math.sin(a)
    rings.append([bm.verts.new((r * ca, r * sa, z)) for r, z in prof])
for i in range(STEPS):
    A, B = rings[i], rings[(i + 1) % STEPS]
    for j in range(len(prof) - 1):
        if prof[j][0] == 0 and prof[j + 1][0] == 0: continue
        try: bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
        except ValueError: pass
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
me = bpy.data.meshes.new('body'); bm.to_mesh(me); bm.free()
body = link(bpy.data.objects.new('body', me))
for m in (M_FIELD, M_RIM): body.data.materials.append(m)
for p in body.data.polygons:
    c = p.center; r = math.hypot(c.x, c.y)
    p.material_index = 0 if (r < 0.783 and abs(c.z) > 0.03) else 1
    p.use_smooth = True
es = body.modifiers.new('es', 'EDGE_SPLIT'); es.split_angle = math.radians(25)

# ---------- reeded edge ----------
bm = bmesh.new(); N = 260
for i in range(N):
    a = 2 * math.pi * (i + 0.5) / N
    mat = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((1.003, 0, 0)) @ Matrix.Diagonal((0.010, 0.0068, 0.112, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
me = bpy.data.meshes.new('reed'); bm.to_mesh(me); bm.free()
reed = link(bpy.data.objects.new('reed', me)); reed.data.materials.append(M_RIM)

# ---------- fonts ----------
def load_font(paths):
    for p in paths:
        try: return bpy.data.fonts.load(p)
        except Exception as e: print('font fail', p, e)
    return None
F_SYM = load_font(['/usr/share/fonts/opentype/inter/Inter-Black.otf'])
F_RIM = load_font(['/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'])

def build_face(ry):
    global sym
    random.seed(11)
    made_before=set(sc.objects)
    # ---------- beads ----------
    bm = bmesh.new(); NB = 120
    for i in range(NB):
        a = 2 * math.pi * i / NB
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.0085,
                                  matrix=Matrix.Translation((0.817 * math.cos(a), 0.817 * math.sin(a), 0.060)))
    me = bpy.data.meshes.new('beads'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    beads = link(bpy.data.objects.new('beads', me)); beads.data.materials.append(M_POL)

    # ---------- central symbol ----------
    cu = bpy.data.curves.new('sym', 'FONT'); cu.body = '\u20bf'; cu.font = F_SYM
    cu.size = 1.32; cu.extrude = 0.020; cu.bevel_depth = 0.013; cu.bevel_resolution = 4
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    sym = link(bpy.data.objects.new('sym', cu)); sym.location = (0.0, 0.0, 0.050 + 0.033)
    sym.rotation_euler = (0, 0, math.radians(-14)); sym.data.materials.append(M_SYM)

    # ---------- circuit traces (own pattern) ----------
    def trace(points, depth=0.0062):
        c = bpy.data.curves.new('tr', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = depth; c.bevel_resolution = 2
        s = c.splines.new('POLY'); s.points.add(len(points) - 1)
        for k, (x, y) in enumerate(points): s.points[k].co = (x, y, 0.050 + 0.004, 1)
        o = link(bpy.data.objects.new('tr', c)); o.data.materials.append(M_TRACE); return o
    bm = bmesh.new()
    NT = 30
    for k in range(NT):
        th = 2 * math.pi * (k + random.uniform(-0.18, 0.18)) / NT
        r0, r1, r2 = 0.30, random.uniform(0.47, 0.60), random.uniform(0.66, 0.745)
        side = random.choice((-1, 1)); dth = side * random.uniform(0.10, 0.20)
        pts = [(r0 * math.cos(th), r0 * math.sin(th)), (r1 * math.cos(th), r1 * math.sin(th))]
        th2 = th + dth
        rb = r1 + abs(dth) * r1 * 0.9
        pts.append((rb * math.cos(th2), rb * math.sin(th2)))
        pts.append((r2 * math.cos(th2), r2 * math.sin(th2)))
        trace(pts)
        ex, ey = pts[-1]
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.019, radius2=0.019, depth=0.010,
                              matrix=Matrix.Translation((ex, ey, 0.050 + 0.005)))
    me = bpy.data.meshes.new('pads'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    pads = link(bpy.data.objects.new('pads', me)); pads.data.materials.append(M_POL)
    # via holes (dark dots) on pads
    mh = bpy.data.materials.new('hole'); mh.use_nodes = True
    mh.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.05, 0.025, 0.0, 1)
    mh.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6

    # ---------- rim lettering ----------
    circ = bpy.data.curves.new('path', 'CURVE'); circ.dimensions = '2D'
    s = circ.splines.new('POLY'); NP = 360; s.points.add(NP)
    RT = 0.895
    for i in range(NP + 1):
        a = math.pi / 2 - 2 * math.pi * i / NP   # clockwise from top
        s.points[i].co = (RT * math.cos(a), RT * math.sin(a), 0, 1)
    path = link(bpy.data.objects.new('path', circ)); path.location = (0, 0, 0.083)
    tx = bpy.data.curves.new('rimtext', 'FONT')
    unit = '  SO BITCOIN  \u2605  \uadf8\ub798\uc11c\ube44\ud2b8  \u2605  2026  \u2605'
    tx.body = unit * 3; tx.font = F_RIM; tx.size = 0.074; tx.extrude = 0.006
    tx.align_x = 'LEFT'
    rt = link(bpy.data.objects.new('rimtext', tx)); rt.location = (0, 0, 0.083); rt.data.materials.append(M_POL)
    bpy.context.view_layer.update()
    L = rt.dimensions.x
    circum = 2 * math.pi * RT
    if L > 0:
        f = (circum * 0.97) / L
        if f > 1.45:
            tx.body = unit * 2; bpy.context.view_layer.update(); L = rt.dimensions.x; f = (circum * 0.97) / L
        tx.size *= f * 0.9
    tx.follow_curve = path
    print('rim text length', L, 'circ', circum, 'size', tx.size)

    face_root=bpy.data.objects.new('face', None); sc.collection.objects.link(face_root)
    for o in set(sc.objects)-made_before:
        if o is not face_root and o.parent is None: o.parent=face_root
    face_root.rotation_euler=(0, ry, 0)
    return face_root
F0=build_face(0.0)
F1=build_face(math.pi)

# ---------- group & pose ----------
root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
for o in list(sc.objects):
    if o is not root and o.parent is None and o.type in ('MESH', 'CURVE', 'FONT', 'EMPTY'):
        o.parent = root
tilt = bpy.data.objects.new('tilt', None); sc.collection.objects.link(tilt)
tilt.rotation_euler = (math.radians(-10), 0, math.radians(3)); root.parent = tilt
SPIN = '--spin' in sys.argv
if SPIN:
    sc.frame_start, sc.frame_end = 0, 82
    T_STOP = 69  # frames until it settles facing front (2.3s)
    for f in range(0, 83):
        u = min(1.0, f / T_STOP); e = 1 - (1 - u) ** 3
        root.rotation_euler = (0, math.radians(10) - 2 * 2 * math.pi * e, 0)
        root.keyframe_insert('rotation_euler', frame=f)
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.45
else:
    root.rotation_euler = (0, math.radians(10), 0)

# ---------- camera ----------
cd = bpy.data.cameras.new('cam'); cd.lens = 62
cd.dof.use_dof = True; cd.dof.aperture_fstop = 3.2
cam = link(bpy.data.objects.new('cam', cd)); cam.location = (0.35, -0.55, 4.3)
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cd.dof.focus_object = tgt
sc.camera = cam

# ---------- lights ----------
def area(name, loc, size, energy, col=(1, 0.93, 0.82), shape='RECTANGLE', sy=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.color = col; ld.shape = shape
    ld.size = size; ld.size_y = sy if sy else size
    o = link(bpy.data.objects.new(name, ld)); o.location = loc
    t = o.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    return o
area('key', (-2.6, 2.4, 3.4), 2.4, 260)
area('strip', (3.0, 0.6, 2.0), 0.5, 360, (1, 0.9, 0.75), sy=3.8)
area('top', (0.0, -2.2, 5.0), 4.5, 90, (1, 0.97, 0.9))
area('low', (-1.5, -3.2, 0.6), 1.5, 70, (1, 0.8, 0.55))
w = bpy.data.worlds.new('w'); w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Generated'], sep.inputs[0])
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.15; mr.inputs['From Max'].default_value = 0.95
nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
ramp = nt.nodes.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements
el[0].position = 0.0; el[0].color = (0.004, 0.003, 0.002, 1)
el[1].position = 1.0; el[1].color = (0.42, 0.32, 0.20, 1)
mid = el.new(0.6); mid.color = (0.035, 0.025, 0.014, 1)
nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
# softbox hot spot up-left
dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = (-0.45, 0.45, 0.77)
nt.links.new(tc.outputs['Generated'], dot.inputs[0])
mr2 = nt.nodes.new('ShaderNodeMapRange'); mr2.inputs['From Min'].default_value = 0.86; mr2.inputs['From Max'].default_value = 0.97
mr2.inputs['To Max'].default_value = 4.0
nt.links.new(dot.outputs['Value'], mr2.inputs['Value'])
add = nt.nodes.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'; add.inputs['Factor'].default_value = 1.0
nt.links.new(ramp.outputs['Color'], add.inputs[6])
comb = nt.nodes.new('ShaderNodeCombineColor')
nt.links.new(mr2.outputs['Result'], comb.inputs[0]); nt.links.new(mr2.outputs['Result'], comb.inputs[1]); nt.links.new(mr2.outputs['Result'], comb.inputs[2])
nt.links.new(comb.outputs[0], add.inputs[7])
nt.links.new(add.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
sc.world = w

# ---------- render ----------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP
sc.cycles.use_denoising = True
sc.render.resolution_x = RES; sc.render.resolution_y = RES; sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
try:
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -0.35
except Exception as e:
    print('cm', e)
sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 6
LIGHT = [x for x in sys.argv if x.startswith('--light=')]
if LIGHT:
    mode = LIGHT[0].split('=')[1]
    tint = {'red': (1.0, 0.18, 0.12), 'green': (0.2, 1.0, 0.35)}.get(mode)
    if tint:
        for o in sc.objects:
            if o.type == 'LIGHT' and o.name in ('strip', 'low'):
                o.data.color = tint; o.data.energy *= 2.2
        rim = bpy.data.lights.new('tintrim', 'AREA'); rim.energy = 520; rim.color = tint; rim.size = 3.0
        ro = link(bpy.data.objects.new('tintrim', rim)); ro.location = (2.2, 2.6, 1.2)
        t = ro.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
if SPIN:
    sc.render.filepath = OUT.rstrip('/') + '/'
    for f in range(sc.frame_start, sc.frame_end + 1):
        if '--frames' in sys.argv and str(f) not in sys.argv[sys.argv.index('--frames') + 1].split(','): continue
        sc.frame_set(f); sc.render.filepath = OUT.rstrip('/') + f'/{f:04d}.png'
        bpy.ops.render.render(write_still=True)
    print('saved frames', OUT)
else:
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    print('saved', OUT)
