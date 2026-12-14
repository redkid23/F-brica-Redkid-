# Estación del paseo: el cilindro reparado se arma solo y pasa la prueba de presión (mangueras + manómetro, el vástago trabaja).
#   prueba suelta: /opt/bpyenv/bin/python tools/taller3d/estacion_armado.py -- --prueba --frames 200
# 270 cuadros (9 s): 1–135 armado · 136–230 prueba de presión · 231–270 toma final (deja aire para la tarjeta).
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from comun import *

N = 270
def orb(ang, dist, alt): r = math.radians(ang); return (dist * math.sin(r), -dist * math.cos(r), alt)

def construir(O, f0):
    antes = set(bpy.data.objects)
    P = cilindro('limpio')

    # ---------- armado: cada pieza llega volando y encaja (expo.out) ----------
    llegadas = [  # grupo, cuadro de llegada, desplazamiento inicial, giro inicial
        (P['base'], 22, (0, 0, -3.4), (0, 0, 1.6)), (P['barril'], 40, (2.6, .4, .6), (0, 1.1, .5)), (P['piston'], 58, (-2.4, .6, 1.8), (1.7, 0, .5)),
        (P['vastago'], 74, (0, 0, 4.4), (0, 0, 3.0)), *[(t, 86 + 4 * k, d, r) for k, (t, d, r) in enumerate(zip(P['tirantes'],
        [(2.2, 2.2, 1.2), (-2.2, 2.2, -1.0), (-2.2, -2.2, 1.2), (2.2, -2.2, -1.0)], [(0, .5, 0), (0, -.5, 0), (.5, 0, 0), (-.5, 0, 0)]))],
        (P['tapa'], 106, (0, 0, 6.5), (0, 0, -2.2)), (P['sello_tapa'], 116, (1.8, -1.0, 3.4), (1.6, 0, 0)),
        *[(t, 122 + 2 * k, (0, 0, 1.6), (0, 0, 4)) for k, t in enumerate(P['tuercas_arriba'])],
        *[(t, 122 + 2 * k, (0, 0, -1.4), (0, 0, -4)) for k, t in enumerate(P['tuercas_abajo'])]]
    for o, f, d, r in llegadas:
        o.location = d; o.rotation_euler = r
        for ff in (1, f - 26): o.keyframe_insert('location', frame=f0 + ff); o.keyframe_insert('rotation_euler', frame=f0 + ff)
        o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.keyframe_insert('location', frame=f0 + f); o.keyframe_insert('rotation_euler', frame=f0 + f)
        for fc in fcs(o):
            for k in fc.keyframe_points: k.interpolation = 'EXPO'; k.easing = 'EASE_OUT'
    for f, z in [(22, -2.0), (40, -.4), (58, -1.6), (74, 1.6), (106, 1.7), (116, 1.9)]: destello(f0 + f, (0, -.7, z))

    # ---------- prueba de presión: el vástago (y el pistón) salen y vuelven ----------
    for o in (P['vastago'], P['piston']):
        for f, z in [(150, 0), (196, 1.5), (226, 1.5), (262, .9)]:
            o.location = (0, 0, z); o.keyframe_insert('location', frame=f0 + f)
        for fc in fcs(o):
            for k in fc.keyframe_points:
                if k.co[0] >= f0 + 150: k.interpolation = 'BEZIER'

    # ---------- manómetro sobre un pie, al lado derecho ----------
    G = grupo('manometro'); G.scale = (1.25, 1.25, 1.25); G.location = (1.75, -.35, -.55); G.rotation_euler = (math.pi / 2, 0, math.radians(-12))
    partes = [cil(.46, .14, -.07, M['oscuro'], bisel=.02), tubo(.44, .395, .05, .06, M['cromo'], bisel=.006)]       # caja y aro cromado
    cara = cil(.4, .01, .065, mat('cara', '#e4e7ea', 0, .45), bisel=0); partes.append(cara)
    vidrio = cil(.41, .01, .09, mat('vidrio', '#ffffff', 0, .02), bisel=0); vidrio.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1
    vidrio.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .25; partes.append(vidrio)
    marca = mat('marcas', '#1b1f24', 0, .5)
    for i in range(41):                                       # escala 0–5000 PSI en 270°
        a = math.radians(225 - i * 270 / 40); largo = .07 if i % 5 == 0 else .035
        c = caja(.012 if i % 5 == 0 else .007, largo, .006, (.36 - largo / 2) * math.cos(a), (.36 - largo / 2) * math.sin(a), .075, marca if i < 32 else M['rojo'], 0)
        c.rotation_euler.z = a - math.pi / 2; partes.append(c)
    aguja = grupo('aguja'); aguja.parent = G; aguja.location = (0, 0, .08)
    ag = caja(.018, .33, .008, 0, .13, 0, mat('aguja', NAR, 0, .4, emis=NAR, emis_f=1.5), 0); ag.parent = aguja
    eje = cil(.035, .03, .075, M['cromo'], bisel=.004); partes.append(eje)
    for o in partes: o.parent = G
    pie = grupo('pie', [cil(.06, 1.9, -2.9, M['oscuro'], x=1.75, y=-.35, bisel=.01), cil(.32, .06, -2.92, M['oscuro'], x=1.75, y=-.35, bisel=.01)])
    aguja.rotation_euler.z = math.radians(225 - 90)            # 0 PSI apunta abajo-izquierda
    # la aguja sube a ~3000 PSI con la presión y se queda firme (sin fugas)
    for f, psi in [(150, 0), (196, 3000), (226, 3000), (262, 2400)]:
        aguja.rotation_euler.z = math.radians(135 - psi / 5000 * 270); aguja.keyframe_insert('rotation_euler', frame=f0 + f, index=2)
    destello(f0 + 196, (0, -.8, 1.4), 200)
    # el manómetro y su pie entran deslizándose desde la derecha antes de la prueba
    for o in (G, pie):
        x0 = o.location.x; o.location.x = x0 + 4; o.keyframe_insert('location', frame=f0 + 128); o.location.x = x0; o.keyframe_insert('location', frame=f0 + 146)
        sc = tuple(o.scale); o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 + 127); o.scale = sc; o.keyframe_insert('scale', frame=f0 + 128)
        for fc in fcs(o):
            for k in fc.keyframe_points: k.interpolation = 'EXPO'; k.easing = 'EASE_OUT'

    # ---------- mangueras hidráulicas: se "dibujan" desde los puertos al manómetro ----------
    def manguera(nombre, puntos, k0):
        cu = bpy.data.curves.new(nombre, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .045; cu.bevel_resolution = 6; cu.use_fill_caps = True
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(puntos) - 1)
        for bp, p in zip(sp.bezier_points, puntos): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        o = bpy.data.objects.new(nombre, cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(M['goma'])
        cu.bevel_factor_end = 0; cu.keyframe_insert('bevel_factor_end', frame=f0 + k0); cu.bevel_factor_end = 1; cu.keyframe_insert('bevel_factor_end', frame=f0 + k0 + 16)
        return o
    zc = -2.2
    manguera('manguera1', [(.72, 0, zc + .69), (1.1, -.1, zc + .5), (1.5, -.3, -1.2), (1.75, -.35, -.98)], 132)
    manguera('manguera2', [(.72, 0, zc + 3.34 - .35 + .34 - .34), (1.15, -.15, .6), (1.75, -.3, .2), (1.75, -.35, -.12)], 138)

    anclar(antes, O, 'est_armado')
    return [(15, orb(-70, 16.5, 2.8), (0, 0, .6)), (90, orb(-38, 13.0, 1.6), (0, 0, .3)), (140, orb(-8, 12.6, 1.0), (.7, 0, .4)),
        (226, orb(8, 12.2, .8), (.7, 0, .7)), (270, orb(18, 12.6, .5), (.5, 0, .9))]

if __name__ == '__main__':
    suelto(sys.modules[__name__], args())
