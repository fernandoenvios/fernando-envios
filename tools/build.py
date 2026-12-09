#!/usr/bin/env python3
"""Genera la app (index.html + data.json) a partir del Cotizador de claude.ai.

Uso: python3 tools/build.py RUTA/AL/cotizador/index.html
Si data.json ya existe, se conserva (tiene los datos que Fernando guarda desde el panel).
"""
import json, os, re, sys

src = open(sys.argv[1], encoding='utf8').read()
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def rep(h, old, new):
    assert h.count(old) == 1, old[:60]
    return h.replace(old, new)

m = re.search(r'<script type="application/json" id="st">(.*?)</script>', src, re.S)
state = json.loads(m.group(1))
h = src[:m.start()] + '<script type="application/json" id="st">{}</script>' + src[m.end():]

# Cabecera: quitar metas de claude, agregar manifest / iconos / color
h = re.sub(r'<meta name="claude:[^>]*>\n?', '', h)
h = rep(h, '<title>Cotizador Fernando Envíos</title>',
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<title>Fernando Envíos · Envía dinero a Bolivia</title>'
        '<meta name="description" content="Calcula tu envío de Chile a Bolivia, paga y avisa por WhatsApp.">'
        '<meta name="theme-color" content="#0f5fc9">'
        '<link rel="manifest" href="manifest.webmanifest">'
        '<link rel="icon" href="icons/icon-32.png" sizes="32x32">'
        '<link rel="apple-touch-icon" href="icons/icon-180.png">'
        '<meta name="apple-mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-title" content="Fernando Envíos">'
        '<meta property="og:title" content="Fernando Envíos · Envía dinero a Bolivia">'
        '<meta property="og:description" content="Calcula tu envío, paga con QR o transferencia y avisa por WhatsApp.">'
        '<meta property="og:image" content="icons/icon-512.png">'
        '<style>html,body{margin:0;padding:0;background:#fff}[hidden]{display:none!important}</style>')
h = h.replace('</head>', '')  # por si acaso

# El código principal se ejecuta cuando llega data.json
h = rep(h, '<script>\n{\nconst CODE=', '<script type="text/plain" id="main">\n{\nconst CODE=')
h += '''
<script>
(async()=>{
  let d=null;
  try{const r=await fetch('data.json?t='+Date.now(),{cache:'no-store'});if(r.ok)d=await r.json()}catch(e){}
  const okd=x=>x&&typeof x==='object'&&x.tasa>0;if(!okd(d))d=null;
  if(!d){try{d=JSON.parse(localStorage.getItem('fe-data')||'null')}catch(e){}if(!okd(d))d=null}
  if(!d){document.getElementById('app').innerHTML='<p style="font:16px sans-serif;padding:24px">Sin conexión. Revisa tu internet y vuelve a abrir.</p>';return}
  try{localStorage.setItem('fe-data',JSON.stringify(d))}catch(e){}
  document.getElementById('st').textContent=JSON.stringify(d);
  const s=document.createElement('script');s.textContent=document.getElementById('main').textContent;document.body.appendChild(s);
})();
if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
</script>
</body></html>
'''

# Guardar QR: sin el permiso de claude, descarga normal
h = rep(h, "const dl=await window.claude?.use?.('downloads');if(!dl)return;",
        "const dl={save:async({filename,data})=>{const u=URL.createObjectURL(data),a=document.createElement('a');a.href=u;a.download=filename;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000)}};")

# Panel del dueño: se abre con ?admin y guarda data.json en GitHub
h = rep(h, '''  const user=await window.claude?.use?.('user');
  const can=(await user?.canEdit?.())??false;
  if(!can)return;
  const art=await window.claude?.use?.('artifact');
  if(!art)return;''',
'''  if(!/[?&]admin\\b/.test(location.search))return;
  const REPO='fernandoenvios/fernando-envios';
  const art={publish:async st=>{
    let tok='';try{tok=localStorage.getItem('fe-token')||''}catch(e){}
    const nt=$('oK').value.trim();if(nt){tok=nt;try{localStorage.setItem('fe-token',tok)}catch(e){}}
    if(!tok){toast('Pega tu clave de GitHub (ver instrucciones)');throw {code:'notoken'}}
    const api='https://api.github.com/repos/'+REPO+'/contents/data.json',hd={Authorization:'Bearer '+tok,Accept:'application/vnd.github+json'};
    const g=await fetch(api+'?t='+Date.now(),{headers:hd,cache:'no-store'});
    if(g.status===401||g.status===403){toast('La clave de GitHub no sirve. Revísala');throw {code:'auth'}}
    const sha=g.ok?(await g.json()).sha:undefined;
    const body=JSON.stringify(st,null,1);const b64=btoa(unescape(encodeURIComponent(body)));
    const p=await fetch(api,{method:'PUT',headers:hd,body:JSON.stringify({message:'Actualizar datos desde el panel',content:b64,sha})});
    if(!p.ok){toast('No se pudo guardar ('+p.status+')');throw {code:'put'}}
    try{localStorage.setItem('fe-data',body)}catch(e){}
    toast('¡Guardado! Tus clientes lo ven en 1 o 2 minutos');$('oS').disabled=false;
  }};''')
h = rep(h, 'try{await art.publish(docFor(st))}', 'try{await art.publish(st)}')
h = rep(h, '<div style="margin-top:12px"><button class="btn" type="submit" id="oS">Guardar y publicar</button></div>',
        '<label for="oK">Clave de GitHub (solo la primera vez en este celular)</label><input id="oK" type="password" autocomplete="off" placeholder="github_pat_…">'
        '<div style="margin-top:12px"><button class="btn" type="submit" id="oS">Guardar y publicar</button></div>')
h = rep(h, 'Tus clientes no ven este cuadro. Al guardar, la página se actualiza para todos.',
        'Tus clientes no ven este cuadro. Al guardar, la app se actualiza para todos en 1 o 2 minutos.')

open(os.path.join(root, 'index.html'), 'w', encoding='utf8').write(h)
dp = os.path.join(root, 'data.json')
if not os.path.exists(dp):
    open(dp, 'w', encoding='utf8').write(json.dumps(state, ensure_ascii=False, indent=1))
print('ok', len(h))
