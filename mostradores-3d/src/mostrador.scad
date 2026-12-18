// =====================================================================
//  MOSTRADOR DE PAGO QR + NFC  -  librería paramétrica (OpenSCAD 2021+)
// ---------------------------------------------------------------------
//  No abras este archivo directo: lo incluye el config.scad que genera
//  tools/build.py a partir de disenos/<cuenta>.json, que define:
//    part, TIENDA_L1, TIENDA_L2, LOGO_TIPO, LOGO_TXT, CARD_TITLE, CARD_SUB, CARD_SUB2,
//    CAMPOS, HINTS, HINT_QR, HINT_NFC, QR, COL_*
//
//  Unidades: mm.  Ejes del conjunto armado:
//    X = ancho (13 cm) · Y = fondo (7 cm, Y=0 es el frente) · Z = alto
// =====================================================================

use <../fuentes/Inter-Black.otf>
use <../fuentes/Inter-ExtraBold.otf>
use <../fuentes/InterDisplay-Black.otf>

$fn = 96;

F_TITULO = "Inter Display:style=Black";
F_BLACK  = "Inter:style=Black";
F_XBOLD  = "Inter:style=ExtraBold";
TXT_FN   = 20;                 // resolución de curvas del texto

// ---------------- medidas generales (de las fotos del bloc) ----------
W        = 130;                // ancho total            (13 cm)
D        = 70;                 // fondo de la base       ( 7 cm)
H_TOTAL  = 200;                // alto total armado      (20 cm)
BASE_H   = 8;                  // alto de la base
PLACA_T  = 1.8;                // espesor de placas finas = altura del CAMBIO DE COLOR
DET      = 0.6;                // relieve de textos/logos (3 capas de 0.2)
TOL      = 0.15;               // holgura por lado en encastres
HP       = H_TOTAL - BASE_H;   // alto visible del panel (192)
PAD      = 9;                  // margen interior del panel
PANEL_R  = 8;                  // radio esquinas superiores del panel
RIM      = 2.5;                // ancho del borde negro del panel

// lengüetas del panel que entran en la base
TAB_H    = 5;
TABS     = [[12, 40], [51, 79], [90, 118]];
PANEL_Y  = D - 4 - PLACA_T;    // Y de la cara frontal del panel (64.2)

// soportes laterales curvos (vista lateral del bloc)
G_T      = 3;                  // espesor
G_R      = 46;                 // radio de la curva
G_X      = [5, W - 5 - G_T];   // X de cada soporte
G_TAB_V  = [10, 24];           // lengüeta trasera (pasa por el panel)
G_TAB_U  = [6, 38];            // lengüeta inferior (entra en la base)
G_TAB_D  = 4;

// fichas redondas (base para QR / base para NFC)
QR_D     = 56;
NFC_D    = 46;
FICHA_T  = PLACA_T;
POCKET   = 1.2;                // profundidad del alojamiento en la base
QR_X     = 39.5;
NFC_X    = 96;
FICHA_Y  = 32.5;
QR_S     = 37.5;               // lado del código QR impreso
NFC_TAG_D = 30.6;              // hueco para sticker NFC de 25 o 30 mm
NFC_TAG_H = 1.0;

// placa del logo del banco
LOGO_S   = 40;
LOGO_R   = 8;
LOGO_U   = W - PAD - LOGO_S;
LOGO_V   = HP - PAD - LOGO_S;
LOGO_RR  = (LOGO_TIPO == "continental") ? 2 : LOGO_R;   // radio de las esquinas
DET_LOGO = 1.0;                // relieve del 2º color del logo (más grueso: que no se transparente)

// Banco Continental (medido del logo, en fracciones del lado; centro del aro = centro de la placa)
CONT_R      = 0.382;           // radio exterior del aro blanco
CONT_RI     = 0.339;           // radio interior del aro
CONT_RAYA   = 0.057;           // grosor de cada raya blanca
CONT_PASO   = 0.114;           // distancia entre rayas (3 rayas: -1, 0, +1)
CONT_TRI    = [[0, 0.339], [-0.257, -0.218], [0.257, -0.218]];   // triángulo verde lima
CONT_PUENTE = 1.5;             // mm: puentes azules arriba y abajo del aro que sostienen el centro

