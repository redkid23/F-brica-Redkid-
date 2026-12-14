# Escena "cromo_sellos" (225 frames, 7.5 s @30fps).
#   1-120   pulido y re-cromado: el vástago gira en el torno, el cabezal pulidor lo recorre y deja espejo detrás.
#   121-225 sellos nuevos: macro del pistón; salen los sellos viejos, entran y asientan los naranjas.
# Uso: /opt/bpyenv/bin/python tools/taller3d/escena_cromo_sellos.py -- --prueba --frames 60
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
from comun import *
from mathutils import Matrix

N, CORTE = 225, 120
A = args(); S = nueva_escena(N, A)
random.seed(7)
PI = math.pi

# ---------- utilidades locales ----------
def vacio(nombre, loc=(0, 0, 0), rot=(0, 0, 0), padre=None):
    e = bpy.data.objects.new(nombre, None); S.collection.objects.link(e)
    e.location = loc; e.rotation_euler = rot
    if padre: e.parent = padre
    return e
def colgar(padre, *objs):
    for o in objs: o.parent = padre
    return objs[0] if len(objs) == 1 else objs
def origen_cero(o):
    """Lleva el origen del objeto a (0,0,0) sin moverlo (para coordenadas 'Object' útiles)."""
    o.data.transform(Matrix.Translation(o.location)); o.location = (0, 0, 0); return o
def interp(o, ruta, tipo):
    for fc in fcs(o):
        if fc.data_path == ruta:
            for k in fc.keyframe_points: k.interpolation = tipo
def visible(objs, desde, hasta):
    """Visible en render solo entre los frames [desde, hasta]."""
    for o in objs:
        for f, h in ((desde - 1, True), (desde, False), (hasta, False), (hasta + 1, True)):
            if 0 <= f <= N + 1: o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
def nuevos(antes): return [o for o in bpy.data.objects if o.name not in antes]
def anillo_x(R, r, x, m, padre):
    """Toro con eje a lo largo de X (padre = vacío con Y girado 90°)."""
    t = toro(R, r, x, m); t.parent = padre; return t
def mat_copia(m, nombre):
    c = m.copy(); c.name = nombre; return c

# =====================================================================
# PARTE 1 — torno: vástago girando, cabezal pulidor que viaja
# =====================================================================
antes = {o.name for o in bpy.data.objects}
X0, X1 = -1.35, 1.25                         # recorrido del cabezal (x mundial)
def hx(f): return X0 + (min(max(f, 1), CORTE) - 1) / (CORTE - 1) * (X1 - X0)
PISO1 = -1.8

