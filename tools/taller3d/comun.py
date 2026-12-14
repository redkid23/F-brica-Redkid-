# Base común de las escenas 3D del taller hidráulico (Blender 5 como módulo: /opt/bpyenv/bin/python).
# Cada escena:  import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from comun import *
#               A = args(); S = nueva_escena(N_FRAMES, A); ...construir...; estudio(); camara(...); render(A, 'nombre')
# Colores 60-30-10: 60 grafito/acero neutro · 30 azul acero #4b6a84 (pintura, resplandor) · 10 naranja #ff7a1a (sellos, destellos, láser).
# El rojo #e5322d solo para daño/errores. Nada de otros colores saturados.
import bpy, math, sys, os, argparse
from mathutils import Vector, Euler

FPS = 30
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
NAR, AZUL, ROJO, GRAFITO = '#ff7a1a', '#4b6a84', '#e5322d', '#14181d'

def args():
    a = argparse.ArgumentParser()
    a.add_argument('--res', type=int, default=1080)          # ancho; alto = ancho*16/9 (vertical)
    a.add_argument('--muestras', type=int, default=16)
    a.add_argument('--frames', default='')                   # '1-120' o '60' o vacío = todos
    a.add_argument('--prueba', action='store_true')          # 432 px, 8 muestras: para revisar rápido
    a.add_argument('--salida', default='')                   # carpeta; por defecto out/taller3d/<escena>/
    A = a.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if A.prueba: A.res, A.muestras = 432, 8
    return A

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

S = None
def nueva_escena(n_frames, A):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene; bpy.context.scene.render.fps = FPS; bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, n_frames
    R = bpy.context.scene.render; R.engine = 'CYCLES'; S.cycles.device = 'CPU'
    R.resolution_x = A.res; R.resolution_y = round(A.res * 16 / 9); R.resolution_percentage = 100
    S.cycles.samples = A.muestras; S.cycles.use_denoising = True
    try: S.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    R.use_motion_blur = True; R.motion_blur_shutter = .5
    S.cycles.max_bounces = 6; S.cycles.glossy_bounces = 4; S.cycles.transparent_max_bounces = 4; S.cycles.transmission_bounces = 4
    S.view_settings.view_transform = 'AgX'
    for lk in ('AgX - Punchy', 'Punchy'):
        try: S.view_settings.look = lk; break
        except Exception: pass
    R.image_settings.file_format = 'JPEG'; R.image_settings.quality = 94
    _materiales(); return S

# ---------- materiales ----------
def mat(nombre, color, metal=0., rug=.4, coat=0., emis=None, emis_f=.6):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*srgb(color), 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rug
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    if emis: b.inputs['Emission Color'].default_value = (*srgb(emis), 1); b.inputs['Emission Strength'].default_value = emis_f
    return m
def _n(m, tipo, **kw):
    n = m.node_tree.nodes.new(tipo)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def _l(m, a, b): m.node_tree.links.new(a, b)
