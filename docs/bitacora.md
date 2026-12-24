# Bitácora

Lo que se ha hecho en el repo y en la web publicada, **por qué** y lo que quedó pendiente; lo más nuevo arriba. El
*qué* exacto está en los commits.

## 2026-12-24 — Publicado (autohacking, con su sí)

- 6654b8e por la API de Vercel (`npx` está bloqueado por el hook de terceros; token con `secreto tomar`, borrado al
  acabar): READY con alias eclipse.alvarosolis.dev.
- En Chromium contra producción: solo salen open-meteo y Nominatim; un dominio cualquiera, bloqueado por la CSP.
- ⚠️ `scripts/deploy.sh` usa `npx vercel`: hasta cambiarlo, publicar con `scripts/desplegar.py` (por la API, cómo se usa en su cabecera).

## 2026-12-24 · Autohacking F2: CSP y HSTS con preload

- custos F2 (hallazgo 3) vio la web sin CSP y con HSTS sin `preload`. `site/vercel.json` pone ahora HSTS con
  `preload` (norma), CSP y `Permissions-Policy`, además de `nosniff` y `Referrer-Policy`, que ya estaban.
- La CSP solo deja al navegador hablar con nuestro origen, con **open-meteo** (las nubes) y con **Nominatim** (buscar
  un sitio). Los demás enlaces de fuera son enlaces y la CSP no los toca. Necesita `'unsafe-inline'` porque la página
  lleva sus scripts y estilos en línea.
- Pruebas: `tests/test_cabeceras.py`, en rojo antes del cambio; los 126 tests pasan con `.venv`. Probado en Chromium
  sirviendo `site/` con las cabeceras de `vercel.json`, a 360 y 1280 px. Las peticiones de fuera se contestaron en
  local, sin salir a internet. Ninguna violación de CSP. open-meteo y Nominatim pasan; un dominio cualquiera, no.
- **Sin publicar:** Vercel, cuando Álvaro dé el sí. Después hay que mirar en producción que la página carga y que se
  puede buscar un sitio.