# material mezcla rayado -> espejo con borde animado a lo largo del eje del vástago
mp = mat_copia(M['cromo_rayado'], 'cromo_pulido'); nt = mp.node_tree
b1 = nt.nodes['Principled BSDF']; sal = nt.nodes['Material Output']
b2 = nt.nodes.new('ShaderNodeBsdfPrincipled')
b2.inputs['Base Color'].default_value = M['cromo'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
b2.inputs['Metallic'].default_value = 1; b2.inputs['Roughness'].default_value = .03
mz = nt.nodes.new('ShaderNodeMixShader'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
borde = nt.nodes.new('ShaderNodeValue'); resta_ = nt.nodes.new('ShaderNodeMath'); resta_.operation = 'SUBTRACT'
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value = -.05, .05
mr.inputs[3].default_value, mr.inputs[4].default_value = 1, 0
nt.links.new(tc.outputs['Object'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], resta_.inputs[0]); nt.links.new(borde.outputs[0], resta_.inputs[1])
nt.links.new(resta_.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], mz.inputs[0])
nt.links.new(b1.outputs[0], mz.inputs[1]); nt.links.new(b2.outputs[0], mz.inputs[2]); nt.links.new(mz.outputs[0], sal.inputs['Surface'])
# el borde sigue al cabezal (un poco por detrás del centro de la rueda)
animar(borde.outputs[0], 'default_value', [(1, X0 - .06), (CORTE, X1 - .06)], interp='LINEAR')

# ejes: 'eje' convierte Z local en X mundial; 'husillo' gira con el plato
eje = vacio('eje', rot=(0, PI / 2, 0))
husillo = vacio('husillo', padre=eje)
animar(husillo, 'rotation_euler', [(1, (0, 0, 0)), (CORTE + 2, (0, 0, -2 * PI * (CORTE + 1) / 70))], interp='LINEAR')

# vástago (x de -1.9 a 1.6), plato de 3 garras, punto giratorio
vas = origen_cero(cil(.2, 3.5, -1.9, mp, v=160, bisel=.02)); colgar(husillo, vas)
gir = [cil(.5, .22, -2.15, M['oscuro'], bisel=.015), cil(.56, .08, -2.23, M['oscuro'], bisel=.01),
       cil(.24, .03, -1.95, M['acero'], bisel=.006)]
for k in range(3):
    a = k * 2 * PI / 3
    for r0, r1, z0, z1 in ((.2, .44, -1.93, -1.8), (.2, .32, -1.8, -1.72)):      # garra escalonada
        g = caja(r1 - r0, .11, z1 - z0, m=M['acero'], bisel=.008); rm = (r0 + r1) / 2
        g.location = (rm * math.cos(a), rm * math.sin(a), (z0 + z1) / 2); g.rotation_euler.z = a; gir.append(g)
    for rr in (.36, .26):                                                         # tornillos de la garra
        t = cil(.022, .02, -1.72 if rr < .3 else -1.8, M['oscuro'], v=6, bisel=0); t.location.x, t.location.y = rr * math.cos(a), rr * math.sin(a)
        if rr < .3: t.location.z = -1.72
        gir.append(t)
    h = cil(.035, .02, -1.94, M['goma'], v=32, bisel=0); b_ = a + PI / 3                # alojamiento de la llave
    h.location.x, h.location.y = .42 * math.cos(b_), .42 * math.sin(b_); gir.append(h)
gir += [cil(.005, .2, 1.57, M['acero'], r2=.09, bisel=.004), cil(.13, .2, 1.77, M['oscuro'], bisel=.01)]
colgar(husillo, *gir)
# contrapunto fijo: pínola, cuerpo, volante
fij = [cil(.11, .5, 1.97, M['cepillado'], bisel=.008), cil(.2, .45, 2.3, M['pintura'], bisel=.02),
       toro(.2, .018, 3.05, M['acero']), cil(.05, .14, 2.92, M['oscuro'], bisel=.006)]
colgar(eje, *fij)
for k in range(3):                                                                  # rayos del volante
    r = caja(.02, .2, .02, m=M['acero'], bisel=.004); a = k * 2 * PI / 3
    r.location = (.1 * math.cos(a), .1 * math.sin(a), 3.05); r.rotation_euler.z = a + PI / 2; r.parent = eje
caja(.6, .7, .55, 2.55, 0, -.36, M['pintura'], .03)                                 # base del contrapunto
# cabezal fijo (bancada izquierda), bancada, guías y patas
caja(1.1, 1.25, 1.35, -2.82, 0, .05, M['pintura'], .04)
cil(.3, .05, -2.28, M['oscuro'], bisel=.01, rot=(0, PI / 2, 0)).location = (-2.255, 0, 0)
caja(6.6, 1.0, .32, -.15, 0, -.79, M['oscuro'], .02)
for y in (-.3, .3): caja(6.4, .13, .06, -.15, y, -.6, M['cepillado'], .008)
caja(6.4, .05, .05, -.15, -.5, -.74, M['cepillado'], .005)                          # cremallera
for x in (-2.75, 2.45): caja(.8, .85, -.95 - PISO1, x, 0, (PISO1 - .95) / 2, M['oscuro'], .02)

# cabezal pulidor (viaja en X)
cab = vacio('cabezal', loc=(X0, 0, 0))
animar(cab, 'location', [(1, (X0, 0, 0)), (CORTE, (X1, 0, 0))], interp='LINEAR')
WC = (0, .34, .34)                                                                  # centro de la rueda (local)
pc = [caja(.55, 1.4, .12, 0, .25, -.51, M['oscuro'], .015),                         # carro
      caja(.3, .3, 1.15, 0, .82, .07, M['oscuro'], .02),                            # columna
      caja(.36, .12, .16, 0, -.48, -.6, M['oscuro'], .01)]                          # delantal
hv = toro(.1, .011, 0, M['acero']); hv.rotation_euler.x = PI / 2; hv.location = (0, -.58, -.6); pc.append(hv)
pc.append(cil(.025, .06, 0, M['acero'], bisel=0, rot=(PI / 2, 0, 0))); pc[-1].location = (0, -.56, -.6)
mot = cil(.17, .46, -.23, M['pintura'], bisel=.02, rot=(0, PI / 2, 0)); mot.location = (0, .9, .5); pc.append(mot)
for xx in (-.16, -.08, 0, .08, .16): pc.append(toro(.172, .008, 0, M['oscuro'])); pc[-1].rotation_euler.y = PI / 2; pc[-1].location = (xx, .9, .5)
dy, dz = .9 - WC[1], .5 - WC[2]; lg = math.hypot(dy, dz)
gc = caja(.06, lg + .2, .18, .2, (WC[1] + .9) / 2, (WC[2] + .5) / 2, M['oscuro'], .03); gc.rotation_euler.x = math.atan2(dz, dy); pc.append(gc)
# guarda de la rueda: cáscara cortada por el plano que mira al vástago
gd = cil(.35, .17, -.085, M['pintura'], bisel=0, rot=(0, PI / 2, 0)); gd.location = WC
hueco = cil(.32, .13, -.065, bisel=0, rot=(0, PI / 2, 0)); hueco.location = WC; restar(gd, hueco)
d = (-math.sqrt(.5), -math.sqrt(.5))
cort = caja(.5, 1.2, 1.2, 0, WC[1] + d[0] * .6, WC[2] + d[1] * .6, bisel=0); cort.rotation_euler.x = math.atan2(d[1], d[0]) - PI / 2
restar(gd, cort); suave(gd, .006); pc.append(gd)
colgar(cab, *pc)
# rueda de paño (gira rápido)
rueda = vacio('rueda', loc=WC, padre=cab)
animar(rueda, 'rotation_euler', [(1, (0, 0, 0)), (CORTE + 2, (-2 * PI * (CORTE + 1) / 5.5, 0, 0))], interp='LINEAR')
pano = mat('pano', '#8a877f', 0, .9); textura(pano, 300, .35, (.75, 1)); suciedad(pano, '#3b3a36', 9, .5, .95)
rd = []
for i, (x, r) in enumerate(((-.04, .275), (-.013, .28), (.013, .277), (.04, .28))):
    rd.append(cil(r, .026, -.013, pano, v=96, bisel=.01, rot=(0, PI / 2, 0))); rd[-1].location.x = x
for x in (-.062, .062): rd.append(cil(.09, .012, -.006, M['acero'], bisel=.003, rot=(0, PI / 2, 0))); rd[-1].location.x = x
rd.append(cil(.035, .5, -.08, M['acero'], bisel=.004, rot=(0, PI / 2, 0))); rd[-1].location.x = .2
rd.append(tuerca(.05, .03, 0, 0, -.015)); rd[-1].rotation_euler = (0, PI / 2, 0); rd[-1].location.x = -.08
colgar(rueda, *rd)

# chispas: bolitas emisivas diminutas; el desenfoque de movimiento las vuelve trazos
CONT = (math.sqrt(.5) * .2, math.sqrt(.5) * .2)                                    # punto de contacto (y,z)
nar2 = mat('chispa', NAR, 0, .5, emis='#ffb066', emis_f=40)
chispas = []
for i in range(42):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=.008); c = bpy.context.object
    c.data.materials.append(nar2); c.visible_shadow = False; chispas.append(c)
    f = 1 - random.randint(0, 10)
    while f <= CORTE + 1:
        vida = random.randint(4, 9); v = random.uniform(.07, .14)
        dirc = Vector((random.uniform(-.15, .15), -.8 + random.uniform(-.1, .1), .6 + random.uniform(-.15, .12))).normalized() * v
        org = Vector((hx(f) + random.uniform(-.04, .04), CONT[0], CONT[1]))
        for t in range(vida + 1):
            ff = f + t
            if 1 <= ff <= CORTE + 1:
                c.location = org + dirc * t + Vector((0, 0, -.0045 * t * t)); c.keyframe_insert('location', frame=ff)
                s = 0 if t == vida else 1 - .6 * t / vida; c.scale = (s, s, s); c.keyframe_insert('scale', frame=ff)
        f += vida + random.randint(0, 3)
    interp(c, 'scale', 'CONSTANT'); interp(c, 'location', 'LINEAR')