def textura(m, escala=60, fuerza=.04, rug=(.22, .42), estirar=(1, 1, 1)):
    """Ruido en rugosidad + relieve leve. estirar=(1,1,60) hace rayas a lo largo de Z (rayones axiales)."""
    b = m.node_tree.nodes['Principled BSDF']
    tc = _n(m, 'ShaderNodeTexCoord'); mp = _n(m, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / estirar[0], 1 / estirar[1], 1 / estirar[2])
    n = _n(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = 10
    r = _n(m, 'ShaderNodeMapRange'); r.inputs[3].default_value, r.inputs[4].default_value = rug
    bm = _n(m, 'ShaderNodeBump'); bm.inputs['Strength'].default_value = fuerza
    _l(m, tc.outputs['Object'], mp.inputs['Vector']); _l(m, mp.outputs[0], n.inputs['Vector'])
    _l(m, n.outputs['Fac'], r.inputs[0]); _l(m, r.outputs[0], b.inputs['Roughness'])
    _l(m, n.outputs['Fac'], bm.inputs['Height']); _l(m, bm.outputs[0], b.inputs['Normal'])
    return m
def suciedad(m, color='#2a2218', escala=14, cantidad=.45, rug=.85):
    """Mezcla mugre/grasa sobre el color base del material (por ruido). Devuelve el nodo MapRange para animar 'cantidad' (limpieza)."""
    b = m.node_tree.nodes['Principled BSDF']
    tc = _n(m, 'ShaderNodeTexCoord'); n = _n(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = 12
    _l(m, tc.outputs['Object'], n.inputs['Vector'])
    r = _n(m, 'ShaderNodeMapRange'); r.inputs[1].default_value = 1 - cantidad; r.inputs[2].default_value = 1 - cantidad + .15
    _l(m, n.outputs['Fac'], r.inputs[0])
    base = tuple(b.inputs['Base Color'].default_value)
    mc = _n(m, 'ShaderNodeMix'); mc.data_type = 'RGBA'; mc.inputs[6].default_value = base; mc.inputs[7].default_value = (*srgb(color), 1)
    _l(m, r.outputs[0], mc.inputs[0]); _l(m, mc.outputs[2], b.inputs['Base Color'])
    rr = _n(m, 'ShaderNodeMapRange'); rr.inputs[3].default_value = b.inputs['Roughness'].default_value; rr.inputs[4].default_value = rug
    _l(m, r.outputs[0], rr.inputs[0]); _l(m, rr.outputs[0], b.inputs['Roughness'])
    return r

M = {}
def _materiales():
    M['cromo'] = mat('cromo', '#f2f4f6', 1, .035)
    M['cromo_rayado'] = textura(mat('cromo_rayado', '#d8dde2', 1, .12), escala=90, fuerza=.12, rug=(.05, .55), estirar=(1, 1, 40))
    M['acero'] = textura(mat('acero', '#9aa2aa', 1, .24), 120, .02, (.18, .32))
    M['oscuro'] = textura(mat('acero_oscuro', '#3a4048', 1, .36), 80, .03, (.3, .5))
    M['cepillado'] = textura(mat('cepillado', '#c9ced3', .7, .4), 200, .01, (.3, .5), estirar=(30, 1, 1))
    M['pintura'] = textura(mat('pintura', AZUL, .1, .3, coat=1))
    M['pintura_sucia'] = textura(mat('pintura_sucia', '#3f5568', .1, .45), 40, .08, (.35, .7)); suciedad(M['pintura_sucia'])
    M['oscuro_sucio'] = textura(mat('oscuro_sucio', '#33383f', .8, .5), 50, .06, (.4, .75)); suciedad(M['oscuro_sucio'], cantidad=.6)
    M['sello'] = mat('sello', NAR, 0, .48)
    M['sello_viejo'] = textura(mat('sello_viejo', '#1c1916', 0, .9), 140, .25, (.75, .95))
    M['laton'] = textura(mat('laton', '#c89b6d', 1, .25), 100, .02, (.2, .35))
    M['goma'] = mat('manguera', '#16181b', 0, .62)
    M['aceite'] = mat('aceite', '#4a3412', 0, .04); M['aceite'].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = .6
    M['rojo'] = mat('dano', ROJO, 0, .4, emis=ROJO, emis_f=1.5)
    M['laser'] = mat('laser', NAR, 0, .5, emis=NAR, emis_f=12)

# ---------- geometría ----------
def suave(o, bisel=.012, seg=3, ang=35):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    if bisel:
        m = o.modifiers.new('bisel', 'BEVEL'); m.width = bisel; m.segments = seg; m.limit_method = 'ANGLE'
    o.select_set(False); return o
def cil(r, h, z=0, m=None, v=96, bisel=.012, x=0, y=0, rot=None, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=(x, y, z + h / 2))
    else: bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=h, location=(x, y, z + h / 2))
    o = bpy.context.object; o.data.materials.append(m or M['acero'])
    if rot: o.rotation_euler = rot
    return suave(o, bisel)
def caja(sx, sy, sz, x=0, y=0, z=0, m=None, bisel=.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m or M['acero']); return suave(o, bisel, 2)
def restar(o, cortador, borrar=True):
    mod = o.modifiers.new('resta', 'BOOLEAN'); mod.object = cortador; mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='resta')
    if borrar: bpy.data.objects.remove(cortador)
    return o
def tubo(ro, ri, h, z=0, m=None, bisel=.01, v=128):
    o = cil(ro, h, z, m or M['pintura'], v=v, bisel=0); restar(o, cil(ri, h + .2, z - .1, bisel=0, v=v))
    if bisel: b = o.modifiers.new('bisel', 'BEVEL'); b.width = bisel; b.segments = 3; b.limit_method = 'ANGLE'
    return o
def toro(R, r, z=0, m=None, x=0, y=0):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=128, minor_segments=20, location=(x, y, z))
    o = bpy.context.object; o.data.materials.append(m or M['sello']); return suave(o, 0)
def tuerca(r, h, x, y, z, m=None):
    """Tuerca hexagonal con agujero."""
    o = cil(r, h, z, m or M['acero'], v=6, bisel=.006, x=x, y=y); o.rotation_euler.z = math.pi / 6
    return o
