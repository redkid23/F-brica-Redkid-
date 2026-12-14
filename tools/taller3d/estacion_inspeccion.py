# Estación del paseo: inspección del vástago (láser + reloj comparador) y bruñido del barril en corte, lado a lado.
#   prueba suelta: /opt/bpyenv/bin/python tools/taller3d/estacion_inspeccion.py -- --prueba --frames 60
# 240 cuadros (8 s), una sola toma continua:
#   1–120 inspección (mesa de granito a la izquierda, x≈-2.5): el láser recorre el vástago; en ~66 el rayón peor se enciende en rojo.
#   110–140 la cámara se desliza a la derecha hasta la bruñidora (x≈+2.5).
#   127–226 bruñido: el interior del barril pasa de oxidado a satinado con rayado cruzado.
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from comun import *
from comun import _n, _l

N = 240
XI, XH = -2.6, 2.5                # centros de la mesa de inspección y de la bruñidora (locales)
PZ = -0.45                        # altura de la superficie de trabajo (sobre las mesas; piso del taller en -2.92)
PISO = -2.92
X90 = (0, math.pi / 2, 0)         # rotación que pasa un eje Z a eje X

# ---------- utilidades locales ----------
def vacio(nombre, loc):
    e = bpy.data.objects.new(nombre, None); bpy.context.scene.collection.objects.link(e); e.location = loc; return e
def emparentar(objs, e):
    for o in objs: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
def colgar(antes, nombre, x):
    """Cuelga lo creado desde 'antes' (sin padre) de un vacío y lo mueve a x: cada montaje se arma centrado en 0."""
    g = grupo(nombre)
    for o in set(bpy.data.objects) - antes:
        if o is not g and o.parent is None: o.parent = g
    g.location.x = x; return g
def bisel(o, w=.008, seg=3):
    b = o.modifiers.new('bisel', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; return o
def liso(o, ang=30):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); o.select_set(False); return o
def vbloque(x, r, zc, ancho=.3, m=None):
    """Bloque en V de 90° (eje X) que apoya un cilindro de radio r con eje a altura zc."""
    top = zc - .42 * r; prof = max(.5, 2.4 * r)
    b = caja(ancho, prof, top - PZ, x, 0, (top + PZ) / 2, m or M['acero'], bisel=.006)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, zc - r * math.sqrt(2) + 1 / math.sqrt(2)), rotation=(math.pi / 4, 0, 0))
    c = bpy.context.object; c.scale = (ancho + .2, 1, 1); restar(b, c)
    return b