# punto caliente + luz parpadeante en el contacto
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.012); hot = bpy.context.object
hot.data.materials.append(nar2); hot.visible_shadow = False; hot.location = (0, CONT[0] + .005, CONT[1] + .005); hot.parent = cab
lc = bpy.data.lights.new('chispazo', 'POINT'); lc.color = srgb(NAR); lc.shadow_soft_size = .03
lco = bpy.data.objects.new('chispazo', lc); S.collection.objects.link(lco); lco.location = (0, CONT[0] - .06, CONT[1] + .03); lco.parent = cab
for f in range(1, CORTE + 2, 2): lc.energy = random.uniform(5, 11); lc.keyframe_insert('energy', frame=f)

# luces de la parte 1 (tiras largas paralelas al vástago = brillos largos en el cromo)
luz('p1_clave', (-2.2, -3, 2.4), 2.2, 220, mira=(0, 0, 0))
luz('p1_tira_sup', (0, -1.1, 1.7), 9, 260, '#e8eef5', mira=(0, 0, 0), sy=.22)
luz('p1_tira_inf', (0, -1.6, -.7), 9, 50, '#dfe8f2', mira=(0, 0, 0), sy=.15)
luz('p1_contra', (0, 3, 1.4), 9, 380, '#9fb8d0', mira=(0, 0, 0), sy=.6)
luz('p1_calida', (2.5, -1.5, .6), .4, 60, '#ffe2c4', mira=(0, 0, 0), sy=3)
PARTE1 = nuevos(antes)

