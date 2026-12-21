#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""parche_v115.py — Beeps 3-2-1 + volumen semanal por músculo + atajo PWA. Idempotente."""
import os, sys, glob, shutil, re, json
RAIZ=os.path.dirname(os.path.abspath(__file__))
def ruta(n): return os.path.join(RAIZ,n)
def leer(n):
    with open(ruta(n),encoding="utf-8") as f: return f.read()
def escribir(n,s):
    with open(ruta(n),"w",encoding="utf-8",newline="\n") as f: f.write(s)
V115='''
// ── v115: beeps cuenta atrás + volumen semanal por músculo ──
let _beepUltimo = {};
function beepCorta(){ try{ const AC=window.AudioContext||window.webkitAudioContext; if(!AC)return; const ctx=beepCorta.ctx||(beepCorta.ctx=new AC()); if(ctx.state==='suspended')ctx.resume(); const o=ctx.createOscillator(),g=ctx.createGain(); o.type='sine'; o.frequency.value=880; g.gain.value=0.12; o.connect(g); g.connect(ctx.destination); const t=ctx.currentTime; o.start(t); g.gain.exponentialRampToValueAtTime(0.001,t+0.15); o.stop(t+0.16);}catch(e){} }
function beepSiToca(key,remaining){ if(remaining>0&&remaining<=3&&!_beepUltimo[key+remaining]){_beepUltimo[key+remaining]=1;beepCorta();setTimeout(()=>{delete _beepUltimo[key+remaining];},900);} }
window.abrirVolumen=function(){ cerrarCuenta();cerrarSidebar();guardarEstadoApp();navPush();ocultarTodas();document.getElementById('pantalla-volumen').classList.remove('oculto');pintarVolumen(); };
function pintarVolumen(){ const cont=document.getElementById('volumen-contenido'); if(!cont)return; const h=leerHistorialCrudo(); const cutoff=Date.now()-7*86400000; const vol={}; h.forEach(s=>{ if(new Date(s.fecha).getTime()<cutoff)return; (s.ejercicios||[]).forEach(ej=>{ const m=ej.musculo||'otros'; const reps=(ej.reps||[]).filter(r=>r!==''&&r!=null).reduce((a,r)=>a+(+r||0),0); vol[m]=(vol[m]||0)+(+ej.peso||0)*reps; }); }); const labels={pectoral:'Pectoral',espalda:'Espalda',hombro:'Hombro',bicep:'Bícep',tricep:'Trícep',antebrazo:'Antebrazo',cuadricep:'Cuádricep',isquio:'Isquio',gluteo:'Glúteo',gemelo:'Gemelo',core:'Core',otros:'Otros'}; const rows=Object.entries(vol).sort((a,b)=>b[1]-a[1]); const max=rows.length?rows[0][1]:1; cont.innerHTML=`<div class="nut-card"><h3>📊 Volumen semanal (kg·reps · 7 días)</h3>${rows.length?rows.map(([m,v])=>`<div class="vol-row"><span>${labels[m]||m}</span><div class="vol-bar"><div style="width:${Math.round(v/max*100)}%"></div></div><strong>${Math.round(v)}</strong></div>`).join(''):'<p class="texto-vacio">Sin sesiones en los últimos 7 días.</p>'}</div>`; }
window.addEventListener('DOMContentLoaded',()=>{ const menu=document.getElementById('menu'); if(menu&&!document.getElementById('btn-v115')){ const b=document.createElement('button'); b.id='btn-v115'; b.className='menu-btn'; b.textContent='📊 Volumen'; b.onclick=()=>window.abrirVolumen(); menu.appendChild(b); } });
'''
BTN_OLD="  if (!btn) return;\n  const label = persona === 0"
BTN_NEW="  if (!btn) return;\n  if (activo && !done) beepSiToca(id+':', remaining);\n  const label = persona === 0"
GT_OLD="    tiempoRestante = Math.max(0, Math.round((tiempoFinal - Date.now()) / 1000));\n    mostrarTiempo();"
GT_NEW=GT_OLD+"\n    beepSiToca('g:', tiempoRestante);"
ACC_OLD="  if (accion === 'timer')     { toggleSidebarRight(); return true; }"
ACC_NEW=ACC_OLD+"\n  if (accion === 'volumen')   { window.abrirVolumen(); return true; }"
SEC='<section id="pantalla-volumen" class="oculto"><div class="pantalla-header"><button onclick="volverMenu()" class="btn-back">←</button><h2>📊 Volumen semanal</h2></div><div id="volumen-contenido"></div></section>\n</body>'
CSSV="\n.vol-row{display:flex;align-items:center;gap:8px;margin:6px 0;font-size:calc(13px*var(--fs));}\n.vol-row span{min-width:90px;color:var(--text-secondary,#9fb3c8);}\n.vol-bar{flex:1;height:10px;border-radius:6px;background:var(--bg-secondary,#16212a);overflow:hidden;}\n.vol-bar div{height:100%;background:var(--success,#39d98a);}\n"
def main():
    for n in ("app.js","index.html","auth.js","manifest.json","style.css","sw.js"):
        if not os.path.exists(ruta(n)): print("FALTA:",n); sys.exit(1)
    app=leer("app.js")
    if "beepSiToca" not in app:
        for o,nw in [(BTN_OLD,BTN_NEW),(GT_OLD,GT_NEW),(ACC_OLD,ACC_NEW)]:
            if app.count(o)!=1: print("ERROR ancla timer/accion !=1. Aborto."); sys.exit(1)
            app=app.replace(o,nw,1)
        m=re.search(r'// gt-build:v\d+\s*$',app)
        if not m: print("ERROR: no hallo gt-build. Aborto."); sys.exit(1)
        app=app[:m.start()]+V115+"\n"+app[m.start():]
    idx=leer("index.html")
    if "pantalla-volumen" not in idx:
        if idx.count("</body>")!=1: print("ERROR </body> !=1. Aborto."); sys.exit(1)
        idx=idx.replace("</body>",SEC,1)
    auth=leer("auth.js")
    if "pantalla-volumen" not in auth:
        auth=re.sub(r'(PANTALLAS_SECUNDARIAS = \[[^\]]*)\]', lambda mm: mm.group(1)+', "pantalla-volumen"]', auth, count=1)
    man=json.loads(leer("manifest.json"))
    if not any(s.get("url","").endswith("accion=volumen") for s in man.get("shortcuts",[])):
        man["shortcuts"].append({"name":"Volumen semanal","short_name":"Volumen","url":"./index.html?accion=volumen","icons":[{"src":"./icons/icon-192.png","sizes":"192x192","type":"image/png"}]})
    css=leer("style.css")
    if ".vol-row" not in css: css=css.rstrip()+CSSV
    buf={"app.js":app,"index.html":idx,"auth.js":auth,"manifest.json":json.dumps(man,ensure_ascii=False,indent=2),"style.css":css}
    for patron in ("*.js","*.css","*.html"):
        for p in glob.glob(ruta(patron)):
            n=os.path.basename(p); s=buf.get(n)
            if s is None: s=leer(n)
            o=s
            s=re.sub(r'gt-build:v\d+','gt-build:v115',s)
            if n=="sw.js":
                s=re.sub(r'(CACHE_VERSION\s*=\s*")v\d+(")',r'\g<1>v115\g<2>',s); s=re.sub(r'(gym-tracker-)v\d+',r'\g<1>v115',s)
            if s!=o: buf[n]=s
    for n,s in buf.items():
        shutil.copyfile(ruta(n),ruta(n)+".bak"); escribir(n,s)
    print("OK v115:",", ".join(sorted(buf)))
if __name__=="__main__": main()
