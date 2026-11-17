# -*- coding: utf-8 -*-
"""Las páginas de publicación: robots.txt, llms.txt, sitemap y los dos legales.

Van aquí y no sueltas en `site/` porque `site.build(out_dir='site')` reescribe esa
carpeta entera en cada despliegue: un fichero puesto a mano ahí desaparece en la
siguiente pasada. Lo que se publica tiene que salir del generador.

El texto legal es el de la plantilla canónica de la casa
(`~/projects/.../politica-publicacion.md`), con los dos huecos —qué se recoge y qué
se mide— rellenados con lo que hace ESTA web, leído de `overview.py` y
`finder_ui.py`, no supuesto:

  * no hay formularios, ni alta, ni cuenta, ni cookies propias, ni `localStorage`;
  * el buscador manda lo que escribes a Nominatim (OpenStreetMap) para convertirlo
    en coordenadas, y los días previos pide la nubosidad a Open-Meteo;
  * hay una cuenta de visitas de Vercel servida desde el propio dominio, sin cookies.

🔴 Nombre y correo, nada más. Nunca el DNI ni el NIF: sin actividad económica, el
RGPD art. 13 solo pide «la identidad y los datos de contacto del responsable».
"""
import os

from .overview import SITE_URL
from .style import CSS

CORREO = 'hola@alvarosolis.dev'
AUTOR = 'Álvaro Solís Pascual'

# Reparto de robots de una web de venta. Los que RESPONDEN y citan con enlace
# entran, porque es así como nos encuentra la gente; los que solo RASPAN para
# entrenar se quedan fuera. Cada agente en su bloque con su línea siguiente:
# declarar el nombre sin el Disallow debajo no bloquea nada.
ROBOTS = f"""# Los que RESPONDEN y citan con enlace: dentro, para poder salir citados.
User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Perplexity-User
Allow: /

User-agent: MistralAI-User
Allow: /

# Google junta en este interruptor el entrenamiento de Gemini Y el «grounding» de
# sus respuestas. Sin el, Gemini no usa la web. No afecta al buscador ni al
# posicionamiento, asi que entra.
User-agent: Google-Extended
Allow: /

# Los que solo RASPAN para entrenar: fuera.
User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Disallow: /

User-agent: anthropic-ai
Disallow: /

User-agent: CCBot
Disallow: /

User-agent: Applebot-Extended
Disallow: /

User-agent: Bytespider
Disallow: /

User-agent: meta-externalagent
Disallow: /

User-agent: cohere-ai
Disallow: /

User-agent: Diffbot
Disallow: /

# Todo lo demas (Google, Bing y el resto de buscadores) puede pasar.
User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""

LLMS = f"""# Eclipse Viewfinder

> Desde dónde ver el eclipse total de Sol del 12 de agosto de 2026 en España
> teniendo en cuenta el terreno real. Durante la totalidad el Sol estará entre 2,5°
> y 10,9° sobre el horizonte, en el azimut 280°–287°: a esa altura una loma a 3 km o
> una sierra a 80 km lo tapan, así que el sitio no lo decide el pueblo sino el
> horizonte. Se cruza la geometría del eclipse (efemérides JPL DE421 vía Skyfield)
> con el modelo de elevación SRTM de 1 arcosegundo (~30 m) trazando rayos sobre el
> terreno, para 184.886 puntos de la franja de totalidad.

Lo publica {AUTOR} a título personal, sin cobros ni publicidad.
Contacto: {CORREO}

## Páginas

- [Portada]({SITE_URL}/): los miradores calculados, el buscador por localidad y
  radio, dónde cae la franja, las zonas recomendadas, la climatología de agosto y
  las dos trampas que no aguantan el análisis del terreno.
- [Aviso legal]({SITE_URL}/aviso-legal): responsable, condiciones de uso y
  propiedad intelectual.
- [Privacidad]({SITE_URL}/privacidad): qué se recoge (casi nada) y qué se mide.

## Datos

- [points.json]({SITE_URL}/points.json): los miradores ya calculados, con su margen
  sobre el terreno, la zona apta alrededor y la altura del Sol en el máximo.

## Cómo citarlo

Citar con enlace a la fuente está permitido y se agradece. Reproducir el contenido
de forma masiva o automatizada, y usarlo para entrenar sistemas de inteligencia
artificial, no: ver [/robots.txt]({SITE_URL}/robots.txt) y el aviso legal.

## Lo que esto NO es

No es una garantía de que vayas a ver el eclipse. El modelo del terreno no sabe de
árboles, naves ni postes, y la nubosidad es un pronóstico. Un punto calculado puede
caer en finca privada o en camino cerrado: el acceso se comprueba antes de ir.

## Código