def ojo(z, m=None, r=.32, ancho=.34, hueco=.14):
    """Ojo de montaje (eje del agujero en Y) con un engrasador pequeño."""
    o = cil(r, ancho, 0, m or M['oscuro'], bisel=0, rot=(math.pi / 2, 0, 0)); o.location = (0, ancho / 2, z)
    h = cil(hueco, ancho + .3, 0, bisel=0, rot=(math.pi / 2, 0, 0)); h.location = (0, (ancho + .3) / 2, z); restar(o, h)
    b = o.modifiers.new('bisel', 'BEVEL'); b.width = .015; b.segments = 3; b.limit_method = 'ANGLE'
    o.location.y = 0; return o
def grupo(nombre, objs=()):
    e = bpy.data.objects.new(nombre, None); bpy.context.scene.collection.objects.link(e)
    for o in objs: o.parent = e
    return e
def hijos(e): return [o for o in bpy.data.objects if o.parent == e]

# ---------- el cilindro (tipo tirantes) ----------
L = 3.0      # largo del barril; el cilindro va de pie (eje Z); CENTRO lo baja a z=-2.2 (piso en z=-2.92)
def cilindro(estado='limpio', centro_z=-2.2):
    """Devuelve dict de grupos: base, barril, piston, vastago, tapa, sello_tapa, tirantes[4], tuercas_arriba[4], tuercas_abajo[4], centro.
    estado: 'limpio' (pintura nueva, cromo espejo, sellos naranja) o 'sucio' (mugre, cromo rayado, sellos viejos).
    Posiciones locales armadas = (0,0,0) en cada grupo. El vástago se extiende subiendo su grupo en Z (máx ~1.6)."""
    sucio = estado == 'sucio'
    PT = M['pintura_sucia'] if sucio else M['pintura']; OS = M['oscuro_sucio'] if sucio else M['oscuro']
    CR = M['cromo_rayado'] if sucio else M['cromo']; SE = M['sello_viejo'] if sucio else M['sello']
    pos4 = [(.48 * math.cos(k * math.pi / 2 + math.pi / 4), .48 * math.sin(k * math.pi / 2 + math.pi / 4)) for k in range(4)]
    pos4t = [(.55 * math.cos(k * math.pi / 2 + math.pi / 4), .55 * math.sin(k * math.pi / 2 + math.pi / 4)) for k in range(4)]
    base = grupo('base', [cil(.62, .34, 0, OS), ojo(-.3, OS), cil(.2, .1, -.1, OS, bisel=.01)])
    # barril con soldaduras, 2 puertos con conector hexagonal y placa de datos remachada
    bar = [tubo(.5, .42, L, .34, PT)]
    for zz in (.34 + .06, .34 + L - .06): bar.append(toro(.5, .018, zz, OS))
    for zz in (.34 + .35, .34 + L - .35):
        bar += [cil(.11, .1, 0, OS, rot=(0, math.pi / 2, 0)), cil(.085, .1, 0, M['laton'], v=6, rot=(0, math.pi / 2, 0)), cil(.05, .08, 0, M['laton'], rot=(0, math.pi / 2, 0))]
        for o, x in zip(bar[-3:], (.5, .58, .66)): o.location = (x, 0, zz)
    bar.append(caja(.42, .012, .26, 0, -.505, .34 + L * .55, M['cepillado'], .004))
    for dx in (-.17, .17):
        for dz in (-.095, .095): bar.append(cil(.012, .02, 0, M['acero'], v=16, bisel=0, rot=(math.pi / 2, 0, 0))); bar[-1].location = (dx, -.515, .34 + L * .55 + dz)
    barril = grupo('barril', bar)
    piston = grupo('piston', [cil(.41, .3, .5, M['acero']), toro(.405, .028, .58, SE), toro(.405, .028, .72, SE), cil(.12, .08, .78, M['acero'], v=6)])
    vastago = grupo('vastago', [cil(.2, 3.5, .8, CR, v=160, bisel=.02), cil(.2, .12, 4.3, M['acero'], bisel=.01), ojo(4.62, M['acero'])])
    tapa = grupo('tapa', [cil(.62, .42, .34 + L, OS), cil(.3, .1, .34 + L + .42, OS, bisel=.01), toro(.215, .022, .34 + L + .32, SE)])
    sello = grupo('sello_tapa', [toro(.235, .03, .34 + L + .48, SE)])
    tirantes = [grupo(f'tirante{k}', [cil(.04, L + .95, -.03, M['acero'], v=32, bisel=.004, x=x, y=y)]) for k, (x, y) in enumerate(pos4t)]
    tu_ar = [grupo(f'tuerca_ar{k}', [tuerca(.085, .09, x, y, .34 + L + .42)]) for k, (x, y) in enumerate(pos4t)]
    tu_ab = [grupo(f'tuerca_ab{k}', [tuerca(.085, .09, x, y, -.12)]) for k, (x, y) in enumerate(pos4t)]
    C = grupo('centro'); C.location = (0, 0, centro_z)
    for e in [base, barril, piston, vastago, tapa, sello, *tirantes, *tu_ar, *tu_ab]: e.parent = C
    return dict(base=base, barril=barril, piston=piston, vastago=vastago, tapa=tapa, sello_tapa=sello, tirantes=tirantes,
                tuercas_arriba=tu_ar, tuercas_abajo=tu_ab, centro=C)

