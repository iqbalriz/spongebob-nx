#!/usr/bin/env python3
"""spongebob-nx (2026-12-21; kanelynch-nx's tools/kanelynch_shader_records.py, same form): where each of the build's
shaders (out/renut_shader_dump) is in Plankton's Robotic Revenge's own files, as the web installer's records (its
lib/sources.js and tools/make_release.py --records).

The game keeps its shaders in its executables, not in data files (tools/spongebob_shader_scan.py, 2026-12-20): 37 in
default.xex and 303 in sponge/lvloader/lvloader.xex, a module the game loads with XexLoadImage. default.xex's own are
found by the page itself (make_release.py's image_sha256), so they need no record. A module's are one record: the
whole .xex file (offset 0, stored = its size), coding "xex" (spongebob-nx-installer's lib/sources.js: the file decoded
to its image by lib/xex.js, as the page decodes default.xex), and each wanted container's place in that image ("at",
"length", "sha256"). The images given with --module are the port's own (out/renut_image.<module>.bin, written by the
code generation from the same .xex files); the installer's test checks that the page's decode gives the same bytes.

    python tools/spongebob_shader_records.py --game ../game --out out/spongebob_shader_records.json
        [--dump out/renut_shader_dump] [--image out/renut_image.bin]
        [--module sponge/lvloader/lvloader.xex=out/renut_image.lvloader.bin ...]

The records hold positions, sizes and hashes only, no game data. Prints what is in default.xex, in the modules and
nowhere (made at run time: the NRO must carry those, "nro_shaders").
"""
import argparse
import hashlib
import json
import os
import re
import struct
import sys

import xxhash

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = ['sponge/lvloader/lvloader.xex=out/renut_image.lvloader.bin',
           'sponge/global/global.xex=out/renut_image.global.bin']


def name_of(blob):
    kind = 'vs' if struct.unpack_from('>I', blob, 0)[0] & 1 else 'ps'
    return '%s_%s' % (kind, xxhash.xxh3_64_hexdigest(blob))


def page_image_containers(image):
    """The page's lib/sources.js imageContainers: 4-aligned, magic 0x102A1101 / 0x102A1100, header and microcode sizes.
    [(offset, bytes)]."""
    found = []
    for m in re.finditer(rb'\x10\x2a\x11[\x00\x01]', image):
        off = m.start()
        if off % 4 or off + 12 > len(image):
            continue
        header, ucode = struct.unpack_from('>II', image, off + 4)
        if header < 12 or header > 1 << 16 or ucode == 0 or ucode > 1 << 20 or ucode % 4:
            continue
        if off + header + ucode > len(image):
            continue
        found.append((off, image[off:off + header + ucode]))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', required=True)
    ap.add_argument('--dump', default=os.path.join(ROOT, 'out', 'renut_shader_dump'))
    ap.add_argument('--image', default=os.path.join(ROOT, 'out', 'renut_image.bin'))
    ap.add_argument('--module', action='append', default=None, help='GAME_PATH=IMAGE (default: both modules)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    wanted = {}
    for n in sorted(os.listdir(a.dump)):
        if re.fullmatch(r'(vs|ps)_[0-9a-f]{16}\.bin', n):
            wanted[n[:-4]] = open(os.path.join(a.dump, n), 'rb').read()
    in_image = {name_of(b) for _, b in page_image_containers(open(a.image, 'rb').read())} & set(wanted)
    rest = {n: b for n, b in wanted.items() if n not in in_image}

    records, covered = [], set()
    for spec in a.module or MODULES:
        rel, image_path = spec.split('=', 1)
        if not os.path.isabs(image_path):
            image_path = os.path.join(ROOT, image_path)
        image = open(image_path, 'rb').read()
        xex = os.path.join(a.game, rel)
        hits = {}
        for off, blob in page_image_containers(image):
            n = name_of(blob)
            if n in rest and rest[n] == blob and n not in covered and n not in hits:
                hits[n] = off
        if not hits:
            continue
        covered |= set(hits)
        records.append({'file': rel, 'offset': 0, 'stored': os.path.getsize(xex), 'size': len(image), 'codec': 'xex',
                        'containers': [{'at': hits[n], 'length': len(rest[n]),
                                        'sha256': hashlib.sha256(rest[n]).hexdigest(), 'name': n}
                                       for n in sorted(hits)]})

    nowhere = sorted(n for n in rest if n not in covered)
    json.dump({'records': records, 'nro_shaders': {'made at runtime': nowhere}, 'image': sorted(in_image)},
              open(a.out, 'w'), indent=1)
    print('shaders: %d; in default.xex (the page\'s scan): %d; in %d records of the modules: %d; nowhere: %d'
          % (len(wanted), len(in_image), len(records), len(covered), len(nowhere)))
    for r in records:
        print('  %-40s %s %8d -> %8d bytes, %d shaders' % (r['file'], r['codec'], r['stored'], r['size'],
                                                          len(r['containers'])))
    if nowhere:
        print('nowhere:', ', '.join(nowhere))


if __name__ == '__main__':
    sys.exit(main())