# =====================================================================
# PARTE 2 — macro del pistón: sellos viejos fuera, sellos nuevos dentro
# =====================================================================
antes = {o.name for o in bpy.data.objects}
P = Vector((40, 0, 0)); PISO2 = -.55
p2 = vacio('p2', loc=P)
# pistón con dos ranuras (r fondo .377) y dos agujeros de llave en la cara superior
pis = cil(.41, .3, 0, M['acero'], v=160, bisel=0)
for zc in (.08, .22): restar(pis, tubo(.6, .377, .062, zc - .031, bisel=0, v=160))
for a in (0, PI): h = cil(.022, .1, .26, bisel=0, v=24); h.location.x, h.location.y = .29 * math.cos(a), .29 * math.sin(a); restar(pis, h)
b = pis.modifiers.new('bisel', 'BEVEL'); b.width = .01; b.segments = 3; b.limit_method = 'ANGLE'
pz = [pis,
      cil(.2, 2.6, .3, M['cromo'], v=160, bisel=.015),                              # vástago ya pulido
      cil(.145, .1, -.1, M['acero'], v=6, bisel=.008),                              # tuerca
      cil(.1, .07, -.165, M['cepillado'], v=48, bisel=.008),                        # punta roscada
      cil(.215, .02, .3, M['acero'], bisel=.004)]                                   # resalte
