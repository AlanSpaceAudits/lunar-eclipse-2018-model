"""blender -b --factory-startup -P blender_build.py -- [size]
Builds both models in 3D from scene.json, looks through every camera, saves the pictures and the landmark pixels Blender sees.
Model B: 1 unit = 1000 km, origin moved from the Sun to the Moon. Model A: sky dome of arbitrary radius, angles only."""
import bpy, json, math, sys, os
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(H + '/scene.json')); N = int(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else 900
RM, RE, KM = 1.7374, 6.371, 1/1000; FOV = .62
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x = sc.render.resolution_y = N
sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (.004, .005, .009); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.004, .005, .009, 1)

def mat(name, col=None, img=None, tint=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    o = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); t.links.new(e.outputs[0], o.inputs[0])
    if img:
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(img); x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = tint
        t.links.new(i.outputs[0], x.inputs[0]); t.links.new(x.outputs[0], e.inputs[0])
    else: e.inputs[0].default_value = (*col, 1)
    return m
def ball(name, r, m, nu=256, nv=128):
    """Latitude and longitude globe: longitude 0 on +X, north on +Z, plate carree map."""
    v, f, uv = [], [], []
    for j in range(nv + 1):
        la = math.pi*(j/nv - .5)
        for i in range(nu + 1):
            lo = 2*math.pi*(i/nu - .5); v.append((r*math.cos(la)*math.cos(lo), r*math.cos(la)*math.sin(lo), r*math.sin(la))); uv.append((i/nu, j/nv))
    for j in range(nv):
        for i in range(nu): a = j*(nu + 1) + i; f.append((a, a + 1, a + nu + 2, a + nu + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); l = me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth = True
        for k in p.loop_indices: l.data[k].uv = uv[me.loops[k].vertex_index]
    me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def rod(name, a, b, r, m, parent=None):
    a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, location=(a + b)/2); o = bpy.context.object
    o.name = name; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); o.data.materials.append(m); o.parent = parent; return o
sph = lambda la, lo: Vector((math.cos(la)*math.cos(lo), math.cos(la)*math.sin(lo), math.sin(la)))
def layer(name, m, parent):
    obs = []
    for k, (la, lo) in S['landmarks'].items():
        p = sph(math.radians(la), math.radians(lo)); bpy.ops.mesh.primitive_torus_add(major_radius=.25 if 'Cris' in k else .13, minor_radius=.013, major_segments=64, location=p*RM*1.004)
        o = bpy.context.object; o.name = f'{name} {k}'; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = p.to_track_quat('Z', 'Y'); o.data.materials.append(m); o.parent = parent; obs.append(o)
    return obs

MOON = ball('Moon', RM, mat('moon', img=H + '/maps/moon.jpg', tint=(1.5, .62, .36))); MOON.rotation_mode = 'QUATERNION'
red, white, cyan = mat('red', (1, .03, .03)), mat('white', (1, 1, 1)), mat('cyan', (.05, .75, 1))
AX = [rod('lunar N', (0, 0, RM), (0, 0, RM*1.25), .022, red, MOON), rod('lunar S', (0, 0, -RM), (0, 0, -RM*1.12), .022, red, MOON)]
GOOD = layer('landmarks', white, MOON); BADP = bpy.data.objects.new('video layer', None); sc.collection.objects.link(BADP); BADP.rotation_mode = 'QUATERNION'; BAD = layer('video', mat('yellow', (1, .8, .05)), BADP)
EARTH = ball('Earth', RE, mat('earth', img=H + '/maps/earth.png')); EARTH.rotation_mode = 'QUATERNION'; EARTH.hide_render = True
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_mode = 'QUATERNION'
rows = lambda M3: Matrix(M3).transposed().to_quaternion()           # body axes given as rows
def aim(pos, right, up, look, fov, lens_clip=(.01, 2000)):
    cam.location = pos; cam.rotation_quaternion = Matrix((right, up, [-x for x in look])).transposed().to_quaternion(); cd.clip_start, cd.clip_end = lens_clip
    cd.sensor_width = 36; cd.lens_unit = 'MILLIMETERS'; cd.lens = 18/math.tan(math.radians(fov)/2); assert abs(cd.lens - 18/math.tan(math.radians(fov)/2)) < 1
def shot(name, obs):
    for o in GOOD + BAD: o.hide_render = True
    for o in obs: o.hide_render = False
    sc.render.filepath = f'{H}/renders/{name}.png'; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
    px = {}
    for k, o in [(o.name.split(' ', 1)[1], o) for o in obs] + [('N', AX[0]), ('S', AX[1]), ('centre', MOON)]:
        q = world_to_camera_view(sc, cam, o.matrix_world.translation); px[k] = (round(q.x*N, 3), round((1 - q.y)*N, 3))
    PX[name] = px
