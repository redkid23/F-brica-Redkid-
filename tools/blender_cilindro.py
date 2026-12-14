# Cilindro hidráulico que se arma solo (vista explotada), render realista con Blender Cycles (gratis).
#   /opt/bpyenv/bin/python tools/blender_cilindro.py --   (Blender 5 como módulo: pip install bpy; trae OpenImageDenoise)
#   --res 1080 --frames 1-300 --salida out/blender/f_ --modo bello|alambre
# Colores 60-30-10: grafito/acero 60 · azul acero pintado 30 · naranja de seguridad (sellos) 10.
import bpy, math, sys, argparse
from mathutils import Vector

a = argparse.ArgumentParser()
a.add_argument('--res', type=int, default=1080)          # ancho; alto = 16/9
a.add_argument('--frames', default='1-300')
a.add_argument('--salida', default='/tmp/f_')
a.add_argument('--modo', default='bello')
a.add_argument('--muestras', type=int, default=48)
A = a.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
FPS, FIN = 30, 300
S.render.fps = FPS; S.frame_start, S.frame_end = 1, FIN

# ---------- materiales ----------
def mat(nombre, color, metal=0., rug=.4, emis=None, coat=0.):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rug
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = .6
    return m
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
CROMO = mat('cromo', srgb('#f2f4f6'), 1, .04)
ACERO = mat('acero', srgb('#9aa2aa'), 1, .22)
OSCURO = mat('acero_oscuro', srgb('#3a4048'), 1, .35)
CEPILLADO = mat('cepillado', srgb('#c9ced3'), .6, .45)
PINTURA = mat('pintura', srgb('#4b6a84'), .1, .3, coat=1)
def textura(m, escala=60, fuerza=.04, rug=(.22, .42)):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = 8
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value, r.inputs[4].default_value = rug
    bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = fuerza
    nt.links.new(n.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    nt.links.new(n.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs[0], b.inputs['Normal'])
textura(PINTURA)
SELLO = mat('sello', srgb('#ff7a1a'), 0, .5)
LATON = mat('laton', srgb('#c89b6d'), 1, .25)

# ---------- geometría ----------
def suave(o, bisel=.012, seg=3):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    if bisel:
        m = o.modifiers.new('bisel', 'BEVEL'); m.width = bisel; m.segments = seg; m.limit_method = 'ANGLE'
    o.select_set(False); return o
def cil(r, h, z=0, m=ACERO, v=96, bisel=.012, x=0, y=0, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=(x, y, z + h / 2))
    o = bpy.context.object; o.data.materials.append(m)
    if rot: o.rotation_euler = rot
    return suave(o, bisel)
def tubo(ro, ri, h, z=0, m=PINTURA, bisel=.01):
    o = cil(ro, h, z, m, bisel=0); b = cil(ri, h + .2, z - .1, m, bisel=0)
    mod = o.modifiers.new('hueco', 'BOOLEAN'); mod.object = b; mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='hueco'); bpy.data.objects.remove(b)
    if bisel: m2 = o.modifiers.new('bisel', 'BEVEL'); m2.width = bisel; m2.segments = 3; m2.limit_method = 'ANGLE'
    return o
def toro(R, r, z, m=SELLO):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=16, location=(0, 0, z))
    o = bpy.context.object; o.data.materials.append(m); return suave(o, 0)
def ojo(z, m, arriba=True):                       # ojo de montaje (horquilla con agujero, eje en Y)
    o = cil(.32, .34, 0, m, bisel=0, rot=(math.pi / 2, 0, 0)); o.location = (0, .17, z)
    h = cil(.14, .6, 0, m, bisel=0, rot=(math.pi / 2, 0, 0)); h.location = (0, .3, z)
    mod = o.modifiers.new('hueco', 'BOOLEAN'); mod.object = h; mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='hueco'); bpy.data.objects.remove(h)
    b = o.modifiers.new('bisel', 'BEVEL'); b.width = .015; b.segments = 3; b.limit_method = 'ANGLE'
    o.location.y = 0; return o
def grupo(nombre, objs):
    e = bpy.data.objects.new(nombre, None); S.collection.objects.link(e)
    for o in objs: o.parent = e
    return e