// Interfisa: símbolo naranja + "INTERFISA / BANCO" azul, dos piezas que encastran
// en huecos del panel (LOGO_HUECO de profundidad). Medido del logo; unidad = semieje mayor.
IF_SW      = 24;               // ancho del símbolo (óvalo)
IF_TW      = 38;               // ancho de "INTERFISA"
IF_TH      = 4.95;             // alto de mayúscula que resulta con ese ancho (Inter Black, spacing 1.15)
IF_BC      = 3.0;              // alto de mayúscula de "BANCO" (más chico no se imprime bien)
IF_GAP1    = 2.6;              // símbolo -> INTERFISA
IF_GAP2    = 2.0;              // INTERFISA -> BANCO
IF_B       = 0.622;            // semieje menor del óvalo
IF_AI      = 0.568;  IF_BI = 0.508;   // agujero interior
IF_BARRA   = 0.135;            // media barra vertical
IF_RAYA    = 0.108;            // ancho de los cortes blancos
IF_H       = IF_SW * IF_B + IF_GAP1 + IF_TH + IF_GAP2 + IF_BC;
IF_Y0      = (LOGO_S - IF_H) / 2;     // línea base de BANCO dentro de la zona del logo
LOGO_HUECO = 0.6;              // profundidad de los huecos del panel donde calzan las piezas

// tarjeta de datos: impresa directo en el panel (borde, título y campos en negro)
CARD_U   = PAD;
CARD_W   = W - 2 * PAD;
CARD_V0  = 34;
CARD_V1  = 135;
CARD_H   = CARD_V1 - CARD_V0;
CARD_R   = 6;
CARD_RING = 6;
CARD_HEAD = (CARD_SUB2 == "") ? 24 : 28.5;   // más alto si el subtítulo va en 2 renglones
CARD_LINE = 1.2;               // grosor del borde negro de la tarjeta
WIN_U    = CARD_U + CARD_RING;
WIN_W    = CARD_W - 2 * CARD_RING;
WIN_V0   = CARD_V0 + CARD_RING;
WIN_V1   = CARD_V1 - CARD_HEAD;

// pernos de ubicación (panel) y agujeros ciegos (piezas que se pegan)
STUD_D   = 2.6;  STUD_H = 0.8;
HOLE_D   = 3.1;  HOLE_H = 1.0;
TILE_HOLES  = [[6, 6], [LOGO_S - 6, LOGO_S - 6]];

// ---------------- utilidades ----------------------------------------
module rrect(w, h, r) { offset(r = r) offset(delta = -r) square([w, h]); }

// achica el texto si no entra en maxw (aprox. ancho medio 0.70 * alto)
function fsize(t, cap, maxw) = min(cap, maxw / (len(t) * 0.70));

module txt(t, cap, font, ha = "left", va = "baseline") {
    text(t, size = cap, font = font, halign = ha, valign = va, $fn = TXT_FN);
}

// =====================================================================
//  PANEL (blanco)  -> detalles en negro sobre la cara frontal
// =====================================================================
module panel_vis2d() {
    hull() {
        square([W, 1]);
        translate([PANEL_R, HP - PANEL_R]) circle(PANEL_R);
        translate([W - PANEL_R, HP - PANEL_R]) circle(PANEL_R);
    }
}

module panel_body2d() {
    difference() {
        union() {
            panel_vis2d();
            for (t = TABS) translate([t[0], -TAB_H]) square([t[1] - t[0], TAB_H + 0.01]);
        }
        // ranuras para la lengüeta trasera de los soportes
        for (x = G_X)
            translate([x - TOL, G_TAB_V[0] - TOL])
                square([G_T + 2 * TOL, G_TAB_V[1] - G_TAB_V[0] + 2 * TOL]);
    }
}

