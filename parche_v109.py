#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""parche_v109.py — Gym Tracker v108 -> v109 (alimentos + unidades + versión).
Uso: copia este archivo a la raíz del repo (junto a index.html) y ejecuta:  python parche_v109.py
Hace copias .bak y valida todo antes de escribir: si un ancla no aparece exactamente una vez, aborta sin tocar nada.
Requisitos: Python 3 (Termux: pkg install python). No necesita internet."""
import os, sys, glob, shutil
RAIZ = os.path.dirname(os.path.abspath(__file__))
VIEJO, NUEVO = "v108", "v109"
def ruta(n): return os.path.join(RAIZ, n)
def leer(n):
    with open(ruta(n), encoding="utf-8") as f: return f.read()
def escribir(n, s):
    with open(ruta(n), "w", encoding="utf-8", newline="\n") as f: f.write(s)
EDITS = [
    ('nutricion.js', 'import { ALIMENTOS, FUENTE_ALIMENTOS } from "./alimentos.js";', 'import { ALIMENTOS, FUENTE_ALIMENTOS, UNIDADES } from "./alimentos.js";', 'import'),
    ('nutricion.js', "let nutBusqueda = '', nutCat = '', nutSel = '', nutOrden = '', nutLimite = 40, nutRecientes = [];", "let nutBusqueda = '', nutCat = '', nutSel = '', nutOrden = '', nutLimite = 40, nutRecientes = [];\nlet nutUnidadIdx = 0, nutCantidad = 1, nutModoUnidad = false;", 'estado'),
    ('nutricion.js', "function todosAlimentos() {\n  return [...ALIMENTOS.map(a => ({ ...a, propio: false })), ...leerPropios().map(a => ({ ...a, cat: 'Mis alimentos', propio: true }))];\n}", "function todosAlimentos() {\n  const conU = a => ({ ...a, unidades: a.unidades || UNIDADES[a.id] || null });\n  return [...ALIMENTOS.map(a => conU({ ...a, propio: false })), ...leerPropios().map(a => conU({ ...a, cat: 'Mis alimentos', propio: true }))];\n}", 'todosAlimentos'),
    ('nutricion.js', "window.nutriElegir = function (id) { nutSel = id; pintarResultadosAlimentos(); document.getElementById('nut-gramos')?.focus(); };", "window.nutriElegir = function (id) {\n  nutSel = id; nutUnidadIdx = 0; nutCantidad = 1;\n  pintarResultadosAlimentos();\n  const a = todosAlimentos().find(x => x.id === id);\n  if (a && a.unidades && a.unidades.length) document.getElementById('nut-cantidad')?.focus();\n  else document.getElementById('nut-gramos')?.focus();\n};", 'nutriElegir'),
    ('nutricion.js', "    sel.classList.toggle('nut-sel-ok', !!a);\n  }\n  nutriPreview();\n}", "    sel.classList.toggle('nut-sel-ok', !!a);\n  }\n  pintarUnidades();\n}", 'finPintar'),
    ('nutricion.js', '    if (valido) { const f = gr / 100; prev.innerHTML = `${fmt1(gr)} g = <strong>${Math.round(a.k * f)} kcal</strong> · P ${fmt1(a.p * f)} · C ${fmt1(a.c * f)} · G ${fmt1(a.g * f)}`; }', "    if (valido) { const f = gr / 100; const uTxt = (nutModoUnidad && a.unidades && a.unidades.length) ? `${nutCantidad} × ${esc(a.unidades[nutUnidadIdx]?.n || '')} = ` : ''; prev.innerHTML = `${uTxt}${fmt1(gr)} g = <strong>${Math.round(a.k * f)} kcal</strong> · P ${fmt1(a.p * f)} · C ${fmt1(a.c * f)} · G ${fmt1(a.g * f)}`; }", 'preview'),
    ('nutricion.js', '  items.push({ id: a.id, n: a.nombre, gr, k: a.k, p: a.p, g: a.g, c: a.c });', '  const item = { id: a.id, n: a.nombre, gr, k: a.k, p: a.p, g: a.g, c: a.c };\n  if (nutModoUnidad && a.unidades && a.unidades.length) { const u = a.unidades[nutUnidadIdx] || a.unidades[0]; item.cant = nutCantidad; item.u = u.n; }\n  items.push(item);', 'anadir'),
    ('nutricion.js', '      <p id="nut-seleccion" class="nut-seleccion"></p>\n      <div class="nut-anadir-fila">\n        <div><label class="form-label" for="nut-gramos">Gramos</label><input id="nut-gramos" type="number" inputmode="decimal" min="1" max="5000" value="100" oninput="nutriPreview()"></div>', '      <p id="nut-seleccion" class="nut-seleccion"></p>\n      <div id="nut-unidades" class="nut-unidades oculto"></div>\n      <div class="nut-anadir-fila">\n        <div id="nut-gramos-wrap"><label class="form-label" for="nut-gramos">Gramos</label><input id="nut-gramos" type="number" inputmode="decimal" min="1" max="5000" value="100" oninput="nutriPreview()"></div>', 'template'),
    ('nutricion.js', '        const f = it.gr / 100;\n        return `<div class="nut-item"><div><strong>${esc(it.n)}</strong><br><small>${esc(it.gr)} g ·', '        const f = it.gr / 100;\n        const cantTxt = it.cant ? `${esc(it.cant)} × ${esc(it.u)} · ` : \'\';\n        return `<div class="nut-item"><div><strong>${esc(it.n)}</strong><br><small>${cantTxt}${esc(it.gr)} g ·', 'diario'),
    ('nutricion.js', 'window.nutriPreview = function () {', 'function pintarUnidades() {\n  const cont = document.getElementById(\'nut-unidades\');\n  const wrap = document.getElementById(\'nut-gramos-wrap\');\n  const rapidos = document.querySelector(\'.nut-gr-rapidos\');\n  const a = todosAlimentos().find(x => x.id === nutSel);\n  const unidades = a && Array.isArray(a.unidades) ? a.unidades : null;\n  nutModoUnidad = !!(unidades && unidades.length);\n  if (!cont) { window.nutriPreview(); return; }\n  if (!nutModoUnidad) {\n    cont.classList.add(\'oculto\'); cont.innerHTML = \'\';\n    wrap?.classList.remove(\'oculto\'); rapidos?.classList.remove(\'oculto\');\n    window.nutriPreview(); return;\n  }\n  wrap?.classList.add(\'oculto\'); rapidos?.classList.add(\'oculto\');\n  cont.classList.remove(\'oculto\');\n  if (nutUnidadIdx >= unidades.length) nutUnidadIdx = 0;\n  const opts = unidades.map((u, i) => `<option value="${i}" ${i === nutUnidadIdx ? \'selected\' : \'\'}>${esc(u.n)} (${u.g} g)</option>`).join(\'\');\n  cont.innerHTML = `\n    <label class="form-label">Cantidad y tamaño</label>\n    <div class="nut-unidad-fila">\n      <div class="nut-stepper">\n        <button type="button" onclick="nutriCantidad(-1)" aria-label="Quitar uno">−</button>\n        <input id="nut-cantidad" type="number" inputmode="numeric" min="1" max="50" value="${nutCantidad}" oninput="nutriCantidadInput(this.value)" aria-label="Cantidad">\n        <button type="button" onclick="nutriCantidad(1)" aria-label="Añadir uno">+</button>\n      </div>\n      <select id="nut-unidad" onchange="nutriUnidad(this.value)" aria-label="Tamaño">${opts}</select>\n    </div>`;\n  sincronizarGramosUnidad();\n}\n\nfunction sincronizarGramosUnidad() {\n  const a = todosAlimentos().find(x => x.id === nutSel);\n  if (!a || !a.unidades || !a.unidades.length) { window.nutriPreview(); return; }\n  const u = a.unidades[nutUnidadIdx] || a.unidades[0];\n  const gr = Math.round(nutCantidad * u.g * 10) / 10;\n  const el = document.getElementById(\'nut-gramos\'); if (el) el.value = gr;\n  window.nutriPreview();\n}\n\nwindow.nutriCantidad = function (d) {\n  nutCantidad = Math.min(50, Math.max(1, (parseInt(nutCantidad, 10) || 1) + d));\n  const el = document.getElementById(\'nut-cantidad\'); if (el) el.value = nutCantidad;\n  sincronizarGramosUnidad();\n};\nwindow.nutriCantidadInput = function (v) {\n  const n = parseInt(v, 10);\n  nutCantidad = Number.isFinite(n) ? Math.min(50, Math.max(1, n)) : 1;\n  sincronizarGramosUnidad();\n};\nwindow.nutriUnidad = function (i) { nutUnidadIdx = parseInt(i, 10) || 0; sincronizarGramosUnidad(); };\n\nwindow.nutriPreview = function () {', 'funciones'),
]
BLOQUE_ALIMENTOS = """  // ── Añadidos en v109 (API oficial USDA FoodData Central, SR Legacy; FDC por línea) ──
  { id: 'leche_polvo', nombre: 'Leche en polvo entera', cat: 'Lácteos', k: 496, p: 26.3, g: 26.7, c: 38.4 }, // FDC 170876
  { id: 'leche_condensada', nombre: 'Leche condensada azucarada', cat: 'Lácteos', k: 321, p: 7.91, g: 8.7, c: 54.4 }, // FDC 171275
  { id: 'leche_evaporada', nombre: 'Leche evaporada', cat: 'Lácteos', k: 134, p: 6.81, g: 7.56, c: 10 }, // FDC 172194
  { id: 'queso_cheddar', nombre: 'Queso cheddar', cat: 'Lácteos', k: 403, p: 22.87, g: 33.31, c: 3.37 }, // FDC 173414
  { id: 'queso_gouda', nombre: 'Queso gouda', cat: 'Lácteos', k: 356, p: 24.9, g: 27.4, c: 2.22 }, // FDC 171241
  { id: 'queso_crema', nombre: 'Queso crema', cat: 'Lácteos', k: 350, p: 6.15, g: 34.4, c: 5.52 }, // FDC 173418
  { id: 'salchicha_cerdo', nombre: 'Salchicha de cerdo (frankfurter)', cat: 'Proteínas', k: 269, p: 12.8, g: 23.7, c: 0.28 }, // FDC 172964
  { id: 'chorizo_crudo', nombre: 'Chorizo de cerdo crudo (para cocinar)', cat: 'Proteínas', k: 296, p: 13.6, g: 25.1, c: 3.78 }, // FDC 173859
  { id: 'mortadela', nombre: 'Mortadela', cat: 'Proteínas', k: 311, p: 16.4, g: 25.4, c: 3.05 }, // FDC 174573
  { id: 'pollo_pechuga_cruda', nombre: 'Pechuga de pollo cruda (sin piel ni hueso)', cat: 'Proteínas', k: 120, p: 22.5, g: 2.62, c: 0 }, // FDC 171077
  { id: 'pollo_asado_piel', nombre: 'Pollo asado (carne con piel)', cat: 'Proteínas', k: 239, p: 27.3, g: 13.6, c: 0 }, // FDC 171450
  { id: 'clara_huevo', nombre: 'Clara de huevo cruda', cat: 'Proteínas', k: 52, p: 10.9, g: 0.17, c: 0.73 }, // FDC 172183
  { id: 'higado_res', nombre: 'Hígado de res frito en sartén', cat: 'Proteínas', k: 175, p: 26.5, g: 4.68, c: 5.16 }, // FDC 168627
  { id: 'cerdo_pierna_asada', nombre: 'Pierna de cerdo asada (pernil, magro y grasa)', cat: 'Proteínas', k: 273, p: 26.8, g: 17.6, c: 0 }, // FDC 168223
  { id: 'cerdo_paleta_asada', nombre: 'Paleta de cerdo asada (magro y grasa)', cat: 'Proteínas', k: 292, p: 23.3, g: 21.4, c: 0 }, // FDC 167844
  { id: 'sierra_cruda', nombre: 'Sierra cruda (caballa rey)', cat: 'Proteínas', k: 105, p: 20.3, g: 2, c: 0 }, // FDC 175122
  { id: 'jurel_lata', nombre: 'Jurel enlatado (escurrido)', cat: 'Proteínas', k: 156, p: 23.2, g: 6.3, c: 0 }, // FDC 175121
  { id: 'maiz_dulce_cocido', nombre: 'Maíz dulce cocido (sin sal)', cat: 'Frutas y vegetales', k: 96, p: 3.41, g: 1.5, c: 21 }, // FDC 169999
  { id: 'harina_maiz', nombre: 'Harina de maíz integral amarilla', cat: 'Cereales y viandas', k: 362, p: 8.12, g: 3.59, c: 76.9 }, // FDC 169697
  { id: 'azucar_morena', nombre: 'Azúcar morena (prieta)', cat: 'Grasas, dulces y bebidas', k: 380, p: 0.12, g: 0, c: 98.1 }, // FDC 168833
  { id: 'miel_cana', nombre: 'Miel de caña (melaza)', cat: 'Grasas, dulces y bebidas', k: 290, p: 0, g: 0.1, c: 74.7 }, // FDC 168820
  { id: 'pan_integral', nombre: 'Pan integral de trigo', cat: 'Cereales y viandas', k: 252, p: 12.4, g: 3.5, c: 42.7 }, // FDC 172688
  { id: 'galletas_sal', nombre: 'Galletas de sal (saltinas)', cat: 'Cereales y viandas', k: 418, p: 9.46, g: 8.64, c: 74 }, // FDC 172746
  { id: 'helado_vainilla', nombre: 'Helado de vainilla', cat: 'Grasas, dulces y bebidas', k: 207, p: 3.5, g: 11, c: 23.6 }, // FDC 167575
  { id: 'mamey', nombre: 'Mamey colorado crudo', cat: 'Frutas y vegetales', k: 124, p: 1.45, g: 0.46, c: 32.1 }, // FDC 167760
  { id: 'tamarindo', nombre: 'Tamarindo crudo', cat: 'Frutas y vegetales', k: 239, p: 2.8, g: 0.6, c: 62.5 }, // FDC 167763
  { id: 'anon', nombre: 'Anón crudo', cat: 'Frutas y vegetales', k: 94, p: 2.06, g: 0.29, c: 23.6 }, // FDC 168175
  { id: 'uvas', nombre: 'Uvas crudas', cat: 'Frutas y vegetales', k: 69, p: 0.72, g: 0.16, c: 18.1 }, // FDC 174683
  { id: 'pera', nombre: 'Pera cruda', cat: 'Frutas y vegetales', k: 57, p: 0.36, g: 0.14, c: 15.2 }, // FDC 169118
  { id: 'manzana', nombre: 'Manzana cruda con piel', cat: 'Frutas y vegetales', k: 52, p: 0.26, g: 0.17, c: 13.81 }, // FDC 171688
  { id: 'pasas', nombre: 'Pasas (uvas pasas)', cat: 'Frutas y vegetales', k: 299, p: 3.3, g: 0.25, c: 79.3 }, // FDC 168165
  { id: 'lenteja_cruda', nombre: 'Lentejas crudas (secas)', cat: 'Legumbres', k: 352, p: 24.6, g: 1.06, c: 63.4 }, // FDC 172420
  { id: 'gandules_cocidos', nombre: 'Gandules cocidos (sin sal)', cat: 'Legumbres', k: 121, p: 6.76, g: 0.38, c: 23.2 }, // FDC 172437
  { id: 'papas_fritas', nombre: 'Papas fritas (en aceite vegetal)', cat: 'Cereales y viandas', k: 312, p: 3.43, g: 14.7, c: 41.4 }, // FDC 170698
  { id: 'platano_maduro_asado', nombre: 'Plátano maduro asado', cat: 'Cereales y viandas', k: 155, p: 1.52, g: 0.16, c: 41.4 }, // FDC 169131
  { id: 'mariquitas', nombre: 'Mariquitas (chips de plátano, con sal)', cat: 'Grasas, dulces y bebidas', k: 531, p: 2.28, g: 29.6, c: 63.8 }, // FDC 173142
  { id: 'refresco_naranja', nombre: 'Refresco de naranja', cat: 'Grasas, dulces y bebidas', k: 48, p: 0, g: 0, c: 12.3 }, // FDC 174854
  { id: 'cacao_polvo', nombre: 'Cacao en polvo sin azúcar', cat: 'Grasas, dulces y bebidas', k: 228, p: 19.6, g: 13.7, c: 57.9 }, // FDC 169593 (fibra 37 g)
  { id: 'chicharos_verdes', nombre: 'Chícharos verdes cocidos (sin sal)', cat: 'Frutas y vegetales', k: 84, p: 5.36, g: 0.22, c: 15.6 }, // FDC 170420