- [Motor y metodología](https://github.com/ouendinga/eclipse-viewfinder)
"""

SITEMAP = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{SITE_URL}/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>
  <url><loc>{SITE_URL}/aviso-legal</loc><changefreq>yearly</changefreq><priority>0.2</priority></url>
  <url><loc>{SITE_URL}/privacidad</loc><changefreq>yearly</changefreq><priority>0.2</priority></url>
</urlset>
"""

# El pie es el mismo en las tres páginas: copyright visible y los dos enlaces.
PIE = (f'<p>© 2026 {AUTOR} · <a href="/aviso-legal">Aviso legal</a> · '
       '<a href="/privacidad">Privacidad</a></p>')

_EXTRA_CSS = """
.legal{max-width:70ch}
.legal h2{margin:30px 0 8px}
.legal h2:first-of-type{margin-top:14px}
.legal p,.legal ul{margin:0 0 14px}
.volver{display:inline-block;margin:0 0 4px;font:600 11px/1.4 var(--mono);
  letter-spacing:.16em;text-transform:uppercase;color:var(--dim);
  text-decoration:none}
.volver:hover{color:var(--sun)}
"""


def _pagina(titulo, slug, descripcion, cuerpo):
    """Una página legal con el mismo diseño que el resto del sitio.

    `noindex` NO: esto es una web de venta y un aviso legal que no se puede leer no
    sirve de nada. Tampoco tarjeta social: no son páginas para compartir.
    """
    return f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo} — Eclipse Viewfinder</title>
<meta name="description" content="{descripcion}">
<link rel="canonical" href="{SITE_URL}/{slug}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Ccircle cx=%2216%22 cy=%2216%22 r=%2213%22 fill=%22%23e08a2e%22/%3E%3Ccircle cx=%2221%22 cy=%2213%22 r=%2213%22 fill=%22%230e131a%22/%3E%3C/svg%3E">
<style>{CSS}{_EXTRA_CSS}</style></head><body>
<div class="wrap">
<header class="top">
  <a class="volver" href="/">← Eclipse Viewfinder</a>
  <h1>{titulo}</h1>