module tienda2d() {
    tw = LOGO_U - 6 - PAD;
    translate([PAD, HP - PAD])
        resize([tw, 0], auto = true)
            union() {
                text(TIENDA_L1, size = 10, font = F_TITULO, halign = "left", valign = "top", $fn = TXT_FN);
                translate([0, -12.5])
                    text(TIENDA_L2, size = 10, font = F_TITULO, halign = "left", valign = "top", $fn = TXT_FN);
            }
}

module campos2d() {
    n  = len(CAMPOS);
    fh = (WIN_V1 - WIN_V0) / n;
    x0 = WIN_U + 5;
    for (i = [0 : n - 1]) {
        top = WIN_V1 - i * fh;
        cv  = (i == 0) ? 6.5 : 5.5;
        lb  = top - 3.0 - 3.4;
        translate([x0, lb]) txt(CAMPOS[i][0], 3.4, F_XBOLD);
        translate([x0, lb - 2.4 - cv]) txt(CAMPOS[i][1], fsize(CAMPOS[i][1], cv, WIN_W - 10), F_BLACK);
        if (i < n - 1) translate([x0, top - fh - 0.4]) square([WIN_W - 10, 0.8]);
    }
}

module flecha2d(x) {
    translate([x, 0]) {
        translate([-0.9, 13]) square([1.8, 9]);
        polygon([[-4, 13.5], [4, 13.5], [0, 7.5]]);
    }
}

// mayúsculas en Inter Black: ancho medio ~0.82 * alto
function fsize_may(t, cap, maxw) = min(cap, maxw / (len(t) * 0.82));

module indicaciones2d() {
    translate([QR_X, 25])  txt(HINT_QR,  fsize_may(HINT_QR,  3.4, 2 * (QR_X - G_X[0] - G_T - 6)), F_BLACK, "center");
    translate([NFC_X, 25]) txt(HINT_NFC, fsize_may(HINT_NFC, 3.4, 2 * (G_X[1] - NFC_X - 6)), F_BLACK, "center");
    flecha2d(QR_X);
    flecha2d(NFC_X);
}

// tarjeta de datos (CANELL...): borde, título, subtítulo y línea bajo el título
module tarjeta2d() {
    translate([CARD_U, CARD_V0]) {
        difference() { rrect(CARD_W, CARD_H, CARD_R); offset(r = -CARD_LINE) rrect(CARD_W, CARD_H, CARD_R); }
        translate([CARD_W / 2, CARD_H - 5 - 6.5])
            txt(CARD_TITLE, fsize(CARD_TITLE, 6.5, CARD_W - 12), F_BLACK, "center");
        translate([CARD_W / 2, CARD_H - 5 - 6.5 - 3.6 - 3.2])
            txt(CARD_SUB, fsize(CARD_SUB, 3.2, CARD_W - 12), F_XBOLD, "center");
        if (CARD_SUB2 != "")
            translate([CARD_W / 2, CARD_H - 5 - 6.5 - 3.6 - 3.2 - 4.7])
                txt(CARD_SUB2, fsize(CARD_SUB2, 3.2, CARD_W - 12), F_XBOLD, "center");
        translate([CARD_RING, CARD_H - CARD_HEAD + 1.2]) square([WIN_W, 1.0]);
    }
}

module panel_det2d() {
    difference() { panel_vis2d(); offset(delta = -RIM) panel_vis2d(); }   // borde
    tienda2d();
    tarjeta2d();
    campos2d();
    if (HINTS) indicaciones2d();
}

module panel_body() {
    difference() {
        linear_extrude(PLACA_T) panel_body2d();
        if (LOGO_TIPO == "interfisa")
            translate([LOGO_U, LOGO_V, PLACA_T - LOGO_HUECO]) linear_extrude(LOGO_HUECO + 1) if_huecos_panel2d();
    }
}

module panel_txt() { translate([0, 0, PLACA_T - 0.01]) linear_extrude(DET + 0.01) panel_det2d(); }

