# Fernando Envíos — app de clientes

App de envíos de dinero Chile → Bolivia, publicada con GitHub Pages en
https://fernandoenvios.github.io/fernando-envios/ (instalable como app, con ícono).

## Regla principal
Todo cambio que el dueño (Fernando) pida para la app se hace AQUÍ, en este repositorio,
y se sube a `main`. GitHub Pages lo publica en 1 o 2 minutos y la app instalada se
actualiza sola (es la misma página). No hay otra copia que mantener: el antiguo
Cotizador de claude.ai es solo un aviso que apunta a esta app.

## Archivos
- `index.html` — toda la app (HTML, CSS y JS en un solo archivo). Se edita directamente.
- `data.json` — datos que Fernando cambia desde su panel (`?admin`): tasa, comisión,
  WhatsApp, banco, QR (imagen base64), qrApp, qrMon, y `usd` (dólar oficial, lo
  actualiza una tarea programada cada 6 horas; solo lo ve el dueño en el panel).
- `manifest.webmanifest`, `sw.js`, `icons/` — lo que permite instalarla como app.

## Cuidados
- Antes de editar: `git pull` (Fernando y la tarea programada también suben cambios a `data.json`).
- No pisar `data.json` salvo que se pida; nunca truncar el campo `qr`.
- Los clientes NO deben ver el dólar oficial ni ninguna cotización distinta de la tasa del dueño.
- Todos los montos (pesos y bolivianos/QR) se calculan con `tasa` de `data.json`.
- El panel guarda `data.json` vía la API de GitHub con una clave personal del dueño
  guardada en su navegador; nunca poner claves en el repositorio.
- Probar en un celular simulado (Playwright) antes de subir. Textos para clientes en
  español sencillo.