for k in range(14): pz.append(toro(.1, .006, -.16 + k * .0045, M['cepillado']))     # hilos de rosca
# prensaestopas (gland) con alojamiento del limpiador arriba
gl = tubo(.34, .206, .2, .62, M['oscuro'], bisel=0); restar(gl, cil(.245, .05, .785, bisel=0))
b = gl.modifiers.new('bisel', 'BEVEL'); b.width = .008; b.segments = 3; b.limit_method = 'ANGLE'
pz += [gl, toro(.34, .012, .67, M['goma'])]
colgar(p2, *pz)
sv = [toro(.405, .028, .22, M['sello_viejo']), toro(.405, .028, .08, M['sello_viejo'])]
for s in sv: s.scale.z = .85; s.parent = p2
sv[0].rotation_euler.z = .7

def sello_nuevo(R, r, nombre):
    m = mat_copia(M['sello'], nombre); t = toro(R, r, 0, m); t.parent = p2
    textura(m, 220, .015, (.42, .55)); return t, m.node_tree.nodes['Principled BSDF']
def pulso(bsdf, f):
    """Brillo naranja breve del sello al asentar."""
    bsdf.inputs['Emission Color'].default_value = (*srgb(NAR), 1)
    for ff, e in ((f - 1, 0), (f, 3.5), (f + 9, 0)): bsdf.inputs['Emission Strength'].default_value = e; bsdf.inputs['Emission Strength'].keyframe_insert('default_value', frame=ff)

E, EO = 'EXPO', 'EASE_OUT'
# sellos viejos: se expanden (salen de la ranura) y salen volando fuera de cuadro
for s, f0, z0, fin, rot in ((sv[0], 134, .22, (.9, -.6, 2.4), (1.1, .4, 1.6)), (sv[1], 141, .08, (-1.0, -.5, -2.0), (-.9, .5, -1.2))):
    sc = s.scale.copy()
    animar(s, 'location', [(CORTE, (0, 0, z0)), (f0, (0, 0, z0)), (f0 + 5, (0, 0, z0 + (.05 if z0 > .15 else -.05)))], interp=E, easing=EO)
    animar(s, 'scale', [(CORTE, tuple(sc)), (f0, tuple(sc)), (f0 + 5, (1.13, 1.13, .85))], interp=E, easing=EO)
    animar(s, 'location', [(f0 + 5, (0, 0, z0 + (.05 if z0 > .15 else -.05))), (f0 + 20, fin)], interp=E, easing='EASE_IN')
    animar(s, 'rotation_euler', [(f0 + 5, tuple(s.rotation_euler)), (f0 + 20, rot)], interp='BEZIER')

# sellos nuevos: llegan agrandados, se centran, deslizan a la ranura y encogen al asentar
SA, ba = sello_nuevo(.405, .028, 'sello_nuevo_inf')
SB, bb = sello_nuevo(.405, .028, 'sello_nuevo_sup')
SC, bc = sello_nuevo(.226, .02, 'limpiador_nuevo')
ASIENTA = {}
def llegar(s, b_, f0, desde, rot0, centro_z, ranura_z, nombre):
    g = 1.17
    s.location = desde; s.rotation_euler = rot0; s.scale = (g, g, g)
    for ff in (CORTE, f0): s.keyframe_insert('location', frame=ff); s.keyframe_insert('rotation_euler', frame=ff); s.keyframe_insert('scale', frame=ff)
    animar(s, 'location', [(f0, desde), (f0 + 11, (0, 0, centro_z)), (f0 + 17, (0, 0, ranura_z))], interp=E, easing=EO)
    animar(s, 'rotation_euler', [(f0, rot0), (f0 + 11, (0, 0, 0))], interp=E, easing=EO)
    fa = f0 + 21
    animar(s, 'scale', [(f0, (g, g, g)), (f0 + 17, (g, g, g)), (fa, (1, 1, 1))], interp=E, easing=EO)
    pulso(b_, fa); ASIENTA[nombre] = fa
    return fa
