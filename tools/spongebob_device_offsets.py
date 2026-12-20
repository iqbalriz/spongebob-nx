#!/usr/bin/env python3
"""spongebob-nx (2026-12-20): moves Renut's CDevice offsets from Beautiful Katamari's layout (XDK 2.0.5632, the base's)
to SpongeBob SquarePants: Plankton's Robotic Revenge's (XDK 2.0.21250; docs/spongebob-notes.md, "The device layout").

Where the sites are: kanelynch-nx is the same base (4618885d) and tagged every device-offset site it moved
(`// kanelynch-nx: X->Y`, Katamari X -> Kane & Lynch Y, 145 lines, console-tested); this finds each such line here by
its text. K&L moved only offsets from 10944; SpongeBob's layout moves the fence and swap words from 10896 too, so the
lines here holding a Katamari value in 10864..10943 next to a device accessor are added (--scan lists them).

The value: Kane & Lynch's offset Y -> SpongeBob's by the votes of tools/d3d_field_votes.py over the paired functions
(out/renut_map/field_votes.txt: the majority value of each K&L offset), else the delta shared by the nearest voted
offsets below and above (a zone), else none (the line is listed for a hand decision). Watch Dogs' XDK 2.0.21256
constants (_refs/watchdogs-nx d3d.h) are printed beside d3d.h's for a check; SpongeBob's own code decides.

  python -I tools/spongebob_device_offsets.py [--apply] [--kl ../../kanelynch/kanelynch-nx]
Each changed line gets `// spongebob-nx: X->Z`; a line already carrying it is skipped.
"""
import argparse
import bisect
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, 'app', 'src', 'renut_engine', 'gpu')
TAG_KL = re.compile(r'\s*//\s*kanelynch-nx:\s*((?:0x[0-9A-Fa-f]+|\d+)->(?:0x[0-9A-Fa-f]+|\d+)(?:,\s*(?:0x[0-9A-Fa-f]+|\d+)->(?:0x[0-9A-Fa-f]+|\d+))*)\s*$')
TOKEN = re.compile(r'(?<![\w.])(0x[0-9A-Fa-f]+|\d+)(u?)(?![\w.])')
# K&L's shift of a Katamari offset (tools/kanelynch_device_zones_apply.py there).


def kl_shift(y):
    if y <= 10943:
        return 0
    if 11764 <= y <= 13180:
        return 8
    if 13184 <= y <= 13428:
        return 16
    if 13480 <= y <= 21560:
        return 24
    if y in (21672, 22244, 22248):
        return 28
    if y == 22264:
        return 36
    return None


def load_votes(path):
    exact = {}
    for line in open(path):
        m = re.match(r'(\d+) 0x[0-9A-F]+ -> (-?\d+) ', line)
        if m:
            exact[int(m.group(1))] = int(m.group(2))
    return exact


def g(y, exact, keys):
    """K&L offset -> SpongeBob offset, with the evidence."""
    if y in exact:
        return exact[y], 'vote'
    i = bisect.bisect_left(keys, y)
    lo = keys[i - 1] if i > 0 else None
    hi = keys[i] if i < len(keys) else None
    if lo is not None and hi is not None:
        dl, dh = exact[lo] - lo, exact[hi] - hi
        if dl == dh:
            return y + dl, f'zone {lo}..{hi} {dl:+d}'
        return None, f'between {lo} ({dl:+d}) and {hi} ({dh:+d})'
    return None, 'outside the votes'


def skeleton(line):
    cut = line.find('//')
    code = line if cut < 0 else line[:cut]
    return re.sub(r'\s+', '', TOKEN.sub('#', code))


def code_tokens(line):
    cut = line.find('//')
    code = line if cut < 0 else line[:cut]
    return [int(m.group(1), 0) for m in TOKEN.finditer(code)]