L = 3.0                                          # largo del barril
piezas = []   # (empty, inicio_frame, posición explotada, giro explotado)
# base: tapa trasera + ojo
base = grupo('base', [cil(.62, .34, 0, OSCURO), ojo(-.3, OSCURO), *[cil(.07, .05, .34, ACERO, v=6, bisel=.005, x=.48 * math.cos(k * math.pi / 2 + math.pi / 4), y=.48 * math.sin(k * math.pi / 2 + math.pi / 4)) for k in range(4)]])
barril = grupo('barril', [tubo(.5, .42, L, .34), cil(.09, .22, 0, LATON, rot=(0, math.pi / 2, 0), x=.56, y=0), cil(.09, .22, 0, LATON, rot=(0, math.pi / 2, 0), x=.56, y=0)])
barril.children[1].location = (.56, 0, .34 + .35); barril.children[2].location = (.56, 0, .34 + L - .35)
for zz in (.34 + .06, .34 + L - .06): toro(.5, .018, zz, OSCURO).parent = barril
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.505, .34 + L * .55)); pl = bpy.context.object
pl.scale = (.42, .012, .26); pl.data.materials.append(CEPILLADO); suave(pl, .004, 2); pl.parent = barril
for dx in (-.17, .17):
    for dz in (-.095, .095): cil(.012, .02, 0, ACERO, v=16, bisel=0, x=dx, y=-.515, rot=(math.pi / 2, 0, 0)).location = (dx, -.515, .34 + L * .55 + dz)
for o in [o for o in S.collection.objects if o.type == 'MESH' and o.parent is None and abs(o.location.y + .515) < .001]: o.parent = barril
piston = grupo('piston', [cil(.41, .3, .5, ACERO), toro(.405, .028, .58), toro(.405, .028, .72)])
vastago = grupo('vastago', [cil(.2, 3.5, .8, CROMO, v=128, bisel=.02), ojo(4.62, ACERO)])
tapa = grupo('tapa', [cil(.62, .42, .34 + L, OSCURO), toro(.215, .022, .34 + L + .32), *[cil(.07, .05, .34 + L + .42, ACERO, v=6, bisel=.005, x=.48 * math.cos(k * math.pi / 2 + math.pi / 4), y=.48 * math.sin(k * math.pi / 2 + math.pi / 4)) for k in range(4)]])
sello = grupo('sello_tapa', [toro(.235, .03, .34 + L + .48)])
tirantes = [grupo(f'tirante{k}', [cil(.04, L + .9, -.02, ACERO, v=32, bisel=.004, x=.55 * math.cos(k * math.pi / 2 + math.pi / 4), y=.55 * math.sin(k * math.pi / 2 + math.pi / 4))]) for k in range(4)]
CENTRO = grupo('centro', [])
for e in [base, barril, piston, vastago, tapa, sello, *tirantes]: e.parent = CENTRO
CENTRO.location = (0, 0, -2.2)

# ---------- animación: piezas explotadas que llegan volando y encajan ----------
def fcs(o):
    ad = o.animation_data
    try:
        from bpy_extras.anim_utils import action_get_channelbag_for_slot
        return action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves
    except ImportError: return ad.action.fcurves
def key(o, f, loc, rot):
    o.location = loc; o.rotation_euler = rot
    o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
llegadas = [  # pieza, frame de llegada, desplazamiento explotado, giro
    (base, 36, (0, 0, -3.4), (0, 0, 1.6)), (barril, 60, (2.6, .4, .6), (0, 1.1, .5)), (piston, 84, (-2.4, .6, 1.8), (1.7, 0, .5)),
    (vastago, 108, (0, 0, 4.4), (0, 0, 3.0)), (tirantes[0], 124, (2.2, 2.2, 1.2), (0, .5, 0)), (tirantes[1], 130, (-2.2, 2.2, -1.0), (0, -.5, 0)),
    (tirantes[2], 136, (-2.2, -2.2, 1.2), (.5, 0, 0)), (tirantes[3], 142, (2.2, -2.2, -1.0), (-.5, 0, 0)),
    (tapa, 164, (0, 0, 6.5), (0, 0, -2.2)), (sello, 182, (1.8, -1.0, 3.4), (1.6, 0, 0))]
