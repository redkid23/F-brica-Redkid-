# Muestra: apartamento estilo Miami en corte (sin techo), vista aérea 3/4. Dos acabados:
#   gris  = modelo 3D en arcilla sobre fondo blanco (el "antes")
#   real  = materiales reales: piso de madera, mármol, vidrio, telas, luz cálida de noche (el "después")
#   /opt/bpyenv/bin/python tools/taller3d/apartamento.py -- --modo real --res 1600 --muestras 96 [--salida out/apartamento/real.jpg]
# Colores 60-30-10: 60 blanco/crema neutro · 30 madera cálida · 10 verde agua de Miami (cojines, cuadros) y luz dorada.
import bpy, math, sys, os, argparse
from mathutils import Vector

a = argparse.ArgumentParser()
a.add_argument('--modo', default='real'); a.add_argument('--res', type=int, default=1600); a.add_argument('--muestras', type=int, default=96)
a.add_argument('--alto', type=int, default=0); a.add_argument('--salida', default='')
a.add_argument('--animar', action='store_true'); a.add_argument('--frames', default='')   # recorrido: 300 cuadros a 24 fps
A = a.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SAL = A.salida or os.path.join(RAIZ, 'out', 'apartamento', A.modo + '.jpg')
GRIS = A.modo == 'gris'

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; R = S.render; R.engine = 'CYCLES'; S.cycles.device = 'CPU'
R.resolution_x = A.res; R.resolution_y = A.alto or round(A.res * 10 / 16); S.cycles.samples = A.muestras
S.cycles.use_denoising = True
try: S.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
S.cycles.max_bounces = 6; S.view_settings.view_transform = 'AgX'
try: S.view_settings.look = 'AgX - Base Contrast' if GRIS else 'AgX - Punchy'
except Exception: pass

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
MATS = {}
def mat(nombre, color, rug=.5, metal=0., alfa=1., emis=None, fuerza=0., coat=0.):
    if nombre in MATS: return MATS[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*srgb(color), 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if alfa < 1: b.inputs['Alpha'].default_value = alfa
    if emis: b.inputs['Emission Color'].default_value = (*srgb(emis), 1); b.inputs['Emission Strength'].default_value = fuerza
    MATS[nombre] = m; return m
def nodos(m): return m.node_tree.nodes, m.node_tree.links

def madera_piso():
    m = mat('piso', '#9a6b45', rug=.38, coat=.15); n, l = nodos(m); b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); br = n.new('ShaderNodeTexBrick'); no = n.new('ShaderNodeTexNoise'); mix = n.new('ShaderNodeMix'); bu = n.new('ShaderNodeBump')
    mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = .55
    br.inputs['Color1'].default_value = (*srgb('#a8774c'), 1); br.inputs['Color2'].default_value = (*srgb('#7d5333'), 1)
    br.inputs['Mortar'].default_value = (*srgb('#3a2616'), 1); br.inputs['Scale'].default_value = 1.
    br.inputs['Mortar Size'].default_value = .006; br.inputs['Brick Width'].default_value = 1.4; br.inputs['Row Height'].default_value = .19
    br.offset = .37; no.inputs['Scale'].default_value = 3.; no.inputs['Detail'].default_value = 8.
    map_ = n.new('ShaderNodeMapping'); map_.inputs['Scale'].default_value = (1, 1, 1)
    l.new(tc.outputs['Object'], map_.inputs['Vector']); l.new(map_.outputs['Vector'], br.inputs['Vector'])
    vs = n.new('ShaderNodeMapping'); vs.inputs['Scale'].default_value = (.6, 14, 1); l.new(tc.outputs['Object'], vs.inputs['Vector']); l.new(vs.outputs['Vector'], no.inputs['Vector'])
    l.new(br.outputs['Color'], mix.inputs[6]); l.new(no.outputs['Color'], mix.inputs[7]); l.new(mix.outputs[2], b.inputs['Base Color'])
    bu.inputs['Strength'].default_value = .25; l.new(br.outputs['Fac'], bu.inputs['Height']); l.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m
def marmol(nombre, base='#f1efea', vena='#8d8a86'):
    m = mat(nombre, base, rug=.12, coat=.3); n, l = nodos(m); b = n['Principled BSDF']
    no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 12; no.inputs['Distortion'].default_value = 4.
    cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .46; cr.color_ramp.elements[0].color = (*srgb(vena), 1)
    cr.color_ramp.elements[1].position = .52; cr.color_ramp.elements[1].color = (*srgb(base), 1)
    l.new(no.outputs['Fac'], cr.inputs['Fac']); l.new(cr.outputs['Color'], b.inputs['Base Color']); return m

