"""Regression tests for the 3.1 hardening pass: network safety, politeness and pack hygiene."""
import gzip
import tempfile
import unittest
from datetime import date
from email.message import Message
from pathlib import Path
from urllib.error import HTTPError

from company_brain_builder import __version__
from company_brain_builder.capture import Fetcher, bounded_decompress, crawl, public_host
from company_brain_builder.cli import build, css_string, load, main

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'examples/demo.json'
TODAY = date(2026, 12, 4)


class Resp:
    def __init__(self, url, body, ctype='text/html', enc=None, final=None):
        self.body, self.final = body, final or url
        self.headers = Message()
        self.headers['Content-Type'] = ctype
        if enc:
            self.headers['Content-Encoding'] = enc

    def read(self, n=-1):
        return self.body[:n] if n > 0 else self.body

    def geturl(self):
        return self.final

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def opener(routes):
    def open_(req, timeout=None):
        url = req.full_url
        if url not in routes:
            raise HTTPError(url, 404, 'not found', {}, None)
        r = routes[url]
        if isinstance(r, Exception):
            raise r
        return r
    return open_


class NetworkSafety(unittest.TestCase):
    def test_private_hosts_refused(self):
        for host in ['localhost', '127.0.0.1', '10.0.0.5', '192.168.1.1', '169.254.169.254', '[::1]', 'printer.localhost']:
            self.assertFalse(public_host(host.strip('[]')), host)
        self.assertTrue(public_host('8.8.8.8'))

    def test_fetcher_blocks_private_by_default(self):
        f = Fetcher(opener=opener({}), allow_private=False)
        with self.assertRaises(PermissionError):
            f.get('http://169.254.169.254/latest/meta-data/', 1000)
        self.assertEqual(f.log[-1]['status'], 'BLOCKED_PRIVATE')

    def test_real_fetcher_defaults(self):
        f = Fetcher()
        self.assertFalse(f.allow_private)
        self.assertGreater(f.delay, 0)

    def test_decompression_bomb_rejected(self):
        bomb = gzip.compress(b'\0' * 5_000_000)
        with self.assertRaises(ValueError):
            bounded_decompress(bomb, 'gzip', 1_000_000)
        self.assertEqual(bounded_decompress(gzip.compress(b'hello'), 'gzip', 100), b'hello')

    def test_multi_member_gzip(self):
        two = gzip.compress(b'aa') + gzip.compress(b'bb')
        self.assertEqual(bounded_decompress(two, 'gzip', 100), b'aabb')
        with self.assertRaises(ValueError):  # limit applies to the combined output
            bounded_decompress(gzip.compress(b'x' * 60) * 2, 'gzip', 100)

    def test_deflate_variants(self):
        import zlib
        raw = zlib.compressobj(wbits=-zlib.MAX_WBITS)
        self.assertEqual(bounded_decompress(raw.compress(b'raw') + raw.flush(), 'deflate', 100), b'raw')
        self.assertEqual(bounded_decompress(zlib.compress(b'zl'), 'deflate', 100), b'zl')

    def test_gzip_page_is_read(self):
        routes = {'https://a.test/robots.txt': Resp('', b'', 'text/plain'),
                  'https://a.test/': Resp('https://a.test/', gzip.compress(b'<title>Gz</title><h1>Hi</h1>'), 'text/html', 'gzip')}
        pages, _ = crawl('https://a.test/', Fetcher(opener=opener(routes)), 3)
        self.assertEqual(pages[0].title, 'Gz')

    def test_robots_5xx_means_disallow(self):
        routes = {'https://down.test/robots.txt': HTTPError('https://down.test/robots.txt', 503, 'busy', {}, None)}
        with self.assertRaises(PermissionError):
            Fetcher(opener=opener(routes)).get('https://down.test/', 1000)

    def test_robots_404_means_allow(self):
        routes = {'https://ok.test/': Resp('https://ok.test/', b'<title>x</title>')}
        Fetcher(opener=opener(routes)).get('https://ok.test/', 1000)

    def test_offsite_redirect_dropped(self):
        home = b'<title>Home</title><a href="/o-nas">o nas</a><a href="/oferta">oferta</a>'
        routes = {
            'https://firm.test/robots.txt': Resp('', b'', 'text/plain'),
            'https://firm.test/': Resp('https://firm.test/', home),
            'https://firm.test/o-nas': Resp('https://firm.test/o-nas', b'<title>About</title>', final='https://spam.test/landing'),
            'https://firm.test/oferta': Resp('https://firm.test/oferta', b'<title>Offer</title>'),
        }
        pages, errors = crawl('https://firm.test/', Fetcher(opener=opener(routes)), 5)
        self.assertEqual([p.title for p in pages], ['Home', 'Offer'])
        self.assertTrue(any('off-site' in e['error'] for e in errors))

    def test_non_html_home_rejected(self):
        routes = {'https://pdf.test/': Resp('https://pdf.test/', b'%PDF', 'application/pdf')}
        with self.assertRaises(RuntimeError):
            crawl('https://pdf.test/', Fetcher(opener=opener(routes)), 3)


class PackHygiene(unittest.TestCase):
    def test_css_font_names_sanitised(self):
        self.assertEqual(css_string('Evil"; } body{display:none'), 'Evil  bodydisplay:none')
        d = load(DEMO)
        d['brand']['typography']['headline'] = 'X"; } :root{--a:1'
        with tempfile.TemporaryDirectory() as td:
            build(d, DEMO.parent, Path(td), True, TODAY)
            css = (Path(td) / 'brand_tokens.css').read_text()
            self.assertEqual(css.count('{'), 1)
            self.assertEqual(css.count('}'), 1)

    def test_manifest_lists_only_current_build(self):
        d = load(DEMO)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            (out / 'old_leftover.txt').write_text('stale')
            build(d, DEMO.parent, out, True, TODAY)
            files = load(out / 'manifest.json')['files']
            self.assertNotIn('old_leftover.txt', files)
            self.assertNotIn('brand_guidelines.png', files)
            self.assertIn('brandbook.html', files)
            self.assertEqual(load(out / 'manifest.json')['tool_version'], __version__)

    def test_version_flag(self):
        with self.assertRaises(SystemExit) as cm:
            main(['--version'])
        self.assertEqual(cm.exception.code, 0)


class RepoConsistency(unittest.TestCase):
    def test_schema_copies_identical(self):
        self.assertEqual((ROOT / 'company_brain_builder/schema.json').read_bytes(), (ROOT / 'schemas/company-brain.schema.json').read_bytes())

    def test_versions_aligned(self):
        self.assertIn(f'version = "{__version__}"', (ROOT / 'pyproject.toml').read_text())
        self.assertIn(f'version: "{__version__}"', (ROOT / 'SKILL.md').read_text())


if __name__ == '__main__':
    unittest.main()