for o, f, d, r in llegadas:
    key(o, 1, d, r); key(o, f - 34, d, r); key(o, f, (0, 0, 0), (0, 0, 0))
    o.location = (d[0] * .95, d[1] * .95, d[2] * .95)
# acción hidráulica al final: el vástago sale y vuelve
for f, z in [(205, 0), (240, 1.1), (270, 1.1), (300, .5)]:
    vastago.location = (0, 0, z); vastago.keyframe_insert('location', frame=f)
for o in [x for x, *_ in llegadas]:
    for fc in fcs(o):
        for k in fc.keyframe_points: k.interpolation = 'EXPO'; k.easing = 'EASE_OUT'
for fc in fcs(vastago):
    for k in fc.keyframe_points:
        if k.co[0] >= 205: k.interpolation = 'BEZIER'
# el pistón viaja con el vástago una vez armado
for f, z in [(205, 0), (240, 1.1), (270, 1.1), (300, .5)]:
    piston.location = (0, 0, z); piston.keyframe_insert('location', frame=f)
    for k in [k for fc in fcs(piston) for k in fc.keyframe_points if k.co[0] >= 205]: k.interpolation = 'BEZIER'

# ---------- estudio: fondo negro, piso con reflejo suave, luces de caja ----------
w = bpy.data.worlds.new('mundo'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb('#0a0c0f'), 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = .4
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -2.92)); piso = bpy.context.object
pm = mat('piso', srgb('#111418'), .2, .32); piso.data.materials.append(pm)
nt = pm.node_tree; bs = nt.nodes['Principled BSDF']; out_ = nt.nodes['Material Output']     # el piso se desvanece a lo lejos: sin línea de horizonte
tr_ = nt.nodes.new('ShaderNodeBsdfTransparent'); mx_ = nt.nodes.new('ShaderNodeMixShader'); tc0 = nt.nodes.new('ShaderNodeTexCoord')
mp0 = nt.nodes.new('ShaderNodeMapping'); mp0.inputs['Scale'].default_value = (1 / 11, 1 / 11, 1); g0 = nt.nodes.new('ShaderNodeTexGradient'); g0.gradient_type = 'SPHERICAL'
r0 = nt.nodes.new('ShaderNodeValToRGB'); r0.color_ramp.elements[0].color = (1, 1, 1, 1); r0.color_ramp.elements[1].color = (0, 0, 0, 1); r0.color_ramp.elements[1].position = .55
nt.links.new(tc0.outputs['Object'], mp0.inputs['Vector']); nt.links.new(mp0.outputs[0], g0.inputs['Vector']); nt.links.new(g0.outputs['Fac'], r0.inputs['Fac'])
nt.links.new(r0.outputs['Color'], mx_.inputs[0]); nt.links.new(bs.outputs[0], mx_.inputs[1]); nt.links.new(tr_.outputs[0], mx_.inputs[2]); nt.links.new(mx_.outputs[0], out_.inputs['Surface'])
def luz(nombre, loc, size, energia, color='#ffffff', mira=(0, 0, 0), forma='RECTANGLE', sy=None):
    d = bpy.data.lights.new(nombre, 'AREA'); d.energy = energia; d.color = srgb(color); d.shape = forma; d.size = size; d.size_y = sy or size
    o = bpy.data.objects.new(nombre, d); S.collection.objects.link(o); o.location = loc
    t = o.constraints.new('TRACK_TO'); t.target = bpy.data.objects.new(nombre + '_m', None); S.collection.objects.link(t.target); t.target.location = mira
    return o