// pernos que ubican el logo (quedan tapados por el logo). Interfisa usa huecos.
module panel_pernos() {
    if (LOGO_TIPO != "interfisa") for (h = TILE_HOLES)  translate([LOGO_U + h[0], LOGO_V + h[1], PLACA_T - 0.01]) cylinder(d = STUD_D, h = STUD_H + 0.01, $fn = 24);
}

module panel_det() { panel_txt(); panel_pernos(); }

// =====================================================================
//  LOGO DEL BANCO: UN SOLO COLOR (naranja) con las letras CALADAS.
//  Se pega sobre el panel blanco y las letras se ven en blanco.
//  logo_huecos2d() lo genera build.py a partir de logo_letras2d(): son las
//  mismas letras con un puentecito en cada "ojo" cerrado (a, o, e...) para
//  que el centro no se caiga.
// =====================================================================
module logo_letras2d() {
    translate([LOGO_S / 2, LOGO_S / 2])
        resize([LOGO_S * 0.74, 0], auto = true)
            text(LOGO_TXT, size = 10, font = F_TITULO, halign = "center", valign = "center", $fn = 64);
}

// ---- Banco Continental: placa azul con el aro y las 3 rayas CALADAS (se ve
//      el panel blanco) + triángulo verde lima en relieve (después de la pausa)
module cont_tri2d() { translate([LOGO_S / 2, LOGO_S / 2]) polygon(LOGO_S * CONT_TRI); }
module continental_huecos2d() {
    R = CONT_R * LOGO_S;  RI = CONT_RI * LOGO_S;
    difference() {
        translate([LOGO_S / 2, LOGO_S / 2]) union() {
            difference() { circle(r = R, $fn = 160); circle(r = RI, $fn = 160); }      // aro
            intersection() {                                                         // rayas
                circle(r = RI + 0.01, $fn = 160);
                for (k = [-1 : 1])
                    translate([-R, k * CONT_PASO * LOGO_S - CONT_RAYA * LOGO_S / 2])
                        square([2 * R, CONT_RAYA * LOGO_S]);
            }
        }
        cont_tri2d();                                            // debajo del triángulo: azul
        for (y = [LOGO_S / 2 + RI - 0.5, LOGO_S / 2 - R - 0.5])  // puentes arriba y abajo
            translate([LOGO_S / 2 - CONT_PUENTE / 2, y]) square([CONT_PUENTE, R - RI + 1]);
    }
}

module tile_huecos2d() { if (LOGO_TIPO == "continental") continental_huecos2d(); else logo_huecos2d(); }

// ---- Interfisa (coordenadas de la zona del logo, 0..LOGO_S)
module if_simbolo_u() {           // símbolo en unidades (semieje mayor = 1), centrado en 0,0
    g = IF_RAYA; c = IF_BARRA;
    difference() {
        intersection() {
            scale([1, IF_B]) circle(1, $fn = 160);
            union() {
                difference() { scale([1, IF_B]) circle(1, $fn = 160); scale([IF_AI, IF_BI]) circle(1, $fn = 160); }
                translate([-c, -1]) square([2 * c, 2]);                         // barra vertical
                translate([-1, 0.081]) square([1 - (c + g), 0.108]);            // brazo del gancho izq.
                translate([c + g, -0.189]) square([1 - (c + g), 0.108]);        // brazo del gancho der.
            }
        }
        translate([-(c + g), 0.081]) square([g, 1]);        // corte vertical arriba-izq.
        translate([-1.1, -0.027]) square([1.1 - c, g]);     // corte horizontal izq.
        translate([c, -1]) square([g, 1 - 0.081]);          // corte vertical abajo-der.
        translate([c, -0.081]) square([1.1, g]);            // corte horizontal der.
    }
}
module if_simbolo2d() {
    translate([LOGO_S / 2, IF_Y0 + IF_BC + IF_GAP2 + IF_TH + IF_GAP1 + IF_SW * IF_B / 2])
        scale(IF_SW / 2) if_simbolo_u();
}
module if_texto2d() {
    translate([LOGO_S / 2, IF_Y0 + IF_BC + IF_GAP2])
        resize([IF_TW, 0], auto = true)
            text("INTERFISA", size = 10, font = F_BLACK, halign = "center", valign = "baseline", spacing = 1.15, $fn = 48);
    translate([LOGO_S / 2, IF_Y0])
        text("BANCO", size = IF_BC, font = F_BLACK, halign = "center", valign = "baseline", spacing = 1.25, $fn = 48);
}
// huecos del panel (un poco más grandes que las piezas)
module if_huecos_panel2d() { offset(r = TOL) { if_simbolo2d(); if_texto2d(); } }