fa = llegar(SA, ba, 152, (-.9, -.5, -1.6), (-1.0, .3, 0), -.4, .08, 'sello inferior')
destello(fa, P + Vector((-.25, -.55, .08)), energia=25)
fb = llegar(SB, bb, 168, (.9, -.4, 2.2), (1.0, -.3, 0), 1.0, .22, 'sello superior')
destello(fb, P + Vector((.2, -.55, .22)), energia=25)
# limpiador del prensaestopas: baja por el vástago y se asienta
SC.location = (0, 0, 2.3); [SC.keyframe_insert('location', frame=ff) for ff in (CORTE, 190)]
animar(SC, 'location', [(190, (0, 0, 2.3)), (204, (0, 0, .818))], interp=E, easing=EO)
animar(SC, 'scale', [(CORTE, (1.1, 1.1, 1.1)), (200, (1.1, 1.1, 1.1)), (206, (1, 1, 1))], interp=E, easing=EO)
pulso(bc, 206); ASIENTA['limpiador'] = 206
destello(206, P + Vector((.15, -.6, .95)), energia=8)

# luces de la parte 2 (tiras verticales: brillos largos en el vástago de pie)
def luz2(n, loc, *a, mira=(0, 0, .35), **k): return luz(n, tuple(P + Vector(loc)), *a, mira=tuple(P + Vector(mira)), **k)
luz2('p2_clave', (-2.2, -2.6, 2.2), 2, 260)
luz2('p2_tira_izq', (-1.6, -.9, .6), .22, 160, '#e8eef5', sy=4)
luz2('p2_tira_der', (1.7, -.6, .5), .22, 110, '#ffe2c4', sy=4)
luz2('p2_contra', (0, 2.6, 1.6), 3, 420, '#9fb8d0')
luz2('p2_bajo', (.4, -1.8, -.5), 1.5, 40)
PARTE2 = nuevos(antes)

# =====================================================================
# cámara: sigue al cabezal (1-120), corte limpio a 120.5, órbita lenta del pistón (121-225)
# =====================================================================
def c1(f, dx, y, z, lens): return (f, (hx(f) + dx, y, z), (hx(f) + .1, .05, .1), lens)
def c2(f, ang, dist, z, lens):
    a = math.radians(ang); t = P + Vector((0, 0, .3))
    return (f, tuple(t + Vector((dist * math.sin(a), -dist * math.cos(a), z))), tuple(t), lens)
claves = [c1(1, -1.55, -2.1, .42, 44), c1(40, -1.45, -2.05, .38, 45), c1(80, -1.35, -2.0, .34, 46), c1(CORTE, -1.25, -1.95, .3, 47),
          c2(CORTE + .5, -48, 3.7, .75, 62), c2(170, -34, 3.45, .68, 63), c2(225, -18, 3.25, .62, 64)]
cam, mira = camara(claves, fstop=2.2)
for o, ruta in ((cam, 'location'), (mira, 'location')):
    for fc in fcs(o):
        for k in fc.keyframe_points:
            if abs(k.co[0] - CORTE) < .01: k.interpolation = 'CONSTANT'
for fc in fcs(cam.data):
    for k in fc.keyframe_points:
        if abs(k.co[0] - CORTE) < .01: k.interpolation = 'CONSTANT'
# f/2.2 en la parte 1 (fondo de campo corto), f/4 en el macro para leer las dos ranuras
for f, fs in ((CORTE, 2.2), (CORTE + .5, 4.0)): cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
for fc in fcs(cam.data):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if 'fstop' in fc.data_path else k.interpolation

# estudio: fondo azul acero que sigue a la cámara; piso de cada set
antes = {o.name for o in bpy.data.objects}
estudio(piso_z=PISO1, luces=False, brillo_fondo=.3)
piso1 = next(o for o in nuevos(antes) if o.data and o.data.materials and o.data.materials[0].name.startswith('piso'))
piso2 = piso1.copy(); S.collection.objects.link(piso2); piso2.location = (P.x, P.y, PISO2)
visible(PARTE1 + [piso1], 1, CORTE)
visible(PARTE2 + [piso2], CORTE + 1, N)
for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.name.startswith('destello')]: visible([o], CORTE + 1, N)

print('ASIENTAN:', ASIENTA)
render(A, 'cromo_sellos')
