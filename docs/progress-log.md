# spongebob-nx progress log

One line per step, newest last. Times are local (the PC's clock).

- 2026-12-20 18:4x: disc image extracted to `spongebob\game` (the XDK 21250 xex, two XexLoadImage DLLs, FMOD banks,
  Bink movies, `.360` data); repo created from renut_nx_ultimate_base 4618885d; Kane & Lynch's and Transformers'
  general fixes, the PC build environment and console tools taken over.
- 2026-12-20 18:5x-19:0x: codegen config (tail-jump targets, 266 discovered functions, one built callback,
  setjmp / longjmp); Katamari's pieces taken out; the two DLLs as manifest modules with their own discovery.
- 2026-12-20 19:2x: the CDevice layout (Watch Dogs' XDK 21256 one: alloc 0x6080, private block +128), guest data and
  game imports (commit 44207779).
- 2026-12-20 19:4x: Renut's hooks at SpongeBob's Direct3D (state tables, Kane & Lynch alignment checked by fields,
  26 by hand; the three lock functions' unused-argument forms; BlockOnFence and Resolve fixed by hand; d19c55e9).
- 2026-12-20 19:5x: audio census: every FSB5 bank is XMA (no PCM: no Opus step in the installer); the Switch tomls
  rewritten as Kane & Lynch's minimal ones; the dxc shim built; fresh codegen and post_codegen in full.
- 2026-12-20 20:0x-20:5x: the first PC build: post_codegen's image check and flush flow given a DLL module's load base
  (70eef58c), the shader scan (b06676d0), the host glslang, the delta chunk count and the modules' own check
  symbols (043ce261); one codegen + post_codegen inside the build.
- 2026-12-20 21:1x-21:3x: first boots: title screen on the emulated GPU (`boot2`) and on Renut (`renut1`); the intro
  movie's three runtime shaders captured and built in; `renut3`: **gameplay in the first level under Renut**, no draw
  skipped, 0 self-check differences.
- 2026-12-20 21:3x-21:5x: the Switch build: the modules linked into the NRO (`REXGLUE_SWITCH_LINK_MODULES`, e03d2000),
  the deko3d PC tools as Kane & Lynch's (RenderDoc 1.46's spirv-cross, uam built with MSYS2's gcc; not in the
  repository), the Switch shader cache from the PC build: `app/out/switch/renut.nro` (64 MB). The Ryujinx run waits:
  another emulator (Eden, not this port's) held the PC's memory (9.4 GB free commit, under run_ryujinx's 12 GB floor).
- 2026-12-20 22:0x-23:xx: Ryujinx: the first NRO stopped 18 s in (an access far outside the guest window). Two
  Switch-only faults of the modules linked into the NRO, neither on the PC (DLLs there):
  1. `REX_INDIRECT_SHARED`'s table `rex_targets` is one for the whole program and holds each function as an offset from
     `RexSiteAnchor`, but each linked module keeps its own anchor (`objcopy --localize-hidden`): a word one module wrote
     was read against another's anchor. The modules are built without the shared table (app/CMakeLists.txt).
  2. `RENUT_FIXED_CTX`: the title's functions take the registers from x27, but post_codegen's module runs returned before
     `fixed_ctx.py`, so the modules' code used x27 as any register and called the title's functions with a wrong
     PPCContext (`tools/fixed_ctx_check.py`: 279 module functions writing x27; wild addresses, different each run).
     post_codegen now runs `fixed_ctx.py` at the end of a module run too. Found with a temporary logging hook
     (records of the global module's thread, flushed per line) and Ryujinx's register dump (x27 held a guest address).
- 2026-12-20 23:1x-23:3x: with both fixes `tools/fixed_ctx_check.py` finds 0 functions writing x27; the Switch shader
  inputs made with `tools/switch_shaders.ps1` (343 shaders, an 880 KB GLSL package), the package on the emulator SD
  (`/switch/spongebob-nx/deko3d_glsl.bin`, as the installer will put it): `emu_switch14`, **the title menu at 80 s and
  the first level's opening at 400 s in Ryujinx**, no shader failed.
- 2026-12-21 00:xx-01:3x: step 1's census (`cg13_level1b`, 1200 s to gameplay): CG-13's sites are VMX code plus one
  float-property setter, judged harmless, so the one flush mode stays on; the rest in docs/spongebob-near-exact.md. The
  census's per-call error line for module targets now names each once (it rotated the census out of the log).
  Promotions (256 sites) and no-cache sites (14) written. Step 2: entry census none, exit reads all `twi 31` traps.
  Library natives: memcpy, memset, memmove in, 0 differences in the guard (verify_natives1); the state flush out.
- 2026-12-21 (day): promotions built and verified (verify_promo1, 900 s to gameplay: 1.66 billion promoted calls
  checked, 0 differences). Step 8: the Bink movies as H.265 (spongebob_bink_hevc.cpp, pgr4-nx's path; needs the fresh
  codegen to take the hook), shown in Ryujinx with the software decoder (emu_movies1); the .360 data as LZ4 (PC packed1
  plays the first level from the packed copy). 1.2 GB -> about 520 MB. The installer (spongebob-nx-installer): game.json,
  the Bink re-encode, the "xex" records coding, the port's chain (py, renut_hlsl, uam, bnx7); test/full_node.mjs +
  check_zip.py OK (340 shaders, 452 variants); the package with the release-shaders NRO (app/out/switch-release,
  66.9 MB) in Ryujinx (emu_pkg1): the page's GLSL and cache taken, the opening scene drawn. Coverage levels wait for a
  console pipeline list. Handoffs for the base in ../out/base-handoff-spongebob.md.
- 2026-12-21 (evening): console run1 (release package): movies on NVDEC, gameplay 59.8 fps, no crash in 6 minutes,
  but the hub showed only Mr. Krabs and stayed on its camera (Ryujinx the same). Cause: CG-13's flush mode zeroes the
  script's integer-as-float-bits slot indexes (spongebob-notes.md, "The hub's missing heroes"). app/out/switch
  configured with -DBLUR_FPCR_ONE_MODE=OFF: emu_exact2 loads all five heroes, shows them on the hub and reaches the
  first level. The release folder and the console wait for the user's word.
- 2026-12-21 (night): the release NRO with CG-13 off (app/out/switch-release, 67,447,854 bytes, sha256 e2c81039...) on
  the console: the user confirmed all five heroes on the hub and the game going on into the level; no new crash log.
  The card's pipeline_list.bin is now 208,914 bytes (the input for the coverage levels). Local co-op (up to 4
  players, drop-in: HUDPlayerJoinWidget) is not tested yet; the SDK's Switch input gives the game 4 players.
- 2026-12-21 (late): the 95 / 99 % shader levels from the console's list (cuts 0.1818 / 0.1071; 1,879 + 105
  variants); installer faaaac5 with the CG-13-off NRO; full_node + check_zip OK at both levels; the package in
  Ryujinx (emu_pkg6) to the hub with all five heroes and into the first level, its cache kept.
- 2026-12-21 (late): local co-op tested by the user on the console with 4 players: it works (players join and
  play); the frame rate drops with 4 players, as expected (not measured: logging off in the player toml).
- 2026-12-21 (night): PGO step 9 started at the user's word ("Start PGO+LTO"): the instrumented NRO
  (E:\sbpgo\build_gen.bat: BANJO_PGO=generate, LTO, in place, CG-13 off, profile folder E:/sbpgo/pgo-inplace; 93,756,462
  bytes, sha256 0d63466e...) boots in Ryujinx and writes its stream (emu_pgogen1); on the card (hash matched; the
  card's release NRO e2c81039 is the installer's release/spongebob-nx.nro). Waiting for the user's training session.
- 2026-12-22: the user's training session on the console gave one stream (banjo_pgo_1.stream, 5.3 MB, written
  00:50); merged with tools/pgo_merge.py --gen-build into E:/sbpgo/pgo-inplace (534 .gcda files, sum_max 1,108,301,824).
  The optimised NRO (E:\sbpgo\build_use.bat: BANJO_PGO=use, LTO, in place, release shaders, CG-13 off, same tree as the
  training build): 71,805,998 bytes, sha256 5dcdf69d...; pgo_profile_check 0 functions missing or changed in all three
  sources; fixed_ctx_check 45,020 functions, 0 change x27. Its LTO link warns 11 times "register of 'rex_ctx_reg' used
  for multiple global register variables" (Kane & Lynch's shipped 1.0.1 build: 107 times; the x27 check is the test).
  On the card in place of the training NRO (hash matched). Next: the console A/B against the release e2c81039.
- 2026-12-22: console A/B, PGO NRO 5dcdf69d against the release e2c81039, both solo (the user's route through the hub
  and a level, about 5 minutes each), the user's toml plus log_level "info" (out/console/ab, tools/renut_log_ab.py):
  in a level 53.4 against 51.3 fps (+4 %), render thread 1.42 against 2.49 ms a frame, GPU 7.1 against 7.3 ms;
  median game frame 17.25 against 18.25 ms, frames over 17 ms 54 against 70 %, mean 1 % low 29.0 against 27.4 fps;
  the heavy windows (under 55 fps) 49.2 against 48.8 fps: the game's own thread, which PGO hardly moves (the
  user felt no difference). No new errors. PGO NRO chosen for the installer. Putting it back on the card failed: the
  console's sys-autopilot dropped every connection after the third upload attempt (the console still pings).
- 2026-12-22: the card is back to the PGO NRO (the third upload attempt had written it: hash 5dcdf69d) and the user's
  own toml (with their renut_lsfg_mode = 0 line; hash matched). Installer 810cdb9: release files with the PGO NRO
  (manifest nro_sha256 5dcdf69d...); full_node + check_zip OK at 95 and 99, the same cache hashes as faaaac5.
- 2026-12-22: pushed at the user's word: spongebob-nx master (384a3f05) and spongebob-nx-installer master (810cdb9) to
  github.com/iqbalriz; history scanned first (no email, console address or user folder). Next: Pages on the installer,
  check_release.py on the live page, the v1.0.0 release with the PGO NRO (5dcdf69d).
- 2026-12-22: Pages on (master, root) for the installer: check_release.py on https://iqbalriz.github.io/spongebob-nx-installer/
  found 5 of 5 release files as the manifest names them. Next: the user's v1.0.0 release with the PGO NRO.
- 2026-12-22: v1.0.0 released on GitHub by the user ("spongebob-nx 1.0.0"); its spongebob-nx.nro downloaded and
  checked: 71,805,998 bytes, sha256 5dcdf69d..., the PGO NRO the installer ships.
- 2026-12-23: the installer's variant lists made again with `--raw-inputs` and `--generic` (same NRO, lists and levels,
  version still 1.0.0): 95 / 99 % 2,998 / 3,103 variants (were 1,879 / 1,984). The 95 % package in Ryujinx compiled 0
  shaders at run time, 1.0.0's 70 (all vertex shaders with raw constants). full_node and check_zip OK at both levels.
  Not tried on the console, not pushed. Details: spongebob-notes.md, "The raw vertex inputs' constants".
- 2026-12-23: 1.0.1 pushed at the user's word (installer 6f20336, port 6377495f): the variant lists above, the NRO still
  1.0.0's (5dcdf69d). The live page: version 1.0.1, check_release 5 of 5. Next: the user's v1.0.1 release on GitHub.
- 2026-12-23: v1.0.1 released on GitHub by the user (tag at c354936a, latest); its spongebob-nx.nro downloaded and checked:
  71,805,998 bytes, sha256 5dcdf69d..., the NRO the installer ships.
