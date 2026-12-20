#!/usr/bin/env python3
"""spongebob-nx (2026-12-20): extends a list of paired Direct3D functions (reference game -> this game) through the call
graph, for the functions whose shape changed too much between two XDKs for tools/d3d_align.py (SpongeBob's XDK
2.0.21250 against Kane & Lynch's 2.0.6132: the draw, resource and device functions grew).

The library calls its own functions in the same order in both builds. For each paired function (r, t) the direct
calls (`bl`) of r and of t, in order, are aligned (difflib over tokens: a callee already paired is its pair's
identity, else its size class); the callees of equal-length matched runs pair positionally, and the callers the same
way in reverse (r's callers that are paired, their call position of r -> the same caller's call at that position in
this game). A new pair is accepted when the two sizes are within a factor of 3 and neither side is paired already; then
again until nothing new. Ambiguous claims (one function claimed for two partners in a round) are dropped and listed.

  python -I tools/d3d_callgraph_pairs.py --ref-image R --ref-gen RG --image out/renut_image.bin --gen app/generated
         --pairs out/renut_map/kl_sb_pairs.txt --out out/renut_map/kl_sb_pairs_cg.txt [--names kl_hooks.toml]

Pairs file lines: `sub_REF sub_OURS [score]` (d3d_align.py --pairs-out). The output adds lines `sub_REF sub_OURS cg:<how>`.
"""
import argparse
import bisect
import collections
import difflib
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3d_match import function_starts, functions  # noqa: E402

BASE = 0x82000000


class Prog:
    def __init__(self, image, gen):
        self.img = open(image, 'rb').read()
        self.starts = function_starts(gen)
        self.size = {}
        self.calls = {}
        callers = collections.defaultdict(list)
        sset = set(self.starts)
        for i, s in enumerate(self.starts):
            e = self.starts[i + 1] if i + 1 < len(self.starts) else s + 4
            e = min(e, s + 4 * 20000)
            self.size[s] = (e - s) // 4
            seq = []
            for a in range(s, e, 4):
                off = a - BASE
                if off + 4 > len(self.img):
                    break
                w = struct.unpack_from('>I', self.img, off)[0]
                if w >> 26 == 18 and (w & 3) == 1:  # bl
                    d = w & 0x03FFFFFC
                    if d & 0x02000000:
                        d -= 0x04000000
                    t = (a + d) & 0xFFFFFFFF
                    if t in sset:
                        seq.append(t)
                        callers[t].append((s, len(seq) - 1))
            self.calls[s] = seq
        self.callers = callers