if GRIS:
    ARC = mat('arcilla', '#b4b4b2', rug=.8); VID = mat('vidrio_g', '#e6e9eb', rug=.1, alfa=.07)
    def M(*a, **k): return VID if k.get('vidrio') else ARC
else:
    TAB = {'pared': mat('pared', '#ece7df', .85), 'canto': mat('canto', '#f4f2ee', .7), 'piso': madera_piso(),
           'deck': mat('deck', '#6e5440', .6), 'negro': mat('negro', '#1b1c1e', .35, .6), 'vidrio': mat('vidrio', '#cfe3ea', .03, alfa=.14),
           'marmol': marmol('marmol'), 'marmol_n': marmol('marmol_n', '#24262a', '#6b6f75'), 'nogal': mat('nogal', '#4a3020', .45, coat=.2),
           'roble': mat('roble', '#b08458', .45), 'tela': mat('tela', '#e9e4da', .95), 'tela2': mat('tela2', '#cfc6b8', .95),
           'agua': mat('agua', '#2f8f8a', .9), 'blanco': mat('blanco', '#f6f5f2', .6), 'cama': mat('cama', '#f2efe9', .9),
           'gris_tela': mat('gris_tela', '#8b8c8e', .95), 'hoja': mat('hoja', '#3f6b3a', .7), 'hoja2': mat('hoja2', '#577f45', .7), 'tronco': mat('tronco', '#7a6650', .9),
           'maceta': mat('maceta', '#d8d2c8', .7), 'laton': mat('laton', '#c9a46a', .3, .9),
           'luz': mat('luz', '#fff1d6', .5, emis='#ffd9a0', fuerza=6.), 'tv': mat('tv', '#0b0c0e', .15, .2),
           'arte1': mat('arte1', '#2f8f8a', .8), 'arte2': mat('arte2', '#e2c9a6', .8)}
    def M(k='pared', **kw): return TAB['vidrio'] if kw.get('vidrio') else TAB[k]

def caja(sx, sy, sz, x, y, z, m, bisel=.012, rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + sz / 2)); o = bpy.context.object
    o.scale = (sx, sy, sz); o.rotation_euler.z = rot; bpy.ops.object.transform_apply(scale=True)
    if bisel > 0 and min(sx, sy, sz) > bisel * 3:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bisel; b.segments = 2; b.limit_method = 'ANGLE'
    o.data.materials.append(m); return o
def cil(r, h, x, y, z, m, v=40):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(x, y, z + h / 2), vertices=v); o = bpy.context.object
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def bola(r, x, y, z, m, esc=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r, location=(x, y, z), subdivisions=3); o = bpy.context.object
    o.scale = esc; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

H, T = 2.8, .16                 # alto y grosor de paredes
# ---------- losa y piso ----------
for (x0, y0, x1, y1) in [(0, 0, 15, 8.5), (0, 8.5, 6.5, 14.5)]:
    caja(x1 - x0 + .3, y1 - y0 + .3, .32, (x0 + x1) / 2, (y0 + y1) / 2, -.34, M('canto'), bisel=.0)
    caja(x1 - x0, y1 - y0, .02, (x0 + x1) / 2, (y0 + y1) / 2, -.02, M('piso'), bisel=0)
caja(15.3, 1.9, .3, 7.5, -.95, -.34, M('canto'), bisel=0)                     # terraza
caja(15, 1.75, .02, 7.5, -.88, -.04, M('deck'), bisel=0)
# ---------- paredes macizas (atrás e izquierda) ----------
def pared(x0, y0, x1, y1, huecos=()):
    """Pared recta con huecos de puerta [(desde, hasta)] medidos sobre su largo."""
    L = math.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / L, (y1 - y0) / L; cortes = [0] + [c for h in huecos for c in h] + [L]
    for i in range(0, len(cortes), 2):
        a_, b_ = cortes[i], cortes[i + 1]
        if b_ - a_ < .01: continue
        cx, cy = x0 + dx * (a_ + b_) / 2, y0 + dy * (a_ + b_) / 2
        caja((b_ - a_) if dx else T, (b_ - a_) if dy else T, H, cx, cy, 0, M('pared'), bisel=.004)
    for h in huecos:                                                           # dintel sobre la puerta
        cx, cy = x0 + dx * (h[0] + h[1]) / 2, y0 + dy * (h[0] + h[1]) / 2
        caja((h[1] - h[0]) if dx else T, (h[1] - h[0]) if dy else T, .5, cx, cy, H - .5, M('pared'), bisel=.004)