PX = {}; slug = lambda k: k.replace('é', 'e').replace(' ', '_').replace(':', '')

def setB(v, fov=FOV):
    MOON.scale = (1, 1, 1); MOON.location = (0, 0, 0); MOON.rotation_quaternion = rows(v['moon_rot'])
    aim((Vector(v['cam']) - Vector(v['moon']))*KM, v['right'], v['up'], v['los'], fov)
for k, v in S['views'].items(): setB(v['B']); shot('B_' + slug(k), GOOD)
# the video's build: landmark layer turned clockwise about the Réunion line of sight, then every other camera looks at the same Moon
r = S['views']['Réunion']['B']; turn = Matrix.Rotation(math.radians(S['video_err']), 3, Vector(r['los'])).to_quaternion()
for k in list(S['views'])[:7]:
    v = S['views'][k]['B']; setB(v); BADP.rotation_quaternion = rows(v['moon_rot']) @ rows(r['moon_rot']).inverted() @ turn @ rows(r['moon_rot']); shot('V_' + slug(k), BAD)
# a Moon 5,000 km above the ground, same apparent size from Réunion
for k, v in S['close'].items():
    d = v['dist']*KM; s = S['close']['Réunion']['dist']/S['views']['Réunion']['B']['dist']; MOON.scale = (s,)*3; MOON.location = (0, 0, 0); MOON.rotation_quaternion = rows(v['moon_rot'])
    aim((Vector(v['cam']) - Vector(v['moon']))*KM, v['right'], v['up'], v['los'], FOV, (.001, 100)); shot('C_' + slug(k), GOOD)
# Model A: observer at the origin, x east, y north, z up; Moon on a dome of arbitrary radius, sized by Espenak's semidiameter 14'42.7"
DOME, SD = 100, math.radians(14/60 + 42.7/3600)
for k, v in S['views'].items():
    a = v['A']; al, az, ro, b, l = [math.radians(a[q]) for q in ('alt', 'az', 'roll', 'slat', 'slon')]
    los = Vector((math.cos(al)*math.sin(az), math.cos(al)*math.cos(az), math.sin(al))); up = (Vector((0, 0, 1)) - los*los.z).normalized(); rt = los.cross(up)
    pole2 = rt*math.sin(ro) + up*math.cos(ro); east2 = rt*math.cos(ro) - up*math.sin(ro)               # screen north and east of the Moon
    zx = -los*math.cos(b) - pole2*math.sin(b); zz = -los*math.sin(b) + pole2*math.cos(b); zy = east2      # axes: facing meridian, pole, east
    xa = zx*math.cos(l) - zy*math.sin(l); ya = zx*math.sin(l) + zy*math.cos(l)
    MOON.scale = (DOME*math.sin(SD)/RM,)*3; MOON.location = los*DOME; MOON.rotation_quaternion = rows([list(xa), list(ya), list(zz)]); aim((0, 0, 0), rt, up, los, FOV); shot('A_' + slug(k), GOOD)
# Earth from the Moon's side with every camera and its own vertical
for o in [MOON] + AX + GOOD + BAD: o.hide_render = True
EARTH.hide_render = False; EARTH.location = (0, 0, 0); EARTH.rotation_quaternion = rows(r['earth_rot']); MOON.scale = (1, 1, 1); pins = []
R0 = Matrix(r['earth_rot']).transposed()
for k in list(S['views'])[:7]:
    v = S['views'][k]; p = R0 @ sph(math.radians(v['lat']), math.radians(v['lon'])); pins.append((k, p)); rod('up ' + k, p*RE, p*RE*1.2, .07, red)
m = (Vector(r['moon'])*KM).normalized(); z = Vector(r['earth_rot'][2]); side = z.cross(m).normalized(); look = -(m*.95 + z*.35).normalized(); up = (z - look*z.dot(look)).normalized()
aim(-look*60, look.cross(up), up, look, 17); sc.render.filepath = H + '/renders/earth_cameras.png'; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
PX['earth_cameras'] = {k: [round(x, 1) for x in (lambda q: (q.x*N, (1 - q.y)*N))(world_to_camera_view(sc, cam, p*RE*1.24))] for k, p in pins}
json.dump(PX, open(H + '/renders/pixels.json', 'w'), indent=1, ensure_ascii=False)
# leave a full-scale scene to open by hand: Model B, Réunion camera, both landmark layers
for o in [MOON] + AX + GOOD + BAD: o.hide_render = False
setB(r); BADP.rotation_quaternion = turn @ rows(r['moon_rot']); EARTH.location = -Vector(r['moon'])*KM
for o in bpy.data.objects:
    if o.name.startswith('up '): o.location = o.location - Vector(r['moon'])*KM
sc.unit_settings.system = 'METRIC'; f = H + '/eclipse_2018_full_scale.blend'; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
