import io
import json
import tempfile
import unittest
from datetime import date
from email.message import Message
from pathlib import Path
from urllib.error import HTTPError

from PIL import Image

from company_brain_builder.capture import Fetcher, capture, css_colours, rank_palette, parse_page
from company_brain_builder.cli import audit, build, load, validate, main
from company_brain_builder.scaffold import scaffold

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'examples/demo.json'
TODAY = date(2026, 12, 4)


def png(color, size=(800, 500)):
    buf = io.BytesIO()
    Image.new('RGB', size, color).save(buf, 'PNG')
    return buf.getvalue()


HOME = '''<!doctype html><html lang="pl"><head><title>Pracownia Łódź | Wnętrza</title>
<meta name="description" content="Projektujemy spokojne wnętrza mieszkań w Łodzi.">
<meta name="theme-color" content="#1F4E3D">
<link rel="stylesheet" href="/style.css"><link rel="icon" href="/favicon.png">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"LocalBusiness","name":"Pracownia Łódź","telephone":"+48 600 100 200",
"logo":"https://pracownia.test/logo.png","address":{"streetAddress":"Piotrkowska 1","addressLocality":"Łódź"},"sameAs":["https://instagram.com/pracownia"]}</script>
<script>document.write('ignore me')</script></head>
<body><header><img class="site-logo" src="/logo.png" alt="Pracownia logo"></header>
<h1>Spokojne wnętrza dla zabieganych</h1><p>Projekt i nadzór.</p>
<a href="/o-nas">O nas</a><a href="/oferta">Oferta</a><a href="/kontakt">Kontakt</a><a href="mailto:hej@pracownia.test">mail</a>
<a href="https://instagram.com/pracownia">IG</a><a href="/admin">x</a><a href="https://other.test/">ext</a>
<img src="/hero.jpg" width="1200" alt="Salon"></body></html>'''
PAGES = {
    'https://pracownia.test/': ('text/html; charset=utf-8', HOME.encode()),
    'https://pracownia.test/o-nas': ('text/html', '<html><title>O nas</title><h1>Zespół</h1><p>Działamy od 2015.</p></html>'.encode()),
    'https://pracownia.test/oferta': ('text/html', '<html><title>Oferta</title><h1>Oferta</h1><h2>Projekt mieszkania</h2><h2>Nadzór</h2></html>'.encode()),
    'https://pracownia.test/kontakt': ('text/html', '<html><title>Kontakt</title><a href="tel:+48600100200">tel</a></html>'.encode()),
    'https://pracownia.test/style.css': ('text/css', b':root{--brand-primary:#1F4E3D;--accent:#C8A96A}body{color:#1A1A1A;background:#FAF8F3;font-family:"Fraunces",serif}h1{font-family:Inter,sans-serif;color:#1F4E3D}.x{color:#1F4E3D}'),
    'https://pracownia.test/logo.png': ('image/png', png('#1F4E3D', (400, 120))),
    'https://pracownia.test/favicon.png': ('image/png', png('#1F4E3D', (64, 64))),
    'https://pracownia.test/hero.jpg': ('image/png', png('#C8A96A', (1200, 800))),
    'https://rival.test/': ('text/html', '<html><title>Rival</title><meta name="description" content="Tanie projekty online"><h1>Projekt w 7 dni</h1></html>'.encode()),
    'https://pracownia.test/robots.txt': ('text/plain', b'User-agent: *\nDisallow: /admin\n'),
    'https://rival.test/robots.txt': ('text/plain', b''),
}


class FakeResp:
    def __init__(self, url, ctype, body):
        self.url, self.body = url, body
        self.headers = Message()
        self.headers['Content-Type'] = ctype

    def read(self, n=-1):
        return self.body[:n] if n > 0 else self.body

    def geturl(self):
        return self.url

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake_open(req, timeout=None):
    url = req.full_url
    if url not in PAGES:
        raise HTTPError(url, 404, 'not found', {}, None)
    ctype, body = PAGES[url]
    return FakeResp(url, ctype, body)


