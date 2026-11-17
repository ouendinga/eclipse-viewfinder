# -*- coding: utf-8 -*-
"""La política de publicación, comprobada en lo que SALE del generador.

El comprobador de la casa (`~/projects/bin/revisar-publicacion`) mira la web ya
publicada, así que avisa tarde: cuando el despliegue ya se ha hecho. Esto mira lo
mismo un paso antes, en el texto que `eclipseview.legal` produce, para que un
reparto de robots roto o un legal sin responsable no lleguen a salir.

Cada caso de aquí es una condición real de la política:
 * esta web es de VENTA: entran los que responden y citan con enlace, salen los que
   solo raspan para entrenar, y lleva `llms.txt`;
 * declarar un agente sin la línea `Disallow:` debajo no bloquea nada (es el fallo
   que tenía Cartego), así que se comprueba el bloque, no el nombre;
 * 🔴 nunca el DNI ni el NIF de Álvaro: sin actividad económica basta nombre y
   correo.
"""
import os
import re
import unittest

from eclipseview import legal, overview

RESPONDEN = ['OAI-SearchBot', 'ChatGPT-User', 'Claude-SearchBot', 'Claude-User',
             'PerplexityBot', 'Perplexity-User', 'MistralAI-User', 'Google-Extended']
ENTRENAN = ['GPTBot', 'ClaudeBot', 'anthropic-ai', 'CCBot', 'Applebot-Extended',
            'Bytespider', 'meta-externalagent', 'cohere-ai', 'Diffbot']

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')


def _bloque(robots, agente):
    """Lo que sigue a `User-agent: <agente>` hasta la línea en blanco."""
    m = re.search(r'^User-agent: *%s *$' % re.escape(agente), robots, re.M | re.I)
    if not m:
        return None
    return robots[m.end():].split('\n\n')[0]


class RobotsTest(unittest.TestCase):
    def test_los_que_responden_entran(self):
        for a in RESPONDEN:
            with self.subTest(agente=a):
                b = _bloque(legal.ROBOTS, a)
                self.assertIsNotNone(b, '%s sin declarar' % a)
                self.assertRegex(b, r'(?m)^Allow: */ *$')

    def test_los_que_entrenan_salen(self):
        for a in ENTRENAN:
            with self.subTest(agente=a):
                b = _bloque(legal.ROBOTS, a)
                self.assertIsNotNone(b, '%s sin declarar' % a)
                # Declarado no basta: sin el Disallow debajo no bloquea nada.
                self.assertRegex(b, r'(?m)^Disallow: */ *$')

    def test_el_resto_puede_pasar(self):
        """Google, Bing y los demás buscadores: una web de venta quiere salir."""
        self.assertRegex(_bloque(legal.ROBOTS, '*'), r'(?m)^Allow: */ *$')

    def test_el_sitemap_que_anuncia_existe(self):
        self.assertIn('Sitemap: %s/sitemap.xml' % overview.SITE_URL, legal.ROBOTS)
        self.assertIn('<loc>%s/</loc>' % overview.SITE_URL, legal.SITEMAP)


class LlmsTest(unittest.TestCase):
    def test_tiene_la_forma_que_se_espera(self):
        """Título markdown y línea de resumen: un texto suelto no cuenta."""
        self.assertTrue(legal.LLMS.startswith('# '))
        self.assertRegex(legal.LLMS, r'(?m)^> ')

    def test_lleva_las_paginas_y_el_limite(self):
        for ruta in ('/aviso-legal', '/privacidad', '/points.json'):
            self.assertIn(overview.SITE_URL + ruta, legal.LLMS)
        # El texto va cortado en líneas: se casa sin que importe dónde parte.
        self.assertRegex(legal.LLMS, r'entrenar\s+sistemas\s+de\s+inteligencia\s+artificial')


class LegalTest(unittest.TestCase):
    PAGINAS = (legal.AVISO_LEGAL, legal.PRIVACIDAD)

    def test_responsable_y_contacto(self):
        for p in self.PAGINAS:
            self.assertIn('Álvaro Solís Pascual', p)
            self.assertIn(legal.CORREO, p)

    def test_nunca_el_dni_ni_el_nif(self):
        """Sin actividad económica, el RGPD art. 13 pide identidad y contacto. Nada más."""
        for p in self.PAGINAS:
            self.assertNotRegex(p, r'\b(NIF|DNI|CIF)\b')
            self.assertNotRegex(p, r'\b\d{8}[A-Z]\b')

    def test_el_aviso_legal_dice_lo_suyo(self):
        for frase in ('Condiciones de uso', 'Propiedad intelectual',
                      'Legislación aplicable', '/robots.txt'):
            self.assertIn(frase, legal.AVISO_LEGAL)

    def test_la_privacidad_dice_lo_suyo(self):
        for frase in ('Agencia Española de Protección de Datos', 'RGPD art. 6.1.a',
                      '14 años', 'Cookies y medición'):
            self.assertIn(frase, legal.PRIVACIDAD)

    def test_la_privacidad_nombra_lo_que_sale_del_navegador(self):
        """Los dos terceros a los que el buscador habla de verdad, y la medición.

        Si alguien añade otra llamada a un tercero y no la nombra aquí, este test no
        la caza: lo que caza es que se borre lo que ya está documentado.
        """
        for quien in ('nominatim.openstreetmap.org', 'api.open-meteo.com',
                      'Vercel Web Analytics'):
            self.assertIn(quien, legal.PRIVACIDAD)

    def test_el_pie_con_copyright_en_las_tres_paginas(self):
        for p in self.PAGINAS:
            self.assertIn('© 2026 Álvaro Solís Pascual', p)
            self.assertIn('href="/aviso-legal"', p)
            self.assertIn('href="/privacidad"', p)

    def test_las_legales_no_llevan_noindex(self):
        """Es una web de venta: un aviso legal que no se puede leer no sirve."""
        for p in self.PAGINAS:
            self.assertNotIn('noindex', p)


class PublicadoTest(unittest.TestCase):
    """Lo que hay en `site/` tiene que ser lo que el generador produce hoy.

    `site/` es la carpeta que se sube a Vercel. Si se toca `legal.py` y no se vuelve a
    escribir, se despliega lo viejo sin que nadie se entere.
    """
    def _leer(self, nombre):
        ruta = os.path.join(SITE, nombre)
        self.assertTrue(os.path.exists(ruta), 'falta site/%s' % nombre)
        with open(ruta) as f:
            return f.read()

    def test_site_al_dia(self):
        for nombre, texto in (('robots.txt', legal.ROBOTS), ('llms.txt', legal.LLMS),
                              ('sitemap.xml', legal.SITEMAP),
                              ('aviso-legal.html', legal.AVISO_LEGAL),
                              ('privacidad.html', legal.PRIVACIDAD)):
            with self.subTest(fichero=nombre):
                self.assertEqual(self._leer(nombre), texto)

    def test_la_portada_publicada_lleva_el_pie(self):
        html = self._leer('index.html')
        self.assertIn('© 2026 Álvaro Solís Pascual', html)
        self.assertIn('href="/aviso-legal"', html)
        self.assertIn('href="/privacidad"', html)


if __name__ == '__main__':
    unittest.main()
