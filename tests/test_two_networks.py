"""Repository-only checks for the read-only two-network study."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / 'research/two-networks'
PIN = 'c525082ec307414f54aded33bb7d8164b6d98872361b52e09750dcae096dc4e7'


class TwoNetworks(unittest.TestCase):
    def test_browser_node_and_recorded_read_agree(self):
        page = (STUDY / 'index.html').read_text('utf-8')
        readme = (STUDY / 'README.md').read_text('utf-8')
        snapshot = json.loads((STUDY / 'evidence/rpc-check.json').read_text('utf-8'))
        self.assertEqual(snapshot['status'], 'PASS')
        self.assertEqual(len(snapshot['cases']), 2)
        pair = []
        for index, case in enumerate(['original', 'replacement']):
            raw = (STUDY / f'evidence/{case}.json').read_bytes().strip()
            self.assertIn(raw.decode(), page)
            pair.append(raw)
            p = json.loads(raw)['payload']
            row = snapshot['cases'][index]
            self.assertEqual((p['plan']['id'], case), (row['id'], row['case']))
            self.assertEqual(row['arc']['hash'], p['arc']['tx'])
            self.assertEqual(row['solana']['signature'], p.get('sol', {}).get('tx'))
            self.assertEqual(row['total_micro'], 1_000_000)
            self.assertEqual([row[k]['credited_micro'] for k in ('arc', 'solana')],
                             [1_000_000 * (1-index), 1_000_000 * index])
            for rail in ('arc', 'sol'):
                if rail in p:
                    for content in (page, readme):
                        self.assertIn(p[rail]['tx'], content)
        self.assertEqual(hashlib.sha256(b'[' + b','.join(pair) + b']').hexdigest(), PIN)
        for content in (page, readme, (STUDY / 'verify.mjs').read_text('utf-8')):
            self.assertIn(PIN, content)

    def test_offline_reader_when_node_is_available(self):
        node = shutil.which('node')
        if not node or int(subprocess.check_output([node, '-p', 'process.versions.node.split(".")[0]'])) < 24:
            self.skipTest('Node 24 or later is required for the separate JavaScript checks')
        for command in (['verify.mjs'], ['--test', 'verify.test.mjs'], ['--check', 'live.mjs']):
            subprocess.run([node, *command], check=True, cwd=STUDY, timeout=60)
