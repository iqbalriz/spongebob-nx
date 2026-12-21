#!/usr/bin/env python3
"""spongebob-nx (2026-12-22): sums up console runs' renut logs (log_level "info") for an A/B of two NROs.

    python tools/renut_log_ab.py A.log B.log ...

Per log: the whole run, the windows in a level (over 20,000 draws in 10 s: not menus or loads) and the heavy ones
among them (under 55 fps): seconds, fps, render thread and GPU ms a frame (weighted by frames); then the mean of the
windows' 1 % lows and the game thread's frame times from the frame pacing bins (a quarter ms each)."""
import re, sys
W = re.compile(r'\] \[renut\] ([0-9.]+) s: (\d+) game frames \(([0-9.]+) fps\), render thread busy ([0-9.]+) ms a frame.*?GPU ([0-9.]+) ms a frame.*?; (\d+) draws')
L = re.compile(r'frame pacing \(blur-nx, for 1 % lows\), [0-9.]+ s: (\d+) game frames, mean ([0-9.]+) ms \(([0-9.]+) fps\); 1 % low ([0-9.]+) fps')
B = re.compile(r"frame pacing's bins.*?game ([^;]*);")
for path in sys.argv[1:]:
    t = open(path, encoding='utf-8', errors='replace').read()
    w = [(float(a), int(b), float(c), float(d), float(e), int(f)) for a, b, c, d, e, f in W.findall(t)]
    lows = [float(x[3]) for x in L.findall(t)]
    # game frame-time histogram (quarter ms bins), summed
    hist = {}
    for m in B.findall(t):
        for kv in m.split():
            if ':' in kv and kv.count(':') == 1:
                k, v = kv.split(':'); hist[int(k)] = hist.get(int(k), 0) + int(v)
    play = [x for x in w if x[5] > 20000]          # in a level (many draws), not menus / loads
    def agg(xs):
        sec = sum(x[0] for x in xs); fr = sum(x[1] for x in xs)
        return sec, fr / sec, sum(x[3]*x[1] for x in xs)/fr, sum(x[4]*x[1] for x in xs)/fr
    a = agg(w); p = agg(play)
    heavy = [x for x in play if x[2] < 55]
    h = agg(heavy) if heavy else (0, 0, 0, 0)
    n = sum(hist.values()); slow = sum(v for k, v in hist.items() if k > 68)  # > 17 ms
    vs = sorted(k for k, v in hist.items() for _ in range(v)); 
    print(path.split('/')[-1])
    print('  all   %5.0f s  %5.2f fps  render %.2f  gpu %.2f' % a)
    print('  level %5.0f s  %5.2f fps  render %.2f  gpu %.2f  (%d windows)' % (p + (len(play),)))
    print('  heavy %5.0f s  %5.2f fps  render %.2f  gpu %.2f  (%d windows under 55 fps)' % (h + (len(heavy),)))
    print('  1%% low mean of windows %.1f; frames over 17 ms %.1f %%; median frame %.2f ms, p90 %.2f, p99 %.2f' % (
        sum(lows)/len(lows), 100*slow/n, vs[n//2]/4, vs[int(n*.9)]/4, vs[int(n*.99)]/4))
