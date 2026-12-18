# Mostradores de pago QR + NFC (impresión 3D)

Exhibidores de mostrador por piezas separadas, como el del video de referencia, con las medidas
del bloc de notas:

* **Panel**: 13 × 20 cm (alto total armado: 20 cm)
* **Base**: 13 × 7 cm, con un alojamiento redondo para la **ficha QR** y otro para la **ficha NFC**
* **Soportes laterales curvos**, como en la vista de costado del boceto

Cada pieza se imprime en su color y después se encastra. Cada diseño sale en **un solo archivo 3MF
con todas sus camas (placas)** (3 en los diseños 1–3, 4 en el diseño 4), preparado para la **Creality SparkX i7 (cama de 260 × 260 mm)**:

* **Mismo color = misma cama.** Las piezas de un solo color se imprimen juntas (base + soportes en
  blanco; el logo naranja aparte).
* **Las piezas de 2 colores van juntas en otra cama, con una sola pausa**: panel + ficha QR + ficha
  NFC empiezan en blanco y en la capa 10 se cambia a negro. Es **la única pausa de todo el diseño**.
* La **tarjeta de datos (CANELL S.R.L., cuenta, RUC...)** va impresa directo en el panel, en blanco y
  negro: no hay marco aparte.
* El **logo de Itaú es de un solo color**: una placa naranja con las letras **caladas** (agujeros
  con la forma de "itaú"). Se pega sobre el panel blanco y las letras se ven en blanco.

El nombre de cada cama dice las piezas, el color inicial, la capa de la pausa y el color al que
cambiar. Como respaldo, las mismas 3 camas también están como archivos sueltos en `camas_separadas/`.

| Diseño | Carpeta | Estado |
|---|---|---|
| 1 · Tienda Yankee · Itaú · CANELL S.R.L. (cuenta 720109475) | [`salida/cuenta1_tienda_yankee_itau`](salida/cuenta1_tienda_yankee_itau/LEEME.md) → `cuenta1_tienda_yankee_itau__3_camas.3mf` | listo |
| 2 · Tienda Yankee · Itaú · CANELL S.R.L. (cuenta 720109476) | [`salida/cuenta2_tienda_yankee_itau`](salida/cuenta2_tienda_yankee_itau/LEEME.md) → `cuenta2_tienda_yankee_itau__3_camas.3mf` | listo |
| 3 · Tienda Yankee · Banco Continental · CANELL SRL (cuenta 4948249009) | [`salida/cuenta3_tienda_yankee_continental`](salida/cuenta3_tienda_yankee_continental/LEEME.md) → `cuenta3_tienda_yankee_continental__3_camas.3mf` | listo |
| 4 · Tienda Yankee · Interfisa Banco · CANELL SRL (cuenta 10303986) | [`salida/cuenta4_tienda_yankee_interfisa`](salida/cuenta4_tienda_yankee_interfisa/LEEME.md) → `cuenta4_tienda_yankee_interfisa__4_camas.3mf` | listo |

![Diseño 1 armado](salida/cuenta1_tienda_yankee_itau/vistas/armado_frente.png)

---

## 1. Camas del diseño 1 (≈97 g de PLA en total)

| Cama | Piezas | Empezar con | Pausa |
|---|---|---|---|
| 1 | Base + 2 soportes laterales | blanco | — |
| 2 | Logo Itaú (calado) | naranja | — |
| 3 | Panel (con la tarjeta de datos) + ficha QR + ficha NFC | blanco | capa 10 (2,0 mm) → **negro** |

![Las 3 camas](salida/cuenta1_tienda_yankee_itau/vistas/camas.png)

**Tiempo total del diseño** (las 3 camas, calculado con un slicer real):
**≈ 3 h** en la SparkX i7 (perfil rápido, PLA) ·
**≈ 7 h 45 min** en una impresora lenta (Ender‑3 clásica a 50 mm/s), como referencia. A eso sumale
el calentado de cada cama y el único cambio de filamento (unos 3 min): sigue muy por debajo de las
10 h. El detalle por cama está en el [LEEME del diseño](salida/cuenta1_tienda_yankee_itau/LEEME.md).

* Los **soportes** salen en **blanco** para que compartan la cama con la base. Si los querés en
  negro, cambiá `"soporte"` a `"negro"` en `disenos/cuenta1.json`: pasan a tener su propia cama.

### ¿Por qué hay "cambio de filamento" si las piezas van separadas?

Los colores grandes son piezas separadas (base, panel, soportes, logo, fichas). Pero las
letras, los números y el QR no se pueden imprimir sueltos: serían más de 60 piecitas, y un QR no se
puede armar por partes. Por eso esas piezas se imprimen en su color y **solo las últimas 3 capas
(0,6 mm de relieve)** salen en el segundo color, con un único cambio de filamento. El video
hace lo mismo con los íconos de las fichas.

