# TiENDA YANKEE · CANELL S.R.L. · cuenta 720109475

Archivo generado por `tools/build.py`. Instrucciones completas en `mostradores-3d/README.md`.

![armado](vistas/armado_frente.png)

## Archivo único

**`cuenta1_tienda_yankee_itau__4_camas.3mf`**: un solo 3MF con **4 camas (placas)**, una impresión por cama. Abrilo en Creality Print (o Bambu Studio / OrcaSlicer) con **"Abrir como proyecto"**. Cada cama tiene en el nombre la pieza, el color y la pausa.

Si tu programa no muestra las camas separadas, usá los mismos archivos uno por uno de [`camas_separadas/`](camas_separadas/).

## Camas (260 × 260 mm, Creality SparkX i7)

Mismo color = misma cama. Las piezas de 2 colores van juntas en su cama, con **una sola pausa**.

| Cama | Archivo suelto | Piezas | Empezar con | Pausa / cambio de filamento | Filamento | Tiempo (Creality SparkX i7) | Tiempo (impresora lenta, Ender-3 clásica) |
|---|---|---|---|---|---|---|---|
| 1 | `1_base_soportes__BLANCO.3mf` | Base, Soporte lateral 1, Soporte lateral 2 | blanco | no | 35 g | 1 h 06 min | 2 h 47 min |
| 2 | `2_logo-banco__NARANJA.3mf` | Logo banco | naranja | no | 3 g | 0 h 06 min | 0 h 15 min |
| 3 | `3_panel_ficha-qr_ficha-nfc__BLANCO__PAUSA-capa10-2.0mm__NEGRO.3mf` | Panel, Ficha QR, Ficha NFC | blanco | **PAUSA en la capa 10 (2.00 mm)** → poner **negro** | 59 g | 1 h 47 min | 4 h 36 min |
| 4 | `4_marco-tarjeta__GRIS-CLARO__PAUSA-capa10-2.0mm__NEGRO.3mf` | Marco tarjeta | gris claro | **PAUSA en la capa 10 (2.00 mm)** → poner **negro** | 9 g | 0 h 18 min | 0 h 46 min |
| | **TOTAL** | | | | **105 g** | **3 h 19 min** | **8 h 26 min** |

Tiempos calculados con PrusaSlicer (PLA, capa 0.2 mm, 2 paredes, relleno 10 % giroide). No incluyen calentar la cama ni los cambios de filamento (~3 min cada uno).

**Pausa en Creality Print:** laminá, en la barra de capas de la derecha subí hasta la capa **10** (la que dice **2.00**), clic derecho en el **+** → **Agregar pausa**. Cuando la impresora se detenga: retirá el filamento, cargá el del 2º color, purgá un poco y reanudá.

Verificación del QR sobre el modelo 3D: **se lee bien** → `https://itacannelyankee1.netlify.app`

## Vistas

| Despiece | Lateral | Panel |
|---|---|---|
| ![](vistas/despiece.png) | ![](vistas/armado_lateral.png) | ![](vistas/panel_de_frente.png) |

