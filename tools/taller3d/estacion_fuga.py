# Estación del paseo: fuga de aceite en el sello de la tapa + desarmado del cilindro (vista explosionada).
#   prueba suelta: /opt/bpyenv/bin/python tools/taller3d/estacion_fuga.py -- --prueba --frames 100
# 225 cuadros (7.5 s): 1–105 fuga (hilo fresco, gotas, charco, anillo rojo 58–94) · 106–225 desarmado.
# Convertida de escena_fuga_desarmado.py: mismas piezas y tiempos, en coords locales (piso z=-2.92), cuadros f0 + k.
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from comun import *

N = 225
CZ = -2.2                       # centro del cilindro (z local); piso en -2.92
EXT = .9                        # extensión inicial del vástago
TH = math.radians(-55)          # ángulo del reguero de aceite (frente-derecha, evita la placa y los puertos)
def mz(z): return z + CZ        # z del cilindro -> z local de la estación
def orb(ang, dist, z): a = math.radians(ang); return (dist * math.sin(a), -dist * math.cos(a), z)

def construir(O, f0):
    antes = set(bpy.data.objects)
    C = cilindro('sucio')

    def clave(o, prop, f, v, interp='BEZIER', easing='AUTO', idx=None):
        """Una clave suelta con interpolación propia; f es cuadro LOCAL (se suma el desfase f0)."""
        f = f0 + f
        if idx is None: setattr(o, prop, v)
        else: getattr(o, prop)[idx] = v
        o.keyframe_insert(prop, frame=f) if idx is None else o.keyframe_insert(prop, frame=f, index=idx)
        for fc in fcs(o.id_data if hasattr(o, 'id_data') and not hasattr(o, 'animation_data') else o):
            if fc.data_path == prop and (idx is None or fc.array_index == idx):
                for k in fc.keyframe_points:
                    if abs(k.co[0] - f) < .01: k.interpolation = interp; k.easing = easing

    def mover(o, fa, fb, desde, hasta, prop='location', idx=None):
        """Llegada expo ease-out de 'desde' a 'hasta' (sin rebote)."""
        clave(o, prop, fa, desde, 'EXPO', 'EASE_OUT', idx); clave(o, prop, fb, hasta, 'EXPO', 'EASE_OUT', idx)

    # ---------- estado inicial: vástago medio extendido ----------
    for k in ('piston', 'vastago'): C[k].location.z = EXT

    # ---------- aceite ----------
    ACE = M['aceite'].copy(); _b = ACE.node_tree.nodes['Principled BSDF']   # aceite: ámbar oscuro, capa brillante
    _b.inputs['Base Color'].default_value = (*srgb('#4a2c0a'), 1); _b.inputs['Roughness'].default_value = .04
    _b.inputs['Transmission Weight'].default_value = .15; _b.inputs['Coat Weight'].default_value = 1; _b.inputs['Coat Roughness'].default_value = .01
    def reguero(pts, nombre, rad, padre, th=TH, sub=4):
        """Hilo de aceite pegado a la superficie. pts = [(r, z, dθ_grados, grosor)] en coords locales del cilindro."""
        cu = bpy.data.curves.new(nombre, 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = rad; cu.bevel_resolution = 4; cu.use_fill_caps = True
        cu.bevel_factor_mapping_end = 'SPLINE'
        densos = []
        for a, b in zip(pts[:-1], pts[1:]):
            for i in range(sub): t = i / sub; densos.append(tuple(a[j] + (b[j] - a[j]) * t for j in range(4)))
        densos.append(pts[-1])
        sp = cu.splines.new('POLY'); sp.points.add(len(densos) - 1)
        for p, (r, z, d, g) in zip(sp.points, densos):
            ang = th + math.radians(d); p.co = (r * math.cos(ang), r * math.sin(ang), z, 1); p.radius = g
        o = bpy.data.objects.new(nombre, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(ACE)
        o.parent = padre; return o

    # trazo: borde del sello -> tapa -> barril -> base (r = radio superficie + medio grosor)
    T_TAPA = [(.245, 3.872, 0, .6), (.305, 3.866, 0, .9), (.312, 3.80, .3, 1), (.36, 3.769, .4, 1.1), (.62, 3.769, .6, 1.2),
              (.631, 3.70, .6, 1.2), (.631, 3.52, .2, 1.0), (.631, 3.38, -.3, 1.3)]
    T_BARRIL = [(.512, 3.31, -.5, 1.1), (.511, 3.0, -.2, .9), (.511, 2.5, .6, .8), (.511, 1.9, 1.1, .85), (.511, 1.3, .6, .75),
                (.511, .8, .1, .8), (.511, .48, -.2, 1.0), (.53, .40, -.2, 1.2), (.511, .36, -.2, 1.3)]
    T_BASE = [(.55, .348, -.2, 1.3), (.62, .348, -.2, 1.2), (.631, .30, -.2, 1.1), (.631, .12, -.1, 1.0), (.632, .02, 0, 1.4)]
    viejos = [reguero(T_TAPA, 'aceite_tapa', .026, C['tapa']), reguero(T_BARRIL, 'aceite_barril', .026, C['barril']),
              reguero(T_BASE, 'aceite_base', .026, C['base'])]
    # hilo fresco que baja (un poco desplazado en ángulo), se revela con bevel_factor_end
    dd = lambda T, s: [(r + .002, z, d + s, g * 1.15) for r, z, d, g in T]
    fresco = [reguero(dd(T_TAPA, 4), 'fresco_tapa', .016, C['tapa']), reguero(dd(T_BARRIL, 4.5), 'fresco_barril', .016, C['barril']),
              reguero(dd(T_BASE, 4.5), 'fresco_base', .016, C['base'])]
    for o, (fa, fb) in zip(fresco, [(4, 22), (22, 62), (62, 74)]):
        cu = o.data; cu.bevel_factor_end = 0; cu.keyframe_insert('bevel_factor_end', frame=f0 + fa)
        cu.bevel_factor_end = 1; cu.keyframe_insert('bevel_factor_end', frame=f0 + fb)
    # película grasienta: manchas brillantes difusas en la tapa y el barril (aceite seco)
    for nombre, r, z, padre, sx, sz in [('mancha_tapa', .628, 3.55, C['tapa'], .10, .17), ('mancha_barril', .507, 2.7, C['barril'], .09, .5)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1); o = bpy.context.object
        o.scale = (sx, .006, sz); o.rotation_euler.z = TH + math.pi / 2 + math.radians(2.5)
        o.location = (r * math.cos(TH + math.radians(2.5)), r * math.sin(TH + math.radians(2.5)), z)
        o.data.materials.append(ACE); bpy.ops.object.shade_smooth(); o.parent = padre

    # gotas: se forman en el borde de la base y caen al piso (gravedad: QUAD ease-in)
    PISO = -2.92
    gx, gy = .645 * math.cos(TH + math.radians(4.5)), .645 * math.sin(TH + math.radians(4.5))
    def gota(f_cae, i):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.028); o = bpy.context.object
        bpy.ops.object.shade_smooth(); o.data.materials.append(ACE); o.name = f'gota{i}'
        z0 = mz(-.03); caida = max(1, round(math.sqrt(2 * (z0 - PISO) / 9.81) * FPS))
        clave(o, 'scale', 1, (0, 0, 0), 'CONSTANT'); clave(o, 'scale', f_cae - 12, (.2, .2, .2), 'LINEAR')
        clave(o, 'scale', f_cae, (1, 1, 1.35), 'CONSTANT'); clave(o, 'scale', f_cae + caida, (0, 0, 0), 'CONSTANT')
        clave(o, 'location', f_cae - 12, (gx, gy, z0 + .01), 'LINEAR'); clave(o, 'location', f_cae, (gx, gy, z0 - .012), 'QUAD', 'EASE_IN')
        clave(o, 'location', f_cae + caida, (gx, gy, PISO + .01), 'CONSTANT')
        return f_cae + caida
    impactos = [gota(f, i) for i, f in enumerate((30, 48, 64, 79, 93, 105))]

    # charco: elipsoides planos que crecen + ondita en cada impacto (aceite más oscuro: espejo pardo)
    CHA = ACE.copy(); CHA.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#24170a'), 1)
    CHA.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0
    charco = []
    for i, (dx, dy, sx, sy, s0) in enumerate([(0, 0, .62, .42, .4), (.24, -.14, .42, .3, .25), (-.2, .1, .36, .28, .3), (.08, .2, .3, .22, .2)]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=16, radius=1); o = bpy.context.object
        bpy.ops.object.shade_smooth(); o.data.materials.append(CHA); o.name = f'charco{i}'
        o.location = (gx * 1.25 + dx, gy * 1.25 + dy, PISO); o.rotation_euler.z = TH + i * .7
        clave(o, 'scale', 1, (sx * s0, sy * s0, .012), 'BEZIER'); clave(o, 'scale', 112, (sx, sy, .014), 'BEZIER')
        charco.append(o)
    for i, f in enumerate(impactos):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.08, major_segments=48, minor_segments=8); o = bpy.context.object
        o.data.materials.append(CHA); o.location = (gx, gy, PISO + .004); bpy.ops.object.shade_smooth()
        clave(o, 'scale', 1, (0, 0, 0), 'CONSTANT'); clave(o, 'scale', f - 1, (0, 0, 0), 'CONSTANT')
        clave(o, 'scale', f, (.03, .03, .05), 'EXPO', 'EASE_OUT'); clave(o, 'scale', f + 14, (.16, .16, .03), 'LINEAR')
        clave(o, 'scale', f + 15, (0, 0, 0), 'CONSTANT')

    # ---------- señal de falla: anillo rojo en el sello de la tapa (f60-90) ----------
    rojo = M['rojo'].copy(); bp = rojo.node_tree.nodes['Principled BSDF']; em = bp.inputs['Emission Strength']
    anillo = toro(.24, .02, 3.875, rojo); anillo.parent = C['sello_tapa']
    for f, v in [(1, 0), (58, 0), (68, 9), (80, 6), (94, 0)]: em.default_value = v; em.keyframe_insert('default_value', frame=f0 + f)
    for f, v in [(1, 0), (58, 0), (59, 1), (94, 1), (95, 0)]:   # oculto fuera del destello
        anillo.scale = (v, v, v); anillo.keyframe_insert('scale', frame=f0 + f)
        for fc in fcs(anillo):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    gl = destello(f0 + 68, (.18, -.32, mz(3.95)), energia=6, color=ROJO, dur=24)

    # ---------- desarmado (106-225) ----------
    pos4t = [(.55 * math.cos(k * math.pi / 2 + math.pi / 4), .55 * math.sin(k * math.pi / 2 + math.pi / 4)) for k in range(4)]
    # 1) el conjunto se eleva un poco del piso (flota)
    mover(C['centro'], 112, 160, (0, 0, CZ), (0, 0, CZ + .55))
    # 2) tuercas de arriba: giran y suben, escalonadas
    for k, (g, (x, y)) in enumerate(zip(C['tuercas_arriba'], pos4t)):
        fa = 106 + 4 * k; t = hijos(g)[0]; rz = t.rotation_euler.z
        clave(t, 'rotation_euler', fa, rz, 'SINE', 'EASE_IN', 2); clave(t, 'rotation_euler', fa + 22, rz + 5 * math.pi, 'EXPO', 'EASE_OUT', 2)
        clave(t, 'rotation_euler', fa + 50, rz + 7 * math.pi, 'EXPO', 'EASE_OUT', 2)
        # se desenrosca subiendo por el tirante y luego vuela a su lugar
        clave(g, 'location', fa, (0, 0, 0), 'SINE', 'EASE_IN'); clave(g, 'location', fa + 22, (0, 0, .2), 'EXPO', 'EASE_OUT')
        clave(g, 'location', fa + 50, (x * .4, y * .4, 2.6), 'EXPO', 'EASE_OUT')
    # 3) tapa: se despega y sube; luego acompaña al vástago
    clave(C['tapa'], 'location', 124, (0, 0, 0), 'EXPO', 'EASE_OUT'); clave(C['tapa'], 'location', 148, (0, 0, .6), 'BEZIER')
    clave(C['tapa'], 'location', 152, (0, 0, .62), 'EXPO', 'EASE_OUT'); clave(C['tapa'], 'location', 188, (0, 0, 1.85), 'EXPO', 'EASE_OUT')
    clave(C['sello_tapa'], 'location', 124, (0, 0, 0), 'EXPO', 'EASE_OUT'); clave(C['sello_tapa'], 'location', 148, (0, 0, .6), 'BEZIER')
    clave(C['sello_tapa'], 'location', 152, (0, 0, .62), 'EXPO', 'EASE_OUT'); clave(C['sello_tapa'], 'location', 196, (0, 0, 2.25), 'EXPO', 'EASE_OUT')
    # 4) vástago + pistón salen hacia arriba (pistón queda sobre el barril, sellos viejos a la vista)
    for k in ('piston', 'vastago'): mover(C[k], 146, 188, (0, 0, EXT), (0, 0, 3.0))
    # 5) tirantes: suben y se abren como un marco alrededor
    for k, (g, (x, y)) in enumerate(zip(C['tirantes'], pos4t)):
        fa = 162 + 4 * k; ab = 1.25 / .55 - 1
        clave(g, 'location', fa, (0, 0, 0), 'EXPO', 'EASE_OUT'); clave(g, 'location', fa + 36, (x * ab, y * ab, .6), 'EXPO', 'EASE_OUT')
    # 6) base baja y tuercas de abajo se separan
    mover(C['base'], 176, 206, (0, 0, 0), (0, 0, -.38))
    for k, (g, (x, y)) in enumerate(zip(C['tuercas_abajo'], pos4t)):
        fa = 178 + 3 * k; t = hijos(g)[0]; rz = t.rotation_euler.z
        mover(t, fa, fa + 30, rz, rz - 4 * math.pi, prop='rotation_euler', idx=2)
        clave(g, 'location', fa, (0, 0, 0), 'EXPO', 'EASE_OUT'); clave(g, 'location', fa + 30, (x * .45, y * .45, -.8), 'EXPO', 'EASE_OUT')
    # deriva lenta final: todo sigue respirando
    clave(C['centro'], 'location', 225, (0, 0, CZ + .62), 'LINEAR')
    fc0 = [fc for fc in fcs(C['centro']) if fc.array_index == 2][0]
    for k in fc0.keyframe_points:
        if abs(k.co[0] - (f0 + 160)) < .01: k.interpolation = 'LINEAR'

    # tira que saca brillo al aceite (luz propia de la estación)
    luz('brillo_aceite', orb(-5, 6, 1.5), .3, 220, '#fff4e8', mira=(0, 0, -.6), sy=5)
    anclar(antes, O, 'est_fuga')
    # cámara: un solo paseo por el lado -Y, derivando hacia +X (ángulo 8° -> 46°)
    return [(15,  orb(8, 14.0, 1.4),  (0, 0, .35)),        # plano medio: cilindro entero + charco
            (105, orb(28, 6.4, 3.0),  (0, 0, mz(3.4))),    # acercamiento a la tapa que gotea
            (150, orb(36, 11.5, 3.3), (0, 0, mz(4.0))),    # tuercas y tapa saliendo
            (210, orb(46, 18.0, 3.0), (0, 0, 1.75))]       # vista explosionada completa, sale hacia +X

if __name__ == '__main__':
    suelto(sys.modules[__name__], args())