luz('principal', (-4, -5, 5), 3, 1300, mira=(0, 0, .5))
luz('tira_izq', (-3.5, 2, 1), .5, 900, '#dfe8f2', sy=7)             # líneas largas de brillo en el cromo
luz('tira_der', (3.8, 1.5, 1), .5, 700, '#ffe2c4', sy=7)
luz('contra', (0, 6, 3), 4, 1200, '#9fb8d0')
luz('techo', (0, 0, 7), 4, 500)
bpy.ops.mesh.primitive_plane_add(size=1); fondo = bpy.context.object; fondo.scale = (40, 30, 1)
fm = bpy.data.materials.new('fondo'); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.clear()
oo = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
tc_ = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.2, 2.6, 1)
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].color = (*srgb('#4b6a84'), 1); cr.color_ramp.elements[1].position = .9
nt.links.new(tc_.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], gr.inputs['Vector']); nt.links.new(gr.outputs['Fac'], cr.inputs['Fac'])
nt.links.new(cr.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = .32; nt.links.new(em.outputs[0], oo.inputs[0])
fondo.data.materials.append(fm); fondo.visible_glossy = False
# destellos naranjas al encajar cada pieza
for f, z in [(36, -2.0), (60, -.4), (84, -1.6), (108, 1.6), (164, 1.7), (182, 1.9)]:
    d = bpy.data.lights.new(f'chispa{f}', 'POINT'); d.color = srgb('#ff7a1a'); d.shadow_soft_size = .05
    o = bpy.data.objects.new(f'chispa{f}', d); S.collection.objects.link(o); o.location = (0, -.7, z)
    for ff, e in [(f - 1, 0), (f, 250), (f + 8, 0)]: d.energy = e; d.keyframe_insert('energy', frame=ff)

# ---------- cámara: giro lento alrededor y acercamiento ----------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam
cam.data.lens = 50; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6
mira = bpy.data.objects.new('mira', None); S.collection.objects.link(mira)
cam.data.dof.focus_object = mira
tc = cam.constraints.new('TRACK_TO'); tc.target = mira
fondo.parent = cam; fondo.location = (0, 1.5, -30); fondo.rotation_euler = (0, 0, 0)
for f, ang, dist, alt, mz in [(1, -70, 16.5, 2.8, .6), (120, -38, 13.0, 1.6, .3), (200, -6, 10.6, .9, .6), (300, 24, 11.6, .4, 1.1)]:
    r = math.radians(ang); cam.location = (dist * math.sin(r), -dist * math.cos(r), alt); cam.keyframe_insert('location', frame=f)
    mira.location = (0, 0, mz); mira.keyframe_insert('location', frame=f)

# ---------- render ----------
R = S.render; R.engine = 'CYCLES'; S.cycles.device = 'CPU'
R.resolution_x = A.res; R.resolution_y = round(A.res * 16 / 9); R.resolution_percentage = 100
S.cycles.samples = A.muestras; S.cycles.use_denoising = True
try: S.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
R.use_motion_blur = True; R.motion_blur_shutter = .5
S.cycles.max_bounces = 6; S.cycles.glossy_bounces = 4; S.cycles.transparent_max_bounces = 2
S.view_settings.view_transform = 'AgX'
for lk in ('AgX - Punchy', 'Punchy'):
    try: S.view_settings.look = lk; break
    except Exception: pass
R.image_settings.file_format = 'JPEG'; R.image_settings.quality = 94
R.filepath = A.salida
if A.modo == 'alambre':        # vista técnica: líneas sobre fondo negro (como el modelo en Blender)
    wm = bpy.data.materials.new('alambre'); wm.use_nodes = True; nt = wm.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); wf = nt.nodes.new('ShaderNodeWireframe'); wf.use_pixel_size = True; wf.inputs['Size'].default_value = 1.4 * A.res / 1080
    mx = nt.nodes.new('ShaderNodeMixShader'); e1 = nt.nodes.new('ShaderNodeEmission'); e1.inputs['Color'].default_value = (*srgb('#1a1f26'), 1)
    e2 = nt.nodes.new('ShaderNodeEmission'); e2.inputs['Color'].default_value = (*srgb('#9fb4c6'), 1); e2.inputs['Strength'].default_value = 1.2
    nt.links.new(wf.outputs[0], mx.inputs[0]); nt.links.new(e1.outputs[0], mx.inputs[1]); nt.links.new(e2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
    S.view_layers[0].material_override = wm; S.cycles.samples = 4; S.cycles.use_denoising = False; cam.data.dof.use_dof = False
    piso.hide_render = True; w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
    S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'
f0, f1 = map(int, A.frames.split('-')) if '-' in A.frames else (int(A.frames), int(A.frames))
S.frame_start, S.frame_end = f0, f1
bpy.ops.render.render(animation=True)
