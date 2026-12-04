"""D41 item 5 (R3 V1(c)): deck-builder defaults equal the D16 production values, and every deck
records the solver settings used in its metadata JSON.

D16 production: viscosity 1e-4 s, n_inc 800, delta 1.6 mm (h_coh 0.1 mm).
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'src'))
from tslid.build_tpeel_inp import parse_args  # noqa: E402

BUILDER = os.path.join(ROOT, 'src', 'tslid', 'build_tpeel_inp.py')
D16 = dict(viscosity=1e-4, n_inc=800, delta=1.6, h_coh=0.1)


class TestBuilderDefaults(unittest.TestCase):
    def test_defaults_equal_d16(self):
        o = parse_args(['--job', 'x'])
        for k, v in D16.items():
            self.assertEqual(getattr(o, k), v, k)

    def test_settings_in_metadata(self):
        coarse = ['--ny', '4', '--h-y0', '0.5', '--h-coh', '0.5', '--h-far', '1.5', '--h-leg', '1.5']
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, BUILDER, '--outdir', d, '--job', 'c', '--law', 'alpha',
                            '--alpha', '0', '--Gc', '0.4', '--sigc', '40'] + coarse,
                           check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)  # py3.6-compatible
            with open(os.path.join(d, 'c.json')) as f:
                meta = json.load(f)
        self.assertEqual(meta['settings'], dict(D16, h_coh=0.5))


if __name__ == '__main__':
    unittest.main()