def size_class(n):
    return 'S%d' % min(12, max(0, n.bit_length()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ref-image', required=True)
    ap.add_argument('--ref-gen', required=True)
    ap.add_argument('--image', required=True)
    ap.add_argument('--gen', required=True)
    ap.add_argument('--pairs', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--names', default=None)
    ap.add_argument('--range', default=None, help='only accept partners in this range of ours (lo:hi hex)')
    ap.add_argument('--ref-range', default=None, help='only pair reference functions in this range (lo:hi hex)')
    a = ap.parse_args()
    R = Prog(a.ref_image, a.ref_gen)
    T = Prog(a.image, a.gen)
    RT = functions(R.img, R.starts)
    TT = functions(T.img, T.starts)
    lo, hi = (int(x, 16) for x in a.range.split(':')) if a.range else (0, 1 << 32)
    rlo, rhi = (int(x, 16) for x in a.ref_range.split(':')) if a.ref_range else (0, 1 << 32)
    pairs, how = {}, {}
    for line in open(a.pairs):
        p = line.replace('sub_', '').split()
        if len(p) >= 2:
            pairs[int(p[0], 16)] = int(p[1], 16)
            how[int(p[0], 16)] = 'align ' + (p[2] if len(p) > 2 else '')
    inv = {v: k for k, v in pairs.items()}
    names = {}
    if a.names:
        names = {int(x.group(1), 16): x.group(2) for x in
                 re.finditer(r'(0x[0-9A-Fa-f]+)\s*=\s*\{\s*name\s*=\s*"([^"]+)"', open(a.names).read())}

    def ok(r, t):
        if r in pairs or t in inv or not (lo <= t < hi) or not (rlo <= r < rhi):
            return False
        sr, st = R.size.get(r, 0), T.size.get(t, 0)
        return sr and st and st <= 3 * sr + 8 and sr <= 3 * st + 8

    rounds = 0
    dropped = []
    window_round = False
    while True:
        rounds += 1
        claims = collections.defaultdict(set)
        why = {}
        for r, t in list(pairs.items()):
            cr, ct = R.calls.get(r, []), T.calls.get(t, [])
            tr = [('P%X' % pairs[c]) if c in pairs else size_class(R.size.get(c, 0)) for c in cr]
            tt = [('P%X' % c) if c in inv else size_class(T.size.get(c, 0)) for c in ct]
            sm = difflib.SequenceMatcher(None, tr, tt, autojunk=False)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op in ('equal', 'replace') and i2 - i1 == j2 - j1:
                    for k in range(i2 - i1):
                        rc, tc = cr[i1 + k], ct[j1 + k]
                        if ok(rc, tc):
                            claims[rc].add(tc)
                            why[(rc, tc)] = f'callee {i1 + k} of sub_{r:08X}/sub_{t:08X}'
        # reverse direction: an unpaired reference caller of paired functions
        for r in R.starts:
            if r in pairs or not (rlo <= r < rhi):
                continue
            cr = R.calls.get(r, [])
            known = [(i, pairs[c]) for i, c in enumerate(cr) if c in pairs]
            if len(known) < 2:
                continue
            votes = collections.Counter()
            for i, tc in known:
                for (tcaller, _) in T.callers.get(tc, []):
                    votes[tcaller] += 1
            if not votes:
                continue
            (best, n), *rest = votes.most_common(2) + [(None, 0)]
            if n >= max(2, (len(known) + 1) // 2) and (not rest or rest[0][1] < n) and ok(r, best):
                claims[r].add(best)
                why[(r, best)] = f'caller of {n} of its {len(known)} paired callees'
        # window: the link order is kept, so an unpaired reference function's partner lies between the partners of its
        # nearest paired neighbours; the best shape there (difflib over d3d_match tokens) with a clear margin.
        if window_round:
            claims.clear()
            pk = sorted(pairs)
            for r in R.starts:
                if r in pairs or not (rlo <= r < rhi) or r in claims:
                    continue
                i = bisect.bisect_left(pk, r)
                if i == 0 or i >= len(pk):
                    continue
                lo_t, hi_t = pairs[pk[i - 1]], pairs[pk[i]]
                if not lo_t < hi_t or hi_t - lo_t > 0x10000:
                    continue
                win = [t for t in T.starts if lo_t < t < hi_t and t not in inv]
                rt = RT.get(r)
                if not rt or not win:
                    continue
                # callee filter: a partner calls the partners of r's paired callees (all of them)
                need = {pairs[c] for c in R.calls.get(r, []) if c in pairs}
                tag = ''
                if need:
                    fit = [t for t in win if need <= set(T.calls.get(t, []))]
                    if fit:
                        win, tag = fit, f' calls {len(need)} paired callees'
                sc = []
                for t in win:
                    tt = TT.get(t)
                    if not tt or not (len(tt) <= 3 * len(rt) + 8 and len(rt) <= 3 * len(tt) + 8):
                        continue
                    sc.append((difflib.SequenceMatcher(None, rt, tt, autojunk=False).ratio(), t))
                sc.sort(reverse=True)
                if not sc:
                    continue
                best, t = sc[0]
                second = sc[1][0] if len(sc) > 1 else 0.0
                if (len(win) == 1 and best >= 0.3) or (best >= 0.4 and best - second >= 0.06):
                    if ok(r, t):
                        claims[r].add(t)
                        why[(r, t)] = f'window {lo_t:08X}..{hi_t:08X} ({len(win)} fns) shape {best:.2f} next {second:.2f}{tag}'
            # out of link order: anywhere in --range, the functions that call every partner of r's paired callees
            for r in R.starts:
                if r in pairs or not (rlo <= r < rhi) or r in claims or not RT.get(r):
                    continue
                need = {pairs[c] for c in R.calls.get(r, []) if c in pairs}
                if not need:
                    continue
                cand = None
                for n in need:
                    cs = {c for c, _ in T.callers.get(n, [])}
                    cand = cs if cand is None else cand & cs
                rt = RT[r]
                cand = [t for t in (cand or ()) if t not in inv and lo <= t < hi and TT.get(t)
                        and len(TT[t]) <= 3 * len(rt) + 8 and len(rt) <= 3 * len(TT[t]) + 8]
                if not cand:
                    continue
                sc = sorted(((difflib.SequenceMatcher(None, rt, TT[t], autojunk=False).ratio(), t) for t in cand),
                            reverse=True)
                best, t = sc[0]
                second = sc[1][0] if len(sc) > 1 else 0.0
                if (len(sc) == 1 and best >= 0.3) or (best >= 0.4 and best - second >= 0.1):
                    if ok(r, t):
                        claims[r].add(t)
                        why[(r, t)] = (f'out of order: calls the partners of its {len(need)} paired callees '
                                       f'({len(sc)} such), shape {best:.2f} next {second:.2f}')
        inv_claims = collections.defaultdict(set)
        for r, ts in claims.items():
            for t in ts:
                inv_claims[t].add(r)
        new = 0
        for r, ts in claims.items():
            if len(ts) != 1:
                dropped.append((r, sorted(ts)))
                continue
            t = next(iter(ts))
            if len(inv_claims[t]) != 1:
                dropped.append((r, [t]))
                continue
            pairs[r], inv[t] = t, r
            how[r] = 'cg: ' + why[(r, t)]
            new += 1
        print(f'round {rounds}{" (window)" if window_round else ""}: {new} new pairs', file=sys.stderr)
        if rounds > 60 or (not new and window_round):
            break
        window_round = not new
    with open(a.out, 'w') as f:
        for r in sorted(pairs):
            f.write(f'sub_{r:08X} sub_{pairs[r]:08X} {how[r].replace(" ", "_")}\n')
    if names:
        hit = sum(1 for r in names if r in pairs)
        print(f'{hit} of {len(names)} named reference functions paired', file=sys.stderr)
        for r in sorted(names):
            if r not in pairs:
                print(f'  unpaired {r:08X} {names[r]}', file=sys.stderr)


if __name__ == '__main__':
    main()
