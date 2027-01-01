#!/usr/bin/env python3
"""loading_probe.py <output folder>: record the first loading picture's upload identities on next-8.
Run from a fresh start with PSX_X_DEBUG_PAUSE=1 REQUIRE_WINDOW=1 and a hidden OpenGL window.
Choose an external CRC-32 pack before starting; restart between original and replacement runs.
The output is private runtime evidence: metadata and screenshots, never pack artwork.
This probe observes uploads; its completion does not prove that HD replacements worked.
"""
import argparse
import json
from pathlib import Path

from dbg import call, picture
from level import Game


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('out', type=Path)
    a = p.parse_args()
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    g = Game()
    g.ok(call('pause'))
    diag = g.ok(call('hd_textures'))
    if diag.get('backend') != 'opengl' or not diag.get('active') or diag.get('format') != 1:
        raise SystemExit('FAILED: an active external CRC-32 pack and OpenGL window are required')
    start = call('frame')['frame']
    if start > 2800:
        raise SystemExit('FAILED: restart with PSX_X_DEBUG_PAUSE=1')
    seen = set()
    candidates = 0
    loaded_at = None
    with (out / 'uploads.jsonl').open('w') as log:
        def record(row):
            log.write(json.dumps(row) + '\n')
            log.flush()

        record(dict(kind='start', frame=start, hd=diag))
        g.step(2900 - start)
        g.run([('cross', 8), ('-', 500), ('cross', 1)])
        for _ in range(3000):
            frame = call('frame')['frame']
            new = []
            for y in range(0, 512, 8):
                for upload in g.ok(call('hd_uploads', x=552, y=y))['uploads']:
                    key = (upload['serial'], tuple(upload['rect']))
                    if key in seen:
                        continue
                    seen.add(key)
                    row = dict(kind='upload', frame=frame, sample=[552, y], **upload)
                    row['direct_name'] = upload['hash'] + '-00000000.png'
                    record(row)
                    if upload['w'] == 432 and upload['h'] == 8:
                        new.append(upload['hash'])
            if new:
                candidates += len(set(new))
                picture(str(out / ('loading-%06d.png' % frame)))
                record(dict(kind='loading-candidate', frame=frame, hashes=sorted(set(new)),
                            hd=g.ok(call('hd_textures'))))
            if g.level() == 0x09 and loaded_at is None:
                loaded_at = frame
            if loaded_at is not None and frame >= loaded_at + 60:
                if not candidates:
                    raise SystemExit('FAILED: no expected loading upload observed; inspect uploads.jsonl')
                record(dict(kind='end', frame=frame, hd=g.ok(call('hd_textures'))))
                print('PROBE COMPLETE: inspect uploads.jsonl and pictures; HD success is not asserted')
                return
            g.run([('-', 1)])
    raise SystemExit('FAILED: first level did not load within 3000 stepped frames')


if __name__ == '__main__':
    main()
