import re
import tempfile
import unittest
from datetime import date
from pathlib import Path
from PIL import Image
from company_brain_builder.cli import validate, audit, build, load
from company_brain_builder.render import contrast, wrap

ROOT=Path(__file__).resolve().parents[1]
DEMO=ROOT/'examples/demo.json'
TODAY=date(2026,12,4)

class BrainTests(unittest.TestCase):
    def setUp(self):self.d=load(DEMO)
    def test_valid(self):self.assertEqual(validate(self.d,DEMO.parent,TODAY),[])
    def test_missing_nonnull(self):
        self.d['facts'][1]['value']='invented';self.assertTrue(validate(self.d,DEMO.parent,TODAY))
    def test_unknown_source(self):
        self.d['facts'][0]['source_ids']=['unknown'];self.assertTrue(validate(self.d,DEMO.parent,TODAY))
    def test_claim_requires_confirmation(self):
        self.d['facts'][0]['approved_claim']=True;self.assertTrue(validate(self.d,DEMO.parent,TODAY))
    def test_claim_freshness_conflict(self):
        f=self.d['facts'][0];f.update(status='CONFIRMED',approved_claim=True,verified_at='2026-11-01',ttl_days=7)
        self.assertEqual(audit(self.d,TODAY)['allowed_claim_ids'],[])
        f['verified_at']='2026-12-04';self.assertEqual(audit(self.d,TODAY)['allowed_claim_ids'],['F01'])
        self.d['conflicts']=[{'fact_id':'F01','source_ids':['S01'],'description':'conflict','resolved':False}]
        self.assertEqual(audit(self.d,TODAY)['allowed_claim_ids'],[])
    def test_blocked_facts_do_not_confirm_category(self):
        fact = self.d['facts'][0]
        fact.update(status='CONFIRMED', verified_at='2026-12-04', ttl_days=7)
        initial = audit(self.d, TODAY)
        self.assertNotIn('offer', initial['categories_without_confirmed_facts'])
        self.assertEqual(initial['allowed_claim_ids'], [])
        fact['approved_claim'] = True
        for reason in ('expired', 'conflict'):
            with self.subTest(reason=reason):
                if reason == 'expired':
                    fact['verified_at'] = '2026-11-01'
                else:
                    fact['verified_at'] = '2026-12-04'
                    self.d['conflicts'] = [dict(fact_id='F01', source_ids=['S01'], description='conflict', resolved=False)]
                result = audit(self.d, TODAY)
                self.assertIn('offer', result['categories_without_confirmed_facts'])
                self.assertLess(result['score']['parts']['facts'], initial['score']['parts']['facts'])
                self.assertIn('F01', result['score']['next_actions'][0])
                self.assertEqual(result['allowed_claim_ids'], [])
        self.d['facts'][1].update(category='offer', status='CONFIRMED', source_ids=['S01'], verified_at='2026-12-04', value='Other offer')
        self.assertNotIn('offer', audit(self.d, TODAY)['categories_without_confirmed_facts'])

    def test_future_date(self):
        self.d['facts'][0]['verified_at']='2027-01-01';self.assertTrue(validate(self.d,DEMO.parent,TODAY))
    def test_asset_traversal(self):
        self.d['brand']['assets']=[{'id':'A01','path':'../outside.png','kind':'LOGO','label':'Test','source_ids':['S01'],'permission':'APPROVED'}]
        self.assertTrue(any('outside' in x for x in validate(self.d,DEMO.parent,TODAY)))
    def test_approval_source(self):
        self.d['brand']['status']='APPROVED';self.d['sources'][0]['type']='USER_REFERENCE'
        self.assertTrue(any('APPROVED brand' in x for x in validate(self.d,DEMO.parent,TODAY)))
    def test_start_guide_tracks_locale_claims_and_current_files(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            build(self.d, DEMO.parent, out, today=TODAY)
            guide = (out / 'START.md').read_text(encoding='utf-8')
            self.assertIn('Internal draft only', guide)
            self.assertIn('brand_guidelines.png', guide)
            self.d['meta']['locale'] = 'pl'
            self.d['facts'][0].update(status='CONFIRMED', verified_at='2026-12-04', approved_claim=True)
            build(self.d, DEMO.parent, out, svg_only=True, today=TODAY)
            guide = (out / 'START.md').read_text(encoding='utf-8')
            self.assertIn('Fakty dopuszczone do publikacji | **1**', guide)
            self.assertNotIn('Tylko szkic', guide)
            self.assertNotIn('brand_guidelines.png', guide)
            self.assertIn('brand_guidelines.svg', guide)
            files = load(out / 'manifest.json')['files']
            self.assertIn('START.md', files)
            for target in re.findall(r'\]\(([^)]+)\)', guide):
                self.assertIn(target, files)
                self.assertTrue((out / target).is_file())

    def test_build_pack(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'out';build(self.d,DEMO.parent,out)
            self.assertEqual(len(list(out.iterdir())),16)
            with Image.open(out/'brand_guidelines.png') as im:self.assertEqual(im.size,(1600,2000))
            self.assertEqual(validate(load(out/'company_brain.json'),out),[])
            self.assertIn('None. Do not invent', (out/'AGENT_CONTEXT.md').read_text())
            self.d['meta']['slug']='different-client'
            with self.assertRaises(ValueError):build(self.d,DEMO.parent,out,True)
    def test_portable_asset(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td);Image.new('RGB',(100,80),'red').save(base/'asset.png')
            self.d['brand']['assets']=[{'id':'A01','path':'asset.png','kind':'ILLUSTRATIVE','label':'Demo image','source_ids':['S01'],'permission':'APPROVED'}]
            self.d['brand']['applications'][0]['asset_id']='A01'
            self.assertEqual(validate(self.d,base,TODAY),[])
            out=base/'out';build(self.d,base,out,True);self.assertEqual(validate(load(out/'company_brain.json'),out),[])
            self.assertIn('data:image/png;base64,',(out/'brand_guidelines.svg').read_text())
    def test_contrast_and_wrap(self):
        self.assertAlmostEqual(contrast('#FFFFFF','#000000'),21)
        self.assertGreater(len(wrap('a'*300,100,20)),1)

if __name__=='__main__':unittest.main()