// puentecitos ARRIBA de la pieza (las últimas 3 capas): unen las partes para
// imprimir y ubicar todo de una vez; se cortan con un cúter después de pegar.
// No tocan el panel, quedan en el aire. ($puentes = false para las vistas)
module con_puentes(p2d) {
    children();
    if (is_undef($puentes) || $puentes)
        translate([0, 0, PLACA_T - 0.6]) linear_extrude(0.6) {
            if (p2d == "sim") logo_puentes_sim2d(); else logo_puentes_txt2d();
        }
}

module tile_body() {
    if (LOGO_TIPO == "interfisa")
        con_puentes("sim") linear_extrude(PLACA_T) if_simbolo2d();
    else
        difference() {
            linear_extrude(PLACA_T) difference() { rrect(LOGO_S, LOGO_S, LOGO_RR); tile_huecos2d(); }
            for (h = TILE_HOLES) translate([h[0], h[1], -0.01]) cylinder(d = HOLE_D, h = HOLE_H + 0.01, $fn = 24);
        }
}
// pieza aparte con el texto del banco (solo Interfisa)
module txt_body() { con_puentes("txt") linear_extrude(PLACA_T) if_texto2d(); }

// cómo se apoya el logo sobre el panel: hundido en sus huecos si es Interfisa
module logo_en_panel() {
    if (LOGO_TIPO == "interfisa")
        translate([0, 0, -LOGO_HUECO]) { color(COL_LOGO) tile_body(); color(COL_LOGO_TXT) txt_body(); }
    else { color(COL_LOGO) tile_body(); color(COL_LOGO_DET) tile_det(); }
}
// 2º color del logo (solo si el logo lo tiene): arranca en la misma capa que todo (2,0 mm)
module tile_det() {
    if (LOGO_TIPO == "continental")
        translate([0, 0, PLACA_T - 0.01]) linear_extrude(DET_LOGO + 0.01) cont_tri2d();
}

// =====================================================================
//  SOPORTES LATERALES - iguales, se imprimen 2
// =====================================================================
module gusset2d() {
    union() {
        difference() {
            intersection() { circle(r = G_R, $fn = 180); square([G_R, G_R]); }
            offset(r = 3) offset(delta = -3)
                intersection() { translate([7, 7]) square([G_R, G_R]); circle(r = G_R - 9, $fn = 180); }
        }
        translate([G_TAB_U[0], -G_TAB_D]) square([G_TAB_U[1] - G_TAB_U[0], G_TAB_D + 0.01]);
        translate([-(PLACA_T + 0.8), G_TAB_V[0]]) square([PLACA_T + 0.8 + 0.01, G_TAB_V[1] - G_TAB_V[0]]);
    }
}
module gusset() { linear_extrude(G_T) gusset2d(); }

// =====================================================================
//  FICHAS: QR (blanco -> QR negro) y NFC (blanco -> ícono negro)
// =====================================================================
module qr_det2d() {
    n = len(QR);
    m = QR_S / n;
    translate([-QR_S / 2, -QR_S / 2])
        for (r = [0 : n - 1]) for (c = [0 : n - 1])
            if (QR[r][c] == 1) translate([c * m, (n - 1 - r) * m]) square([m + 0.02, m + 0.02]);
}

