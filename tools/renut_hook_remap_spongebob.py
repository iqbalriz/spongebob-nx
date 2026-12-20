#!/usr/bin/env python3
"""spongebob-nx (2026-12-20): moves Renut's hook table (app/src/renut_engine/gpu/d3d/hooks/*.cpp, at Beautiful
Katamari's addresses, XDK 2.0.5632) to SpongeBob SquarePants: Plankton's Robotic Revenge's functions (XDK 2.0.21250,
D3D9 without LTCG). One-off per hook state of the tree; docs/spongebob-notes.md, "Renut at SpongeBob's Direct3D", has
the method and the evidence. Adapted from kanelynch-nx's tools/renut_hook_remap_kanelynch.py.

Each hook line names its D3D function in its first comment (`BANJO_RENUT_HOOK(sub_X, F_hook);  // <D3D name>  // ...`).
The address for that name comes from out/renut_map/hook_leads.json (tools/spongebob_hook_leads.py), which takes, in
this order: tools/renut_hook_map_spongebob.txt (by hand; null = not linked here), SpongeBob's render / sampler state
tables, and Kane & Lynch's placed hooks through the alignment of the two Direct3D blocks.

A hooked line with no address becomes BANJO_RENUT_UNHOOKED_* (compiled, registered nowhere: a Katamari address is
another function here). A line Katamari left unhooked is bound only when the hand map names an address for it; the
others stay as they are and the report lists them. Two hooks may not map to one address unless both are _SHARED forms:
the second is left unhooked and reported. Lines with no D3D name (the raw hooks) are left for hand edits and reported.

  python -I tools/renut_hook_remap_spongebob.py [--dry-run]
"""
import argparse
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, 'app', 'src', 'renut_engine', 'gpu', 'd3d', 'hooks')
MAP = os.path.join(ROOT, 'out', 'renut_map')
LINE = re.compile(r'^(\s*)BANJO_RENUT_(UNHOOKED_)?(HOOK|HOOK_SHARED|HOOK_RAW|HOOK_RAW_SHARED)\((sub_[0-9A-Za-z_]+)([,)])(.*)$')
NAME = re.compile(r'^[^/]*;\s*//\s*([A-Za-z0-9_]+)\b')
TAG = '// spongebob-nx:'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    leads = json.load(open(os.path.join(MAP, 'hook_leads.json')))
    used = {}
    report = []
    counts = {'by hand': 0, 'state table': 0, 'K&L pair': 0, 'unhooked': 0, 'kept unhooked': 0, 'no name': 0, 'shared': 0}
    for fname in sorted(os.listdir(HOOKS)):
        if not fname.endswith('.cpp'):
            continue
        path = os.path.join(HOOKS, fname)
        text = open(path, encoding='utf-8', newline='').read()
        nl = '\r\n' if '\r\n' in text else '\n'
        lines = text.split(nl)
        changed = False
        for k, line in enumerate(lines):
            m = LINE.match(line)
            if not m or TAG in line:
                continue
            indent, unhooked, kind, old, sep, rest = m.groups()
            n = NAME.match(line)
            name = n.group(1) if n else None
            if not name or name.startswith('katamari') or name.startswith('renut'):
                counts['no name'] += 1
                report.append(f'{fname:12s} {old} no D3D name: by hand')
                continue
            target, why = None, 'no lead'
            if name in leads:
                addr, why = leads[name]
                target = f'sub_{addr}' if addr else None
            src = ('by hand' if why.startswith('by hand') else 'state table' if 'state table' in why else 'K&L pair')
            if unhooked and not (target and src == 'by hand'):
                counts['kept unhooked'] += 1
                report.append(f'{fname:12s} {name:48s} unhooked in Katamari; here: {target or "-"} ({why})')
                continue
            shared = kind.endswith('SHARED')
            if target and target in used and not (shared and used[target][1]):
                why = f'{target} already taken by {used[target][0]}'
                target = None
            if target:
                if target in used:
                    counts['shared'] += 1
                used.setdefault(target, (name, shared))
                counts[src] += 1
                new = f'{indent}BANJO_RENUT_{kind}({target}{sep}{rest}  {TAG} Katamari {old}, {why}'
            else:
                counts['unhooked'] += 1
                new = f'{indent}BANJO_RENUT_UNHOOKED_{kind}({old}{sep}{rest}  {TAG} not hooked ({why})'
            report.append(f'{fname:12s} {name:48s} {old} -> {target or "-":12s} {why}')
            if new != line:
                lines[k] = new
                changed = True
        if changed and not a.dry_run:
            open(path, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    out = os.path.join(MAP, 'remap_report.txt')
    open(out, 'w', encoding='utf-8').write('\n'.join(report) + '\n')
    print(counts, 'report:', out)


if __name__ == '__main__':
    main()
