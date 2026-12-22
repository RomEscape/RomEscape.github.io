"""Build a test copy with no live analytics account or connections."""
from pathlib import Path
import tempfile
import unittest
import shutil

import build
import yaml


class VisitTest(unittest.TestCase):
    def test_site_modes(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'source'
            for directory in ('static', 'content'):
                shutil.copytree(build.ROOT / directory, source / directory)
            for mode in ('off', 'article', 'all'):
                with self.subTest(mode=mode):
                    site = dict(name='Test', visits_url='' if mode == 'off' else 'https://sample-lab.goatcounter.com',
                                visits_all=mode == 'all')
                    (source / 'site.yml').write_text(yaml.safe_dump(site), encoding='utf-8')
                    root, *_ = build.build(root=source, out=Path(tmp) / mode)
                    self.assertTrue((root / build.VISIT_ARTICLE).exists())
                    self.assertTrue((root / 'static/visits.js').exists())
                    settings = (root / 'visits.html').read_text(encoding='utf-8')
                    self.assertIn('data-settings="browser"', settings)
                    self.assertNotIn('data-account=', settings)
                    self.assertIn('noindex', settings)
                    self.assertEqual('sample-lab.goatcounter.com' in settings, mode != 'off')
                    for f in root.rglob('*.html'):
                        rel = f.relative_to(root).as_posix()
                        html = f.read_text(encoding='utf-8')
                        eligible = '<footer class="inner">' in html and rel != 'visits.html'
                        target = rel == build.VISIT_ARTICLE or mode == 'all' and eligible
                        self.assertEqual(html.count('data-account="sample-lab"'),
                                         int(mode != 'off' and target), rel)
                        if target:
                            self.assertIn('visits.html', html)

    def test_only_approved_hosts(self):
        self.assertEqual(build.visit_account('https://sample-lab.goatcounter.com/count'), 'sample-lab')
        for name in ('https://evil.example', 'test.goatcounter.com.other.invalid',
                     'test.goatcounter.com/?token=private', 'example.com@a.goatcounter.com'):
            with self.assertRaises(ValueError):
                build.visit_account(name)