module arco2d(r, w, a) {
    R = 2 * (r + w);
    intersection() {
        difference() { circle(r + w / 2, $fn = 120); circle(r - w / 2, $fn = 120); }
        polygon([[0, 0], [R * cos(-a), R * sin(-a)], [R, 0], [R * cos(a), R * sin(a)]]);
    }
    for (s = [-1, 1]) translate([r * cos(s * a), r * sin(s * a)]) circle(d = w, $fn = 24);
}
module nfc_det2d() {          // símbolo "sin contacto" ))))
    translate([-11, 0]) {
        circle(d = 3.2, $fn = 32);
        for (r = [6.5, 11, 15.5]) arco2d(r, 2.4, 48);
    }
}

module qr_body()  { cylinder(d = QR_D, h = FICHA_T); }
module qr_det()   { translate([0, 0, FICHA_T - 0.01]) linear_extrude(DET + 0.01) qr_det2d(); }
module nfc_body() { cylinder(d = NFC_D, h = FICHA_T); }
module nfc_det()  { translate([0, 0, FICHA_T - 0.01]) linear_extrude(DET + 0.01) nfc_det2d(); }

// =====================================================================
//  BASE (blanca)
// =====================================================================
module base() {
    difference() {
        linear_extrude(BASE_H) rrect(W, D, 6);
        // alojamientos de las fichas
        translate([QR_X,  FICHA_Y, BASE_H - POCKET]) cylinder(d = QR_D  + 2 * TOL + 0.1, h = POCKET + 1, $fn = 160);
        translate([NFC_X, FICHA_Y, BASE_H - POCKET]) cylinder(d = NFC_D + 2 * TOL + 0.1, h = POCKET + 1, $fn = 160);
        // hueco para el sticker NFC (queda debajo de la ficha NFC)
        translate([NFC_X, FICHA_Y, BASE_H - POCKET - NFC_TAG_H]) cylinder(d = NFC_TAG_D, h = NFC_TAG_H + 0.01, $fn = 120);
        // ranuras del panel
        for (t = TABS)
            translate([t[0] - TOL, PANEL_Y - TOL, BASE_H - TAB_H - 0.3])
                cube([t[1] - t[0] + 2 * TOL, PLACA_T + 2 * TOL, TAB_H + 1]);
        // ranuras de los soportes
        for (x = G_X)
            translate([x - TOL, PANEL_Y - G_TAB_U[1] - TOL, BASE_H - G_TAB_D - 0.3])
                cube([G_T + 2 * TOL, G_TAB_U[1] - G_TAB_U[0] + 2 * TOL, G_TAB_D + 1]);
    }
}

// =====================================================================
//  CONJUNTO ARMADO (solo para ver)
// =====================================================================
module en_panel()  { multmatrix([[1, 0, 0, 0], [0, 0, -1, PANEL_Y + PLACA_T], [0, 1, 0, BASE_H], [0, 0, 0, 1]]) children(); }
module sobre_panel(u, v) { multmatrix([[1, 0, 0, u], [0, 0, -1, PANEL_Y], [0, 1, 0, BASE_H + v], [0, 0, 0, 1]]) children(); }

module assembly() {
    color(COL_BASE) base();
    en_panel() { color(COL_PANEL) panel_body(); color(COL_TEXTO) panel_det(); }
    sobre_panel(LOGO_U, LOGO_V) logo_en_panel($puentes = false);
    for (x = G_X)
        multmatrix([[0, 0, 1, x], [-1, 0, 0, PANEL_Y], [0, 1, 0, BASE_H], [0, 0, 0, 1]]) color(COL_SOPORTE) gusset();
    translate([QR_X,  FICHA_Y, BASE_H - POCKET]) { color(COL_FICHA) qr_body();  color(COL_TEXTO) qr_det(); }
    translate([NFC_X, FICHA_Y, BASE_H - POCKET]) { color(COL_FICHA) nfc_body(); color(COL_TEXTO) nfc_det(); }
}

