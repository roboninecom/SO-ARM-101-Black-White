# -*- coding: utf-8 -*-
"""Build the SO-ARM101 assembly booklet (v1.6).

  python build_booklet.py                 # convert STEP, re-render, lay out PDF
  python build_booklet.py --layout-only   # reuse renders already in booklet/renders
  python build_booklet.py --skip-cad      # re-render from existing GLB cache

3D sources (booklet/cad_step):
  SO101 Screws Follower.STEP  follower steps
  SO101 Screws Leader.STEP    leader handle and trigger
  motor.step                  servo disk page
"""
import argparse
import subprocess
import sys
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def run(script, extra=None):
    cmd = [sys.executable, '-X', 'utf8', str(HERE / script)]
    if extra:
        cmd += extra
    print('=' * 60)
    print('RUN', ' '.join(cmd))
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--skip-cad', action='store_true', help='skip STEP → GLB')
    ap.add_argument('--layout-only', action='store_true',
                    help='only run booklet.py (reuse existing renders)')
    args = ap.parse_args()

    if not args.layout_only:
        if not args.skip_cad:
            run('prepare_cad.py')
        run('render_servo_disks.py')
        run('render_screws_test_f1f3.py')
        run('render_screws_leader.py')
        if not (HERE.parent / 'renders' / 'voltage_warning.png').exists():
            run('diagrams.py')

    run('booklet.py')
    print('DONE: booklet/SO-ARM101_assembly_A5_v1.6.pdf')


if __name__ == '__main__':
    main()