Las 3 piezas cambian **a la misma altura: la capa que empieza en 2,0 mm (capa 10 con capas de
0,2 mm)**, así que con **una sola pausa** salen todas. Las placas miden 1,8 mm y el relieve va de
1,8 a 2,4 mm (los 2 pernitos de encastre del logo, que quedan tapados por él, llegan a 2,6 mm).

El logo de Itaú no necesita cambio: las letras atraviesan la placa naranja. El ojo de la "a" queda
sostenido por un **puentecito de 1,2 mm** abajo (como en las letras de plantilla), para que no se
caiga.

---

## 2. Cómo imprimir

### Ajustes (PLA)

| Ajuste | Valor |
|---|---|
| Altura de capa | **0,2 mm** (primera capa 0,2 mm) · con otra altura el cambio no cae en 2,0 mm |
| Paredes | 2 |
| Capas superiores / inferiores | 4 / 3 |
| Relleno | 10 %, giroide |
| Soportes | **no** |
| Borde (brim) | no; usalo solo si el panel se te levanta en las puntas |
| Cama | preparado para 260 × 260 mm (SparkX i7). Para otra impresora cambiá `"cama_mm"` en el JSON y regenerá. El panel mide 130 × 197 mm: **no entra en una A1 mini (180 mm).** |

### Pausa para el cambio de filamento

**Creality Print** (en las camas que dicen **PAUSA** en el nombre):

1. Abrí el 3MF del diseño eligiendo **"Abrir como proyecto"**. Vas a ver las 3 camas. Elegí la
   **SparkX i7**, PLA y capa de **0,2 mm**, seleccioná una cama y laminala (o "Laminar todo").
2. En la barra de capas de la derecha subí hasta la **capa 10**, la que muestra **2,00 mm**.
   Es la primera capa de las letras, el QR o el ícono.
3. Clic derecho en el **"+"** de esa capa → **"Agregar pausa"**. Si tu versión no tiene esa opción,
   usá "Agregar cambio de filamento".
4. Volvé a laminar y mandá a imprimir. Cuando la impresora se detenga en esa capa: retirá el
   filamento, cargá el del 2º color, purgá hasta que salga limpio y reanudá.

Las camas sin "PAUSA" en el nombre se imprimen de un solo color.

En la cama del panel la pausa sirve para las 3 piezas a la vez (panel, ficha QR y ficha NFC): todas
cambian a negro en la misma capa. **Todas las pausas de todos los diseños van en la capa 10
(2,00 mm)**, también la del logo del Continental.

Si tu versión de Creality Print no separa las camas al abrir el archivo (por ejemplo, junta todo
en una sola), usá los archivos de `camas_separadas/`, uno por impresión: tienen las mismas piezas en
el mismo orden.

**Otros slicers**: PrusaSlicer ya trae la pausa marcada en 2,00 mm. En Bambu Studio / OrcaSlicer es
igual que en Creality Print (capa 10, "+"). En Cura: *Extensiones → Post procesamiento → Modificar
G-code → Filament Change* en la capa 10.

---

## 3. Armado

![Despiece](salida/cuenta1_tienda_yankee_itau/vistas/despiece.png)

1. **NFC**: comprá un sticker NFC redondo **NTAG213 o NTAG215 de 25 o 30 mm**. Antes de pegarlo,
   grabalo con la app gratuita **NFC Tools**: *Escribir → Agregar registro → URL* con el mismo link
   del QR **de esa cuenta** (está en el LEEME de cada diseño: cuenta 1 →
   `https://itacannelyankee1.netlify.app`, cuenta 2 → `https://itayankee2.netlify.app`,
   cuenta 3 → `https://canellcontiyankee.netlify.app`, cuenta 4 →
   `https://cannelinterfisayankee.netlify.app`).
   Ojo con no mezclar los stickers entre mostradores. Pegalo en el hueco redondo del fondo del
   alojamiento derecho de la base. La ficha NFC va encima y lo tapa.
2. **Panel → base**: meté las 3 lengüetas de abajo del panel en las 3 ranuras traseras de la base.
3. **Soportes**: cada soporte tiene una lengüeta abajo, que va a la ranura de la base, y otra
   atrás, que pasa por la ranura del panel. Van uno a cada lado, con la curva hacia adelante.
4. **Logo**: tiene 2 agujeritos debajo que calzan en los pernos del panel, así queda
   derecho solo. Pegalo con unas gotas de cianoacrilato o con cinta doble faz fina. En el logo
   calado, poné el pegamento en la parte naranja (no en las letras) para que no se vea por los
   agujeros; el panel blanco de abajo es el que forma las letras. (En el diseño 4 el logo va
   distinto: ver la sección 4.)
5. **Fichas**: la ficha QR va en el alojamiento grande y la NFC en el chico. Si quedan flojas,
   usá una gota de pegamento.
