# Mostradores de pago QR + NFC (impresión 3D)

Exhibidores de mostrador por piezas separadas, como el del video de referencia, con las medidas
del bloc de notas:

* **Panel**: 13 × 20 cm (alto total armado: 20 cm)
* **Base**: 13 × 7 cm, con un alojamiento redondo para la **ficha QR** y otro para la **ficha NFC**
* **Soportes laterales curvos**, como en la vista de costado del boceto

Cada pieza se imprime en su color y después se encastra. Cada diseño sale en **un solo archivo 3MF
con 7 camas (placas)**, para camas de 220 × 220 mm (Creality K1 / K1C / Ender‑3 V3). Las piezas que
llevan cambio de color van **cada una sola en su cama**, para ponerle la pausa a mano en Creality
Print. El nombre de cada cama dice la pieza, el color inicial, la capa de la pausa y el color al que
cambiar.

Como respaldo, las mismas 7 camas también están como archivos sueltos en `camas_separadas/`.

| Diseño | Carpeta | Estado |
|---|---|---|
| 1 · Tienda Yankee · Itaú · CANELL S.R.L. | [`salida/cuenta1_tienda_yankee_itau`](salida/cuenta1_tienda_yankee_itau/LEEME.md) → `cuenta1_tienda_yankee_itau__7_camas.3mf` | listo |
| 2 | — | falta que me pases los datos |
| 3 | — | falta que me pases los datos |
| 4 | — | falta que me pases los datos |

![Diseño 1 armado](salida/cuenta1_tienda_yankee_itau/vistas/armado_frente.png)

---

## 1. Piezas del diseño 1 (≈106 g de PLA en total)

| Cama | Pieza | Empezar con | Pausa |
|---|---|---|---|
| 1 | Base | blanco | — |
| 2 | 2 soportes laterales | negro | — |
| 3 | Panel | blanco | capa 10 (2,0 mm) → **negro** |
| 4 | Logo del banco | naranja | capa 10 (2,0 mm) → **blanco** |
| 5 | Marco de la tarjeta de datos | gris claro (o blanco) | capa 10 (2,0 mm) → **negro** |
| 6 | Ficha QR | blanco | capa 10 (2,0 mm) → **negro** |
| 7 | Ficha NFC | blanco | capa 10 (2,0 mm) → **negro** |

**Tiempo total del diseño** (las 7 camas, calculado con un slicer real):
**≈ 3 h 20 min** en Creality K1 / Ender‑3 V3 o Bambu A1/P1S ·
**≈ 8 h 30 min** en una Ender‑3 / V2 clásica a 50 mm/s. A eso sumale el calentado de cada
cama y los 5 cambios de filamento (unos 3 min cada uno): sigue por debajo de las 10 h.
El detalle por impresión está en el [LEEME del diseño](salida/cuenta1_tienda_yankee_itau/LEEME.md).

### ¿Por qué hay "cambio de filamento" si las piezas van separadas?

Los colores grandes son piezas separadas (base, panel, soportes, logo, marco, fichas). Pero las
letras, los números y el QR no se pueden imprimir sueltos: serían más de 60 piecitas, y un QR no se
puede armar por partes. Por eso esas piezas se imprimen en su color y **solo las últimas 3 capas
(0,6 mm de relieve)** salen en el segundo color, con un único cambio de filamento. El video hace lo
mismo con los íconos de las fichas.

Todos los cambios van **a la misma altura: la capa que empieza en 2,0 mm (capa 10 con capas de
0,2 mm)**. Las placas miden 1,8 mm y el relieve va de 1,8 a 2,4 mm.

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
| Cama | ≥ 200 mm de lado: el panel mide 130 × 197 mm. **No entra en una A1 mini (180 mm).** |

### Pausa para el cambio de filamento

**Creality Print** (camas 3 a 7):

1. Abrí el 3MF del diseño eligiendo **"Abrir como proyecto"**. Vas a ver las 7 camas. Elegí tu
   impresora, PLA y capa de **0,2 mm**, seleccioná una cama y laminala (o "Laminar todo").
2. En la barra de capas de la derecha subí hasta la **capa 10**, la que muestra **2,00 mm**.
   Es la primera capa de las letras, el QR o el ícono.
3. Clic derecho en el **"+"** de esa capa → **"Agregar pausa"**. Si tu versión no tiene esa opción,
   usá "Agregar cambio de filamento".
4. Volvé a laminar y mandá a imprimir. Cuando la impresora se detenga en esa capa: retirá el
   filamento, cargá el del 2º color, purgá hasta que salga limpio y reanudá.

En las camas 1 y 2 no hay pausa: se imprimen de un solo color.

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
   del QR (`https://itacannelyankee1.netlify.app`). Pegalo en el hueco redondo del fondo del
   alojamiento derecho de la base. La ficha NFC va encima y lo tapa.
2. **Panel → base**: meté las 3 lengüetas de abajo del panel en las 3 ranuras traseras de la base.
3. **Soportes**: cada soporte tiene una lengüeta abajo, que va a la ranura de la base, y otra
   atrás, que pasa por la ranura del panel. Van uno a cada lado, con la curva hacia adelante.
4. **Logo y marco**: tienen agujeritos debajo que calzan en los pernos del panel, así quedan
   derechos solos. Pegalos con una gota de cianoacrilato o con cinta doble faz fina.
5. **Fichas**: la ficha QR va en el alojamiento grande y la NFC en el chico. Si quedan flojas,
   usá una gota de pegamento.
6. Recomendado: poné **cinta doble faz o patitas antideslizantes** debajo de la base. El panel
   está atrás y es alto, así que un empujón arriba lo puede voltear hacia atrás.

Los encastres tienen 0,15 mm de holgura por lado. Si alguno queda duro, pasale una lija;
si queda flojo, una gota de pegamento.

---

## 4. Diseños 2, 3 y 4

Para cada cuenta pasame lo mismo que para la primera: la foto del bloc (si cambia algo del
diseño), los datos de la tarjeta, el banco y el **QR** (imagen o link). Con eso se genera un
`disenos/cuentaN.json` y salen los 3MF con el mismo sistema de piezas.

### Regenerar o editar (en una computadora)

Requisitos: **OpenSCAD 2021+**, **Python 3** con `pip install numpy segno`. Para las
estimaciones de tiempo hace falta también **PrusaSlicer**; para las vistas, `xvfb-run`;
para verificar el QR, `zbarimg`.

```bash
cd mostradores-3d
python3 tools/build.py disenos/cuenta1.json
```

* Los textos, el link del QR y los colores se cambian en `disenos/cuenta1.json`.
* Para sacar las leyendas "ESCANEÁ EL QR / ACERCÁ TU CELULAR", poné `"indicaciones": false`.
* Las medidas y tolerancias están al principio de `src/mostrador.scad`.
* El script exporta las piezas, arma los 3MF, renderiza las vistas, **comprueba que el QR modelado
  en 3D se lea** y lamina cada impresión con dos perfiles (`tools/perfiles/`) para estimar tiempo y
  gramos.

Fuente: Inter (licencia SIL OFL, incluida en `fuentes/`).
