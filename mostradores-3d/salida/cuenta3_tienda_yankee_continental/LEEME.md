# TiENDA YANKEE · CANELL SRL · cuenta 4948249009

Archivo generado por `tools/build.py`. Instrucciones completas en `mostradores-3d/README.md`.

![armado](vistas/armado_frente.png)

## Archivo único

**`cuenta3_tienda_yankee_continental__3_camas.3mf`**: un solo 3MF con **3 camas (placas)**, una impresión por cama. Abrilo en Creality Print (o Bambu Studio / OrcaSlicer) con **"Abrir como proyecto"**. Cada cama tiene en el nombre la pieza, el color y la pausa.

Si tu programa no muestra las camas separadas, usá los mismos archivos uno por uno de [`camas_separadas/`](camas_separadas/).

## Camas (260 × 260 mm, Creality SparkX i7)

Mismo color = misma cama. Las piezas de 2 colores van juntas en su cama, con **una sola pausa**.

| Cama | Archivo suelto | Piezas | Empezar con | Pausa / cambio de filamento | Filamento | Tiempo (Creality SparkX i7) | Tiempo (impresora lenta, Ender-3 clásica) |
|---|---|---|---|---|---|---|---|
| 1 | `1_base_soportes__BLANCO.3mf` | Base, Soporte lateral 1, Soporte lateral 2 | blanco | no | 35 g | 1 h 06 min | 2 h 47 min |
| 2 | `2_panel_ficha-qr_ficha-nfc__BLANCO__PAUSA-capa10-2.0mm__NEGRO.3mf` | Panel, Ficha QR, Ficha NFC | blanco | **PAUSA en la capa 10 (2.00 mm)** → poner **negro** | 60 g | 1 h 49 min | 4 h 40 min |
| 3 | `3_logo-banco__AZUL__PAUSA-capa10-2.0mm__VERDE-LIMA.3mf` | Logo banco | azul | **PAUSA en la capa 10 (2.00 mm)** → poner **verde lima** | 3 g | 0 h 07 min | 0 h 17 min |
| | **TOTAL** | | | | **97 g** | **3 h 03 min** | **7 h 46 min** |

Tiempos calculados con PrusaSlicer (PLA, capa 0.2 mm, 2 paredes, relleno 10 % giroide). No incluyen calentar la cama ni los cambios de filamento (~3 min cada uno).

**Pausa en Creality Print:** laminá, en la barra de capas de la derecha subí hasta la capa **10** (la que dice **2.00**), clic derecho en el **+** → **Agregar pausa**. Cuando la impresora se detenga: retirá el filamento, cargá el del 2º color, purgá un poco y reanudá.

**Sticker NFC de esta cuenta:** grabalo con NFC Tools (*Escribir → Agregar registro → URL*) con `https://canellcontiyankee.netlify.app`, el mismo link del QR.

Verificación del QR sobre el modelo 3D: **se lee bien** → `https://canellcontiyankee.netlify.app`

## Vistas

| Despiece | Lateral | Panel |
|---|---|---|
| ![](vistas/despiece.png) | ![](vistas/armado_lateral.png) | ![](vistas/panel_de_frente.png) |

