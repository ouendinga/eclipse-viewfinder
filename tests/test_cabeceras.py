# -*- coding: utf-8 -*-
"""Cabeceras de seguridad de la web (custos F2, hallazgo 3: sin CSP).

La web es estática en Vercel y las cabeceras las pone `site/vercel.json`. Desde el
navegador solo se llama a open-meteo (nubes) y a Nominatim (buscar un sitio); lo
demás son enlaces, que la CSP no toca.
"""
import json
import os
import unittest

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')


def _cabeceras():
    conf = json.load(open(os.path.join(SITE, 'vercel.json')))
    for regla in conf['headers']:
        if regla['source'] == '/(.*)':
            return {h['key'].lower(): h['value'] for h in regla['headers']}
    raise AssertionError('falta la regla para todas las rutas')


class Cabeceras(unittest.TestCase):
    def test_hsts_con_preload(self):
        self.assertEqual(_cabeceras().get('strict-transport-security'),
                         'max-age=63072000; includeSubDomains; preload')

    def test_nosniff_y_referrer_siguen(self):
        h = _cabeceras()
        self.assertEqual(h['x-content-type-options'], 'nosniff')
        self.assertEqual(h['referrer-policy'], 'strict-origin-when-cross-origin')

    def test_csp(self):
        csp = _cabeceras().get('content-security-policy', '')
        for d in ("default-src 'self'", "object-src 'none'", "base-uri 'self'",
                  "frame-ancestors 'none'", "form-action 'self'"):
            self.assertIn(d, csp)
        self.assertIn("connect-src 'self' https://api.open-meteo.com https://nominatim.openstreetmap.org", csp)
        self.assertNotIn('unsafe-eval', csp)
        self.assertNotIn(' * ', csp + ' ')


if __name__ == '__main__':
    unittest.main()