6. Recomendado: poné **cinta doble faz o patitas antideslizantes** debajo de la base. El panel
   está atrás y es alto, así que un empujón arriba lo puede voltear hacia atrás.

Los encastres tienen 0,15 mm de holgura por lado. Si alguno queda duro, pasale una lija;
si queda flojo, una gota de pegamento.

---

## 4. Diseños 2, 3 y 4

* **Cuenta 2**: igual que la 1, con la cuenta 720109476 y su QR.
* **Cuenta 3 (Banco Continental)**: el logo es una placa **azul** con el aro y las 3 rayas
  **caladas** (al pegarla sobre el panel blanco, las rayas se ven blancas) y el triángulo en
  **verde lima**: empezá en azul y en la **pausa de la capa 10** cambiá a verde lima. El triángulo
  tiene 1 mm de relieve para que el azul de abajo no se transparente. El centro del logo queda
  sostenido por **2 puentecitos azules** en el aro (arriba y abajo).
* **Cuenta 4 (Interfisa Banco)**: el logo son **2 piezas de un solo color, cada una en su cama**:
  el símbolo en **naranja** (cama 2) y el texto "INTERFISA BANCO" en **azul** (cama 3). No llevan
  pausa; la única pausa del diseño sigue siendo la del panel (capa 10).
  * El símbolo tiene 3 partes sueltas y el texto 14 letras. Para que no se pierdan, salen unidas
    por **puentecitos finos arriba** (0,6 mm).
  * El panel tiene **huecos de 0,6 mm con la forma exacta** del símbolo y del texto: las piezas
    entran solas en su lugar, sin medir.
  * Armado: poné una gota de pegamento en cada hueco, apoyá la pieza entera con los puentes
    hacia arriba y, cuando seque, **cortá los puentecitos con un cúter** al ras.

Para cada cuenta pasame lo mismo que para la primera: la foto del bloc (si cambia algo del
diseño), los datos de la tarjeta, el banco y el **QR** (imagen o link). Con eso se genera un
`disenos/cuentaN.json` y salen los 3MF con el mismo sistema de piezas.

### Archivos para CAD (SketchUp, Fusion 360...)

Cada diseño tiene un `salida/<carpeta>/<carpeta>__CAD.zip` con el mostrador **armado**, en
milímetros y con los colores de impresión:

| Archivo | Para | Cómo abrirlo |
|---|---|---|
| `<carpeta>_armado.step` | **Fusion 360**, SolidWorks, Onshape, FreeCAD, Inventor | Fusion: *Archivo → Abrir → Abrir desde mi equipo*. Cada pieza queda como componente con sus cuerpos sólidos y su color. |
| `<carpeta>_armado.dae` | **SketchUp** (escritorio y iPad) | *Archivo → Importar →* COLLADA (.dae). En *Opciones* activá **unir caras coplanares** (*Merge coplanar faces*) para que no se vean los triangulitos. Cada pieza queda como un grupo con su material. |
| `stl/*.stl` | cualquier programa (también SketchUp Free, Blender, Tinkercad) | Importalos todos con unidades en **milímetros**: ya vienen en su lugar y se arman solos. Un archivo por pieza y color. |

* Los relieves negros (textos, QR, ícono NFC) y los logos son cuerpos aparte, para poder
  cambiarles el color o moverlos.
* Las curvas vienen en tramos rectos chiquitos, igual que en la impresión. Se pueden medir y
  modificar sin problema.
* En el diseño 4 el logo de Interfisa va **sin los puentecitos**, como queda ya pegado. Para
  imprimir usá siempre el 3MF.

Para regenerarlos: `python3 tools/exportar_cad.py disenos/cuenta1.json` (después de `build.py`;
necesita además `pip install cadquery-ocp`).

### Regenerar o editar (en una computadora)

Requisitos: **OpenSCAD 2021+**, **Python 3** con `pip install numpy segno shapely`. Para las
estimaciones de tiempo hace falta también **PrusaSlicer**; para las vistas, `xvfb-run`;
para verificar el QR, `zbarimg`.

```bash
cd mostradores-3d
python3 tools/build.py disenos/cuenta1.json
```

* Los textos, el link del QR y los colores se cambian en `disenos/cuenta1.json`.
* Para sacar las leyendas "ESCANEÁ EL QR / ACERCÁ TU CELULAR", poné `"indicaciones": false`.
* La cama (`"cama_mm"`) y el nombre de la impresora (`"impresora"`) también están en el JSON.
* Las medidas y tolerancias están al principio de `src/mostrador.scad`.
* El script cala las letras del logo (con los puentecitos), exporta las piezas, junta en cada
  cama las de igual color, arma los 3MF, renderiza las vistas, **comprueba que el QR modelado
  en 3D se lea** y lamina cada impresión con dos perfiles (`tools/perfiles/`) para estimar tiempo y
  gramos.

Fuente: Inter (licencia SIL OFL, incluida en `fuentes/`).