pared(0, 0, 0, 14.5)                       # oeste
pared(0, 14.5, 6.5, 14.5)                  # norte del ala
pared(6.5, 8.5, 6.5, 14.5)                 # este del ala
pared(6.5, 8.5, 15, 8.5)                   # norte del salón (cocina)
pared(0, 8.5, 6.5, 8.5, huecos=[(2.2, 3.1), (4.3, 5.2)])   # puertas de los cuartos
pared(3.25, 8.5, 3.25, 14.5)               # entre cuartos
# ---------- fachada de vidrio (frente y derecha) con marcos negros ----------
def ventanal(x0, y0, x1, y1, cada=1.5):
    L = math.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / L, (y1 - y0) / L
    caja(L if dx else .03, L if dy else .03, H - .1, (x0 + x1) / 2, (y0 + y1) / 2, .05, M(vidrio=True), bisel=0)
    n = int(L / cada)
    for i in range(n + 1):
        t = i * L / n; caja(.06, .06, H, x0 + dx * t, y0 + dy * t, 0, M('negro'), bisel=.008)
    for z in (0, H - .06): caja(L if dx else .06, L if dy else .06, .06, (x0 + x1) / 2, (y0 + y1) / 2, z, M('negro'), bisel=.008)
ventanal(0, 0, 15, 0); ventanal(15, 0, 15, 8.5)
def baranda(x0, y0, x1, y1):
    L = math.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / L, (y1 - y0) / L
    caja(L if dx else .025, L if dy else .025, 1.0, (x0 + x1) / 2, (y0 + y1) / 2, 0, M(vidrio=True), bisel=0)
    caja(L if dx else .05, L if dy else .05, .05, (x0 + x1) / 2, (y0 + y1) / 2, 1.0, M('negro'), bisel=.01)
    for i in range(int(L / 1.5) + 1):
        t = min(L, i * 1.5); caja(.05, .05, 1.0, x0 + dx * t, y0 + dy * t, 0, M('negro'), bisel=.008)
baranda(0, -1.82, 15, -1.82); baranda(15, -1.82, 15, 0); baranda(0, -1.82, 0, 0)
# ---------- mobiliario ----------
def planta(x, y, s=1.):
    cil(.28 * s, .5 * s, x, y, 0, M('maceta'))
    for i in range(7):
        ang = i * 2.4; r = .18 * s
        bola(.32 * s, x + math.cos(ang) * r, y + math.sin(ang) * r, (.8 + .12 * (i % 3)) * s + .2 * s * (i / 7), M('hoja' if i % 2 else 'hoja2'), (1, 1, 1.5))
def lampara(x, y, z=.55):
    cil(.05, z, x, y, 0, M('laton')); cil(.16, .2, x, y, z, M('luz'))
    if not GRIS:
        bpy.ops.object.light_add(type='POINT', location=(x, y, z + .1)); L = bpy.context.object; L.data.energy = 35; L.data.color = srgb('#ffc98a'); L.data.shadow_soft_size = .15
def cama(x, y, rot):
    import mathutils
    def p(dx, dy):
        v = mathutils.Vector((dx, dy)); v.rotate(mathutils.Matrix.Rotation(rot, 2)); return x + v.x, y + v.y
    def c(sx, sy, sz, dx, dy, z, m, b=.03):
        px, py = p(dx, dy); caja(sx, sy, sz, px, py, z, m, bisel=b, rot=rot)
    c(1.8, 2.15, .28, 0, 0, 0, M('nogal'))
    c(1.7, 2.0, .24, 0, .02, .28, M('cama'), .06)
    c(1.72, 1.2, .06, 0, -.35, .5, M('gris_tela'), .03)
    c(1.9, .1, 1.0, 0, 1.12, 0, M('nogal'))
    for dx in (-.42, .42): c(.62, .32, .16, dx, .78, .52, M('blanco'), .06)
    c(.55, .32, .14, 0, .55, .52, M('agua'), .05)
    for dx in (-1.25, 1.25):
        c(.5, .42, .5, dx, .85, 0, M('nogal')); px, py = p(dx, .85); lampara(px, py, .5 + .02)
    c(2.6, 1.9, .015, 0, -.6, 0, M('tela2'), 0)
