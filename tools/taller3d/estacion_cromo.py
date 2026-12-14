# Estación del paseo: pulido y re-cromado del vástago en el torno + sellos nuevos en el pistón (banco al lado).
#   prueba suelta: /opt/bpyenv/bin/python tools/taller3d/estacion_cromo.py -- --prueba --frames 60
# 225 cuadros (7.5 s): 1–120 el vástago gira en el torno y el cabezal pulidor deja espejo detrás · 105–138 la cámara
# se desliza al banco · 137–225 salen los sellos viejos y asientan los naranjas (asientan en 173, 189, 206).
# Torno en x≈-2.8 (local), banco de sellos en x=+3; ambos de pie sobre el piso del taller (z=-2.92), a la vez.
import sys, os, math, random; sys.path.insert(0, os.path.dirname(__file__))
from comun import *
from mathutils import Matrix

N = 225
CORTE = 120                       # fin del pulido
PISO = -2.92
TX, BX = -2.8, 3.0                # torno y banco (x local de la estación)
ZB = 0.0                          # origen del pistón en el banco (la mesa queda en ZB - .55)
X0, X1 = -1.35, 1.25              # recorrido del cabezal (x en el torno)
PI = math.pi
ASIENTA = {}

def hx(f): return X0 + (min(max(f, 1), CORTE) - 1) / (CORTE - 1) * (X1 - X0)

