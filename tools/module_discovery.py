#!/usr/bin/env python3
"""spongebob-nx (2026-12-20): tools/pointer_fixpoint.py and tools/gap_sweep.py on one of the game's other modules.

Both tools know only the main module: its image at 0x82000000, app/generated, app/overrides.toml, config/renut_funcs.toml
and assets/default.xex. A module (a [[modules]] entry of app/renut_manifest.toml) has its own image dump
(out/renut_image.<name>.bin), image base, generated folder (app/generated/<name>), function files (app/config/<name>/)
and XEX. This sets those in the tools' module before their main() runs; everything else is theirs, unchanged (the
scratch codegen, the classification, the overrides' form, the full codegen after each pass).

  python tools/module_discovery.py <name> <hex image base> <xex path under app/> pointer|gap [--dry-run]
  python tools/module_discovery.py global 0x88200000 assets/sponge/global/global.xex pointer
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
APP = os.path.join(ROOT, 'app')
sys.path.insert(0, TOOLS)


def configure(pf, name, base, xex):
    pf.GEN = os.path.join(APP, 'generated', name)
    pf.OVERRIDES = os.path.join(APP, 'config', name, 'overrides.toml')
    pf.IMAGE_BASE = base
    funcs = os.path.join(APP, 'config', name, 'renut_funcs.toml')
    xex_abs = os.path.realpath(os.path.join(APP, xex)).replace('\\', '/')

    def scratch_codegen(rexglue, d, candidates):
        # pointer_fixpoint.scratch_codegen with the module's files and XEX.
        import re
        import subprocess
        entries, declared = [], set()
        for path in (funcs, pf.OVERRIDES):
            if os.path.exists(path):
                text = open(path).read()
                m = re.search(r'^\[functions\]\s*$', text, re.M)
                if m:
                    entries.append(text[m.end():])
                    declared.update(int(x, 16) for x in
                                    re.findall(r'^\s*"0x([0-9A-Fa-f]{1,8})"\s*=', text[m.end():], re.M))
        body = ''.join(f'"0x{a:08X}" = {{ }}\n' for a in sorted(candidates) if a not in declared)
        open(os.path.join(d, 'overrides.toml'), 'w').write('[functions]\n' + body + '\n'.join(entries))
        man = ('[project]\nsdk_version = "0.10.0"\nname = "renut"\n\n[entrypoint]\n'
               f'file_path = "{xex_abs}"\nout_directory_path = "gen"\nincludes = ["overrides.toml"]\n')
        open(os.path.join(d, 'renut_manifest.toml'), 'w').write(man)
        log = os.path.join(d, 'codegen.log')
        with open(log, 'w') as f:
            subprocess.run([rexglue, '--force', 'codegen', 'renut_manifest.toml'], cwd=d, stdout=f,
                           stderr=subprocess.STDOUT)
        return os.path.join(d, 'gen'), log

    pf.scratch_codegen = scratch_codegen


def main():
    if len(sys.argv) < 5 or sys.argv[4] not in ('pointer', 'gap'):
        sys.exit(__doc__)
    name, base, xex, which = sys.argv[1], int(sys.argv[2], 16), sys.argv[3], sys.argv[4]
    rest = sys.argv[5:]
    image = os.path.join(ROOT, 'out', f'renut_image.{name}.bin')
    scratch = os.path.join(ROOT, 'out', f'{"ptrscan" if which == "pointer" else "gapsweep"}_{name}')
    import pointer_fixpoint as pf
    configure(pf, name, base, xex)
    sys.argv = [which, '--image', image, '--scratch', scratch] + rest
    if which == 'pointer':
        pf.main()
    else:
        import gap_sweep
        configure(gap_sweep.pf, name, base, xex)
        gap_sweep.main()


if __name__ == '__main__':
    main()