cama(1.62, 11.6, -math.pi / 2)            # cuarto 1: cabecera en la pared oeste
cama(4.88, 13.2, 0)                       # cuarto 2: cabecera en la pared norte
caja(1.6, .6, 2.2, 4.88, 8.9, 0, M('roble'), .01); caja(.06, .5, 2.2, .3, 9.6, 0, M('roble'), 0)
caja(1.4, .6, 2.2, 1.0, 14.15, 0, M('roble'), .01)
planta(2.8, 14.0, .8); planta(6.0, 9.2, .8)
# cocina: muebles bajos, encimera de mármol, columna alta, isla con banquetas y lámparas colgantes
caja(5.6, .62, .88, 11.4, 8.12, 0, M('nogal')); caja(5.64, .66, .05, 11.4, 8.12, .88, M('marmol'), .01)
caja(1.4, .62, 2.4, 14.2, 8.12, 0, M('nogal')); caja(4.0, .36, .55, 11.0, 8.25, 1.65, M('nogal'))
caja(.75, .05, .45, 9.0, 8.4, .93, M('marmol_n'), 0)
caja(3.0, 1.0, .9, 11.0, 6.3, 0, M('nogal')); caja(3.2, 1.15, .06, 11.0, 6.3, .9, M('marmol'), .015)
for i in range(4):
    x = 9.85 + i * .77; cil(.03, .72, x, 5.45, 0, M('negro')); cil(.21, .06, x, 5.45, .72, M('tela2')); cil(.2, .02, x, 5.45, 0, M('negro'))
for x in (10.2, 11.0, 11.8):
    cil(.006, 1.0, x, 6.3, 1.8, M('negro')); bola(.13, x, 6.3, 1.75, M('luz'))
    if not GRIS:
        bpy.ops.object.light_add(type='POINT', location=(x, 6.3, 1.6)); L = bpy.context.object; L.data.energy = 30; L.data.color = srgb('#ffcf96')
# comedor
caja(2.2, 1.0, .05, 4.3, 5.6, .74, M('roble'), .015); caja(.08, .7, .74, 3.4, 5.6, 0, M('negro'), 0); caja(.08, .7, .74, 5.2, 5.6, 0, M('negro'), 0)
for dx in (-.7, 0, .7):
    for s in (-1, 1):
        y = 5.6 + s * .78; caja(.45, .45, .45, 4.3 + dx, y, 0, M('tela2'), .04); caja(.45, .06, .45, 4.3 + dx, y + s * .2, .45, M('tela2'), .02)