# ---------- animación ----------
def fcs(o):
    ad = o.animation_data
    try:
        from bpy_extras.anim_utils import action_get_channelbag_for_slot
        return action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves
    except ImportError: return ad.action.fcurves
def animar(o, prop, claves, interp='BEZIER', easing='AUTO', idx=None):
    """claves = [(frame, valor)]. prop: 'location', 'rotation_euler', 'scale', o una ruta de datos (p. ej. nodo.inputs[0].default_value
    pasando o=socket y prop='default_value'). interp: 'EXPO' (llegada seca tipo expo.out con easing='EASE_OUT'), 'BEZIER', 'LINEAR', 'CONSTANT'."""
    for f, v in claves:
        setattr(o, prop, v); o.keyframe_insert(prop, frame=f) if idx is None else o.keyframe_insert(prop, frame=f, index=idx)
    try: curvas = fcs(o.id_data if not hasattr(o, 'animation_data') else o)
    except Exception: curvas = []
    for fc in curvas:
        if fc.data_path.endswith(prop):
            for k in fc.keyframe_points:
                if any(abs(k.co[0] - f) < .01 for f, _ in claves): k.interpolation = interp; k.easing = easing
def destello(f, pos, energia=250, color=NAR, dur=8):
    d = bpy.data.lights.new(f'destello{f}', 'POINT'); d.color = srgb(color); d.shadow_soft_size = .05
    o = bpy.data.objects.new(f'destello{f}', d); bpy.context.scene.collection.objects.link(o); o.location = pos
    for ff, e in [(f - 1, 0), (f, energia), (f + dur, 0)]: d.energy = e; d.keyframe_insert('energy', frame=ff)
    return o

# ---------- estudio ----------
def luz(nombre, loc, size, energia, color='#ffffff', mira=(0, 0, 0), sy=None, tipo='AREA'):
    d = bpy.data.lights.new(nombre, tipo); d.energy = energia; d.color = srgb(color)
    if tipo == 'AREA': d.shape = 'RECTANGLE'; d.size = size; d.size_y = sy or size
    o = bpy.data.objects.new(nombre, d); bpy.context.scene.collection.objects.link(o); o.location = loc; o.visible_camera = False   # la cámara no ve la lámpara
    t = o.constraints.new('TRACK_TO'); m = bpy.data.objects.new(nombre + '_m', None); bpy.context.scene.collection.objects.link(m); m.location = mira; t.target = m
    return o
