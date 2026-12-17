#!/usr/bin/env python3
"""Check the offline release with Python 3.12. Optional native rendering requires Linux, Bash and jq."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent


def command(*args):
    run=subprocess.run([sys.executable,"-B",*args],cwd=ROOT,text=True,capture_output=True)
    if run.returncode:
        raise SystemExit(f"{args[0]} did not pass.\n{run.stdout}\n{run.stderr}")
    return run.stdout


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--native',action='store_true',help='rerun Headlong and the paired check')
    p.add_argument('--working-copy',action='store_true',help='skip file hashes when intentionally editing code')
    args=p.parse_args()
    if not args.working_copy:
        for line in (ROOT/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split('  ',1)
            if sha256((ROOT/name).read_bytes()).hexdigest()!=expected:
                raise SystemExit(f'Content changed in {name}')
        print('OK   Release files match the supplied SHA-256 inventory.')
    for test in ['test_kit.py','harbor_adapter/check.py','swap/test_swap.py',
                 'paraphrase/test_paraphrase.py','notice/test_notice.py']:
        command(test)
        print('OK  ',test)
    for name in ['try_agent.py','notice/run.py']:
        command(name,'--check')
    from tools.build_page import build
    if build()!=(ROOT/'index.html').read_text(encoding='utf-8'):
        raise SystemExit('Demo differs from the archived evidence')
    print('OK   Demo agrees with all 576 scripted cases.')
    bound=json.loads(command('bound.py'))
    print(f"OK   {bound['groups']} matched triples, shortcut {bound['shortcut_exact']}/576, ceiling {bound['shortcut_ceiling']}/576.")
    if args.native:
        for module, reference in [(['headlong/replay.py','--all'],'headlong/results.json'),
                                  (['refresh/run.py'],'refresh/results.json')]:
            if json.loads(command(*module))!=json.loads((ROOT/reference).read_text()):
                raise SystemExit(f'Mismatch with {reference}')
            print('OK  ',reference,'reproduced')
    print('Offline checks passed. See harbor_adapter/README.md to run Harbor separately.')


if __name__=='__main__':
    main()