def wd_index(wd_engine, rel):
    path = os.path.join(wd_engine, rel)
    idx = {}
    if os.path.exists(path):
        for l in open(path, encoding='utf-8', errors='replace').read().splitlines():
            idx.setdefault(skeleton(l), []).append(l)
    return idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kl', default=os.path.join(ROOT, '..', '..', 'kanelynch', 'kanelynch-nx'))
    ap.add_argument('--wd', default=os.path.join(ROOT, '..', '..', '_refs', 'watchdogs-nx'))
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--override', action='append', default=[],
                    help='KATAMARI=SPONGEBOB for a value decided by hand (evidence in the notes)')
    a = ap.parse_args()
    exact = load_votes(os.path.join(ROOT, 'out', 'renut_map', 'field_votes.txt'))
    # Only K&L offsets of the device's private part with a clear vote; the low ones vote 0 (unchanged).
    exact = {k: v for k, v in exact.items() if k >= 10864 and abs(v - k) < 3000}
    keys = sorted(exact)
    hand = {int(k, 0): int(v, 0) for k, v in (o.split('=') for o in a.override)}
    kl_engine = os.path.join(a.kl, 'app', 'src', 'renut_engine', 'gpu')
    todo, unknown, missing = {}, [], []
    for dp, dn, fn in os.walk(kl_engine):
        for f in fn:
            if not f.endswith(('.h', '.cpp')):
                continue
            rel = os.path.relpath(os.path.join(dp, f), kl_engine)
            ours_path = os.path.join(ENGINE, rel)
            kl_lines = open(os.path.join(dp, f), encoding='utf-8', errors='replace').read().splitlines()
            if not os.path.exists(ours_path):
                continue
            ours = open(ours_path, encoding='utf-8', newline='').read()
            nl = '\r\n' if '\r\n' in ours else '\n'
            ours_lines = ours.split(nl)
            norm = {}
            for k, l in enumerate(ours_lines):
                norm.setdefault(re.sub(r'\s+', '', l), []).append(k)
            for l in kl_lines:
                m = TAG_KL.search(l)
                if not m:
                    continue
                pairs = [tuple(int(x, 0) for x in p.split('->')) for p in re.split(r',\s*', m.group(1))]
                base = l[:m.start()]
                for x, y in pairs:  # K&L's value back to Katamari's
                    base = re.sub(r'(?<![\w.])%s(?![\w.])' % re.escape(('0x%X' % y) if '0x' in l.lower() and ('0x%X' % y).lower() in l.lower() else str(y)),
                                  ('0x%X' % x) if ('0x%X' % y).lower() in l.lower() else str(x), base, count=1)
                ks = norm.get(re.sub(r'\s+', '', base))
                if not ks:
                    missing.append((rel, l.strip()[:110]))
                    continue
                for k in ks:
                    todo.setdefault((rel, k), []).extend(pairs)
    total = 0
    wd_engine = os.path.join(a.wd, 'app', 'src', 'renut_engine', 'gpu')
    wd_cache = {}
    disagree = []
    for (rel, k), pairs in sorted(todo.items()):
        path = os.path.join(ENGINE, rel)
        text = open(path, encoding='utf-8', newline='').read()
        nl = '\r\n' if '\r\n' in text else '\n'
        lines = text.split(nl)
        line = lines[k]
        if 'spongebob-nx:' in line:
            continue
        cut = line.find('//')
        code, comment = (line, '') if cut < 0 else (line[:cut], line[cut:])
        changes, notes = [], []
        want = {x: y for x, y in pairs}
        if rel not in wd_cache:
            wd_cache[rel] = wd_index(wd_engine, rel)
        wd_lines = wd_cache[rel].get(skeleton(line), [])
        wd_vals = {}
        if len(set(wd_lines)) == 1:
            for ours_v, wd_v in zip(code_tokens(line), code_tokens(wd_lines[0])):
                wd_vals.setdefault(ours_v, wd_v)

        def sub(m):
            tok, suffix = m.group(1), m.group(2)
            v = int(tok, 0)
            if v not in want:
                return m.group(0)
            vote, vwhy = g(want[v], exact, keys)
            if v in hand:
                new, why = hand[v], 'by hand'
            elif v in wd_vals and abs(wd_vals[v] - v) < 3000 and 10000 <= wd_vals[v] < 0x6080:
                new, why = wd_vals[v], "Watch Dogs' line"
                if vote is not None and vote != new:
                    disagree.append(f'{rel}:{k + 1} Katamari {tok}: Watch Dogs {new}, votes {vote} ({vwhy})')
                    why += f'; votes {vote} ({vwhy})'
                elif vote is not None:
                    why += ', votes agree'
            else:
                new, why = vote, vwhy
            if new is None:
                unknown.append(f'{rel}:{k + 1} Katamari {tok} (K&L {want[v]}): {why}  | {line.strip()[:100]}')
                return m.group(0)
            notes.append(f'{tok} K&L {want[v]} -> {new} ({why})')
            if new == v:
                return m.group(0)
            out = ('0x%X' % new) if tok.lower().startswith('0x') else str(new)
            changes.append(f'{tok}->{out}')
            return out + suffix
        code2 = TOKEN.sub(sub, code)
        for n in notes:
            print(f'{rel}:{k + 1}  {n}')
        if changes:
            tag = '// spongebob-nx: ' + ', '.join(changes)
            lines[k] = (code2 + comment + '  ' + tag) if comment else (code2.rstrip() + '  ' + tag)
            total += len(changes)
            if a.apply:
                open(path, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    print(f'{total} offsets {"moved" if a.apply else "to move"}')
    print(f'{len(disagree)} where Watch Dogs and the votes differ:')
    for d in disagree:
        print('  ' + d)
    print(f'{len(unknown)} without a value:')
    for u in unknown:
        print('  ' + u)
    print(f'{len(missing)} K&L lines not found here:')
    for r, l in missing:
        print(f'  {r}: {l}')


if __name__ == '__main__':
    main()