"""
UNIDADES_EXPORT = """// Pesos por unidad/tamaño (USDA foodPortions), por id de alimento.
export const UNIDADES = {
  banana: [ { n: 'Muy pequeño (<15 cm)', g: 81 }, { n: 'Pequeño (15–17 cm)', g: 101 }, { n: 'Mediano (18–20 cm)', g: 118 }, { n: 'Grande (20–22 cm)', g: 136 }, { n: 'Muy grande (≥23 cm)', g: 152 }, { n: '1 taza en rodajas', g: 150 } ], // FDC 173944
  huevo_crudo: [ { n: 'Pequeño', g: 38 }, { n: 'Mediano', g: 44 }, { n: 'Grande', g: 50 }, { n: 'Extra grande', g: 56 }, { n: 'Jumbo', g: 63 } ], // FDC 171287
  naranja: [ { n: 'Pequeña', g: 96 }, { n: 'Mediana', g: 131 }, { n: 'Grande', g: 184 } ], // FDC 169097
  mandarina: [ { n: 'Pequeña', g: 76 }, { n: 'Mediana', g: 88 }, { n: 'Grande', g: 120 } ], // FDC 169105
  mango: [ { n: '1 mango entero (pulpa)', g: 336 }, { n: '1 taza en trozos', g: 165 } ], // FDC 169910
  papa_cruda: [ { n: 'Pequeña', g: 170 }, { n: 'Mediana', g: 213 }, { n: 'Grande', g: 369 } ], // FDC 170026
  platano_macho: [ { n: '1 plátano entero', g: 270 }, { n: '1 taza en rodajas', g: 148 } ], // FDC 169130
  manzana: [ { n: 'Muy pequeña', g: 101 }, { n: 'Pequeña', g: 149 }, { n: 'Mediana', g: 182 }, { n: 'Grande', g: 223 } ], // FDC 171688
};
"""
CSS_NUEVO = """.nut-unidades{margin:8px 0}
.nut-unidad-fila{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.nut-stepper{display:flex;align-items:center;border:1px solid var(--border,#3a3a3a);border-radius:8px;overflow:hidden}
.nut-stepper button{width:42px;height:42px;font-size:20px;background:var(--bg-secondary,#2a2a2a);color:var(--text,#fff);border:none;cursor:pointer}
.nut-stepper input{width:56px;height:42px;text-align:center;border:none;background:transparent;color:var(--text,#fff);font-size:16px;-moz-appearance:textfield}
.nut-stepper input::-webkit-outer-spin-button,.nut-stepper input::-webkit-inner-spin-button{-webkit-appearance:none;margin:0}
.nut-unidad-fila select{flex:1;min-width:160px;height:42px}
"""
def main():
    for n in ("alimentos.js","nutricion.js","style.css","sw.js","index.html"):
        if not os.path.exists(ruta(n)):
            print("FALTA:", n, "- ejecuta esto en la raíz del repo."); sys.exit(1)
    ali = leer("alimentos.js")
    if "UNIDADES" in ali or "leche_polvo" in ali:
        print("alimentos.js ya parece parcheado. Aborto para no duplicar."); sys.exit(1)
    nut = leer("nutricion.js")
    for arch, old, new, label in EDITS:
        c = nut.count(old)
        if c != 1:
            print("ERROR [%s]: el ancla aparece %d veces (debe ser 1). No se modificó nada." % (label, c))
            print("Tu nutricion.js difiere del esperado. Ancla:", repr(old[:120])); sys.exit(1)
        nut = nut.replace(old, new, 1)
    a1 = "// FDC 174817\n];"
    if ali.count(a1) != 1: print("ERROR: no hallo el cierre de ALIMENTOS (ron + '];'). Aborto."); sys.exit(1)
    ali = ali.replace(a1, "// FDC 174817\n" + BLOQUE_ALIMENTOS + "\n];", 1)
    a2 = "export const FUENTE_ALIMENTOS"
    if ali.count(a2) != 1: print("ERROR: no hallo FUENTE_ALIMENTOS. Aborto."); sys.exit(1)
    ali = ali.replace(a2, UNIDADES_EXPORT + "\n" + a2, 1)
    css = leer("style.css")
    if ".nut-unidades" not in css:
        css = css.rstrip() + "\n\n/* ── Unidades por tamaño (v109) ── */\n" + CSS_NUEVO
    cambios = {"nutricion.js":nut, "alimentos.js":ali, "style.css":css}
    for patron in ("*.js","*.css","*.html"):
        for p in glob.glob(ruta(patron)):
            n = os.path.basename(p)
            s = cambios.get(n)
            if s is None: s = leer(n)
            o = s
            s = s.replace("gt-build:"+VIEJO, "gt-build:"+NUEVO)
            if n == "sw.js": s = s.replace(VIEJO, NUEVO)
            if s != o: cambios[n] = s
    for n, s in cambios.items():
        shutil.copyfile(ruta(n), ruta(n)+".bak"); escribir(n, s)
    print("OK. Archivos modificados:")
    for n in sorted(cambios): print("  -", n, "(.bak creado)")
    print("Alimentos: 152 -> 191. Unidades por tamaño en 8 alimentos.")
    rest = [os.path.basename(p) for patron in ("*.js","*.css","*.html") for p in glob.glob(ruta(patron)) if "gt-build:"+VIEJO in leer(os.path.basename(p))]
    print("AVISO: marcas viejas en:", rest) if rest else print("Marcas gt-build actualizadas a", NUEVO, "en todos los archivos.")
    print("Siguiente: git add -A && git commit -m 'v109: alimentos + unidades' && git push")
if __name__ == "__main__":
    main()