caja(3.0, 1.8, .015, 4.3, 5.6, 0, M('tela'), 0)
for x in (3.9, 4.7): cil(.005, 1.2, x, 5.6, 1.6, M('negro')); bola(.18, x, 5.6, 1.6, M('luz'), (1, 1, .55))
# sala: sofá en L, mesa de centro de mármol negro, butacas, alfombra, mueble de TV en la pared oeste
caja(5.4, 3.8, .015, 10.8, 2.55, 0, M('tela'), 0)
def sofa(x0, y0, x1, y1, fondo, frente):          # tramo recto de sofá; frente = dirección hacia donde mira (dx, dy)
    L = math.hypot(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hz = abs(x1 - x0) > abs(y1 - y0)
    sx, sy = (L, fondo) if hz else (fondo, L)
    caja(sx, sy, .42, cx, cy, 0, M('tela'), .05)
    bx, by = cx - frente[0] * (fondo / 2 - .1), cy - frente[1] * (fondo / 2 - .1)
    caja(sx if hz else .22, .22 if hz else sy, .42, bx, by, .42, M('tela'), .06)
    for i in range(3):
        t = (i + .5) / 3; px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        caja(.42 if hz else .14, .14 if hz else .42, .38, px - frente[0] * (fondo / 2 - .3), py - frente[1] * (fondo / 2 - .3), .42, M('agua' if i == 1 else 'tela2'), .06)
sofa(8.9, 4.0, 12.6, 4.0, 1.0, (0, -1)); sofa(12.6, 2.2, 12.6, 4.5, 1.0, (-1, 0))
caja(1.5, .9, .36, 10.6, 2.6, 0, M('marmol_n'), .03)
for x in (9.6, 11.4):
    caja(.85, .8, .4, x, .95, 0, M('tela2'), .05); caja(.85, .16, .4, x, .62, .4, M('tela2'), .05)
caja(.4, 2.6, .5, 8.2, 2.5, 0, M('nogal')); caja(.05, 1.9, 1.08, 8.4, 2.5, .95, M('tv'), 0)
for y, m in ((10.8, 'arte1'), (12.3, 'arte2')): caja(.03, .9, 1.1, .1, y + 0, 1.2, M(m), 0)   # cuadros en el cuarto 1
planta(14.4, .5, 1.1); planta(7.4, 7.6, 1.0); planta(.6, .6, 1.0); planta(14.4, 7.4, .9)
# escritorio
caja(1.5, .7, .04, 1.4, 2.0, .74, M('roble'), .01); caja(.05, .6, .74, .7, 2.0, 0, M('negro'), 0); caja(.05, .6, .74, 2.1, 2.0, 0, M('negro'), 0)
caja(.5, .5, .45, 1.4, 1.4, 0, M('tela2'), .04); lampara(.85, 2.1, .78)
# terraza: tumbonas, mesita y plantas
for x in (11.4, 13.2):
    caja(.7, 1.6, .3, x, -.95, 0, M('blanco'), .04); caja(.7, .5, .35, x, -.45, .3, M('blanco'), .04)
caja(.45, .45, .4, 12.3, -.95, 0, M('roble'), .02)
planta(14.5, -1.4, .9); planta(.5, -1.4, .9); planta(7.5, -1.4, .7)
caja(2.2, .9, .4, 4.0, -.95, 0, M('tela'), .05); caja(2.2, .2, .4, 4.0, -1.35, .4, M('tela'), .05)
# ---------- detalles ----------
def palma(x, y, h=3.2, s=1.):
    for i in range(6): cil(.11 - i * .008, h / 6 + .02, x + .04 * i * s, y, i * h / 6, M('tronco') if not GRIS else M())
    for k in range(9):
        ang = k * 2 * math.pi / 9; dx, dy = math.cos(ang), math.sin(ang)
        o = bola(.5, x + .24 * s + dx * .75, y + dy * .75, h + .05 - .25 * (k % 2), M('hoja' if k % 2 else 'hoja2'), (1.7, .28, .05))
        o.rotation_euler = (0, math.radians(18), ang)
cil(.35, .45, 14.3, -1.3, 0, M('maceta')); palma(14.3, -1.3, 3.0)
cil(.35, .45, .7, -1.3, 0, M('maceta')); palma(.7, -1.3, 2.6)
caja(5.6, .02, .62, 11.4, 8.42, .93, M('marmol'), 0)                                  # salpicadero de mármol
for i in range(12): caja(.06, .2, 2.1, 7.95, 1.35 + i * .2, .4, M('roble'), 0)       # listones de madera tras la TV
caja(.03, 1.3, .9, .1, 4.6, 1.3, M('arte2'), 0); caja(.03, .8, .9, .1, 6.0, 1.3, M('arte1'), 0)   # cuadros sala
cil(.02, 1.6, 13.3, 4.65, 0, M('laton')); cil(.22, .3, 13.3, 4.65, 1.5, M('luz'))                    # lámpara de pie
caja(.36, 1.4, 1.9, .2, 3.6, 0, M('nogal'), .01)                                       # librero
for j in range(4):
    for i in range(5): caja(.24, .05 + .02 * (i % 2), .26 + .04 * (i % 3), .22, 3.05 + i * .1 + j * .03, .25 + j * .42, M('agua' if (i + j) % 4 == 0 else 'tela2' if i % 2 else 'nogal'), 0)
caja(.5, .35, .08, 10.4, 2.5, .36, M('agua'), .01); caja(.4, .3, .05, 10.45, 2.5, .44, M('tela2'), .01)  # libros en la mesa
cil(.12, .3, 11.6, 6.3, .96, M('blanco')); bola(.16, 11.6, 6.3, 1.32, M('hoja2'), (1, 1, .8))           # florero en la isla
cil(.2, .06, 4.3, 5.6, .79, M('blanco'))                                                # frutero comedor
caja(1.0, .12, .5, 9.0, 4.45, .55, M('agua'), .02)                                      # manta sobre el sofá
# ---------- mundo, luces y cámara ----------
W = bpy.data.worlds.new('m'); S.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']
if GRIS:
    bg.inputs['Color'].default_value = (*srgb('#f4f4f2'), 1); bg.inputs['Strength'].default_value = .55
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(35), math.radians(10), math.radians(30))); sol = bpy.context.object
    sol.data.energy = 3.2; sol.data.angle = math.radians(8)