def construir(O, f0):
    S = bpy.context.scene
    antes = set(bpy.data.objects)
    rnd = random.Random(7)

    def vacio(nombre, loc=(0, 0, 0), rot=(0, 0, 0), padre=None):
        e = bpy.data.objects.new(nombre, None); S.collection.objects.link(e)
        e.location = loc; e.rotation_euler = rot
        if padre: e.parent = padre
        return e
    def colgar(padre, *objs):
        for o in objs: o.parent = padre
        return objs[0] if len(objs) == 1 else objs
    def origen_cero(o):
        o.data.transform(Matrix.Translation(o.location)); o.location = (0, 0, 0); return o
    def interp(o, ruta, tipo):
        for fc in fcs(o):
            if fc.data_path == ruta:
                for k in fc.keyframe_points: k.interpolation = tipo
    def adoptar(padre, desde):
        """Cuelga del vacío 'padre' todo lo suelto creado desde 'desde' (coordenadas locales del subconjunto)."""
        for o in set(bpy.data.objects) - desde:
            if o is not padre and o.parent is None: o.parent = padre
    def ocultar(objs, desde, hasta=None):
        """hide_render: visible solo en [desde, hasta] (cuadros locales)."""
        for o in objs:
            ks = [(desde - 1, True), (desde, False)] + ([(hasta, False), (hasta + 1, True)] if hasta else [])
            for f, h in ks: o.hide_render = h; o.keyframe_insert('hide_render', frame=f0 + f)
            interp(o, 'hide_render', 'CONSTANT')
    def mat_copia(m, nombre):
        c = m.copy(); c.name = nombre; return c

    # =====================================================================
    # TORNO — de pie sobre el piso; eje del husillo a z=0 (2.9 sobre el piso)
    # =====================================================================
    a_torno = set(bpy.data.objects)
    T = vacio('torno', loc=(TX, 0, 0))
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
    animar(borde.outputs[0], 'default_value', [(f0 + 1, X0 - .06), (f0 + CORTE, X1 - .06)], interp='LINEAR')

    # ejes: 'eje' convierte Z local en X; 'husillo' gira con el plato y frena suave al terminar
    eje = vacio('eje', rot=(0, PI / 2, 0))
    husillo = vacio('husillo', padre=eje)
    w1 = 2 * PI / 70                                            # rad por cuadro
    animar(husillo, 'rotation_euler', [(f0 + 1, (0, 0, 0)), (f0 + CORTE, (0, 0, -w1 * (CORTE - 1)))], interp='LINEAR')
    animar(husillo, 'rotation_euler', [(f0 + CORTE, (0, 0, -w1 * (CORTE - 1))), (f0 + CORTE + 24, (0, 0, -w1 * (CORTE - 1 + 12)))], interp='QUAD', easing='EASE_OUT')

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
            gir.append(t)
        h = cil(.035, .02, -1.94, M['goma'], v=32, bisel=0); b_ = a + PI / 3           # alojamiento de la llave
        h.location.x, h.location.y = .42 * math.cos(b_), .42 * math.sin(b_); gir.append(h)
    gir += [cil(.005, .2, 1.57, M['acero'], r2=.09, bisel=.004), cil(.13, .2, 1.77, M['oscuro'], bisel=.01)]
    colgar(husillo, *gir)
    # contrapunto fijo: pínola, cuerpo, volante
    fij = [cil(.11, .5, 1.97, M['cepillado'], bisel=.008), cil(.2, .45, 2.3, M['pintura'], bisel=.02),
           toro(.2, .018, 3.05, M['acero']), cil(.05, .14, 2.92, M['oscuro'], bisel=.006)]
    colgar(eje, *fij)
    for k in range(3):                                                                # rayos del volante
        r = caja(.02, .2, .02, m=M['acero'], bisel=.004); a = k * 2 * PI / 3
        r.location = (.1 * math.cos(a), .1 * math.sin(a), 3.05); r.rotation_euler.z = a + PI / 2; r.parent = eje
    caja(.6, .7, .55, 2.55, 0, -.36, M['pintura'], .03)                               # base del contrapunto
    # cabezal fijo, bancada, guías, cremallera
    caja(1.1, 1.25, 1.35, -2.82, 0, .05, M['pintura'], .04)
    cil(.3, .05, -2.28, M['oscuro'], bisel=.01, rot=(0, PI / 2, 0)).location = (-2.255, 0, 0)
    for k, dz in enumerate((.3, .12)):                                                # perillas de velocidad del cabezal
        cil(.05, .06, 0, M['oscuro'], bisel=.006, rot=(PI / 2, 0, 0)).location = (-3.05 + .25 * k, -.65, dz)
    caja(.28, .02, .16, -2.62, -.63, .32, M['cepillado'], .004)                       # placa del cabezal
    caja(6.6, 1.0, .32, -.15, 0, -.79, M['oscuro'], .02)
    for y in (-.3, .3): caja(6.4, .13, .06, -.15, y, -.6, M['cepillado'], .008)
    caja(6.4, .05, .05, -.15, -.5, -.74, M['cepillado'], .005)                        # cremallera
    # gabinetes/patas hasta el piso del taller + charola de virutas entre ellos
    zt = -.95
    for x, ancho in ((-2.75, 1.0), (2.45, .85)):
        caja(ancho, .9, zt - PISO, x, 0, (PISO + zt) / 2, M['pintura'], .02)
        caja(ancho + .06, .96, .1, x, 0, PISO + .05, M['oscuro'], .01)                # zócalo
        caja(ancho - .2, .015, .9, x, -.455, (PISO + zt) / 2 + .15, M['oscuro'], .006) # puerta
        caja(.16, .03, .03, x, -.47, (PISO + zt) / 2 + .5, M['cepillado'], .004)       # jaladera
    caja(4.5, 1.05, .05, -.15, 0, zt - .32, M['oscuro'], .006)                         # charola de virutas
    for y in (-.52, .52): caja(4.5, .03, .14, -.15, y, zt - .25, M['oscuro'], .004)

    # cabezal pulidor (viaja en X)
    cab = vacio('cabezal', loc=(X0, 0, 0))
    animar(cab, 'location', [(f0 + 1, (X0, 0, 0)), (f0 + CORTE, (X1, 0, 0))], interp='LINEAR')
    WC = (0, .34, .34)                                                                # centro de la rueda (local)
    pc = [caja(.55, 1.4, .12, 0, .25, -.51, M['oscuro'], .015),                       # carro
          caja(.3, .3, 1.15, 0, .82, .07, M['oscuro'], .02),                          # columna
          caja(.36, .12, .16, 0, -.48, -.6, M['oscuro'], .01)]                        # delantal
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
    # rueda de paño (gira rápido, frena suave al terminar)
    rueda = vacio('rueda', loc=WC, padre=cab)
    w2 = 2 * PI / 5.5
    animar(rueda, 'rotation_euler', [(f0 + 1, (0, 0, 0)), (f0 + CORTE, (-w2 * (CORTE - 1), 0, 0))], interp='LINEAR')
    animar(rueda, 'rotation_euler', [(f0 + CORTE, (-w2 * (CORTE - 1), 0, 0)), (f0 + CORTE + 30, (-w2 * (CORTE - 1 + 15), 0, 0))], interp='QUAD', easing='EASE_OUT')
    pano = mat('pano', '#8a877f', 0, .9); textura(pano, 300, .35, (.75, 1)); suciedad(pano, '#3b3a36', 9, .5, .95)
    rd = []
    for x, r in ((-.04, .275), (-.013, .28), (.013, .277), (.04, .28)):
        rd.append(cil(r, .026, -.013, pano, v=96, bisel=.01, rot=(0, PI / 2, 0))); rd[-1].location.x = x
    for x in (-.062, .062): rd.append(cil(.09, .012, -.006, M['acero'], bisel=.003, rot=(0, PI / 2, 0))); rd[-1].location.x = x
    rd.append(cil(.035, .5, -.08, M['acero'], bisel=.004, rot=(0, PI / 2, 0))); rd[-1].location.x = .2
    rd.append(tuerca(.05, .03, 0, 0, -.015)); rd[-1].rotation_euler = (0, PI / 2, 0); rd[-1].location.x = -.08
    colgar(rueda, *rd)

    # chispas: bolitas emisivas diminutas; el desenfoque de movimiento las vuelve trazos. Se apagan al terminar el pulido.
    CONT = (math.sqrt(.5) * .2, math.sqrt(.5) * .2)                                  # punto de contacto (y,z)
    nar2 = mat('chispa', NAR, 0, .5, emis='#ffb066', emis_f=40)
    chispas = []
    for i in range(42):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=.008); c = bpy.context.object
        c.data.materials.append(nar2); c.visible_shadow = False; chispas.append(c)
        f = 1 - rnd.randint(0, 10)
        while f <= CORTE + 1:
            vida = rnd.randint(4, 9); v = rnd.uniform(.07, .14)
            dirc = Vector((rnd.uniform(-.15, .15), -.8 + rnd.uniform(-.1, .1), .6 + rnd.uniform(-.15, .12))).normalized() * v
            org = Vector((hx(f) + rnd.uniform(-.04, .04), CONT[0], CONT[1]))
            for t in range(vida + 1):
                ff = f + t
                if 1 <= ff <= CORTE + 1:
                    c.location = org + dirc * t + Vector((0, 0, -.0045 * t * t)); c.keyframe_insert('location', frame=f0 + ff)
                    s = 0 if t == vida else 1 - .6 * t / vida; c.scale = (s, s, s); c.keyframe_insert('scale', frame=f0 + ff)
            f += vida + rnd.randint(0, 3)
        c.scale = (0, 0, 0); c.keyframe_insert('scale', frame=f0 + CORTE + 2)
        interp(c, 'scale', 'CONSTANT'); interp(c, 'location', 'LINEAR')
    ocultar(chispas, 1, CORTE + 2)
    # punto caliente + luz parpadeante en el contacto
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.012); hot = bpy.context.object
    hot.data.materials.append(nar2); hot.visible_shadow = False; hot.location = (0, CONT[0] + .005, CONT[1] + .005); hot.parent = cab
    ocultar([hot], 1, CORTE)
    lc = bpy.data.lights.new('chispazo', 'POINT'); lc.color = srgb(NAR); lc.shadow_soft_size = .03
    lco = bpy.data.objects.new('chispazo', lc); S.collection.objects.link(lco); lco.location = (0, CONT[0] - .06, CONT[1] + .03); lco.parent = cab
    for f in range(1, CORTE + 2, 2): lc.energy = rnd.uniform(5, 11); lc.keyframe_insert('energy', frame=f0 + f)
    lc.energy = 0; lc.keyframe_insert('energy', frame=f0 + CORTE + 4)

    # luces propias del torno (tiras largas paralelas al vástago = brillos largos en el cromo)
    luz('p1_tira_sup', (0, -1.1, 1.7), 9, 200, '#e8eef5', mira=(0, 0, 0), sy=.22)
    luz('p1_tira_inf', (0, -1.6, -.7), 9, 40, '#dfe8f2', mira=(0, 0, 0), sy=.15)
    luz('p1_contra', (0, 3, 1.4), 9, 260, '#9fb8d0', mira=(0, 0, 0), sy=.6)
    adoptar(T, a_torno)

    # =====================================================================
    # BANCO DE SELLOS — pistón de pie en un sujetador sobre la mesa de trabajo
    # =====================================================================
    a_banco = set(bpy.data.objects)
    B = vacio('banco', loc=(BX, 0, ZB))
    zm = -.55                                                                         # cubierta de la mesa (local del banco)
    # mesa: cubierta de acero, patas azul acero, entrepaño y travesaños
    cubierta = textura(mat('cubierta', '#2c3137', .85, .38), 60, .02, (.3, .5), estirar=(20, 1, 1))     # placa de acero oscuro cepillada
    caja(2.6, 1.3, .07, 0, .1, zm - .035, cubierta, .008)
    caja(2.64, 1.34, .05, 0, .1, zm - .095, M['oscuro'], .006)
    for x in (-1.2, 1.2):
        for y in (-.45, .65): caja(.09, .09, zm - .12 - PISO, x, y, (PISO + zm - .12) / 2, M['pintura'], .01)
    caja(2.45, 1.15, .04, 0, .1, PISO + .45, M['oscuro'], .006)                       # entrepaño
    caja(2.45, .05, .1, 0, -.45, zm - .2, M['pintura'], .008)                         # faldón frontal
    # cajón de herramientas bajo la mesa
    caja(.9, 1.0, .32, .55, .1, zm - .42, M['oscuro'], .012)
    caja(.3, .03, .03, .55, -.41, zm - .42, M['cepillado'], .004)
    # sujetador: placa, poste roscado que recibe la punta del vástago, columna trasera con mordaza arriba
    sj = [cil(.3, .05, zm, M['oscuro'], bisel=.008), cil(.075, -.165 - zm - .05, zm + .05, M['acero'], bisel=.006),
          cil(.12, .08, zm + .05, M['oscuro'], v=6, bisel=.006),
          caja(.14, .14, 3.25 - zm, 0, .72, (3.25 + zm) / 2, M['oscuro'], .012),
          caja(.32, .24, .07, 0, .72, zm + .035, M['oscuro'], .006)]
    brazo = caja(.12, .5, .12, 0, .44, 2.58, M['oscuro'], .012); sj.append(brazo)
    mordaza = tubo(.27, .203, .14, 2.51, M['oscuro'], bisel=.006); sj.append(mordaza)
    sj.append(cil(.035, .2, 0, M['cepillado'], bisel=.004, rot=(0, PI / 2, 0))); sj[-1].location = (.3, 0, 2.58)   # tornillo de la mordaza
    sj.append(toro(.27, .008, 2.58, M['laser']))                                      # filo naranja de la mordaza (10 %)
    # pistón con dos ranuras (r fondo .377) y dos agujeros de llave en la cara superior
    pis = cil(.41, .3, 0, M['acero'], v=160, bisel=0)
    for zc in (.08, .22): restar(pis, tubo(.6, .377, .062, zc - .031, bisel=0, v=160))
    for a in (0, PI): h = cil(.022, .1, .26, bisel=0, v=24); h.location.x, h.location.y = .29 * math.cos(a), .29 * math.sin(a); restar(pis, h)
    b = pis.modifiers.new('bisel', 'BEVEL'); b.width = .01; b.segments = 3; b.limit_method = 'ANGLE'
    pz = [pis, cil(.2, 2.6, .3, M['cromo'], v=160, bisel=.015),                       # vástago ya pulido
          cil(.145, .1, -.1, M['acero'], v=6, bisel=.008),                            # tuerca
          cil(.1, .07, -.165, M['cepillado'], v=48, bisel=.008),                      # punta roscada
          cil(.215, .02, .3, M['acero'], bisel=.004)]                                 # resalte
    for k in range(14): pz.append(toro(.1, .006, -.16 + k * .0045, M['cepillado']))   # hilos de rosca
    gl = tubo(.34, .206, .2, .62, M['oscuro'], bisel=0); restar(gl, cil(.245, .05, .785, bisel=0))
    b = gl.modifiers.new('bisel', 'BEVEL'); b.width = .008; b.segments = 3; b.limit_method = 'ANGLE'
    pz += [gl, toro(.34, .012, .67, M['goma'])]
    # charola con el kit de sellos (a la izquierda, sobre la mesa)
    ch = [caja(.6, .4, .03, -.75, -.05, zm + .015, M['oscuro'], .006)]
    for y in (-.25, .15): ch.append(caja(.6, .02, .06, -.75, y, zm + .05, M['oscuro'], .004))
    for x in (-1.05, -.45): ch.append(caja(.02, .4, .06, x, -.05, zm + .05, M['oscuro'], .004))
    ch.append(toro(.12, .014, zm + .045, M['goma'], x=-.88, y=-.02)); ch.append(toro(.08, .012, zm + .045, M['goma'], x=-.6, y=-.1))
    sv = [toro(.405, .028, .22, M['sello_viejo']), toro(.405, .028, .08, M['sello_viejo'])]
    for s in sv: s.scale.z = .85
    sv[0].rotation_euler.z = .7

    def sello_nuevo(R, r, nombre):
        m = mat_copia(M['sello'], nombre); t = toro(R, r, 0, m)
        textura(m, 220, .015, (.42, .55)); return t, m.node_tree.nodes['Principled BSDF']
    def pulso(bsdf, f):
        """Brillo naranja breve del sello al asentar."""
        bsdf.inputs['Emission Color'].default_value = (*srgb(NAR), 1)
        for ff, e in ((f - 1, 0), (f, 3.5), (f + 9, 0)): bsdf.inputs['Emission Strength'].default_value = e; bsdf.inputs['Emission Strength'].keyframe_insert('default_value', frame=f0 + ff)

    E, EO = 'EXPO', 'EASE_OUT'
    # sellos viejos: se expanden (salen de la ranura), salen volando fuera de cuadro y desaparecen
    for s, fs, z0, fin, rot in ((sv[0], 137, .22, (1.3, -.9, 2.0), (1.1, .4, 1.6)), (sv[1], 143, .08, (-1.5, -.8, .9), (-.9, .5, -1.2))):
        sc = s.scale.copy(); zu = z0 + (.05 if z0 > .15 else -.05)
        animar(s, 'location', [(f0 + fs, (0, 0, z0)), (f0 + fs + 5, (0, 0, zu))], interp=E, easing=EO)
        animar(s, 'scale', [(f0 + fs, tuple(sc)), (f0 + fs + 5, (1.13, 1.13, .85))], interp=E, easing=EO)
        animar(s, 'location', [(f0 + fs + 5, (0, 0, zu)), (f0 + fs + 20, fin)], interp=E, easing='EASE_IN')
        animar(s, 'rotation_euler', [(f0 + fs + 5, tuple(s.rotation_euler)), (f0 + fs + 20, rot)], interp='BEZIER')
        ocultar([s], -400, fs + 20)

    # sellos nuevos: llegan agrandados (desde fuera de cuadro), se centran, deslizan a la ranura y encogen al asentar
    SA, ba = sello_nuevo(.405, .028, 'sello_nuevo_inf')
    SB, bb = sello_nuevo(.405, .028, 'sello_nuevo_sup')
    SC, bc = sello_nuevo(.226, .02, 'limpiador_nuevo')
    def llegar(s, b_, fl, desde, rot0, centro_z, ranura_z, nombre):
        g = 1.17
        s.location = desde; s.rotation_euler = rot0; s.scale = (g, g, g)
        animar(s, 'location', [(f0 + fl, desde), (f0 + fl + 11, (0, 0, centro_z)), (f0 + fl + 17, (0, 0, ranura_z))], interp=E, easing=EO)
        animar(s, 'rotation_euler', [(f0 + fl, rot0), (f0 + fl + 11, (0, 0, 0))], interp=E, easing=EO)
        fa = fl + 21
        animar(s, 'scale', [(f0 + fl, (g, g, g)), (f0 + fl + 17, (g, g, g)), (f0 + fa, (1, 1, 1))], interp=E, easing=EO)
        pulso(b_, fa); ASIENTA[nombre] = fa; ocultar([s], fl)
        return fa
    fa = llegar(SA, ba, 152, (-1.2, -.7, -.1), (-1.0, .3, 0), -.32, .08, 'sello inferior')
    destello(f0 + fa, (-.25, -.55, .08), energia=25)
    fb = llegar(SB, bb, 168, (1.1, -.5, 2.0), (1.0, -.3, 0), 1.0, .22, 'sello superior')
    destello(f0 + fb, (.2, -.55, .22), energia=25)
    # limpiador del prensaestopas: baja por el vástago (desde debajo de la mordaza) y se asienta
    SC.location = (0, 0, 2.3); SC.scale = (1.1, 1.1, 1.1)
    animar(SC, 'location', [(f0 + 190, (0, 0, 2.3)), (f0 + 204, (0, 0, .818))], interp=E, easing=EO)
    animar(SC, 'scale', [(f0 + 200, (1.1, 1.1, 1.1)), (f0 + 206, (1, 1, 1))], interp=E, easing=EO)
    pulso(bc, 206); ASIENTA['limpiador'] = 206; ocultar([SC], 186)
    destello(f0 + 206, (.15, -.6, .95), energia=8)

    # luces propias del banco (tiras verticales: brillos largos en el vástago de pie)
    luz('p2_tira_izq', (-1.6, -.9, .6), .22, 130, '#e8eef5', mira=(0, 0, .35), sy=4)
    luz('p2_tira_der', (1.7, -.6, .5), .22, 90, '#ffe2c4', mira=(0, 0, .35), sy=4)
    luz('p2_contra', (0, 2.6, 1.6), 3, 300, '#9fb8d0', mira=(0, 0, .35))
    adoptar(B, a_banco)

    for o in set(bpy.data.objects) - antes:                                           # las tiras no se ven directo en cámara
        if o.type == 'LIGHT': o.visible_camera = False
    anclar(antes, O, 'est_cromo')

    # =====================================================================
    # cámara (local): sigue al cabezal, se desliza al banco (105–138) y orbita lento el pistón
    # =====================================================================
    def c1(f, dx, y, z, lens): return (f, (TX + hx(f) + dx, y, z), (TX + hx(f) + .1, .05, .1), lens)
    def c2(f, ang, dist, z, lens):
        a = math.radians(ang); t = Vector((BX, 0, ZB + .3))
        return (f, tuple(t + Vector((dist * math.sin(a), -dist * math.cos(a), z))), tuple(t), lens)
    return [c1(15, -1.5, -2.1, .42, 44), c1(55, -1.4, -2.05, .38, 45), c1(88, -1.3, -2.0, .34, 46), c1(105, -1.25, -2.0, .34, 46),
            (122, (.5, -4.4, .95), (BX - .3, 0, .05), 36),
            c2(138, -40, 3.8, .7, 58), c2(175, -30, 3.5, .66, 62), c2(N - 15, -18, 3.3, .62, 64)]

if __name__ == '__main__':
    suelto(sys.modules[__name__], args())
