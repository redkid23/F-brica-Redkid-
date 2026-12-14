# El paseo por el taller: UNA toma continua que recorre las estaciones del proceso, sin cortes (como un recorrido de cámara por el lugar).
#   /opt/bpyenv/bin/python tools/taller3d/paseo.py -- --prueba --frames 230          (render: -- --res 1080 --muestras 16)
# Estaciones en fila sobre +X, separadas 16 unidades; la cámara camina por el lado -Y. Piso del taller en z = -2.92.
# Colores 60-30-10: concreto/acero/grafito 60 · azul acero (gabinetes, franja de pared, resplandor) 30 · naranja (líneas del piso, sellos, chispas) 10.
import sys, os, importlib; sys.path.insert(0, os.path.dirname(__file__))
from comun import *

SEP = 16.0
ESTACIONES = ['estacion_fuga', 'estacion_inspeccion', 'estacion_cromo', 'estacion_armado']
PISO = -2.92

def piso_taller():
    bpy.ops.mesh.primitive_plane_add(size=1, location=(24, -6, PISO)); p = bpy.context.object; p.scale = (110, 70, 1)
    m = textura(mat('concreto', '#2b2e32', 0, .3), 3, .04, (.16, .5)); suciedad(m, '#1f2124', 1.1, .45, .6)
    p.data.materials.append(m)
    junta = mat('junta', '#141618', 0, .8)                     # juntas del concreto cada 6 unidades
    for x in range(-24, 76, 6): caja(.025, 70, .003, x, -6, PISO + .001, junta, 0)
    for y in range(-40, 30, 6): caja(110, .025, .003, 24, y, PISO + .001, junta, 0)
    # líneas de seguridad naranjas a lo largo del pasillo (10 %)
    for y in (-3.2, -3.5):
        caja(80, .06, .004, 24, y, PISO + .002, mat('linea', NAR, 0, .55), 0)

def nave():
    """Pared de lámina, columnas, franja azul acero, estantes, gabinetes y luces de techo."""
    lamina = textura(mat('lamina', '#2a2f36', .7, .42), 2, .02, (.35, .5))
    # pared corrugada: tiras verticales alternas
    for k in range(120):
        x = -14 + k * .7; caja(.34, .08, 13, x, 9 + (.05 if k % 2 else 0), PISO + 6.5, lamina, 0)
    caja(84, .12, 1.4, 24, 8.85, PISO + .7, mat('franja', AZUL, .2, .4), .01)                       # franja azul acero (30 %)
    acero_viga = mat('viga', '#3b4148', .8, .45)
    for x in range(-8, 64, 8):                                                                     # columnas tipo I en la pared
        caja(.5, .5, 13, x, 8.5, PISO + 6.5, acero_viga, .01)
    for x in (8, 24, 40):                                                                          # columnas en primer plano: dan paralaje al caminar
        caja(.45, .45, 13, x, -5.2, PISO + 6.5, acero_viga, .01)
        caja(.9, .9, .12, x, -5.2, PISO + .06, acero_viga, .01)
    caja(84, .4, .5, 24, 8.4, PISO + 10.5, acero_viga, .01); caja(84, .4, .5, 24, -5.2, PISO + 10.5, acero_viga, .01)  # vigas del techo
    # estantes con cajas entre estaciones
    gab = mat('gabinete', AZUL, .3, .38); carton = textura(mat('carton', '#6b5a45', 0, .8), 20, .05, (.7, .9))
    for x in (-8, 8, 24, 40, 56):
        for z in (0, 1.6, 3.2):
            caja(3.2, 1.0, .06, x, 7.6, PISO + .6 + z, acero_viga, .005)
            for j in range(3): caja(.7, .6, .55, x - 1 + j * .95, 7.6, PISO + .93 + z, carton if (j + int(z)) % 2 else gab, .01)
        for dx in (-1.55, 1.55): caja(.08, 1.0, 4.4, x + dx, 7.6, PISO + 2.2, acero_viga, .005)
    for x in (3.5, 19.5, 35.5, 51.5):                                                              # gabinetes de herramienta azul acero
        caja(1.6, .8, 1.1, x, 7.4, PISO + .55, gab, .015)
        for j in range(4): caja(1.5, .02, .02, x, 7.0, PISO + .2 + j * .25, M['cepillado'], 0)
    # luminarias de techo: tiras emisivas + luz de área real encima de cada estación
    emis = mat('lampara', '#ffffff', 0, .5, emis='#eef3f8', emis_f=6)
    for x in range(-8, 64, 4): caja(2.4, .25, .06, x, 1.5, PISO + 10, emis, 0)

def luces_estacion(x):
    """Las luces de producto de estudio() alrededor de cada estación (el look de las escenas sueltas)."""
    luz(f'principal{x}', (x - 4, -5, 5), 3, 1100, mira=(x, 0, .5))
    luz(f'tira_izq{x}', (x - 3.5, 2, 1), .5, 750, '#dfe8f2', sy=7)
    luz(f'tira_der{x}', (x + 3.8, 1.5, 1), .5, 600, '#ffe2c4', sy=7)
    luz(f'contra{x}', (x, 6, 3), 4, 900, '#9fb8d0', mira=(x, 0, 0))
    luz(f'techo{x}', (x, 0, 7), 4, 450, mira=(x, 0, 0))

if __name__ == '__main__':
    A = args()
    mods = []
    for nombre in ESTACIONES:
        try: mods.append(importlib.import_module(nombre))
        except ModuleNotFoundError: print('falta', nombre, '(se deja el hueco)'); mods.append(None)
    total = sum(m.N if m else 225 for m in mods)
    S = nueva_escena(total, A)
    w = bpy.data.worlds.new('mundo'); S.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb('#0b0e12'), 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = .5
    piso_taller(); nave()
    claves, f0 = [], 0
    for i, m in enumerate(mods):
        x = i * SEP; luces_estacion(x)
        if m:
            for c in m.construir(Vector((x, 0, 0)), f0):
                k, p, o = c[:3]; claves.append((f0 + k, (p[0] + x, p[1], p[2]), (o[0] + x, o[1], o[2]), *c[3:]))
        f0 += m.N if m else 225
    claves.sort(key=lambda c: c[0])
    cam, mira = camara(claves, fstop=4)
    # el resplandor azul de fondo de estudio() sigue a la cámara (profundidad detrás de las estaciones, sin piso propio)
    estudio(piso=False, luces=False, brillo_fondo=.18)
    render(A, 'paseo')