</header>
<section class="legal">
{cuerpo}
</section>
<footer>{PIE}</footer>
</div>
</body></html>
'''


AVISO_LEGAL = _pagina(
    'Aviso legal', 'aviso-legal',
    f'Aviso legal de eclipse.alvarosolis.dev: responsable, condiciones de uso y propiedad intelectual. Lo publica {AUTOR} a título personal.',
    f'''  <h2>Responsable</h2>
  <p>Este sitio lo publica <b>{AUTOR}</b> a título personal.</p>
  <p>Contacto: <a href="mailto:{CORREO}">{CORREO}</a></p>
  <p>Este sitio no realiza actividad económica: no hay cobros, suscripciones,
  publicidad ni enlaces de afiliación. Si eso cambia, este aviso se actualiza antes.</p>

  <h2>Condiciones de uso</h2>
  <p>El contenido se ofrece tal cual, para informar. Se procura que esté correcto y al
  día, pero no se garantiza que lo esté en todo momento, y usarlo es decisión de
  quien lo usa.</p>
  <p>No se permite reproducir el contenido de forma masiva ni automatizada, ni usarlo
  para entrenar sistemas de inteligencia artificial. Los lectores automáticos que
  tienen permiso están declarados en <a href="/robots.txt">/robots.txt</a>, y ese
  fichero es parte de estas condiciones.</p>
  <p>Citar con enlace a la fuente sí está permitido, y se agradece.</p>

  <h2>Propiedad intelectual</h2>
  <p>© {AUTOR}. Todos los derechos reservados sobre el contenido, el
  diseño y el código de este sitio, salvo donde se indique otra licencia.</p>
  <p>Las marcas, nombres y logotipos de terceros que aparezcan pertenecen a sus
  titulares y se usan solo para identificarlos.</p>

  <h2>Enlaces a otros sitios</h2>
  <p>Si hay enlaces a sitios de terceros, es para dar contexto. No se controla su
  contenido y no se responde de él.</p>

  <h2>Legislación aplicable</h2>
  <p>Se aplica la legislación española.</p>''')


PRIVACIDAD = _pagina(
    'Privacidad', 'privacidad',
    'Qué recoge eclipse.alvarosolis.dev: ni formularios, ni cuenta, ni cookies propias. Lo que sale del navegador al usar el buscador, dicho entero.',
    f'''  <h2>Quién responde de tus datos</h2>
  <p><b>{AUTOR}</b>, a título personal.<br>
  Contacto: <a href="mailto:{CORREO}">{CORREO}</a></p>

  <h2>Qué se recoge, y solo esto</h2>
  <p>Esta web es estática: no tiene formularios, ni registro, ni cuenta, ni cookies
  propias, ni guarda nada en tu navegador. <b>No se recoge ningún dato personal en un
  servidor nuestro</b>, porque no hay servidor nuestro que los reciba.</p>
  <p>Lo que sí pasa, y conviene que lo sepas, es que al usar el buscador tu navegador
  habla con dos servicios de terceros:</p>
  <ul>
    <li><b>Nominatim, de OpenStreetMap</b> (<code>nominatim.openstreetmap.org</code>):
    cuando escribes el nombre de una localidad, ese texto se le manda para convertirlo
    en coordenadas. Le llega lo que has escrito y tu dirección IP, como en cualquier
    visita a una web. Su política está en
    <a href="https://wiki.osmfoundation.org/wiki/Privacy_Policy" rel="noreferrer">la
    OpenStreetMap Foundation</a>.</li>
    <li><b>Open-Meteo</b> (<code>api.open-meteo.com</code>): en los diez días previos
    al eclipse se le piden las nubes previstas para los miradores que te ha salido,
    mandándole sus coordenadas —las del mirador, no las tuyas— y tu dirección IP. Su
    política está en <a href="https://open-meteo.com/en/terms" rel="noreferrer">sus
    condiciones</a>.</li>
  </ul>
  <p>La localidad y el radio que eliges viajan en la dirección de la página
  (<code>?lat=…&amp;lon=…</code>) para que puedas compartir el resultado; eso se queda
  en tu navegador y no se envía a ningún sitio nuestro.</p>

  <h2>Para qué</h2>
  <p>Para responder a lo que nos escribas y para que el servicio funcione. Para nada más.</p>

  <h2>Base legal</h2>
  <p>Tu consentimiento, que das al escribirnos o al registrarte (RGPD art. 6.1.a), y la
  ejecución del servicio que has pedido (art. 6.1.b).</p>

  <h2>Cuánto tiempo</h2>
  <p>Lo que haga falta para lo anterior. Si pides que se borre, se borra.</p>

  <h2>Con quién se comparte</h2>
  <p>Con nadie, salvo los proveedores que hacen funcionar el servicio (alojamiento y
  envío de correo), que solo tratan los datos por encargo y no para lo suyo.
  No se venden datos ni se ceden a terceros para publicidad.</p>
  <p>El alojamiento es <b>Vercel</b>, que como cualquier servidor ve la dirección IP y
  el navegador de quien pide la página. Los dos servicios del apartado anterior
  (OpenStreetMap y Open-Meteo) no son encargados nuestros: les hablas tú directamente
  desde el navegador, y por eso están nombrados con su política.</p>

  <h2>Tus derechos</h2>
  <p>Puedes pedir acceso, rectificación, supresión, limitación, portabilidad y
  oposición escribiendo a <a href="mailto:{CORREO}">{CORREO}</a>.
  Si no te respondemos como debemos, puedes reclamar ante la
  <b>Agencia Española de Protección de Datos</b>
  (<a href="https://www.aepd.es" rel="noreferrer">https://www.aepd.es</a>).</p>

  <h2>Edad mínima</h2>
  <p><b>14 años.</b> Por debajo hace falta el consentimiento de madre, padre o tutor
  (LOPDGDD art. 7).</p>

  <h2>Cookies y medición</h2>
  <p><b>No se usa ninguna cookie</b>, ni propia ni de terceros.</p>
  <p>Sí hay una cuenta de visitas: <b>Vercel Web Analytics</b>, servida desde este
  mismo dominio (<code>/_vercel/insights/</code>). Cuenta páginas vistas y registra la
  dirección de la página, de dónde venías, el tipo de navegador y el país deducido de
  la IP; <b>no guarda la IP, no pone cookies y no sigue a nadie de una web a otra</b>.
  Su script lee —nunca escribe— una clave de <code>localStorage</code> que solo
  existiría si esta web identificara a sus visitantes con nombre o grupo, cosa que no
  hace: aquí siempre está vacía.</p>
  <p>Por eso no hay ventana de consentimiento: no se almacena nada en tu equipo ni se
  elabora un perfil. Si alguna vez se añadiera una medición que sí lo haga, se pedirá
  permiso antes de cargarla, como manda el art. 22.2 de la LSSI.</p>''')


def write(out_dir):
    """Deja en `out_dir` las cuatro cosas de publicación más las dos legales.

    Los `.html` sin extensión en la URL los resuelve `cleanUrls` de `site/vercel.json`:
    `aviso-legal.html` se sirve en `/aviso-legal`. Si algún día se cambia de
    alojamiento, eso hay que replicarlo o los enlaces del pie se rompen.
    """
    _w = lambda n, t: open(os.path.join(out_dir, n), 'w').write(t)
    _w('robots.txt', ROBOTS)
    _w('llms.txt', LLMS)
    _w('sitemap.xml', SITEMAP)
    _w('aviso-legal.html', AVISO_LEGAL)
    _w('privacidad.html', PRIVACIDAD)