else:
    n, l = W.node_tree.nodes, W.node_tree.links; g = n.new('ShaderNodeTexGradient'); tc = n.new('ShaderNodeTexCoord'); cr = n.new('ShaderNodeValToRGB')
    mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.radians(90), 0)
    l.new(tc.outputs['Generated'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], g.inputs['Vector']); l.new(g.outputs['Fac'], cr.inputs['Fac'])
    cr.color_ramp.elements[0].color = (*srgb('#0b1424'), 1); cr.color_ramp.elements[1].color = (*srgb('#24395a'), 1)
    l.new(cr.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .9
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(38), math.radians(8), math.radians(35))); sol = bpy.context.object
    sol.data.energy = 1.1; sol.data.color = srgb('#bcd0ff'); sol.data.angle = math.radians(15)
    bpy.ops.object.light_add(type='AREA', location=(7.5, 6.5, 6.5)); ar = bpy.context.object; ar.data.shape = 'RECTANGLE'
    ar.data.size, ar.data.size_y = 15, 13; ar.data.energy = 2600; ar.data.color = srgb('#ffe2bd')
    try: ar.visible_camera = False
    except Exception: pass
cam_d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_d); S.collection.objects.link(cam); S.camera = cam
diana = bpy.data.objects.new('diana', None); S.collection.objects.link(diana)
tr = cam.constraints.new('TRACK_TO'); tr.target = diana; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
FR = []
if A.animar:                                    # recorrido: vuelo alrededor y entrada a la sala
    S.render.fps = 24; S.frame_start, S.frame_end = 1, 300; cam_d.lens = 22
    claves = [(1, (-7, -15, 25), (7.5, 6.5, 0)), (90, (7.5, -19, 17), (7.5, 5.5, 0)), (180, (21, -10, 11), (8.5, 5.5, 0)),
              (300, (14.2, -1.2, 4.6), (10.4, 5.6, .7))]
    for f, loc, mira in claves:
        cam.location = loc; diana.location = mira
        cam.keyframe_insert('location', frame=f); diana.keyframe_insert('location', frame=f)
    S.cycles.max_bounces = 4
    f0, f1 = (map(int, A.frames.split('-')) if '-' in A.frames else (int(A.frames),) * 2) if A.frames else (1, 300)
    FR = list(range(f0, f1 + 1))
else:
    cam_d.lens = 38; cam.location = (21.5, -12.5, 23.5); diana.location = (7.2, 5.6, -.6)
    if A.alto and A.alto > A.res: cam_d.lens = 28
R.film_transparent = True; R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGBA'
from PIL import Image, ImageDraw, ImageFilter
def fondo_de(w, h):
    c0, c1 = ((246, 246, 244), (226, 227, 228)) if GRIS else ((40, 60, 96), (9, 15, 28))
    f = Image.new('RGB', (w, h), c1); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).ellipse((-w * .15, -h * .25, w * 1.15, h * 1.25), fill=255)
    f.paste(Image.new('RGB', (w, h), c0), (0, 0), m.filter(ImageFilter.GaussianBlur(w // 5))); return f.convert('RGBA')
def componer(png, jpg, fondo):
    im = Image.open(png).convert('RGBA'); f = fondo.copy(); f.alpha_composite(im); f.convert('RGB').save(jpg, quality=93); os.remove(png)
if A.animar:
    carpeta = A.salida or os.path.join(RAIZ, 'out', 'apartamento', 'recorrido'); os.makedirs(carpeta, exist_ok=True)
    fondo = fondo_de(R.resolution_x, R.resolution_y)
    for f in FR:
        jpg = os.path.join(carpeta, f'f_{f:04d}.jpg')
        if os.path.exists(jpg): continue
        S.frame_set(f); png = os.path.join(carpeta, f'f_{f:04d}.png'); R.filepath = png
        bpy.ops.render.render(write_still=True); componer(png, jpg, fondo); print('cuadro', f, flush=True)
    print('listo', carpeta)
else:
    os.makedirs(os.path.dirname(SAL), exist_ok=True); PNG = os.path.splitext(SAL)[0] + '.png'; R.filepath = PNG
    bpy.ops.render.render(write_still=True); componer(PNG, SAL, fondo_de(R.resolution_x, R.resolution_y)); print('listo', SAL)