def estudio(piso_z=-2.92, brillo_fondo=.32, luces=True, piso=True):
    """Fondo negro con resplandor azul acero (sigue a la cámara: llamar después de camara()), piso con reflejo que se desvanece, luces de producto."""
    w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb('#0a0c0f'), 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = .4
    if piso:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, piso_z)); p = bpy.context.object
        pm = textura(mat('piso', '#111418', .2, .32), 8, .02, (.25, .4)); p.data.materials.append(pm)
        nt = pm.node_tree; bs = nt.nodes['Principled BSDF']; out_ = nt.nodes['Material Output']
        tr = _n(pm, 'ShaderNodeBsdfTransparent'); mx = _n(pm, 'ShaderNodeMixShader'); tc = _n(pm, 'ShaderNodeTexCoord')
        mp = _n(pm, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 11, 1 / 11, 1); g = _n(pm, 'ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
        r = _n(pm, 'ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (1, 1, 1, 1); r.color_ramp.elements[1].color = (0, 0, 0, 1); r.color_ramp.elements[1].position = .55
        _l(pm, tc.outputs['Object'], mp.inputs['Vector']); _l(pm, mp.outputs[0], g.inputs['Vector']); _l(pm, g.outputs['Fac'], r.inputs['Fac'])
        _l(pm, r.outputs['Color'], mx.inputs[0]); _l(pm, bs.outputs[0], mx.inputs[1]); _l(pm, tr.outputs[0], mx.inputs[2]); _l(pm, mx.outputs[0], out_.inputs['Surface'])
    if luces:
        luz('principal', (-4, -5, 5), 3, 1300, mira=(0, 0, .5))
        luz('tira_izq', (-3.5, 2, 1), .5, 900, '#dfe8f2', sy=7)        # líneas largas de brillo en el cromo
        luz('tira_der', (3.8, 1.5, 1), .5, 700, '#ffe2c4', sy=7)
        luz('contra', (0, 6, 3), 4, 1200, '#9fb8d0')
        luz('techo', (0, 0, 7), 4, 500)
    if bpy.context.scene.camera:
        bpy.ops.mesh.primitive_plane_add(size=1); f = bpy.context.object; f.scale = (40, 30, 1)
        fm = bpy.data.materials.new('fondo'); fm.use_nodes = True; fm.node_tree.nodes.clear()
        oo = _n(fm, 'ShaderNodeOutputMaterial'); em = _n(fm, 'ShaderNodeEmission'); gr = _n(fm, 'ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
        tc = _n(fm, 'ShaderNodeTexCoord'); mp = _n(fm, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.2, 2.6, 1)
        cr = _n(fm, 'ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].color = (*srgb(AZUL), 1); cr.color_ramp.elements[1].position = .9
        _l(fm, tc.outputs['Object'], mp.inputs['Vector']); _l(fm, mp.outputs[0], gr.inputs['Vector']); _l(fm, gr.outputs['Fac'], cr.inputs['Fac'])
        _l(fm, cr.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = brillo_fondo; _l(fm, em.outputs[0], oo.inputs[0])
        f.data.materials.append(fm); f.visible_glossy = False; f.visible_shadow = False
        f.parent = bpy.context.scene.camera; f.location = (0, 1.5, -30)

def camara(claves, lens=50, fstop=5.6, interp='BEZIER'):
    """claves = [(frame, (x,y,z) posición, (x,y,z) a dónde mira)]; lens fijo o claves con 4º elemento = lens."""
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    cam.data.lens = lens; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.clip_start = .02
    mira = bpy.data.objects.new('mira', None); bpy.context.scene.collection.objects.link(mira); cam.data.dof.focus_object = mira
    t = cam.constraints.new('TRACK_TO'); t.target = mira
    for c in claves:
        f, p, m = c[:3]; cam.location = p; cam.keyframe_insert('location', frame=f); mira.location = m; mira.keyframe_insert('location', frame=f)
        if len(c) > 3: cam.data.lens = c[3]; cam.data.keyframe_insert('lens', frame=f)
    return cam, mira

def render(A, nombre):
    sal = A.salida or os.path.join(RAIZ, 'out', 'taller3d', nombre + ('-prueba' if A.prueba else ''))
    os.makedirs(sal, exist_ok=True); bpy.context.scene.render.filepath = os.path.join(sal, 'f_')
    if A.frames:
        f0, f1 = map(int, A.frames.split('-')) if '-' in A.frames else (int(A.frames), int(A.frames))
        bpy.context.scene.frame_start, bpy.context.scene.frame_end = f0, f1
    bpy.ops.render.render(animation=True)

# ---------- estaciones del paseo por el taller (tools/taller3d/paseo.py) ----------
# Cada estacion_<x>.py define N (cuadros) y construir(O, f0) -> claves de cámara locales.
#   O  = Vector, origen de la estación en el mundo (el piso del taller está en z = -2.92, igual que en las escenas sueltas).
#   f0 = desfase global: el cuadro local k de la estación es el cuadro global f0 + k.
# Patrón:  antes = set(bpy.data.objects); ...construir en coordenadas locales, animar con f0 + k...; anclar(antes, O, 'estA')
# Devuelve [(k_local, (x,y,z) pos local, (x,y,z) mira local[, lens])]. NO llamar nueva_escena/camara/estudio/render dentro de construir.
def anclar(antes, O, nombre):
    """Cuelga de un vacío en O todo lo creado desde 'antes' que no tenga padre (objetos, luces y sus objetivos)."""
    raiz = grupo(nombre)
    for o in set(bpy.data.objects) - antes:
        if o is not raiz and o.parent is None: o.parent = raiz
    raiz.location = O
    return raiz
def suelto(modulo, A):
    """Modo de prueba de una estación sola: escena, estación en el origen, cámara con sus claves, estudio y render."""
    nueva_escena(modulo.N, A)
    claves = modulo.construir(Vector((0, 0, 0)), 0)
    camara(claves, fstop=4)
    estudio()
    render(A, os.path.splitext(os.path.basename(modulo.__file__))[0])