// vista "despiece" para las instrucciones de armado
module despiece() {
    color(COL_BASE) base();
    translate([0, 0, 45]) en_panel() { color(COL_PANEL) panel_body(); color(COL_TEXTO) panel_det(); }
    translate([0, -40, 45]) sobre_panel(LOGO_U, LOGO_V) logo_en_panel($puentes = false);
    for (i = [0, 1])
        translate([i == 0 ? -30 : 30, -25, 22])
            multmatrix([[0, 0, 1, G_X[i]], [-1, 0, 0, PANEL_Y], [0, 1, 0, BASE_H], [0, 0, 0, 1]]) color(COL_SOPORTE) gusset();
    translate([QR_X,  FICHA_Y, BASE_H + 20]) { color(COL_FICHA) qr_body();  color(COL_TEXTO) qr_det(); }
    translate([NFC_X, FICHA_Y, BASE_H + 20]) { color(COL_FICHA) nfc_body(); color(COL_TEXTO) nfc_det(); }
    color("#2a7de1") translate([NFC_X, FICHA_Y, BASE_H + 8]) cylinder(d = 25, h = 0.4);   // sticker NFC
}

// =====================================================================
//  UNA PARTE SOLA EN SU LUGAR DEL ARMADO (lo usa exportar_cad.py)
//  openscad -D part="armado" -D PIEZA="panel_body" [-D IDX=1]
// =====================================================================
module parte(p) {
    if      (p == "base")         base();
    else if (p == "panel_body")   panel_body();
    else if (p == "panel_txt")    panel_txt();
    else if (p == "panel_pernos") panel_pernos();
    else if (p == "tile_body")    tile_body();
    else if (p == "tile_det")     tile_det();
    else if (p == "txt_body")     txt_body();
    else if (p == "gusset")       gusset();
    else if (p == "qr_body")      qr_body();
    else if (p == "qr_det")       qr_det();
    else if (p == "nfc_body")     nfc_body();
    else if (p == "nfc_det")      nfc_det();
}
module en_armado(p, i = 0) {
    if (p == "base") children();
    else if (p == "panel_body" || p == "panel_txt" || p == "panel_pernos") en_panel() children();
    else if (p == "tile_body" || p == "tile_det" || p == "txt_body")
        sobre_panel(LOGO_U, LOGO_V) translate([0, 0, LOGO_TIPO == "interfisa" ? -LOGO_HUECO : 0]) children();
    else if (p == "gusset")
        multmatrix([[0, 0, 1, G_X[i]], [-1, 0, 0, PANEL_Y], [0, 1, 0, BASE_H], [0, 0, 0, 1]]) children();
    else if (p == "qr_body" || p == "qr_det")   translate([QR_X,  FICHA_Y, BASE_H - POCKET]) children();
    else if (p == "nfc_body" || p == "nfc_det") translate([NFC_X, FICHA_Y, BASE_H - POCKET]) children();
}

// =====================================================================
//  SELECTOR DE PIEZA (lo usa build.py)
// =====================================================================
if      (part == "base")       base();
else if (part == "panel_body") panel_body();
else if (part == "panel_txt")  panel_txt();
else if (part == "panel_pernos") panel_pernos();
else if (part == "tile_body")  tile_body();
else if (part == "tile_det")   tile_det();
else if (part == "txt_body")   txt_body();
else if (part == "if_simbolo2d") if_simbolo2d();
else if (part == "if_texto2d")   if_texto2d();
else if (part == "logo_letras2d") logo_letras2d();
else if (part == "gusset")     gusset();
else if (part == "qr_body")    qr_body();
else if (part == "qr_det")     qr_det();
else if (part == "nfc_body")   nfc_body();
else if (part == "nfc_det")    nfc_det();
else if (part == "qr_vista")   { color("white") qr_body(); color("black") qr_det(); }
else if (part == "logo_vista")  { color(COL_PANEL) translate([-4, -4, -1]) cube([LOGO_S + 8, LOGO_S + 8, 1]);
                                  logo_en_panel(); }
else if (part == "panel_vista") { color(COL_PANEL) panel_body(); color(COL_TEXTO) panel_det();
                                  translate([LOGO_U, LOGO_V, PLACA_T]) logo_en_panel($puentes = false); }
else if (part == "despiece")    despiece();
else if (part == "armado")      en_armado(PIEZA, is_undef(IDX) ? 0 : IDX) parte(PIEZA, $puentes = false);
else                            assembly();