class CaptureTests(unittest.TestCase):
    def run_capture(self, td):
        return capture('https://pracownia.test/', Path(td), competitors=['https://rival.test/'], fetcher=Fetcher(opener=fake_open), today=TODAY)

    def test_capture_evidence(self):
        with tempfile.TemporaryDirectory() as td:
            r = self.run_capture(td)
            s = r['site']
            self.assertEqual(s['name'], 'Pracownia Łódź')
            self.assertIn('hej@pracownia.test', s['emails'])
            self.assertIn('+48600100200', s['phones'])
            self.assertIn('instagram', s['socials'])
            self.assertEqual({p['kind'] for p in s['pages']}, {'home', 'about', 'offer', 'contact'})
            self.assertTrue(any(a['kind'] == 'LOGO' for a in s['assets']))
            self.assertTrue(any(a['kind'] == 'PHOTO' for a in s['assets']))
            self.assertIn('Fraunces', [f['name'] for f in s['fonts']])
            self.assertEqual(next(c for c in s['palette'] if c['role'] == 'primary')['hex'], '#1F4E3D')
            self.assertEqual(r['competitors'][0]['name'], 'Rival')
            self.assertTrue((Path(td) / 'capture' / 'SUMMARY.md').exists())
            self.assertNotIn('ignore me', (Path(td) / 'capture' / 'pages' / '01-home.md').read_text())
            self.assertFalse(any('admin' in x['url'] for x in r['fetch_log'] if x['status'] == 'OK'))

    def test_scaffold_is_valid_and_safe(self):
        with tempfile.TemporaryDirectory() as td:
            draft = scaffold(self.run_capture(td), TODAY)
            self.assertEqual(validate(draft, Path(td), TODAY), [])
            self.assertEqual(draft['meta']['locale'], 'pl')
            self.assertFalse(any(f['status'] == 'CONFIRMED' for f in draft['facts']))
            self.assertEqual(draft['brand']['status'], 'OBSERVED')
            self.assertTrue(all(a['permission'] == 'REFERENCE_ONLY' for a in draft['brand']['assets']))
            self.assertEqual(len(draft['competitors']), 1)
            out = Path(td) / 'out'
            result = build(draft, Path(td), out, True, TODAY)
            self.assertEqual(result['allowed_claim_ids'], [])
            self.assertIn('None. Do not invent', (out / 'AGENT_CONTEXT.md').read_text())

    def test_robots_blocked(self):
        f = Fetcher(opener=fake_open)
        with self.assertRaises(PermissionError):
            f.get('https://pracownia.test/admin', 1000)

    def test_unsafe_svg_rejected(self):
        from company_brain_builder.capture import store_image
        with tempfile.TemporaryDirectory() as td, self.assertRaises(ValueError):
            store_image(b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>', 'image/svg+xml', 'x.svg', Path(td) / 'logo')

    def test_palette_merge(self):
        pal = rank_palette(css_colours('a{color:#FFFFFF}b{color:#FEFEFE}c{color:#111111}d{color:#2255AA}'), {})
        self.assertEqual(len([c for c in pal if c['hex'] in ('#FFFFFF', '#FEFEFE')]), 1)
        self.assertEqual({c['role'] for c in pal}, {'background', 'text', 'primary'})

    def test_parse_ignores_scripts(self):
        p = parse_page('https://x.test/', '<h1>Hi</h1><script>var secret=1</script><style>.a{}</style><p>Body</p>')
        self.assertNotIn('secret', p.text)
        self.assertEqual(p.headings[0]['text'], 'Hi')


class PackTests(unittest.TestCase):
    def test_v3_pack_and_score(self):
        d = load(DEMO)
        self.assertEqual(validate(d, DEMO.parent, TODAY), [])
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'out'
            result = build(d, DEMO.parent, out, True, TODAY)
            for name in ['SYSTEM_PROMPT.md', 'COMPETITORS.md', 'CONTENT_PLAYBOOK.md', 'approved_claims.json', 'brandbook.html', 'manifest.json']:
                self.assertTrue((out / name).exists(), name)
            self.assertIn('Atelier Fjord', (out / 'COMPETITORS.md').read_text())
            html = (out / 'brandbook.html').read_text()
            self.assertIn('Studio North', html)
            self.assertNotIn('<script', html)
            self.assertTrue(0 < result['score']['total'] <= 100)
            self.assertIn('brandbook.html', load(out / 'manifest.json')['files'])

    def test_html_escaped(self):
        d = load(DEMO)
        d['brand']['name'] = '<script>alert(1)</script>'
        with tempfile.TemporaryDirectory() as td:
            build(d, DEMO.parent, Path(td), True, TODAY)
            self.assertNotIn('<script>alert', (Path(td) / 'brandbook.html').read_text())

    def test_competitor_needs_source(self):
        d = load(DEMO)
        d['competitors'][0]['source_ids'] = []
        self.assertTrue(validate(d, DEMO.parent, TODAY))

    def test_score_cli(self):
        self.assertEqual(main(['score', str(DEMO)]), 0)


if __name__ == '__main__':
    unittest.main()