def emisivo(nombre, color, fuerza, alfa=1.):
    """Emisión pura (con transparencia opcional, para halos)."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = _n(m, 'ShaderNodeOutputMaterial'); e = _n(m, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(color), 1)
    e.inputs['Strength'].default_value = fuerza
    if alfa < 1:
        t = _n(m, 'ShaderNodeBsdfTransparent'); mx = _n(m, 'ShaderNodeMixShader'); mx.inputs[0].default_value = alfa
        _l(m, t.outputs[0], mx.inputs[1]); _l(m, e.outputs[0], mx.inputs[2]); _l(m, mx.outputs[0], o.inputs[0])
    else: _l(m, e.outputs[0], o.inputs[0])
    return m, e

def mesa(largo, fondo, y, cubierta):
    """Banco de taller de acero (patas azul acero, travesaños, repisa baja) con la cubierta arriba en z = PZ."""
    pata = M['pintura']; z_bajo = PZ - .14
    caja(largo, fondo, .14, 0, y, PZ - .07, cubierta, .012)                                   # cubierta
    caja(largo - .1, fondo - .1, .12, 0, y, z_bajo - .06, pata, .01)                          # bastidor
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * (largo / 2 - .16), y + sy * (fondo / 2 - .16)
            caja(.13, .13, z_bajo - .12 - (PISO + .05), px, py, (z_bajo - .12 + PISO + .05) / 2, pata, .008)
            cil(.09, .05, PISO, M['oscuro'], v=24, x=px, y=py, bisel=.006)                    # patas niveladoras
    caja(largo - .3, fondo - .3, .05, 0, y, PISO + .5, M['oscuro'], .006)                     # repisa baja
    for sy in (-1, 1): caja(largo - .3, .08, .08, 0, y + sy * (fondo / 2 - .16), PISO + .5, pata, .006)

def construir(O, f0):
    antes = set(bpy.data.objects)
    sc = bpy.context.scene

    # =====================================================================
    # MESA 1 — INSPECCIÓN DEL VÁSTAGO (armada en x=0, luego se mueve a XI)
    # =====================================================================
    a1 = set(bpy.data.objects)
    RV = .2; LV = 3.5
    # cromo gastado: copia de cromo_rayado con rayado menos exagerado
    CRV = M['cromo_rayado'].copy(); CRV.name = 'cromo_gastado'
    for nd in CRV.node_tree.nodes:
        if nd.type == 'MAP_RANGE': nd.inputs[3].default_value, nd.inputs[4].default_value = .07, .32
        if nd.type == 'BUMP': nd.inputs['Strength'].default_value = .04
        if nd.type == 'MAPPING': nd.inputs['Scale'].default_value = (1, 1, 1 / 12)
    vas = cil(RV, LV, -LV / 2, CRV, v=192, bisel=0, rot=X90)
    # rayones axiales: (ángulo alrededor del eje [0 = +Y, -90 = abajo], x0, x1, radio de la ranura)
    TH_PEOR = math.radians(-160)
    RAYAS = [(-160, .18, .78, .0075), (-150, -.95, -.55, .0035), (-172, -.3, -.05, .003), (-140, .95, 1.25, .004),
             (-128, -.2, .35, .0028), (-185, 1.05, 1.4, .003)]
    inserto = None
    for k, (th, x0, x1, rr) in enumerate(RAYAS):
        t = math.radians(th); y, z = (RV + rr * .25) * math.cos(t), (RV + rr * .25) * math.sin(t)
        c = cil(rr, x1 - x0, -(x1 - x0) / 2, v=12, bisel=0, rot=X90); c.location = ((x0 + x1) / 2, y, z)
        restar(vas, c)
        if k == 0:  # relleno oscuro dentro del rayón peor: es el que se enciende en rojo
            yi, zi = (RV - rr * .55) * math.cos(t), (RV - rr * .55) * math.sin(t)
            inserto = cil(rr * .8, x1 - x0 - .01, -(x1 - x0 - .01) / 2, v=12, bisel=0, rot=X90); inserto.location = ((x0 + x1) / 2, yi, zi)
    bisel(vas, .02, 4); liso(vas, 30)
    mr = M['rojo'].copy(); mr.name = 'rayon_rojo'; br = mr.node_tree.nodes['Principled BSDF']
    br.inputs['Base Color'].default_value = (*srgb('#1a1b1d'), 1); br.inputs['Roughness'].default_value = .7
    inserto.data.materials.clear(); inserto.data.materials.append(mr)
    F_ROJO = 66
    animar(br.inputs['Emission Strength'], 'default_value', [(f0 + f, v) for f, v in [(1, 0), (F_ROJO - 2, 0), (F_ROJO + 4, 9), (F_ROJO + 18, 7), (F_ROJO + 40, 0)]])
    r_luz = bpy.data.lights.new('luz_rayon', 'POINT'); r_luz.color = srgb(ROJO); r_luz.shadow_soft_size = .15
    ro = bpy.data.objects.new('luz_rayon', r_luz); sc.collection.objects.link(ro)
    ro.location = (.48, (RV + .12) * math.cos(TH_PEOR), (RV + .12) * math.sin(TH_PEOR))
    for f, e in [(1, 0), (F_ROJO - 2, 0), (F_ROJO + 4, 2.5), (F_ROJO + 18, 2), (F_ROJO + 40, 0)]: r_luz.energy = e; r_luz.keyframe_insert('energy', frame=f0 + f)

    # franja de luz larga paralela al vástago: el brillo largo típico del cromo
    luz('tira_vastago', (0, -1.3, 1.7), 6, 260, '#eef3f8', mira=(0, 0, 0), sy=.3)
    for x in (-1.15, 1.15): vbloque(x, RV, 0, .28)

    # cabezal láser: anillo en C en un carro sobre un riel trasero
    LZ = vacio('laser', (0, 0, 0))
    cab = tubo(.36, .29, .07, -.035, M['oscuro'], bisel=0, v=128)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.4, -.12)); c = bpy.context.object; c.scale = (.3, .5, .34); restar(cab, c)
    cab.rotation_euler = X90; bisel(cab, .006); liso(cab, 30)
    ventana = toro(.29, .006, 0, M['laser']); ventana.rotation_euler = X90
    anillo = toro(RV + .003, .0035, 0, M['laser']); anillo.rotation_euler = X90
    mh, _ = emisivo('halo_laser', NAR, 2, .2)
    halo = toro(RV + .004, .012, 0, mh); halo.rotation_euler = X90; halo.visible_shadow = False
    brazo = caja(.05, .5, .05, 0, .55, .18, M['oscuro'], .006)
    poste = caja(.05, .05, .5, 0, .78, -.05, M['oscuro'], .006)
    carro = caja(.18, .14, .1, 0, .78, -.33, M['cepillado'], .008)
    pl = bpy.data.lights.new('luz_laser', 'POINT'); pl.color = srgb(NAR); pl.energy = 6; pl.shadow_soft_size = .05
    plo = bpy.data.objects.new('luz_laser', pl); sc.collection.objects.link(plo); plo.location = (0, -.3, -.05)
    emparentar([cab, ventana, anillo, halo, brazo, poste, carro, plo], LZ)
    caja(3.8, .1, .06, 0, .78, -.41, M['acero'], .005)                                       # riel
    for x in (-1.85, 1.85): caja(.12, .16, .04, x, .78, -.43, M['oscuro'], .005)
    # recorrido: llega al rayón peor (expo ease-out), se detiene midiendo, sigue hasta el final
    animar(LZ, 'location', [(f0 + 1, (-1.55, 0, 0)), (f0 + F_ROJO, (.48, 0, 0))], interp='EXPO', easing='EASE_OUT')
    animar(LZ, 'location', [(f0 + F_ROJO + 16, (.48, 0, 0)), (f0 + 120, (1.45, 0, 0))], interp='EXPO', easing='EASE_OUT')
    for fc in fcs(LZ):
        if fc.data_path == 'location':
            for k in fc.keyframe_points: k.interpolation = 'EXPO'; k.easing = 'EASE_OUT' if abs(k.co[0] - (f0 + F_ROJO + 16)) > .01 else 'EASE_IN_OUT'

    # reloj comparador sobre base magnética, palpando la parte alta del vástago
    XD = -.62; ZD = .56
    cara_m = mat('cara_reloj', '#d9dcdf', 0, .45); tic_m = mat('tics', '#1a1c1f', 0, .5)
    cuerpo = cil(.14, .055, 0, M['cepillado'], v=96, bisel=.006, rot=(math.pi / 2, 0, 0)); cuerpo.location = (XD, 0, ZD)
    bisel_r = toro(.14, .012, 0, M['cromo']); bisel_r.rotation_euler = (math.pi / 2, 0, 0); bisel_r.location = (XD, -.03, ZD)
    cara = cil(.128, .004, 0, cara_m, v=96, bisel=0, rot=(math.pi / 2, 0, 0)); cara.location = (XD, -.029, ZD)
    vidrio = cil(.13, .004, 0, M['cromo'], v=96, bisel=0, rot=(math.pi / 2, 0, 0)); vidrio.location = (XD, -.042, ZD)
    gm = mat('vidrio', '#ffffff', 0, .02); gb = gm.node_tree.nodes['Principled BSDF']; gb.inputs['Transmission Weight'].default_value = 1; gb.inputs['IOR'].default_value = 1.5
    vidrio.data.materials[0] = gm; vidrio.visible_shadow = False
    for i in range(50):
        a = i / 50 * 2 * math.pi; largo = .022 if i % 5 == 0 else .011
        t = caja(.003 if i % 5 else .005, .002, largo, 0, 0, 0, tic_m, 0)
        t.location = (XD + (.112 - largo / 2) * math.sin(a), -.032, ZD + (.112 - largo / 2) * math.cos(a)); t.rotation_euler = (0, a, 0)
    aguja = caja(.005, .002, .1, 0, 0, .035, M['sello'], 0); aguja.location = (XD, -.035, ZD)
    piv = vacio('pivote_aguja', (XD, -.035, ZD)); emparentar([aguja], piv)
    eje_aguja = cil(.008, .006, 0, M['cromo'], v=24, bisel=0, rot=(math.pi / 2, 0, 0)); eje_aguja.location = (XD, -.036, ZD)
    cil(.025, .07, ZD - .14 - .07, M['cromo'], v=48, x=XD, bisel=.004)                        # cuello
    cil(.009, .16, RV + .01, M['cromo'], v=32, x=XD, bisel=.002)                               # palpador
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.013, location=(XD, 0, RV + .01)); punta = bpy.context.object
    punta.data.materials.append(M['oscuro']); liso(punta, 80)
    oreja = cil(.03, .1, 0, M['cepillado'], v=32, rot=(math.pi / 2, 0, 0), bisel=.004); oreja.location = (XD, .075, ZD)
    varilla = cil(.016, .55, 0, M['cromo'], v=32, rot=(math.pi / 2, 0, 0), bisel=.003); varilla.location = (XD, .38, ZD)
    nudo = cil(.04, .08, 0, M['oscuro'], v=32, bisel=.006); nudo.location = (XD, .66, ZD - .04)
    cil(.018, ZD - PZ - .1, PZ + .12, M['cromo'], v=32, x=XD, y=.66, bisel=.003)               # columna
    caja(.24, .2, .16, XD, .66, PZ + .08, M['oscuro'], .008)                                   # base magnética
    perilla = cil(.025, .05, 0, M['sello'], v=32, rot=(math.pi / 2, 0, 0), bisel=.004); perilla.location = (XD, .55, PZ + .1)
    # la aguja tiembla levemente: medición viva
    animar(piv, 'rotation_euler', [(f0 + f, (0, r, 0)) for f, r in [(1, .2), (30, .32), (60, .24), (90, .4), (120, .3)]])

    # banco: placa de granito negro (mármol de inspección) sobre banco de acero
    granito = textura(mat('granito', '#17191c', 0, .3), 260, .004, (.22, .36))
    mesa(4.5, 1.9, .2, granito)
    colgar(a1, 'mesa_inspeccion', XI)

    # =====================================================================
    # MESA 2 — BRUÑIDORA HORIZONTAL CON EL BARRIL EN CORTE (armada en x=0, luego a XH)
    # =====================================================================
    a2 = set(bpy.data.objects)
    RO, RI, LB, ZB = .5, .42, 3.0, .42
    bar = tubo(RO, RI, LB, -LB / 2, M['pintura'], bisel=0, v=192)
    bar.rotation_euler = X90; bpy.context.view_layer.objects.active = bar; bar.select_set(True)
    bpy.ops.object.transform_apply(rotation=True); bar.select_set(False)
    # corte de un cuarto (arriba-adelante): se ve el interior
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -1, 1)); c = bpy.context.object; c.scale = (LB + 1, 2, 2); restar(bar, c)

    def mat_bruñido():
        """Interior del barril: de oxidado opaco a satinado con rayado cruzado. Devuelve el socket F (0 = sucio, 1 = bruñido)."""
        m = bpy.data.materials.new('bruñido'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        tc = _n(m, 'ShaderNodeTexCoord'); sp = _n(m, 'ShaderNodeSeparateXYZ'); _l(m, tc.outputs['Object'], sp.inputs[0])
        at = _n(m, 'ShaderNodeMath', operation='ARCTAN2'); _l(m, sp.outputs['Z'], at.inputs[0]); _l(m, sp.outputs['Y'], at.inputs[1])
        ar = _n(m, 'ShaderNodeMath', operation='MULTIPLY'); ar.inputs[1].default_value = RI; _l(m, at.outputs[0], ar.inputs[0])
        uv = _n(m, 'ShaderNodeCombineXYZ'); _l(m, sp.outputs['X'], uv.inputs[0]); _l(m, ar.outputs[0], uv.inputs[1])
        rayas = []
        for ang in (32, -32):   # dos familias de rayas helicoidales que se cruzan
            rot = _n(m, 'ShaderNodeMapping'); rot.inputs['Rotation'].default_value = (0, 0, math.radians(ang))
            esc = _n(m, 'ShaderNodeMapping'); esc.inputs['Scale'].default_value = (.04, 1, 1)
            nz = _n(m, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 80; nz.inputs['Detail'].default_value = 3
            _l(m, uv.outputs[0], rot.inputs[0]); _l(m, rot.outputs[0], esc.inputs[0]); _l(m, esc.outputs[0], nz.inputs['Vector'])
            rayas.append(nz)
        suma = _n(m, 'ShaderNodeMath', operation='MAXIMUM'); _l(m, rayas[0].outputs['Fac'], suma.inputs[0]); _l(m, rayas[1].outputs['Fac'], suma.inputs[1])
        hatch = _n(m, 'ShaderNodeMapRange'); hatch.inputs[1].default_value = .5; hatch.inputs[2].default_value = .8; _l(m, suma.outputs[0], hatch.inputs[0])
        ox = _n(m, 'ShaderNodeTexNoise'); ox.inputs['Scale'].default_value = 9; ox.inputs['Detail'].default_value = 12
        _l(m, tc.outputs['Object'], ox.inputs['Vector'])
        pic = _n(m, 'ShaderNodeTexVoronoi'); pic.inputs['Scale'].default_value = 70; _l(m, tc.outputs['Object'], pic.inputs['Vector'])
        # máscara de avance: manchas que se van limpiando según F
        F = _n(m, 'ShaderNodeValue'); F.outputs[0].default_value = 0
        e0 = _n(m, 'ShaderNodeMath', operation='MULTIPLY_ADD'); e0.inputs[1].default_value = -1.35; e0.inputs[2].default_value = 1.2
        _l(m, F.outputs[0], e0.inputs[0])
        e1 = _n(m, 'ShaderNodeMath', operation='ADD'); e1.inputs[1].default_value = .12; _l(m, e0.outputs[0], e1.inputs[0])
        av = _n(m, 'ShaderNodeTexNoise'); av.inputs['Scale'].default_value = 3.5; av.inputs['Detail'].default_value = 6; _l(m, tc.outputs['Object'], av.inputs['Vector'])
        inv = _n(m, 'ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1; _l(m, av.outputs['Fac'], inv.inputs[1])
        msk = _n(m, 'ShaderNodeMapRange'); msk.interpolation_type = 'SMOOTHSTEP'
        _l(m, inv.outputs[0], msk.inputs[0]); _l(m, e0.outputs[0], msk.inputs[1]); _l(m, e1.outputs[0], msk.inputs[2])
        cs = _n(m, 'ShaderNodeMix'); cs.data_type = 'RGBA'; cs.inputs[6].default_value = (*srgb('#0e0c0b'), 1); cs.inputs[7].default_value = (*srgb('#2c2119'), 1)
        _l(m, ox.outputs['Fac'], cs.inputs[0])
        cl = _n(m, 'ShaderNodeMix'); cl.data_type = 'RGBA'; cl.inputs[6].default_value = (*srgb('#c8ced4'), 1); cl.inputs[7].default_value = (*srgb('#8e959c'), 1)
        _l(m, hatch.outputs[0], cl.inputs[0])
        cf = _n(m, 'ShaderNodeMix'); cf.data_type = 'RGBA'; _l(m, msk.outputs[0], cf.inputs[0]); _l(m, cs.outputs[2], cf.inputs[6]); _l(m, cl.outputs[2], cf.inputs[7])
        _l(m, cf.outputs[2], b.inputs['Base Color'])
        rs = _n(m, 'ShaderNodeMapRange'); rs.inputs[3].default_value, rs.inputs[4].default_value = .78, .95; _l(m, ox.outputs['Fac'], rs.inputs[0])
        rl = _n(m, 'ShaderNodeMapRange'); rl.inputs[3].default_value, rl.inputs[4].default_value = .12, .3; _l(m, hatch.outputs[0], rl.inputs[0])
        rf = _n(m, 'ShaderNodeMix'); rf.data_type = 'FLOAT'; _l(m, msk.outputs[0], rf.inputs[0]); _l(m, rs.outputs[0], rf.inputs[2]); _l(m, rl.outputs[0], rf.inputs[3])
        _l(m, rf.outputs[0], b.inputs['Roughness'])
        mf_ = _n(m, 'ShaderNodeMix'); mf_.data_type = 'FLOAT'; mf_.inputs[2].default_value = 0; mf_.inputs[3].default_value = 1
        _l(m, msk.outputs[0], mf_.inputs[0]); _l(m, mf_.outputs[0], b.inputs['Metallic'])
        hs = _n(m, 'ShaderNodeMix'); hs.data_type = 'FLOAT'; _l(m, msk.outputs[0], hs.inputs[0])
        _l(m, pic.outputs['Distance'], hs.inputs[2]); _l(m, hatch.outputs[0], hs.inputs[3])
        bs = _n(m, 'ShaderNodeMix'); bs.data_type = 'FLOAT'; bs.inputs[2].default_value = .5; bs.inputs[3].default_value = .07; _l(m, msk.outputs[0], bs.inputs[0])
        bm = _n(m, 'ShaderNodeBump'); _l(m, hs.outputs[0], bm.inputs['Height']); _l(m, bs.outputs[0], bm.inputs['Strength'])
        _l(m, bm.outputs[0], b.inputs['Normal'])
        return m, F.outputs[0]

    MB, F_soc = mat_bruñido()
    mcorte = textura(mat('corte', '#aab1b8', 1, .3), 200, .015, (.25, .4), estirar=(1, 30, 1))
    bar.data.materials.clear()
    for m_ in (M['pintura'], MB, mcorte): bar.data.materials.append(m_)
    for p in bar.data.polygons:   # 0 = pintura exterior, 1 = bruñido interior, 2 = caras mecanizadas (corte y extremos)
        c = p.center; n = p.normal; r = math.hypot(c.y, c.z)
        if abs(n.x) > .9 or (abs(n.y) > .9 and abs(c.y) < .01) or (abs(n.z) > .9 and abs(c.z) < .01): p.material_index = 2
        elif r < (RO + RI) / 2: p.material_index = 1
    bar.location.z = ZB; bisel(bar, .006, 2); liso(bar, 30)
    CORTE = 121
    animar(F_soc, 'default_value', [(f0 + 1, 0), (f0 + CORTE + 6, 0), (f0 + 226, 1)], interp='BEZIER')
    for x in (-1.0, 1.0): vbloque(x, RO, ZB, .32, M['oscuro'])

    # bruñidor: cabezal con 4 piedras abrasivas, resortes anulares, eje y acople. HT va y viene; HZ (hijo) gira.
    HT = vacio('bruñidor_carrera', (0, 0, ZB)); HZ = vacio('bruñidor', (0, 0, ZB)); HZ.parent = HT; HZ.location = (0, 0, 0)
    piedra_m = textura(mat('piedra', '#75787b', 0, .92), 400, .25, (.85, .98))
    partes = [cil(.24, .62, -.31, M['acero'], v=64, rot=X90, bisel=.01)]
    partes.append(cil(.24, .12, 0, M['acero'], v=64, rot=X90, bisel=.01, r2=.12)); partes[-1].location.x = -.37; partes[-1].rotation_euler = (0, -math.pi / 2, 0)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        for (r0, r1, ancho, largo, m_) in ((.235, .30, .09, .56, M['acero']), (.30, RI - .002, .07, .5, piedra_m)):
            rc = (r0 + r1) / 2; o = caja(largo, ancho, r1 - r0, 0, 0, 0, m_, .004)
            o.rotation_euler = (a - math.pi / 2, 0, 0); o.location = (0, rc * math.cos(a), ZB + rc * math.sin(a)); partes.append(o)
    for x in (-.2, .2):
        t = toro(.305, .012, ZB, M['acero'], x=x); t.rotation_euler = X90; partes.append(t)
    partes.append(cil(.045, 2.5, -1.25, M['cromo'], v=48, rot=X90, bisel=.004)); partes[-1].location = (1.55, 0, ZB)
    partes.append(cil(.09, .22, -.11, M['sello'], v=48, rot=X90, bisel=.01)); partes[-1].location = (2.35, 0, ZB)   # acople naranja
    for dx in (-.07, .07):
        o = cil(.02, .2, -.1, M['oscuro'], v=6, bisel=0); o.location = (2.35 + dx, 0, ZB + .09); partes.append(o)
    partes.append(cil(.06, .12, -.06, M['acero'], v=48, rot=X90, bisel=.006)); partes[-1].location = (.37, 0, ZB)
    emparentar(partes, HZ)
    # cabezal motriz: husillo + caja del motor en un carro sobre las guías de la bancada (va y viene, no gira)
    cabezal = [cil(.13, .3, -.15, M['acero'], v=48, rot=X90, bisel=.01), caja(.62, .78, .78, 0, 0, 0, M['pintura'], .03),
               caja(.7, .9, .08, 0, 0, 0, M['oscuro'], .01), caja(.5, .66, ZB - PZ - .43, 0, 0, 0, M['oscuro'], .01),
               cil(.24, .12, -.06, M['oscuro'], v=48, rot=X90, bisel=.01)]
    for o, (x, z) in zip(cabezal, [(2.61, ZB), (3.07, ZB + .05), (3.07, ZB - .38), (3.07, (ZB - .42 + PZ) / 2), (3.44, ZB + .05)]): o.location = (x, 0, z)
    for k in range(5): cabezal.append(caja(.008, .8, .5, 3.0 + k * .045, 0, ZB + .1, M['oscuro'], 0))  # aletas del motor
    emparentar(cabezal, HT)
    # carrera (golpes de 20 cuadros) y giro continuo
    golpes = [(CORTE - 2, .6)] + [(f, (.6 if i % 2 else -.6)) for i, f in enumerate(range(CORTE + 18, N + 22, 20))]
    animar(HT, 'location', [(f0 + f, (x, 0, ZB)) for f, x in golpes])
    animar(HZ, 'rotation_euler', [(f0 + CORTE - 2, (0, 0, 0)), (f0 + N + 2, (2 * math.pi * 4.8, 0, 0))], interp='LINEAR')
    luz('tira_barril', (0, -1.6, 3.2), .5, 220, '#e8eef4', mira=(0, 0, ZB), sy=5)
    # reflector grande arriba-al frente: el interior bruñido lo refleja (antes lo daba el piso de estudio); invisible a cámara
    rf = luz('reflector_barril', (.3, -1.3, 2.7), 4.2, 260, '#e6edf4', mira=(0, 0, ZB), sy=1.8); rf.visible_camera = False

    # bancada de la bruñidora: gabinete de grafito con guías rectificadas y charola de aceite
    BX0, BX1 = -2.0, 4.1; bl = BX1 - BX0; bc = (BX0 + BX1) / 2
    caja(bl, 1.6, PZ - .1 - (PISO + .12), bc, .1, (PZ - .1 + PISO + .12) / 2, M['oscuro'], .02)      # gabinete
    caja(bl - .2, 1.4, .12, bc, .1, PISO + .06, mat('zoclo', '#0d0f12', .3, .6), .01)                 # zoclo
    caja(bl + .1, 1.7, .1, bc, .1, PZ - .05, M['oscuro'], .012)                                          # mesa rectificada
    for y in (-.62, .62): caja(bl, .1, .06, bc, y, PZ + .03, M['cepillado'], .006)                      # guías
    for x in (bc - 1.5, bc + 1.5): caja(2.6, .02, 1.3, x, -.71, -1.75, mat('puerta', '#262b31', .6, .4), .01)   # puertas grafito
    for x in (bc - .35, bc + .35): caja(.04, .03, .4, x, -.73, -1.35, M['cepillado'], .006)           # jaladeras
    # tablero con botón naranja y la línea de aceite
    tab = caja(.5, .14, .7, BX1 - .4, -.6, PZ + .55, M['oscuro'], .02); tab.rotation_euler.x = math.radians(-12)
    cil(.05, .04, 0, mat('boton', NAR, 0, .4, emis=NAR, emis_f=2), v=32, rot=(math.pi / 2, 0, 0), x=BX1 - .4, y=-.69, bisel=.008).location.z = PZ + .65
    cil(.03, PZ + .6 - (PZ + .1), PZ + .02, M['oscuro'], v=24, x=BX1 - .4, y=-.48, bisel=.004)         # poste del tablero
    colgar(a2, 'bruñidora', XH)

    anclar(antes, O, 'est_inspeccion')
    # ---------- cámara: una sola toma (macro sobre el vástago → deslizamiento → bruñido) ----------
    return [(15, (XI - 2.4, -1.8, .5), (XI - .9, 0, .02), 50),
            (60, (XI - 1.5, -1.95, .48), (XI + .25, 0, .04), 52),
            (104, (XI - .5, -2.05, .5), (XI + 1.0, 0, .06), 52),
            (122, (-.2, -6.8, 2.0), (.6, 0, -.2), 30),
            (142, (XH - 2.9, -4.3, 2.6), (XH + .1, 0, ZB + .2), 38),
            (185, (XH - 2.4, -4.3, 2.15), (XH + .15, 0, ZB + .12), 40),
            (225, (XH - 1.6, -3.5, 1.7), (XH + .2, 0, ZB + .06), 44)]

if __name__ == '__main__':
    suelto(sys.modules[__name__], args())
