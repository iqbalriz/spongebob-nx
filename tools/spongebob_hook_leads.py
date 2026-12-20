#!/usr/bin/env python3
"""spongebob-nx (2026-12-20): where each of Renut's Direct3D hooks sits in SpongeBob SquarePants: Plankton's Robotic
Revenge (XDK 2.0.21250), from Kane & Lynch's placed hooks (kanelynch-nx, XDK 2.0.6132: its image, generated tree and
hook files are on this PC). docs/spongebob-notes.md, "Renut at SpongeBob's Direct3D", has the method and the evidence.

Sources, per hook name (the first comment of each hook line in app/src/renut_engine/gpu/d3d/hooks/*.cpp):
  1. tools/renut_hook_map_spongebob.txt: `<D3D name> <address or -> <evidence>`, by hand (they win; `-` = not linked);
  2. render / sampler state hooks: their index (the base's comment "render state N setter|getter", "sampler state N")
     in SpongeBob's state tables (out/renut_map/state_tables.txt, tools/renut_state_tables.py against K&L's tables);
  3. the name's address in kanelynch-nx's hook files, through the order-and-shape alignment of K&L's Direct3D block to
     SpongeBob's (tools/d3d_align.py --pairs-out out/renut_map/kl_sb_pairs.txt), with its score.
Writes out/renut_map/hook_leads.json {name: [address, evidence]} and prints the names with no lead.

  python -I tools/spongebob_hook_leads.py [--kl ../../kanelynch/kanelynch-nx]
"""
import argparse
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(ROOT, 'out', 'renut_map')
LINE = re.compile(r'^\s*BANJO_RENUT_(UNHOOKED_)?(HOOK|HOOK_SHARED|HOOK_RAW|HOOK_RAW_SHARED)\(sub_([0-9A-F]{8})[,)].*?;\s*//\s*([A-Za-z0-9_]+)(.*)$')


def hook_lines(hookdir):
    out = []
    for f in sorted(glob.glob(os.path.join(hookdir, '*.cpp'))):
        for line in open(f, encoding='utf-8', errors='replace'):
            m = LINE.match(line)
            if m:
                out.append((os.path.basename(f), bool(m.group(1)), m.group(3), m.group(4), m.group(5)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kl', default=os.path.join(ROOT, '..', '..', 'kanelynch', 'kanelynch-nx'))
    a = ap.parse_args()
    ours = hook_lines(os.path.join(ROOT, 'app', 'src', 'renut_engine', 'gpu', 'd3d', 'hooks'))
    kl = {}
    for f, unhooked, addr, name, rest in hook_lines(os.path.join(a.kl, 'app', 'src', 'renut_engine', 'gpu', 'd3d', 'hooks')):
        if not unhooked:
            kl.setdefault(name, addr)
    pairs = {}
    for line in open(os.path.join(MAP, 'kl_sb_pairs_cg.txt')):
        p = line.replace('sub_', '').split()
        if len(p) >= 2 and re.fullmatch(r'[0-9A-Fa-f]{8}', p[0]) and re.fullmatch(r'[0-9A-Fa-f]{8}', p[1]):
            pairs[p[0].upper()] = (p[1].upper(), p[2] if len(p) > 2 else '')
    states = {}
    for line in open(os.path.join(MAP, 'state_tables.txt')):
        p = line.split()
        if len(p) >= 5 and p[0] in ('render', 'sampler') and p[2] in ('get', 'set'):
            states[(p[0], int(p[1]), p[2])] = p[4].upper()
    hand = {}
    hpath = os.path.join(ROOT, 'tools', 'renut_hook_map_spongebob.txt')
    if os.path.exists(hpath):
        for line in open(hpath, encoding='utf-8'):
            if line.strip() and not line.startswith('#'):
                name, addr, why = line.split(None, 2)
                hand[name] = (None if addr == '-' else addr.upper(), 'by hand: ' + why.strip())
    leads, missing = {}, []
    for f, unhooked, addr, name, rest in ours:
        if name in leads or name.startswith('katamari'):
            continue
        st = re.search(r'(render|sampler) state (\d+) (setter|getter)', rest)
        if name in hand:
            leads[name] = hand[name]
        elif st:
            key = (st.group(1), int(st.group(2)), 'set' if st.group(3) == 'setter' else 'get')
            if key in states:
                leads[name] = (states[key], f"SpongeBob's {key[0]} state table, record {key[1]} {key[2]}ter")
        elif name in kl and kl[name] in pairs:
            sb, score = pairs[kl[name]]
            leads[name] = (sb, f'K&L sub_{kl[name]} paired ({score})')
        if name not in leads:
            missing.append((f, name, 'unhooked in Katamari' if unhooked else '', f'K&L sub_{kl[name]}' if name in kl else 'not in K&L'))
    json.dump(leads, open(os.path.join(MAP, 'hook_leads.json'), 'w'), indent=1, sort_keys=True)
    print(len(leads), 'names placed;', len(missing), 'without a lead:')
    for m in missing:
        print('  %-12s %-48s %-22s %s' % m)


if __name__ == '__main__':
    main()
