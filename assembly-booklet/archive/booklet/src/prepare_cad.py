# -*- coding: utf-8 -*-
"""Sync the STEP files this booklet actually uses into cad_cache/ and convert to GLB."""
import pathlib
import shutil
import cascadio

SRC = pathlib.Path(__file__).resolve().parent
STEP_DIR = SRC.parent / 'cad_step'
CACHE = SRC / 'cad_cache'
CACHE.mkdir(exist_ok=True)

# source name in cad_step -> (cache step name, glb name)
MAP = {
    'SO101 Screws Follower.STEP': (
        'SO101 Screws Follower.STEP',
        'SO101_Screws_Follower.glb',
    ),
    'SO101 Screws Leader.STEP': (
        'SO101 Screws Leader.STEP',
        'SO101_Screws_Leader.glb',
    ),
    'motor.step': ('ref_parts/motor.step', 'ref_parts/motor.glb'),
}


def convert(step: pathlib.Path, glb: pathlib.Path, force=False):
    if glb.exists() and not force and glb.stat().st_mtime >= step.stat().st_mtime:
        print('ok', glb.name)
        return
    print('convert', step.name, '->', glb.name)
    glb.parent.mkdir(parents=True, exist_ok=True)
    cascadio.step_to_glb(str(step), str(glb), tol_linear=0.5, tol_angular=0.5)


def main(force=False):
    if not STEP_DIR.is_dir():
        raise SystemExit(f'missing STEP folder: {STEP_DIR}')
    for src_name, (dst_step, dst_glb) in MAP.items():
        src = STEP_DIR / src_name
        if not src.exists():
            print('WARN missing', src)
            continue
        dst_s = CACHE / dst_step
        dst_g = CACHE / dst_glb
        dst_s.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst_s)
        convert(dst_s, dst_g, force=force)
    print('cad_cache ready from', STEP_DIR)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true', help='reconvert even if GLB newer')
    main(force=ap.parse_args().force)
