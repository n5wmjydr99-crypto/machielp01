#!/usr/bin/env python3
"""
Archivos para programas de CAD a partir de un diseño ya generado con build.py.

    python3 tools/exportar_cad.py disenos/cuenta1.json

Deja en salida/<carpeta>/cad/:
  * <carpeta>_armado.step  sólidos con nombre y color (Fusion 360, SolidWorks, Onshape, FreeCAD...)
  * <carpeta>_armado.dae   COLLADA con colores (SketchUp: Archivo > Importar)
  * stl/*.stl              una malla por pieza y color, en milímetros y en su lugar del armado

Necesita, además de lo de build.py: pip install cadquery-ocp
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent


# ----------------------------------------------------------------- mallas
def exportar_armado(config_scad, tmp, partes):
    """partes: lista de (parte_scad, idx). Devuelve {(parte, idx): triángulos} en su lugar del armado."""
    def una(pi):
        p, i = pi
        out = tmp / f"armado_{p}_{i}.stl"
        r = subprocess.run(["openscad", "--export-format", "binstl", "-D", 'part="armado"', "-D", f'PIEZA="{p}"',
                            "-D", f"IDX={i}", "-o", str(out), str(config_scad)], capture_output=True, text=True)
        if r.returncode != 0 and "top level object is empty" in r.stderr:
            return pi, np.zeros((0, 3, 3))
        if r.returncode != 0:
            raise RuntimeError(f"Falló la exportación de {p}:\n{r.stderr}")
        return pi, build.leer_stl(out)

    with ThreadPoolExecutor() as ex:
        return dict(ex.map(una, partes))


def volumenes(cfg, mallas):
    """Una entrada por pieza y color: nombre, color, hex, triángulos."""
    vols = []
    for pieza, vv in build.piezas_def(cfg):
        idx = 1 if pieza.endswith(" 2") else 0
        for k, (vnombre, partes, clave) in enumerate(vv):
            tris = np.concatenate([mallas[(p, idx)] for p in partes])
            if len(tris) == 0:
                continue
            color = cfg["colores"][clave]
            nombre = f"{pieza} ({color})" if k == 0 else f"{pieza} - {vnombre} ({color})"
            vols.append(dict(pieza=pieza, nombre=nombre, color=color, hex=build.hexcol(cfg, clave), tris=tris))
    return vols


def componentes(f):
    """Separa una malla indexada en partes conectadas (cada letra, cada cuadradito del QR...)."""
    padre = np.arange(f.max() + 1)

    def raiz(a):
        while padre[a] != a:
            padre[a] = padre[padre[a]]
            a = padre[a]
        return a

    for a, b, c in f:
        ra, rb, rc = raiz(a), raiz(b), raiz(c)
        padre[rb] = ra
        padre[rc] = ra
    r = np.array([raiz(a) for a in f[:, 0]])
    return [f[r == k] for k in np.unique(r)]


# ----------------------------------------------------------------- STEP
def malla_a_solido(v, f):
    from OCP.BRep import BRep_Builder
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeVertex
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.ShapeFix import ShapeFix_Shell, ShapeFix_Solid
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    from OCP.TopoDS import TopoDS_Shell, TopoDS_Wire
    from OCP.gp import gp_Pnt

    B = BRep_Builder()
    usados = np.unique(f)
    V = {int(i): BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float, v[i]))).Vertex() for i in usados}
    E = {}
    shell = TopoDS_Shell()
    B.MakeShell(shell)
    for tri in f:
        w = TopoDS_Wire()
        B.MakeWire(w)
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            a, b = int(a), int(b)
            k = (min(a, b), max(a, b))
            if k not in E:
                E[k] = BRepBuilderAPI_MakeEdge(V[k[0]], V[k[1]]).Edge()
            B.Add(w, E[k] if a < b else E[k].Reversed())
        mf = BRepBuilderAPI_MakeFace(w, True)
        if mf.IsDone():
            B.Add(shell, mf.Face())
    fs = ShapeFix_Shell(shell)
    fs.Perform()
    sol = ShapeFix_Solid().SolidFromShell(fs.Shell())
    u = ShapeUpgrade_UnifySameDomain(sol, True, True, False)
    u.Build()
    limpio = u.Shape()
    return limpio if BRepCheck_Analyzer(limpio).IsValid() else sol


def escribir_step(vols, destino, titulo):
    from OCP.BRep import BRep_Builder
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.Quantity import Quantity_Color, Quantity_TypeOfColor
    from OCP.STEPCAFControl import STEPCAFControl_Writer
    from OCP.STEPControl import STEPControl_StepModelType
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDocStd import TDocStd_Document
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS_Compound
    from OCP.XCAFDoc import XCAFDoc_ColorType, XCAFDoc_DocumentTool
    from OCP.Interface import Interface_Static

    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    raiz = st.NewShape()
    TDataStd_Name.Set_s(raiz, TCollection_ExtendedString(titulo))
    B = BRep_Builder()
    for vol in vols:
        v, f = build.indexar(vol["tris"])
        comp = TopoDS_Compound()
        B.MakeCompound(comp)
        for cf in componentes(f):
            B.Add(comp, malla_a_solido(v, cf))
        lab = st.AddShape(comp, False)
        TDataStd_Name.Set_s(lab, TCollection_ExtendedString(vol["nombre"]))
        h = vol["hex"].lstrip("#")
        rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        ct.SetColor(lab, Quantity_Color(*rgb, Quantity_TypeOfColor.Quantity_TOC_sRGB), XCAFDoc_ColorType.XCAFDoc_ColorGen)
        st.AddComponent(raiz, lab, TopLoc_Location())
        vol["solidos"] = len(componentes(f))
    st.UpdateAssemblies()
    w = STEPCAFControl_Writer()          # crea primero el writer: así ya existen los parámetros de abajo
    assert Interface_Static.SetCVal_s("write.step.unit", "MM")
    assert Interface_Static.SetCVal_s("write.step.schema", "AP214IS")
    assert Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)   # sin curvas 2D auxiliares: archivo más chico
    w.SetColorMode(True)
    w.SetNameMode(True)
    w.Transfer(doc, STEPControl_StepModelType.STEPControl_AsIs)
    if w.Write(str(destino)) != IFSelect_RetDone:
        raise RuntimeError("No se pudo escribir el STEP")


# ----------------------------------------------------------------- COLLADA (SketchUp)
def escribir_dae(vols, destino, titulo):
    mats = {}
    for vol in vols:
        mats.setdefault(vol["color"], vol["hex"])
    mid = {c: f"mat{i}" for i, c in enumerate(mats)}
    L = ['<?xml version="1.0" encoding="utf-8"?>',
         '<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">',
         '<asset><contributor><authoring_tool>mostradores-3d</authoring_tool></contributor>',
         '<unit name="millimeter" meter="0.001"/><up_axis>Z_UP</up_axis></asset>',
         '<library_effects>']
    for c, hx in mats.items():
        h = hx.lstrip("#")
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        L.append(f'<effect id="{mid[c]}-fx"><profile_COMMON><technique sid="common"><lambert>'
                 f'<diffuse><color>{r:.4f} {g:.4f} {b:.4f} 1</color></diffuse>'
                 f'</lambert></technique></profile_COMMON></effect>')
    L.append('</library_effects><library_materials>')
    for c in mats:
        L.append(f'<material id="{mid[c]}" name="{escape(c)}"><instance_effect url="#{mid[c]}-fx"/></material>')
    L.append('</library_materials><library_geometries>')
    for i, vol in enumerate(vols):
        v, f = build.indexar(vol["tris"])
        pos = " ".join(f"{x:.4f}" for x in v.ravel())
        idx = " ".join(map(str, f.ravel()))
        L.append(f'<geometry id="g{i}" name="{escape(vol["nombre"])}"><mesh>'
                 f'<source id="g{i}-pos"><float_array id="g{i}-pos-a" count="{v.size}">{pos}</float_array>'
                 f'<technique_common><accessor source="#g{i}-pos-a" count="{len(v)}" stride="3">'
                 '<param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/>'
                 '</accessor></technique_common></source>'
                 f'<vertices id="g{i}-v"><input semantic="POSITION" source="#g{i}-pos"/></vertices>'
                 f'<triangles material="m" count="{len(f)}"><input semantic="VERTEX" source="#g{i}-v" offset="0"/>'
                 f'<p>{idx}</p></triangles></mesh></geometry>')
    L.append(f'</library_geometries><library_visual_scenes><visual_scene id="escena" name="{escape(titulo)}">')
    piezas = {}
    for i, vol in enumerate(vols):
        piezas.setdefault(vol["pieza"], []).append(i)
    for j, (pieza, ii) in enumerate(piezas.items()):
        L.append(f'<node id="n{j}" name="{escape(pieza)}">')
        for i in ii:
            L.append(f'<node id="n{j}_{i}" name="{escape(vols[i]["nombre"])}"><instance_geometry url="#g{i}">'
                     f'<bind_material><technique_common><instance_material symbol="m" target="#{mid[vols[i]["color"]]}"/>'
                     '</technique_common></bind_material></instance_geometry></node>')
        L.append('</node>')
    L.append('</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#escena"/></scene></COLLADA>')
    Path(destino).write_text("\n".join(L), encoding="utf-8")


# ----------------------------------------------------------------- STL
def escribir_stl(tris, destino):
    t = tris.astype(np.float32)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(t), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    rec["n"], rec["v"] = n, t
    with open(destino, "wb") as fh:
        fh.write(b"mostradores-3d".ljust(80, b" ") + np.uint32(len(t)).tobytes() + rec.tobytes())


def slug(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "".join(c if c.isalnum() else "-" for c in s).strip("-").replace("--", "-")


# ----------------------------------------------------------------- principal
def main():
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = RAIZ / "salida" / cfg["carpeta"]
    config = out / "fuente" / "config.scad"
    if not config.exists():
        sys.exit(f"Falta {config}: corré primero tools/build.py {sys.argv[1]}")
    cad = out / "cad"
    (cad / "stl").mkdir(parents=True, exist_ok=True)
    for viejo in (cad / "stl").glob("*.stl"):
        viejo.unlink()
    tmp = Path(subprocess.run(["mktemp", "-d"], capture_output=True, text=True).stdout.strip())

    partes = sorted({(p, 1 if pieza.endswith(" 2") else 0)
                     for pieza, vv in build.piezas_def(cfg) for _, ps, _ in vv for p in ps})
    print("Exportando las partes en su lugar del armado...")
    vols = volumenes(cfg, exportar_armado(config, tmp, partes))
    titulo = f"Mostrador {cfg['carpeta']}"

    for i, vol in enumerate(vols, 1):
        escribir_stl(vol["tris"], cad / "stl" / f"{i:02d}_{slug(vol['pieza'])}__{slug(vol['color'])}.stl")
    escribir_dae(vols, cad / f"{cfg['carpeta']}_armado.dae", titulo)
    print("Armando sólidos para el STEP...")
    escribir_step(vols, cad / f"{cfg['carpeta']}_armado.step", titulo)
    for vol in vols:
        print(f"  {vol['nombre']}: {len(vol['tris'])} triángulos, {vol['solidos']} sólido(s)")
    c = cfg["carpeta"]
    (cad / "LEEME.txt").write_text(
        f"Mostrador {c}: armado, en milimetros, con los colores de impresion.\n\n"
        f"* {c}_armado.step -> Fusion 360, SolidWorks, Onshape, FreeCAD, Inventor.\n"
        "  Fusion: Archivo > Abrir > Abrir desde mi equipo. Cada pieza es un componente con sus solidos.\n"
        f"* {c}_armado.dae  -> SketchUp (escritorio e iPad): Archivo > Importar > COLLADA (.dae).\n"
        "  En Opciones activa 'unir caras coplanares' (Merge coplanar faces).\n"
        "* stl/*.stl        -> cualquier programa (SketchUp Free, Blender, Tinkercad...).\n"
        "  Importalos todos en milimetros: ya vienen en su lugar. Un archivo por pieza y color.\n\n"
        "Para imprimir usa siempre el 3MF de la carpeta del diseno.\n", encoding="utf-8")
    zipf = out / f"{cfg['carpeta']}__CAD.zip"
    zipf.unlink(missing_ok=True)
    import zipfile
    with zipfile.ZipFile(zipf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(cad.rglob("*")):
            if f.is_file():
                z.write(f, f"{cfg['carpeta']}_CAD/{f.relative_to(cad)}")
    print(f"Listo: {cad}  ->  {zipf.name} ({zipf.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
