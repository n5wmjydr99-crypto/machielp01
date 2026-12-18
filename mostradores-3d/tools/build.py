#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera los archivos 3MF listos para imprimir de un mostrador QR + NFC.

    python3 tools/build.py disenos/cuenta1.json

Necesita: openscad, python3 con numpy y segno.
Opcional: prusa-slicer (estima tiempo/filamento), xvfb-run (vistas PNG),
          zbarimg (comprueba que el QR impreso se pueda leer).

Sale UN 3MF con varias camas (placas): cada cama es una impresión.
Las piezas de un mismo color van juntas en una cama; las de 2 colores van
juntas en otra, con la pausa para el cambio de filamento en la capa 10.
La cama por defecto es de 260 x 260 mm (Creality SparkX i7); se cambia con
"cama_mm" en el JSON del diseño.
Necesita además shapely (para calar las letras del logo).
"""
import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import segno
from shapely.geometry import LineString, Point, Polygon, box
from shapely import set_precision
from shapely.ops import nearest_points, unary_union

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "mostrador.scad"
PERFILES = ROOT / "tools" / "perfiles"

CAMA = 260.0          # Creality SparkX i7: 260 x 260 x 255 mm (se cambia con "cama_mm")
MARGEN = 8.0
SEPARACION = 6.0
PLACA_T = 1.8         # = PLACA_T de mostrador.scad
CAPA = 0.2
Z_CAMBIO = round(PLACA_T + CAPA, 2)   # primera capa en el 2do color (2.0 mm)

COLORES = {
    "blanco": "#F4F4F2", "negro": "#1B1B1B", "naranja": "#EC7000",
    "gris claro": "#C9CDD2", "gris": "#8E9399", "azul": "#1F4FA0",
    "rojo": "#D0202A", "amarillo": "#F7C600", "verde": "#1E8E3E",
    "celeste": "#4FB3E8", "dorado": "#C9A227", "plateado": "#B8BCC2",
    "verde lima": "#C8D62E", "azul marino": "#26408B",
}

# pieza -> volúmenes (nombre, partes de mostrador.scad, clave de color)
PIEZAS = [
    ("Base", [("Base", ["base"], "base")]),
    ("Panel", [("Panel", ["panel_body"], "panel"),
               ("Textos del panel", ["panel_txt", "panel_pernos"], "texto")]),
    ("Soporte lateral 1", [("Soporte", ["gusset"], "soporte")]),
    ("Soporte lateral 2", [("Soporte", ["gusset"], "soporte")]),
    ("Logo banco", [("Logo calado", ["tile_body"], "logo"),
                    ("Detalle logo", ["tile_det"], "logo_detalle")]),   # solo si hay color "logo_detalle"
    ("Texto banco", [("Texto banco", ["txt_body"], "logo_texto")]),      # solo si hay color "logo_texto"
    ("Ficha QR", [("Ficha QR", ["qr_body"], "ficha"),
                  ("Codigo QR", ["qr_det"], "texto")]),
    ("Ficha NFC", [("Ficha NFC", ["nfc_body"], "ficha"),
                   ("Icono NFC", ["nfc_det"], "texto")]),
]


# nombre corto de cada pieza (para el nombre del archivo)
SLUG = {"Base": "base", "Panel": "panel", "Soporte lateral 1": "soportes", "Soporte lateral 2": "soportes",
        "Logo banco": "logo-banco", "Texto banco": "texto-banco", "Ficha QR": "ficha-qr",
        "Ficha NFC": "ficha-nfc"}
ORDEN = [n for n, _ in PIEZAS]


def piezas_def(cfg):
    """PIEZAS sin los volúmenes cuyo color no está en el diseño (p. ej. un logo de un solo color)."""
    out = [(n, [v for v in vols if v[2] in cfg["colores"]]) for n, vols in PIEZAS]
    return [(n, vols) for n, vols in out if vols]


# ----------------------------------------------------------------- utilidades
def hexcol(cfg, clave):
    nombre = cfg["colores"][clave]
    return nombre if nombre.startswith("#") else COLORES[nombre.lower()]


def scad_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"Falló: {' '.join(map(str, cmd))}\n{r.stdout}\n{r.stderr}")
    return r


def leer_stl(path):
    data = Path(path).read_bytes()
    if data[:5] == b"solid" and b"facet" in data[:400]:
        nums = re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data)
        return np.array(nums, dtype=np.float64).reshape(-1, 3, 3)
    n = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(data, dtype=dt, count=n, offset=84)["v"].astype(np.float64)


def indexar(tris):
    v = tris.reshape(-1, 3)
    uniq, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    return uniq, f[ok]


# ----------------------------------------------------------------- generación
def escribir_config(cfg, destino):
    qr = segno.make(cfg["qr_contenido"], error="m")
    filas = [list(r) for r in qr.matrix_iter(border=0)]
    filas = [[1 if b else 0 for b in r] for r in filas]
    L = [
        "// Generado por tools/build.py - editá disenos/<cuenta>.json y volvé a correrlo",
        'part = "assembly";',
        f"TIENDA_L1 = {scad_str(cfg['tienda_linea1'])};",
        f"TIENDA_L2 = {scad_str(cfg['tienda_linea2'])};",
        f"LOGO_TIPO = {scad_str(cfg.get('logo_tipo', 'texto'))};",
        f"LOGO_TXT = {scad_str(cfg.get('logo_banco_texto', ''))};",
        f"CARD_TITLE = {scad_str(cfg['tarjeta_titulo'])};",
        f"CARD_SUB = {scad_str(cfg['tarjeta_subtitulo'])};",
        f"CARD_SUB2 = {scad_str(cfg.get('tarjeta_subtitulo2', ''))};",
        "CAMPOS = [" + ", ".join(f"[{scad_str(a)}, {scad_str(b)}]" for a, b in cfg["campos"]) + "];",
        f"HINTS = {'true' if cfg.get('indicaciones', True) else 'false'};",
        f"HINT_QR = {scad_str(cfg.get('indicacion_qr', 'ESCANEÁ EL QR'))};",
        f"HINT_NFC = {scad_str(cfg.get('indicacion_nfc', 'ACERCÁ TU CELULAR'))};",
    ]
    for var, clave in [("COL_BASE", "base"), ("COL_PANEL", "panel"), ("COL_TEXTO", "texto"),
                       ("COL_LOGO", "logo"),
                       ("COL_SOPORTE", "soporte"), ("COL_FICHA", "ficha")]:
        L.append(f'{var} = "{hexcol(cfg, clave)}";')
    L.append(f'COL_LOGO_DET = "{hexcol(cfg, "logo_detalle" if "logo_detalle" in cfg["colores"] else "logo")}";')
    L.append(f'COL_LOGO_TXT = "{hexcol(cfg, "logo_texto" if "logo_texto" in cfg["colores"] else "logo")}";')
    L.append(f"// QR: {cfg['qr_contenido']}  (versión {qr.version}, corrección {qr.error})")
    L.append("QR = [\n" + ",\n".join("  [" + ",".join(map(str, r)) + "]" for r in filas) + "\n];")
    L.append("module logo_huecos2d() {}   // lo completa calar_logo()")
    L.append("module logo_puentes_sim2d() {}   // lo completa puentes_logo()")
    L.append("module logo_puentes_txt2d() {}   // lo completa puentes_logo()")
    L.append("include <../../../src/mostrador.scad>")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(L) + "\n", encoding="utf-8")
    return qr


# ----------------------------------------------------------------- logo calado
PUENTE = 1.2        # ancho de los puentecitos que sostienen los "ojos" de las letras
LOGO_S = 40.0       # = LOGO_S de mostrador.scad
TILE_HOLES = [(6, 6), (34, 34)]
HOLE_R = 3.1 / 2


def _anillos_svg(txt):
    anillos = []
    for d in re.findall(r'd="([^"]+)"', txt):
        for sub in re.split(r"[zZ]", d):
            pts = [(float(x), -float(y)) for x, y in re.findall(r"(-?[\d.eE+]+),(-?[\d.eE+]+)", sub)]
            if len(pts) >= 3:
                anillos.append(pts)
    return anillos


def _conectado(letra, ojo, r):
    """¿El centro del ojo sigue unido a la placa aunque se adelgace todo r mm?"""
    x0, y0, x1, y1 = letra.bounds
    zona = box(x0 - 3, y0 - 3, x1 + 3, y1 + 3)
    e = zona.difference(letra).buffer(-r)
    isla = ojo.buffer(-r)
    if isla.is_empty:
        return False
    pi = isla.representative_point()
    borde = Point(x0 - 2.5, y0 - 2.5)
    return any(c.contains(pi) and c.contains(borde) for c in getattr(e, "geoms", [e]))


def _puentes(letra):
    """Corta el trazo de la letra para unir cada ojo (el centro de la a, o,
    e...) con el resto de la placa. Prueba 72 direcciones y se queda con la
    que menos trazo corta (mejor si es recta) y deja un puente de verdad."""
    r = PUENTE * 0.75 / 2      # puente real >= 0.9 mm
    while letra.interiors:
        ojo = Polygon(letra.interiors[0])
        c = ojo.centroid if ojo.centroid.within(ojo) else ojo.representative_point()
        mejor = None
        for k in range(72):
            a = np.radians(k * 5)
            barra = LineString([(c.x, c.y), (c.x + np.cos(a) * 15, c.y + np.sin(a) * 15)]).buffer(
                PUENTE / 2, cap_style=2)
            corte = letra.intersection(barra)
            trozos = [t for t in getattr(corte, "geoms", [corte])
                      if t.geom_type == "Polygon" and t.distance(ojo.exterior) < 1e-6]
            if not trozos:
                continue
            cand = letra.difference(unary_union(trozos)).buffer(0)
            if cand.geom_type != "Polygon" or len(cand.interiors) >= len(letra.interiors):
                continue          # no llegó a atravesar el trazo o partió la letra
            if not _conectado(cand, ojo, r):
                continue          # el puente sale a una ranura demasiado angosta
            area = sum(t.area for t in trozos)
            if k % 18:            # se prefieren puentes rectos (vertical/horizontal),
                area *= 1.25      # como en las letras de plantilla (stencil)
            if mejor is None or area < mejor[0]:
                mejor = (area, cand)
        if mejor is None:
            raise RuntimeError("no encontré dónde poner el puente de una letra del logo")
        letra = mejor[1]
    return letra


def calar_logo(config_scad, tmp):
    """Arma logo_huecos2d(): las letras del logo con puentecitos, para
    atravesar la placa naranja (un solo color) y que se vea el panel blanco."""
    svg = tmp / "logo_letras.svg"
    run(["openscad", "-D", 'part="logo_letras2d"', "-o", str(svg), str(config_scad)])
    g = Polygon()
    for anillo in _anillos_svg(svg.read_text()):
        g = g.symmetric_difference(Polygon(anillo).buffer(0))
    letras = [_puentes(p) for p in getattr(g, "geoms", [g])]
    huecos = unary_union(letras)
    # limpiar astillas y puntos pegados que deja el corte, y fijar a 0.001 mm
    huecos = huecos.buffer(-0.02, join_style="mitre").buffer(0.02, join_style="mitre")
    huecos = set_precision(huecos.simplify(0.005), 0.001)
    if not huecos.is_valid:
        raise RuntimeError("el contorno del logo calado quedó inválido")
    # controles: que la placa no quede con islas sueltas ni puentes finitos
    placa = box(0, 0, LOGO_S, LOGO_S).difference(huecos)
    sueltas = len(getattr(placa, "geoms", [placa]))
    if sueltas != 1:
        raise RuntimeError(f"el logo calado quedó en {sueltas} pedazos")
    for hx, hy in TILE_HOLES:
        if huecos.distance(Point(hx, hy)) < HOLE_R + 1.0:
            raise RuntimeError("las letras del logo quedan muy cerca de los agujeros de pegado")
    polys = []
    for p in getattr(huecos, "geoms", [huecos]):
        anillos = [list(p.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in p.interiors]
        pts, paths, n = [], [], 0
        for r in anillos:
            pts += r
            paths.append(list(range(n, n + len(r))))
            n += len(r)
        polys.append("  polygon(points=[" + ",".join(f"[{x:.3f},{y:.3f}]" for x, y in pts) + "], paths="
                     + str(paths).replace(" ", "") + ");")
    txt = config_scad.read_text(encoding="utf-8")
    txt = txt.replace("module logo_huecos2d() {}   // lo completa calar_logo()",
                      f"// letras del logo con {sum(len(p.interiors) for p in getattr(g, 'geoms', [g]))} puente(s) de {PUENTE} mm\n"
                      "module logo_huecos2d() {\n" + "\n".join(polys) + "\n}")
    config_scad.write_text(txt, encoding="utf-8")
    return len(polys)


# ----------------------------------------------------------------- puentes para cortar
SPRUE = 0.9          # ancho de los puentecitos (mm)
SPRUE_IN = 0.6       # cuánto entran en cada parte


def _componentes(svg):
    g = Polygon()
    for anillo in _anillos_svg(svg.read_text()):
        g = g.symmetric_difference(Polygon(anillo).buffer(0))
    return list(getattr(g, "geoms", [g]))


def _tramo(parte, o, u, signo):
    """Sobre la recta o + s*u, el borde de 'parte' que mira hacia el otro lado
    (signo +1: el punto más adelante de la parte; -1: el más atrás)."""
    linea = LineString([tuple(o - u * 30), tuple(o + u * 30)])
    inter = linea.intersection(parte)
    if inter.is_empty:
        return None
    ss = [float(np.dot(np.array(c) - o, u)) for g in getattr(inter, "geoms", [inter]) for c in g.coords]
    return max(ss) if signo > 0 else min(ss)


def _puente(a, b, lejos_de=None):
    """Barrita entre las partes a y b: donde el hueco es más corto, apoyada
    entera (todo su ancho) en las dos partes y lo más centrada posible."""
    if lejos_de is not None:
        a = a.difference(lejos_de)
        b = b.difference(lejos_de)
        if a.is_empty or b.is_empty:
            return None, 9e9
    p, q = nearest_points(a, b)
    d = np.array([q.x - p.x, q.y - p.y])
    L = float(np.hypot(*d))
    if L < 1e-6:
        return None, 0.0
    u = d / L
    nrm = np.array([-u[1], u[0]])
    base = np.array([p.x, p.y])
    cand = []
    for t in np.linspace(-6, 6, 241):
        fin_a, ini_b = [], []
        for dt in (-SPRUE / 2, 0, SPRUE / 2):
            o = base + nrm * (t + dt)
            ea, sb = _tramo(a, o, u, +1), _tramo(b, o, u, -1)
            if ea is None or sb is None or sb < ea - 1e-6:
                break
            fin_a.append(ea)
            ini_b.append(sb)
        else:
            cand.append((max(ini_b) - min(fin_a), t, min(fin_a), max(ini_b)))
    if not cand:
        return None, 9e9
    gmin = min(c[0] for c in cand)
    buenos = [c for c in cand if c[0] <= gmin + 0.15]
    largo, t, sa, sb = buenos[len(buenos) // 2]          # el del medio de los más cortos
    o = base + nrm * t
    barra = LineString([tuple(o + u * (sa - SPRUE_IN)), tuple(o + u * (sb + SPRUE_IN))]).buffer(
        SPRUE / 2, cap_style=2)
    return barra, largo


def _poligonos_scad(geom):
    polys = []
    for p in getattr(geom, "geoms", [geom]):
        if p.is_empty:
            continue
        anillos = [list(p.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in p.interiors]
        pts, paths, n = [], [], 0
        for r in anillos:
            pts += r
            paths.append(list(range(n, n + len(r))))
            n += len(r)
        polys.append("  polygon(points=[" + ",".join(f"[{x:.3f},{y:.3f}]" for x, y in pts) + "], paths="
                     + str(paths).replace(" ", "") + ");")
    return "\n".join(polys)


def puentes_logo(config_scad, tmp):
    """Logos de piezas sueltas (Interfisa): une todas las partes de cada pieza
    con puentecitos arriba, para imprimir y ubicar cada pieza de una vez."""
    res = {}
    for clave, parte in [("sim", "if_simbolo2d"), ("txt", "if_texto2d")]:
        svg = tmp / f"{parte}.svg"
        run(["openscad", "-D", f'part="{parte}"', "-o", str(svg), str(config_scad)])
        comps = _componentes(svg)
        barras = []
        if clave == "txt":
            # renglones (INTERFISA / BANCO): letras vecinas unidas; los renglones, con 2 puentes
            ys = sorted({round(c.bounds[1], 0) for c in comps})
            filas = [sorted([c for c in comps if round(c.bounds[1], 0) == y], key=lambda c: c.bounds[0]) for y in ys]
            for fila in filas:
                for a, b in zip(fila, fila[1:]):
                    barra, _ = _puente(a, b)
                    if barra is not None:
                        barras.append(barra)
            for abajo, arriba in zip(filas, filas[1:]):
                todo = unary_union(arriba)
                for letra in (abajo[0], abajo[-1]):
                    barra, _ = _puente(letra, todo)
                    if barra is not None:
                        barras.append(barra)
        else:
            # la parte más grande es el centro; cada gancho se une con 2 puentes
            comps.sort(key=lambda c: -c.area)
            centro = comps[0]
            for c in comps[1:]:
                b1, _ = _puente(c, centro)
                barras.append(b1)
                b2, L2 = _puente(c, centro, lejos_de=b1.buffer(3.0))
                if b2 is not None and L2 < 3.0:
                    barras.append(b2)
        todo = unary_union(comps + barras)
        if todo.geom_type != "Polygon":
            raise RuntimeError(f"los puentes no unen todas las partes de {parte}")
        res[clave] = (len(comps), len(barras))
        txt = config_scad.read_text(encoding="utf-8")
        txt = txt.replace(f"module logo_puentes_{clave}2d() {{}}   // lo completa puentes_logo()",
                          f"module logo_puentes_{clave}2d() {{\n" + _poligonos_scad(unary_union(barras)) + "\n}")
        config_scad.write_text(txt, encoding="utf-8")
    return res


def exportar_partes(config_scad, tmp, cfg):
    partes = sorted({p for _, vols in piezas_def(cfg) for _, ps, _ in vols for p in ps})

    def una(p):
        out = tmp / f"{p}.stl"
        r = subprocess.run(["openscad", "--export-format", "binstl", "-D", f'part="{p}"', "-o", str(out),
                            str(config_scad)], capture_output=True, text=True)
        if r.returncode != 0 and "top level object is empty" in r.stderr:
            return p, np.zeros((0, 3, 3))          # parte que este diseño no usa (p. ej. pernos)
        if r.returncode != 0:
            raise RuntimeError(f"Falló la exportación de {p}:\n{r.stderr}")
        return p, leer_stl(out)

    with ThreadPoolExecutor() as ex:
        return dict(ex.map(una, partes))


def piezas_con_mallas(cfg, mallas):
    piezas = []
    for nombre, vols in piezas_def(cfg):
        vv = []
        for vnombre, partes, clave in vols:
            tris = np.concatenate([mallas[p] for p in partes])
            vv.append(dict(nombre=vnombre, tris=tris, color=cfg["colores"][clave], hex=hexcol(cfg, clave)))
        todos = np.concatenate([v["tris"] for v in vv]).reshape(-1, 3)
        mn, mx = todos.min(0), todos.max(0)
        piezas.append(dict(nombre=nombre, vols=vv, mn=mn, mx=mx,
                           firma=(vv[0]["color"], vv[1]["color"] if len(vv) > 1 else None)))
    return piezas


def agrupar(piezas):
    """Junta en la misma cama las piezas con los mismos colores:
    - un solo color (p. ej. base + soportes blancos; logo naranja)
    - dos colores iguales (p. ej. panel + fichas: blanco -> pausa -> negro).
    Si un grupo no entra en una cama, sigue en otra con los mismos colores."""
    grupos = {}
    for p in piezas:
        grupos.setdefault(p["firma"], []).append(p)
    trabajos = []
    util = CAMA - 2 * MARGEN
    for firma, ps in grupos.items():
        ps = sorted(ps, key=lambda p: -(p["mx"][1] - p["mn"][1]))
        camas, actual, cx, cw, y = [], [], 0.0, 0.0, 0.0
        for p in ps:
            w, h = p["mx"][0] - p["mn"][0], p["mx"][1] - p["mn"][1]
            if w > util or h > util:
                print(f"  ! {p['nombre']} ({w:.0f}x{h:.0f} mm) no entra en {CAMA:.0f} mm", file=sys.stderr)
            if y > 0 and y + h > util:
                cx, cw, y = cx + cw + SEPARACION, 0.0, 0.0
            if actual and cx + w > util:
                camas.append(actual)
                actual, cx, cw, y = [], 0.0, 0.0, 0.0
            actual.append((p, cx, y))
            y += h + SEPARACION
            cw = max(cw, w)
        camas.append(actual)
        for cama in camas:
            ancho = max(x + p["mx"][0] - p["mn"][0] for p, x, _ in cama)
            alto = max(y + p["mx"][1] - p["mn"][1] for p, _, y in cama)
            ox, oy = (CAMA - ancho) / 2, (CAMA - alto) / 2
            trabajos.append(dict(firma=firma, items=[(p, ox + x, oy + y) for p, x, y in cama]))
    # primero lo que no lleva cambio de color, después el resto
    trabajos.sort(key=lambda t: (t["firma"][1] is not None, ORDEN.index(t["items"][0][0]["nombre"])))
    return trabajos


def nombre_trabajo(i, t):
    a, b = t["firma"]
    nombres = []
    for p, _, _ in t["items"]:
        if SLUG[p["nombre"]] not in nombres:
            nombres.append(SLUG[p["nombre"]])
    col = a.upper().replace(" ", "-")
    if b:
        col += f"__PAUSA-capa{round(Z_CAMBIO / CAPA)}-{Z_CAMBIO:.1f}mm__{b.upper().replace(' ', '-')}"
    return f"{i}_{'_'.join(nombres)}__{col}.3mf"


def escribir_3mf(t, destino, miniatura=None):
    mats = []
    for p, _, _ in t["items"]:
        for v in p["vols"]:
            if (v["color"], v["hex"]) not in mats:
                mats.append((v["color"], v["hex"]))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<model unit="millimeter" xml:lang="es-PY" '
           'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
           '<metadata name="Title">Mostrador QR + NFC</metadata>',
           '<metadata name="Application">mostradores-3d/tools/build.py</metadata>',
           "<resources>",
           '<basematerials id="1">' + "".join(
               f'<base name="{n}" displaycolor="{h}FF"/>' for n, h in mats) + "</basematerials>"]
    # Cada pieza = UN objeto con una sola malla; las partes (cuerpo / texto)
    # se declaran por rango de triángulos en Slic3r_PE_model.config.
    # PrusaSlicer (y sus derivados) las cargan como partes del mismo objeto;
    # un slicer que no lea ese archivo ve un solo objeto, que igual se imprime
    # bien con el cambio de filamento por altura.
    oid, build, conf = 1, [], ['<?xml version="1.0" encoding="UTF-8"?>', "<config>"]
    for p, x, y in t["items"]:
        oid += 1
        vs, fs, rangos, base_v, base_f = [], [], [], 0, 0
        for v in p["vols"]:
            verts, faces = indexar(v["tris"])
            vs.append(verts)
            fs.append(faces + base_v)
            rangos.append((base_f, base_f + len(faces) - 1, v["nombre"]))
            base_v += len(verts)
            base_f += len(faces)
        verts, faces = np.concatenate(vs), np.concatenate(fs)
        # posición en la cama incorporada a los vértices (transformación identidad)
        verts = verts + np.array([x - p["mn"][0], y - p["mn"][1], -p["mn"][2]])
        pindex = mats.index((p["vols"][0]["color"], p["vols"][0]["hex"]))
        xml.append(f'<object id="{oid}" name="{p["nombre"]}" type="model" pid="1" pindex="{pindex}">'
                   "<mesh><vertices>")
        xml.append("".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in verts))
        xml.append("</vertices><triangles>")
        xml.append("".join(f'<triangle v1="{i}" v2="{j}" v3="{k}"/>' for i, j, k in faces))
        xml.append("</triangles></mesh></object>")
        build.append(f'<item objectid="{oid}"/>')
        conf.append(f' <object id="{oid}" instances_count="1">')
        conf.append(f'  <metadata type="object" key="name" value="{p["nombre"]}"/>')
        for a0, a1, vn in rangos:
            conf += [f'  <volume firstid="{a0}" lastid="{a1}">',
                     f'   <metadata type="volume" key="name" value="{vn}"/>',
                     '   <metadata type="volume" key="volume_type" value="ModelPart"/>',
                     '   <mesh edges_fixed="0" degenerate_facets="0" facets_removed="0" '
                     'facets_reversed="0" backwards_edges="0"/>',
                     "  </volume>"]
        conf.append(" </object>")
    conf.append("</config>")
    xml += ["</resources>", "<build>", *build, "</build>", "</model>"]

    tipos = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
             '<Default Extension="png" ContentType="image/png"/>'
             '<Default Extension="xml" ContentType="application/xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
            + ('<Relationship Target="/Metadata/thumbnail.png" Id="rel1" '
               'Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/>'
               if miniatura else "") + "</Relationships>")
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", tipos)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", "\n".join(xml))
        z.writestr("Metadata/Slic3r_PE_model.config", "\n".join(conf) + "\n")
        if miniatura:
            z.write(miniatura, "Metadata/thumbnail.png")
        cambio = t["firma"][1]
        if cambio:
            h = next(v["hex"] for p, _, _ in t["items"] for v in p["vols"] if v["color"] == cambio)
            # PrusaSlicer
            z.writestr("Metadata/Prusa_Slicer_custom_gcode_per_print_z.xml",
                       '<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_print_z>\n'
                       f'<code print_z="{Z_CAMBIO}" type="0" extruder="1" color="{h}" extra="" gcode="M600"/>\n'
                       '<mode value="SingleExtruder"/>\n</custom_gcodes_per_print_z>\n')
            # En Creality Print / Orca / Bambu Studio la pausa se pone a mano (ver README):
            # no se incrusta un M600 que algunas impresoras no ejecutan.


# ----------------------------------------------------------------- 3MF único con varias camas
def _x(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def _uuid(n, tipo):
    return f"{n:08x}-{tipo:04x}-4000-8000-{n * 7919 + tipo:012x}"


def nombre_cama(i, t):
    a, b = t["firma"]
    piezas = " + ".join(dict.fromkeys(p["nombre"].replace(" lateral 1", "s").replace(" lateral 2", "s")
                                      for p, _, _ in t["items"]))
    txt = f"{i} {piezas} ({a})"
    if b:
        txt += f" PAUSA capa {round(Z_CAMBIO / CAPA)} ({Z_CAMBIO:.1f} mm) -> {b}"
    return txt


def escribir_3mf_proyecto(trabajos, destino, minis):
    """Un solo 3MF con una cama (placa) por trabajo, en el formato de proyecto
    de Bambu Studio / OrcaSlicer / Creality Print 6 (extensión de producción
    3MF + Metadata/model_settings.config con las placas).

    Las placas se ubican como lo hacen esos programas: en grilla de
    ceil(sqrt(n)) columnas, separadas 1,2 x el tamaño de la cama.
    """
    n = len(trabajos)
    r = round(n ** 0.5)
    cols = r + 1 if n ** 0.5 > r else r
    paso = CAMA * 1.2
    ns = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
          'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
          'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
    # "BambuStudio-..." es la marca de formato que reconocen Bambu Studio, Orca y
    # Creality Print para leer las placas; no es un archivo hecho con Bambu Studio.
    main = ['<?xml version="1.0" encoding="UTF-8"?>',
            f'<model unit="millimeter" xml:lang="en-US" {ns}>',
            '<metadata name="Application">BambuStudio-01.09.00.70</metadata>',
            '<metadata name="BambuStudio:3mfVersion">1</metadata>',
            '<metadata name="Title">Mostrador QR + NFC</metadata>',
            '<metadata name="Description">Generado por mostradores-3d/tools/build.py</metadata>',
            "<resources>"]
    build, rels, conf, placas, ensamble, archivos = [], [], ['<?xml version="1.0" encoding="UTF-8"?>', "<config>"], [], [], {}
    gid, ident = 1, 100
    for k, t in enumerate(trabajos):
        fila, col = divmod(k, cols)
        ox, oy = col * paso, -fila * paso
        instancias = []
        for p, x, y in t["items"]:
            cx, cy = (p["mn"][0] + p["mx"][0]) / 2, (p["mn"][1] + p["mx"][1]) / 2
            sub, partes = [], []
            for v in p["vols"]:
                verts, faces = indexar(v["tris"])
                verts = verts - np.array([cx, cy, p["mn"][2]])
                sid = gid
                gid += 1
                sub.append(f'<object id="{sid}" p:UUID="{_uuid(sid, 1)}" type="model"><mesh><vertices>'
                           + "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in verts)
                           + "</vertices><triangles>"
                           + "".join(f'<triangle v1="{i}" v2="{j}" v3="{q}"/>' for i, j, q in faces)
                           + "</triangles></mesh></object>")
                partes.append((sid, v["nombre"]))
            oid = gid
            gid += 1
            ruta = f"/3D/Objects/object_{oid}.model"
            archivos[ruta[1:]] = "\n".join(
                ['<?xml version="1.0" encoding="UTF-8"?>', f'<model unit="millimeter" xml:lang="en-US" {ns}>',
                 '<metadata name="BambuStudio:3mfVersion">1</metadata>', "<resources>", *sub,
                 "</resources>", "<build/>", "</model>"])
            rels.append(f'<Relationship Target="{ruta}" Id="rel-{oid}" '
                        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>')
            main.append(f'<object id="{oid}" p:UUID="{_uuid(oid, 2)}" type="model"><components>'
                        + "".join(f'<component p:path="{ruta}" objectid="{sid}" p:UUID="{_uuid(sid, 3)}" '
                                  'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for sid, _ in partes)
                        + "</components></object>")
            tx = f"1 0 0 0 1 0 0 0 1 {ox + x + (cx - p['mn'][0]):.4f} {oy + y + (cy - p['mn'][1]):.4f} 0"
            build.append(f'<item objectid="{oid}" p:UUID="{_uuid(oid, 4)}" transform="{tx}" printable="1"/>')
            ensamble.append(f'<assemble_item object_id="{oid}" instance_id="0" transform="{tx}" offset="0 0 0"/>')
            conf += [f'<object id="{oid}">', f'<metadata key="name" value="{_x(p["nombre"])}"/>',
                     '<metadata key="extruder" value="1"/>']
            for sid, vn in partes:
                conf += [f'<part id="{sid}" subtype="normal_part">', f'<metadata key="name" value="{_x(vn)}"/>',
                         '<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>',
                         '<mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" '
                         'facets_reversed="0" backwards_edges="0"/>', "</part>"]
            conf.append("</object>")
            instancias.append((oid, ident))
            ident += 1
        pl = ["<plate>", f'<metadata key="plater_id" value="{k + 1}"/>',
              f'<metadata key="plater_name" value="{_x(nombre_cama(k + 1, t))}"/>',
              '<metadata key="locked" value="false"/>']
        if minis and minis[k]:
            pl.append(f'<metadata key="thumbnail_file" value="Metadata/plate_{k + 1}.png"/>')
        for oid, idn in instancias:
            pl += ["<model_instance>", f'<metadata key="object_id" value="{oid}"/>',
                   '<metadata key="instance_id" value="0"/>', f'<metadata key="identify_id" value="{idn}"/>',
                   "</model_instance>"]
        pl.append("</plate>")
        placas += pl
    main += ["</resources>", f'<build p:UUID="{_uuid(0, 5)}">', *build, "</build>", "</model>"]
    conf += placas + ["<assemble>", *ensamble, "</assemble>", "</config>"]

    tipos = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
             '<Default Extension="png" ContentType="image/png"/>'
             '<Default Extension="config" ContentType="text/xml"/></Types>')
    rels_raiz = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Target="/3D/3dmodel.model" Id="rel-1" '
                 'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
                 + ('<Relationship Target="/Metadata/plate_1.png" Id="rel-2" '
                    'Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/>'
                    if minis and minis[0] else "") + "</Relationships>")
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", tipos)
        z.writestr("_rels/.rels", rels_raiz)
        z.writestr("3D/3dmodel.model", "\n".join(main))
        z.writestr("3D/_rels/3dmodel.model.rels",
                   '<?xml version="1.0" encoding="UTF-8"?>\n'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   + "".join(rels) + "</Relationships>")
        for ruta, contenido in archivos.items():
            z.writestr(ruta, contenido)
        z.writestr("Metadata/model_settings.config", "\n".join(conf) + "\n")
        for k, m in enumerate(minis or []):
            if m:
                z.write(m, f"Metadata/plate_{k + 1}.png")
    return cols


# ----------------------------------------------------------------- vistas
def png(scad, salida, camara, tam="1400,1400", proy="p", extra=()):
    cmd = ["xvfb-run", "-a", "openscad", "-o", str(salida), f"--imgsize={tam}",
           f"--camera={camara}", "--viewall", "--autocenter", f"--projection={proy}",
           "--colorscheme=Tomorrow", *extra, str(scad)]
    run(cmd)


def miniatura_trabajo(t, tmp, nombre):
    """Renderiza la cama de un trabajo (para la miniatura del 3MF)."""
    lineas = []
    for k, (p, x, y) in enumerate(t["items"]):
        for j, v in enumerate(p["vols"]):
            f = tmp / f"mini_{nombre}_{k}_{j}.stl"
            tris = v["tris"].astype("<f4")
            with open(f, "wb") as fh:
                fh.write(b"\0" * 80 + struct.pack("<I", len(tris)))
                rec = np.zeros(len(tris), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
                rec["v"] = tris
                fh.write(rec.tobytes())
            lineas.append(f'color("{v["hex"]}") translate([{x - p["mn"][0]:.2f},{y - p["mn"][1]:.2f},0]) import("{f}");')
    lineas.append(f'color("#d0d0d0") translate([0,0,-0.6]) cube([{CAMA},{CAMA},0.5]);')
    scad = tmp / f"mini_{nombre}.scad"
    scad.write_text("\n".join(lineas))
    out = tmp / f"mini_{nombre}.png"
    png(scad, out, "0,0,0,35,0,20,500", tam="512,512")
    return out


# ----------------------------------------------------------------- estimación
def estimar(archivo3mf, tmp):
    res = {}
    for perfil in sorted(PERFILES.glob("*.ini")):
        g = tmp / f"{archivo3mf.stem}__{perfil.stem}.gcode"
        cama = f"0x0,{CAMA:g}x0,{CAMA:g}x{CAMA:g},0x{CAMA:g}"
        r = subprocess.run(["prusa-slicer", "--export-gcode", "--dont-arrange", "--load", str(perfil),
                            "--bed-shape", cama, "--output", str(g), str(archivo3mf)],
                           capture_output=True, text=True)
        if r.returncode != 0 or not g.exists():
            res[perfil.stem] = dict(error=(r.stdout + r.stderr)[-600:])
            continue
        txt = g.read_text(errors="ignore")
        t = re.search(r"estimated printing time \(normal mode\) = (.+)", txt)
        gr = re.search(r"filament used \[g\] = ([\d.]+)", txt)
        m = re.search(r"filament used \[mm\] = ([\d.]+)", txt)
        # dónde quedó el cambio de color
        zc = None
        pos = txt.find("\nM600")
        if pos >= 0:
            zs = re.findall(r";Z:([\d.]+)", txt[:pos])
            zc = float(zs[-1]) if zs else None
        zmax = max(float(z) for z in re.findall(r";Z:([\d.]+)", txt))
        res[perfil.stem] = dict(tiempo=t.group(1).strip() if t else "?", gramos=float(gr.group(1)) if gr else 0,
                                metros=float(m.group(1)) / 1000 if m else 0, z_cambio=zc, z_max=zmax,
                                segundos=a_segundos(t.group(1)) if t else 0)
    return res


def a_segundos(s):
    tot = 0
    for n, u in re.findall(r"(\d+)([dhms])", s):
        tot += int(n) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[u]
    return tot


def hm(seg):
    return f"{seg // 3600} h {seg % 3600 // 60:02d} min"


# ----------------------------------------------------------------- LEEME
def escribir_leeme(cfg, resumen, out):
    trab = [r for r in resumen if "archivo" in r]
    perfiles = sorted({k for r in trab for k in r["estimacion"]})
    rap = next((p for p in perfiles if p.startswith("rapido")), None)
    est = next((p for p in perfiles if p.startswith("estandar")), None)
    impresora = cfg.get("impresora", "Creality SparkX i7")
    L = [f"# {cfg['tienda_linea1']} {cfg['tienda_linea2']} · {cfg['tarjeta_titulo']} · cuenta {cfg['campos'][0][1]}",
         "", "Archivo generado por `tools/build.py`. Instrucciones completas en `mostradores-3d/README.md`.",
         "", "![armado](vistas/armado_frente.png)", ""]
    unico = next((r for r in resumen if "archivo_unico" in r), None)
    if unico:
        L += ["## Archivo único", "",
              f"**`{unico['archivo_unico']}`**: un solo 3MF con **{len(unico['camas'])} camas (placas)**, "
              "una impresión por cama. Abrilo en Creality Print (o Bambu Studio / OrcaSlicer) con "
              "**\"Abrir como proyecto\"**. Cada cama tiene en el nombre la pieza, el color y la pausa.", "",
              "Si tu programa no muestra las camas separadas, usá los mismos archivos uno por uno de "
              "[`camas_separadas/`](camas_separadas/).", ""]
    L += [f"## Camas ({CAMA:g} × {CAMA:g} mm, {impresora})", "",
          "Mismo color = misma cama. Las piezas de 2 colores van juntas en su cama, con **una sola pausa**.", "",
          f"| Cama | Archivo suelto | Piezas | Empezar con | Pausa / cambio de filamento | Filamento | Tiempo ({impresora}) | Tiempo (impresora lenta, Ender-3 clásica) |",
          "|---|---|---|---|---|---|---|---|"]
    tg = tr = te = 0
    for i, r in enumerate(trab, 1):
        a, b = r["firma"]
        e = r["estimacion"]
        g = e.get(rap or est, {}).get("gramos", 0)
        sr = e.get(rap, {}).get("segundos", 0) if rap else 0
        se = e.get(est, {}).get("segundos", 0) if est else 0
        tg, tr, te = tg + g, tr + sr, te + se
        cambio = (f"**PAUSA en la capa {round(Z_CAMBIO / CAPA)} ({Z_CAMBIO:.2f} mm)** → poner **{b}**" if b else "no")
        gtxt = f"{g:.0f} g" if g >= 1 else f"{g:.1f} g"
        L.append(f"| {i} | `{r['archivo']}` | {', '.join(r['piezas'])} | {a} | {cambio} | "
                 f"{gtxt} | {hm(sr) if sr else '-'} | {hm(se) if se else '-'} |")
    L.append(f"| | **TOTAL** | | | | **{tg:.0f} g** | **{hm(tr)}** | **{hm(te)}** |")
    L += ["", "Tiempos calculados con PrusaSlicer (PLA, capa 0.2 mm, 2 paredes, relleno 10 % giroide). "
          "No incluyen calentar la cama ni los cambios de filamento (~3 min cada uno).", "",
          "**Pausa en Creality Print:** laminá, en la barra de capas de la derecha subí hasta la capa "
          f"**{round(Z_CAMBIO / CAPA)}** (la que dice **{Z_CAMBIO:.2f}**), clic derecho en el **+** → **Agregar pausa**. "
          "Cuando la impresora se detenga: retirá el filamento, cargá el del 2º color, purgá un poco y reanudá.", ""]
    L += [f"**Sticker NFC de esta cuenta:** grabalo con NFC Tools (*Escribir → Agregar registro → URL*) con "
          f"`{cfg['qr_contenido']}`, el mismo link del QR.", ""]
    if cfg.get("logo_tipo") == "interfisa":
        L += ["**Logo (símbolo naranja + texto azul):** cada uno sale de una pieza, con sus partes unidas por "
              "**puentecitos finos arriba**. El panel tiene huecos de 0,6 mm con la forma exacta: poné una gota de "
              "pegamento en cada hueco, apoyá la pieza entera con los puentes hacia arriba y, cuando seque, "
              "**cortá los puentecitos con un cúter** al ras.", ""]
    q = next((r["verificacion_qr"] for r in resumen if "verificacion_qr" in r), None)
    if q:
        L.append(f"Verificación del QR sobre el modelo 3D: **{'se lee bien' if q['ok'] else 'NO se pudo leer'}** "
                 f"→ `{q['leido']}`")
    L += ["", "## Vistas", "", "| Despiece | Lateral | Panel |", "|---|---|---|",
          "| ![](vistas/despiece.png) | ![](vistas/armado_lateral.png) | ![](vistas/panel_de_frente.png) |", ""]
    (out / "LEEME.md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ----------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("diseno")
    ap.add_argument("--sin-estimar", action="store_true")
    ap.add_argument("--sin-vistas", action="store_true")
    a = ap.parse_args()

    cfg = json.loads(Path(a.diseno).read_text(encoding="utf-8"))
    global CAMA
    CAMA = float(cfg.get("cama_mm", CAMA))
    out = ROOT / "salida" / cfg["carpeta"]
    if out.exists():
        shutil.rmtree(out)
    (out / "vistas").mkdir(parents=True)
    config_scad = out / "fuente" / "config.scad"
    qr = escribir_config(cfg, config_scad)
    print(f"QR: versión {qr.version}-{qr.error}, {qr.symbol_size(border=0)[0]} módulos")

    vistas = not a.sin_vistas and shutil.which("xvfb-run")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        if cfg.get("logo_tipo", "texto") == "texto":
            n = calar_logo(config_scad, tmp)
            print(f"Logo calado: {n} letras/partes atraviesan la placa")
        elif cfg["logo_tipo"] == "interfisa":
            for k, (nc, nb) in puentes_logo(config_scad, tmp).items():
                print(f"Logo {k}: {nc} partes unidas con {nb} puentecitos para cortar")
        else:
            print(f"Logo: {cfg['logo_tipo']} (dibujado en mostrador.scad)")
        print("Exportando piezas con OpenSCAD...")
        mallas = exportar_partes(config_scad, tmp, cfg)
        piezas = piezas_con_mallas(cfg, mallas)
        trabajos = agrupar(piezas)

        resumen, minis = [], []
        (out / "camas_separadas").mkdir()
        for i, t in enumerate(trabajos, 1):
            nombre = nombre_trabajo(i, t)
            mini = miniatura_trabajo(t, tmp, f"t{i}") if vistas else None
            minis.append(mini)
            destino = out / "camas_separadas" / nombre
            escribir_3mf(t, destino, mini)
            if mini:
                shutil.copy(mini, out / "vistas" / f"cama_{i}.png")
            est = estimar(destino, tmp) if not a.sin_estimar and shutil.which("prusa-slicer") else {}
            resumen.append(dict(archivo=nombre, firma=t["firma"],
                                piezas=[p["nombre"] for p, _, _ in t["items"]], estimacion=est))
            print(f"  {nombre}: {', '.join(r for r in resumen[-1]['piezas'])}")
            for k, v in est.items():
                print(f"      {k}: {v}")

        if vistas and all(minis):
            try:            # las camas en una sola imagen (para el README)
                from PIL import Image
                ims = [Image.open(x) for x in minis]
                cols = min(len(ims), 2)
                filas = -(-len(ims) // cols)
                hoja = Image.new("RGB", (512 * cols, 512 * filas), "white")
                for k, im in enumerate(ims):
                    hoja.paste(im, ((k % cols) * 512, (k // cols) * 512))
                hoja.save(out / "vistas" / "camas.png")
            except ImportError:
                pass

        unico = out / f"{cfg['carpeta']}__{len(trabajos)}_camas.3mf"
        escribir_3mf_proyecto(trabajos, unico, minis)
        resumen.insert(0, dict(archivo_unico=unico.name,
                               camas=[nombre_cama(i, t) for i, t in enumerate(trabajos, 1)]))
        print(f"  ARCHIVO ÚNICO: {unico.name} ({len(trabajos)} camas)")

        if vistas:
            print("Renderizando vistas...")
            jobs = [("armado_frente.png", "assembly", "0,0,0,68,0,22,600", "p"),
                    ("armado_lateral.png", "assembly", "0,0,0,85,0,270,600", "o"),
                    ("armado_arriba.png", "assembly", "0,0,0,40,0,25,600", "p"),
                    ("despiece.png", "despiece", "0,0,0,65,0,28,700", "p"),
                    ("panel_de_frente.png", "panel_vista", "0,0,0,0,0,0,600", "o"),
                    ("ficha_qr.png", "qr_vista", "0,0,0,0,0,0,300", "o")]

            def r(j):
                png(config_scad, out / "vistas" / j[0], j[2], proy=j[3], extra=["-D", f'part="{j[1]}"'])
            with ThreadPoolExecutor() as ex:
                list(ex.map(r, jobs))
            if shutil.which("zbarimg"):
                z = subprocess.run(["zbarimg", "--raw", "-q", str(out / "vistas" / "ficha_qr.png")],
                                   capture_output=True, text=True)
                leido = z.stdout.strip()
                ok = leido == cfg["qr_contenido"]
                print(f"Verificación QR (render 3D): {'OK' if ok else 'FALLÓ'} -> {leido!r}")
                resumen.append(dict(verificacion_qr=dict(ok=ok, leido=leido)))

    (out / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    escribir_leeme(cfg, resumen, out)
    print(f"Listo: {out}")


if __name__ == "__main__":
    main()
