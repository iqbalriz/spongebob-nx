# SpongeBob SquarePants: Plankton's Robotic Revenge port: notes

Title ID 41560900, the USA disc. Started 2026-12-20 from renut-ultimate's base (renut_nx_ultimate_base 4618885d) with
the base's `docs/porting-a-360-game-prompt.md`, as kanelynch-nx (Kane & Lynch: Dead Men) and transformers-nx were.
The game's files are never in this repository and are never distributed.

## Decisions (made without asking, as the request said)

- Short name `spongebob`; SD folder `sdmc:/switch/spongebob-nx`; the player's toml `spongebob.toml`.
- NRO author Iqbalriz, version 1.0.0, 60 fps by default (`frame_cap = "60"`), the cover as the icon (git-ignored).
- Kane & Lynch's and Transformers' general fixes taken over (the XamContentCreate outputs, LTO's `-Wa,-I`, STFS
  contiguous reads, the PC build environment and console tools); Beautiful Katamari's lists, natives, profiles,
  tomls, stage diagnostic and movie hook taken out.
- The Switch tomls (`app/spongebob_switch_defaults.toml`, `app/spongebob_switch.toml`) written as Kane & Lynch's, with
  none of Kane & Lynch's measured decisions: each comes back only after this game's own census or A/B. SMAA off in both
  modes (pixel-identical by default).
- Renut's hooks placed from Kane & Lynch's (the nearest XDK with an image and placed hooks on this PC), with Watch Dogs'
  XDK 21256 tree (`_refs/watchdogs-nx`, no image) for the device layout and the forms.

## The game (2026-12-20)

- XDK 2.0.21250 (its strings say "xdknov12"); compiler 16.0.11886, linker 10.0.11886. Direct3D is **D3D9, not
  D3D9LTCG**: every Direct3D function keeps its full argument list (unlike Kane & Lynch's specialised forms).
- Static libraries: XGRAPHC, XWMAD, XAUDIO2, XAPOBA, XMIC, XAPILIB, XNET, XMP, XMCORE, D3D9, D3DX9, LIBCPMT, QNETXA2,
  XRNSS, XRNMS, XBOXKRNL, XHV2, XPARTY, XONLINE.
- Audio through FMOD (`.fsb` FSB5 banks, `.fev` projects). Every bank is XMA (9 FSB5 files, 148 MB; the header's
  codec field 10), none PCM: so the installer has no Opus step (Kane & Lynch's Opus audio replaced PCM banks; XMA is
  already compressed and is decoded by the SDK's XMA decoder). Movies are Bink (`BIKi`, 10 files, 646 MB); data in `.360`
  files (410 files, 438 MB).
- Two more code modules, loaded with XexLoadImage (flags 0x9): `sponge/lvloader/lvloader.xex` (base 0x88000000,
  851,968 bytes; the image's "StartingLUName = lvloader") and `sponge/global/global.xex` (0x88200000, 2,949,120 bytes).

## Code generation (2026-12-20)

- The main module's config: tail-jump targets, 266 functions found by the discovery tools, one built callback
  (0x82695300), setjmp 0x825DBE90 / longjmp 0x825DBB70.
- The two DLLs are `[[modules]]` of `app/renut_manifest.toml` (the runtime matches them by guest path, with a file-name
  fallback), each with its own config (`app/renut_config_{lvloader,global}.toml`, `app/config/<name>/`). Declared by
  hand: lvloader's hand-written memcpy 0x880B1348 (its unaligned loop branches back into it) and global's two
  forwarding thunks 0x88306DB0 / 0x88306EC0. `tools/module_discovery.py` runs pointer_fixpoint and gap_sweep on a module:
  global 76 by pointers and 206 by the gap sweep, lvloader 30 by the gap sweep; built_ptr_scan found nothing more;
  switch_check: nothing truncated, wrong or missed (main 423 switches, global 27).

## Renut at SpongeBob's Direct3D (XDK 2.0.21250; 2026-12-20)

The Direct3D block runs from about 0x824E8000 to 0x82518000. Its link order differs from Kane & Lynch's: the shader and
state functions come first (0x824F0xxx), so an alignment in order needed widening and an out-of-order rule.

### The device layout (`tools/spongebob_device_offsets.py`)

The CDevice is Watch Dogs' XDK 21256 one: Direct3D_CreateDevice (sub_824FAF00) allocates 0x6080 bytes; the constructor
sub_8250B948 sets the count at +60, the XDK's qword from 0x827B6518 at +11008, the creation thread at +11016,
IsTitleProcess at +11020 and the -1 words at 21968 / 21972 / 15340; SetPixelShader / SetVertexShader store at
+13068 / +13072, SetVertexDeclaration at +12240. Kane & Lynch's 145 moved values (`// kanelynch-nx: X->Y`) were mapped
to this layout from the field votes of the paired functions (`out/renut_map/field_votes.txt`), from Watch Dogs' line
with the same shape where there is one, and by hand where neither did (each checked against SpongeBob's code):

- the private block from 10880 moves +128 (fence tag 0x2B1C, flags 0x2B3C-0x2B3F, predication 0x2B34 / 0x2B38, GPR
  allocation 0x2B28 and screen-extent mode 0x2B24, which Watch Dogs' tree had left at their old values: SpongeBob's
  SetShaderGPRAllocation sub_824F12A0 stores +11048, SetScreenExtentQueryMode sub_825034C0 +11044);
- the device's own declaration and InitializeApiState's group +384 (0x3118, 0x3130-0x3160), the snapshot 13088;
- the display mode words +436 (0x55C0-0x55CC) and +428 (0x367C-0x3684); the swap's argument +0x36DC.

Guest data: render / sampler state tables 0x827B5F60 / 0x827B6420 (every record paired with Kane & Lynch's by its
default value), the format table 0x82110688 and the full viewport 0x82134994 (Kane & Lynch's bytes, read by the
Direct3D code), the VdGlobalDevice import slot 0x82000628 (it holds the kernel variable Kane & Lynch's slot holds;
0x82000624 is the XAM device's), XPhysicalAlloc sub_824E5670's no-large-pages flag 0x82850508, the HiZ owner word
0x82850530 (CreateSurface / D3DResource_Destroy), GetCurrentThreadId sub_824E5970, XMemFree sub_821D00A8.
GetDeviceCaps is not linked (no D3DCAPS9 copy).

### The hooks (`tools/renut_hook_remap_spongebob.py`)

`tools/spongebob_hook_leads.py` gives each hook name an address from, in order, `tools/renut_hook_map_spongebob.txt`
(by hand), SpongeBob's state tables (222 render / sampler state hooks) and Kane & Lynch's placed hooks through the
alignment (`tools/d3d_align.py`, then `tools/d3d_callgraph_pairs.py`: callees, callers, windows between paired
neighbours, out-of-order candidates). Every alignment pair a hook uses was checked against the device fields it touches.
Pairs at the block's edges were wrong and are replaced by hand: Release (the alignment's sub_824F47C8 is an allocator;
SpongeBob's is the atomic sub_824FAAB0), AcquireThreadOwnership (not linked), ConstantBuffer_Unlock (not linked; the
alignment's is a fence check), BlockOnFence (sub_82505458, Kane & Lynch's word for word; the alignment's writes GPU
registers). Resolve is hooked at the public sub_82503428, whose arguments are the base form's; the internal
sub_825022D0 it calls takes two more.

Forms: this XDK keeps the first release's unused second argument of D3D_LockResource, D3D_LockSurface and
D3D_Lock2DSurface (the base's `_unused` hooks, as its note says for 21250); BeginIndexedVertices (raw, ninth argument at
sp+84), DrawIndexedVerticesUP and a called EndVertices (sub_824F92B0, the base's EndIndexedVertices hook) are linked
and bound; BeginTiling / EndTiling have Katamari's raw registers. Not linked here: Present (the game calls Swap),
the buffer creators and locks, the tessellated draw, the cube / volume getters, SetTexture_Inline, UnsetAll,
BeginRingManual. `tools/hook_arg_audit.py`: the flags left are registers passed through to a call.

## Code generation in the build; the PC build (2026-12-20)

- **Run the generator once, then post_codegen once.** The PC build runs the code generator itself when
  `app/generated/codegen.build.stamp` is missing, and appends post_codegen to it. After a codegen by hand
  (`tools/codegen.ps1`) the build's generator found every file up to date, post_codegen ran a second time over the
  processed tree, and dead_ctx_defs stopped ("still has the macros of this step after restore()"). Fix: delete the
  generator's stamps (`app/generated/codegen.stamp`, `global/` and `lvloader/codegen.stamp`, `codegen.build.stamp`) and
  let the build generate and post-process once.
- **A DLL module's load base.** global.xex's PE header keeps the linker's base 0x88000000; its XEX loads it at
  0x88200000 (the codegen's REX_IMAGE_BASE). ro_constants refused the image, and flush_mode_flow would have missed the
  module's entry point: ro_constants, ro_constants_cfg and flush_mode_flow take the base from the module's pch.
- **The modules' own check symbols.** On the PC the modules are DLLs (REXGLUE_MODULE_LIBRARY_TYPE SHARED), which cannot
  reach the exe's generated-code check counters and reporters (src/cpu/banjo_codegen_checks.cpp):
  `src/cpu/spongebob_module_checks.cpp` gives each module its own, so the checks still run in module code (their
  lines say "DIFFERENCE (module)"). Not on the Switch (the modules are linked into the NRO there).
- The narrow delta list has 40 chunks with this XDK's 13088-byte snapshot, as Watch Dogs' XDK 21256 (N&B 39).
- PC tools: the dxc shim (`tools/build_dxc_shim.bat`) and the host glslangValidator (`tools/build_glslang.bat`).

## Shaders (2026-12-20)

`tools/spongebob_shader_scan.py` (Kane & Lynch's scan over several images): 340 containers, 37 in the main image and
303 in lvloader.xex (70 vertex, 270 pixel); none in the data files. Three more are made at run time (two pixel, one
vertex, for the Bink movies: 67B7FF9B7116D42A, 5C7482DFE2C9A357, 95E97F4991D2C6F6): the first Renut run skipped the
intro movie's 290 draws for want of them, Renut captured them and the next build added them (343). The release NRO must
keep them (the installer's records: runtime-only shaders in `nro_shaders`, as Kane & Lynch).

## First boots (2026-12-20)

- lvloader.xex and global.xex load and register (632 functions in lvloader). The game asks lvloader for export ordinal
  10; lvloader exports 1-9 (its XEX export table), so the call fails as it would on the console, and nothing follows
  from it.
- `boot2` (emulated GPU, `--banjo_renderer=emulated --gpu_plugin=xenos`): the title screen.
- `renut2` / `renut3` (Renut on Vulkan, `input_script` START and A presses, then random sticks): title, the character
  select, the intro movie (Bink; black until the three runtime shaders were in), the opening scene and **gameplay** in
  the first level at 285 s, with the HUD. The generated-code self-checks: 0 differences.

## The Switch build in Ryujinx (2026-12-20)

- The NRO links the two DLL modules in (`REXGLUE_SWITCH_LINK_MODULES=ON`). Two faults only that build has (the PC loads
  the modules as DLLs), both fixed in 8b5a81cc:
  - `REX_INDIRECT_SHARED`: its table `rex_targets` is one for the program and stores each function as an offset from
    `RexSiteAnchor`, but each module keeps a local anchor (`objcopy --localize-hidden`). The modules are built with
    `-UREX_INDIRECT_SHARED` (app/CMakeLists.txt): each call site's own word, against its own module's anchor.
  - `RENUT_FIXED_CTX`: the title's functions take the PPCContext from x27; post_codegen's module runs returned before
    `fixed_ctx.py`, so the modules' code used x27 as a scratch register and called the title with a wrong context (wild
    addresses 19 s in, different each run). A module run now ends with `fixed_ctx.py`. Check every Switch build with
    `python tools/fixed_ctx_check.py app/out/switch/renut` (279 module functions writing x27 before, 0 after).
- Ryujinx's register dump and PC after an invalid access are stale (the last call boundary), and its GDB stub drops the
  connection on `continue`. A temporary logging hook writing a file flushed per line found the thread's real progress.
- The shader inputs come from `tools/switch_shaders.ps1` (343 shaders: an 880 KB GLSL package and the Switch shader
  cache). A test build loads the package from the SD, `/switch/spongebob-nx/deko3d_glsl.bin` (the installer's place);
  without it every draw is skipped and the screen is a flat colour.
- `emu_switch14` (420 s, HostMappedUnsafe): the title menu at 80 s, the first level's opening at 400 s, no shader failed.

## Calling convention (step 2; 2026-12-20)

- `tools/cc_entry_census.py` (out/cc_entry.txt): 26,084 functions, 105 read a vector register on entry (v127-v104, the
  callee-saved ones); "pointer-reached functions reading v0 or v32-v63 on entry (must be none): **none**".
- `tools/cc_exit_census.py` (out/cc_exit.txt): 7,504 indirect call sites, 3 with an EXIT_DEAD register read after the
  call, all r0 by `twi 31,r0,22` (sub_82562F68 twice, sub_8254B4F8): an unconditional trap (TO = 31), the game's
  assert, which traps whatever r0 holds. Value-independent: the exit ABI liveness stays on.

## Library natives (2026-12-20/21)

- `python tools/natives_find.py out/renut_image.bin --xdk 21250 --csv out/natives_found.csv`: 336 matches, 31 "yes"
  (instruction for instruction) and 305 "check by hand" (257 of them 10-word C++ runtime "XAudio glue" frames from PGR3's
  XDK 2099 that call PGR3's own guest addresses).
- In (hand.txt, with their hooks in localized.txt; a hand native runs only where its function's copy is used, and this
  port has no other copies yet): memcpy 825D2DD0 (N&B's 82C111C0), memset 825D3D30 (82C116F0's code, Katamari's
  827E7A40 words), memmove 825D46E0 (Bangai-O's 82424250). `verify_natives1` (PC, 900 s to gameplay, the guard on every
  call): 4.36 M, 3.29 M and 278 K calls compared, 0 differences.
- Out: the Direct3D state flush 825086E8 (N&B's 821FBC70 words): never called under Renut, whose own Direct3D hooks
  replace the game's flush, so no run shows it working.
- Not yet: the other "yes" matches whose code the base's banjo_hand_natives.h lacks (Bangai-O's shader-constant
  writers 824F0950 / 824F0A28, likely unreached under Renut as the flush is; Blur's memcpy variant 825D3258; PGR3's
  memchr, strrchr, strlen, _fpclass, round-to-even and integer classifier; PGR4's strcmp and memcmp; Katamari's C runtime
  words at 825D6850, 825D6AE0, 825DB950, 825DC160, 825E2200, 825E8C18; Beautiful Katamari's / PGR4's Direct3D ones at
  824E7C00-824E8CA0; XAudio's GetValues and glue). Each needs its namespace copied with its helpers and a guard run; the
  console guard build and the no-guard play test wait for the user's go (console runs only at the user's word).

## Smaller game files (step 8; 2026-12-21)

The game folder by kind (first 4 bytes): 10 Bink 1 movies (`BIKi`, 616 MB, MOVIES/HD: five 1280x720 for 16:9, five
640x480 for 4:3, 29.97 fps, three stereo Bink audio tracks each), 410 `.360` data packages (418 MB), 9 FMOD `FSB5`
banks (148 MB, XMA), the three executables (6.7 MB) and the disc's update packages (`$SystemUpdate`, skipped).

- **Movies, Bink to H.265** (`app/src/cpu/spongebob_bink_hevc.cpp`, pgr4-nx's path): this game's Bink library is a
  2010 build (its BINK section 8277F200-8278F7C0). Its video decode is `sub_82788B38` (r3 the frame buffers, r6 the
  frame's video data, r8 its end; four calls of the plane decode `sub_82786820`), called from `sub_82781344` and
  `sub_82781E14`. Unlike PGR3's, PGR4's and Kameo's it does not store FrameNum (Blur's does not either), so the hook
  leaves it alone. `tools/bik_hevc_pack.py` (libx265, fraction 0.22, gop 120): 616.9 MB to 183 MB (the video 563 MB
  to 104 MB; the Bink audio tracks stay). `--check` on NTSC_169_NICK: every byte outside the video data the same,
  every tag in place, PSNR every 30th frame mean 62.1 dB, lowest 52.1.
  - A new hook needs a fresh code generation: `tools/direct_calls.py` turns calls of functions without a hook into
    `__imp__` calls, and the first build (incremental) called `__imp__sub_82788B38` from both callers, past the hook.
  - PC (`packed1` / `packed2`, the packed copy): the hook reads every frame's tag (form 0: Bink has word-swapped the
    packet); the PC has no H.265 decoder, so it logs that and shows nothing for those movies.
  - Ryujinx (`emu_movies1`, `spongebob_hevc_nvdec = false`, FFmpeg's software decoder): the logos and 300 frames of
    the intro shown from H.265 into Bink's buffers with the right colours; the title menu and the opening scene
    follow. The console's NVDEC decode is not measured yet (Blur's figure: 2.9-3.2 ms a frame plus 0.5 ms copy).
- **Data, LZ4**: the `.360` packages (zlib estimate 39 %); on the PC copy `tools/lz4b_pack.py` made 368 of them
  (those of 4 KB or more) into `.360.lz4b`, and the copy's whole folder went from 574 MB (without the movies) to
  338 MB. `packed1` (PC, 700 s) plays the first level from it.
- **Sound**: FMOD FSB5 banks of XMA, already compressed (zlib: 96.5 %): kept as they are. No PCM in the game, so no
  Opus step (the installer's note says so).
- Whole folder: 1.2 GB to about 520 MB with both.

## The web installer (2026-12-21)

`spongebob-nx-installer`, from the ultimate base's installer:
- game.json: the `.360` packages LZ4, the `.xex` files as they are, the Bink movies as H.265 (pgr4-nx-installer's
  `lib/biks.js` and `wasm/bink`), the XMA sound kept.
- Shaders: 37 in default.xex (the page scans it), 303 in `sponge/lvloader/lvloader.xex` as one record of a new coding,
  `xex` (the page decodes the module as it decodes default.xex; `tools/spongebob_shader_records.py` writes the record,
  the installer's `test/xex_record_node.mjs` finds all 303 at their places), 3 made at run time built into the
  release NRO (`tools/renut_release_shaders.py --keep out/spongebob_shader_records.json`).
- The page's chain from this port: `tools/sync_from_base.py --base ../spongebob-nx` (the template's passes were the
  base's of early December), `wasm/renut_hlsl` and `wasm/uam` rebuilt (BANJO_NX = this port, EMSDK E:/tools/emsdk,
  CMAKE_BIN = VS 2022 Build Tools' CMake), `CACHE_TAG` bnx7. `test/uam_native_node.mjs`: the page's uam gives the PC
  uam.exe's DKSH byte for byte on all 343 shaders.
- Shader coverage (95 / 99 %): the emulator's pipeline list has 48 pipelines, too few to calibrate the cuts
  (`tools/predict_curve.py` with its first 75 %: 95 % never reached). The levels need a console session's
  `pipeline_list.bin`.

## The hub's missing heroes: CG-13 off (2026-12-21)

On the console and in Ryujinx the hub after the opening showed only Mr. Krabs; on the PC it shows SpongeBob, Patrick,
Sandy and Squidward with him, and the game went on from there only on the PC (the Switch stayed on the hub's
letterbox camera). The read trace (`masseffect_io_trace_record`) showed the main-menu load open all five heroes'
packages on the PC (`spngebob`, `sboutf01`, `patstar`, ... `mrkrabs`, `mkoutf01`) and only the last, `mrkrabs` and
`mkoutf01`, on the Switch.

The chain, found with temporary logs in the generated code (removed again):

- `sub_88414AF0` (global module) walks a five-slot hero roster (72 bytes a slot, from `sub_88344A60`'s table + 20)
  and loads each slot's packages. On the Switch slot 0 held Mr. Krabs and slots 1-4 were empty.
- `sub_883E0FB8` fills the roster from the script; its slot index is the script argument read by `sub_882DA730`:
  `sub_882E71F0` returns the argument in f1 (`lfs`), and `sub_882DA730` stores it with `stfs` and loads the word
  back with `lwz`. The script passes integers as float bits: 1-4 are denormal singles.
- The Switch build had CG-13 (`BLUR_FPCR_ONE_MODE`, on by default there) on: all guest float code in the flush mode,
  so `lfs` / `stfs` of a denormal give 0. Every hero went to slot 0, and the last one written stayed. The Xenon's
  scalar FPU keeps denormals, as the PC build (CG-13 off) does.

Step 1's census (`cg13_level1b`) did not show this: its sites were all in the main image, none in the global module
where the script engine is. The fix: the Switch folders are configured with `-DBLUR_FPCR_ONE_MODE=OFF` (exact float
mode, the `msr fpcr` switches back). With it Ryujinx (`emu_exact2`, 360 s with the read trace) opens all five heroes
at 29-30 s as the PC does, shows the five on the hub, and goes on into the first level with SpongeBob. The earlier
factory difference (object id 2AA9A009 got another descriptor on the Switch) was most likely the same cause.

## Shader coverage levels (2026-12-21)

The user copied the card's `pipeline_list.bin` after the console session that confirmed the hub fix (208,914 bytes,
149 pipelines, 17 of the game's 272 pixel shaders drawn: the opening, the hub and the start of the first level).
`tools/predict_curve.py` with the list's first 25 / 50 / 75 % as the sample and the whole list as the truth: 25 and
50 % never reach 99 %; 75 % reaches 95 % at score >= 0.1818 and 99 % at >= 0.1071 (Kane & Lynch's method).
`tools/deko3d_variant_predict.py` on the whole list: 3,037 pipelines. The release command, in spongebob-nx-installer
(installer faaaac5):

    python tools/make_release.py --port ../spongebob-nx --nro ../spongebob-nx/app/out/switch-release/renut.nro
      --game ../game --version 1.0.0 --records ../spongebob-nx/out/spongebob_shader_records.json
      --pipeline-list <the card's list> --predicted <predicted.txt> --coverage 95:0.1818 --coverage 99:0.1071
      --variant-arg=--shipped-only --variant-arg=--code-copy --variant-arg=4:6 --variant-arg=--res-copies
      --variant-arg=--res-odd-heights
    node test/full_node.mjs ../game OUT.zip --native-glsl=../spongebob-nx/out/deko3d_shaders/glsl_opt --reference [--coverage=99]
    python test/check_zip.py OUT.zip ../game

95 %: 1,879 variants (about 25.6 MB on the card), 99 %: 105 more (27.1 MB). Both levels pass full_node and
check_zip. The 95 % package in Ryujinx (`emu_pkg6`, 360 s): the cache read (2,221 variants), kept and grown a little
(18,683,956 -> 18,983,044 bytes), all five heroes loaded, the hub and the first level reached. The levels are only
as wide as the one session: a later, longer console session's list (merged with tools/pipeline_list_merge.py) would
make them cover more of the game.

Seen in Ryujinx (`emu_exact2`, `emu_pkg6`): a white area over the picture for a moment (a whole white
frame during a load, a white wedge over the first level at 303 s). The user saw none of it on the console (asked
2026-12-21): Ryujinx only, left alone.

### The raw vertex inputs' constants (2026-12-23)

1.0.0's variant lists lack the constants of the raw vertex inputs (ids 1430-1461 and 1470-1479,
`pgr3_gpu_raw_vertex_inputs`, on by default), so every drawn vertex shader was compiled on the console the first time.
The release command now ends with `--variant-arg=--raw-inputs=<the card's list> --variant-arg=--generic` (NRO:
E:/sbpgo/use1/renut.nro, the list ../pipeline_list.bin, out/console/pred/predicted.txt; the rest as above).

| | 1.0.0's lists | with both options |
|---|---|---|
| variants, 95 / 99 % | 1,879 / 1,984 | 2,998 / 3,103 |
| vertex lines with raw constants, 95 % list | 0 of 309 | 198 of 507 |
| `deko3d_shaders.bin`, 95 / 99 % | 18.7 / 19.0 MB | 24.8 / 25.1 MB |
| compiled at run time (95 % package, Ryujinx, 300 s) | 70, all vertex shaders with raw constants | 0 |

The 70 were 1 `uam: BLOCKING`, 24 `uam: blocking` and 40 `background` lines (the log stops the last two at 64), counted
with `s4ep2_deko3d_log_every_compile`; the cache grew by the same 70. The old package's run reached the hub's talk, the
new one's the hub's play. `emu_pkg6`'s log above shows no raw
constants at all (its toml had both enhancement switches off; whether that is why was not checked). The layouts come from the drawn pipelines: 51 vertex shaders that are only in predicted pipelines
have no known layout and may still compile on the console. `--raw-inputs` alone gives 1,894 / 1,999 variants.

## PGO + LTO (2026-12-22)

Step 9 of the base's prompt, with the tree unchanged between the training build and the final one and CG-13 off in
both. Build scripts outside the repository (a folder without spaces, for GCC's parallel LTO link):

- Training: `BANJO_PGO=generate`, `BANJO_SWITCH_LTO=ON`, in-place copies, `BANJO_PGO_DIR_IN_PLACE` its own profile
  folder, `BLUR_FPCR_ONE_MODE=OFF`; make at the end of PATH. 93.8 MB NRO.
- The user's session (solo and 4-player co-op) wrote one stream; `tools/pgo_merge.py STREAMS PROFILE --gen-build
  TRAINING.nro` merged it into 534 .gcda files.
- Final: the same options with `BANJO_PGO=use` and `BANJO_RENUT_RELEASE_SHADERS=ON`. 71.8 MB NRO (the plain release:
  67.4 MB). `tools/pgo_profile_check.py BUILD` found every function of its three sources in the profile;
  `tools/fixed_ctx_check.py BUILD/renut` (the unstripped ELF, not renut.stripped.elf) found 0 x27 changes.
- The LTO link's "register of 'rex_ctx_reg' used for multiple global register variables" warnings (11 here) are known
  from Kane & Lynch's shipped build; fixed_ctx_check is what decides.

Console A/B (2026-12-22, solo, about 5 minutes each, `tools/renut_log_ab.py`): the PGO NRO ran 53.4 fps in the
levels against the plain release's 51.3 (+4 %), its render thread 1.42 ms a frame against 2.49, the GPU the same
(7.1 / 7.3 ms). The slow scenes stay slow (49.2 against 48.8 fps): there the game's own thread takes 20-25 ms a frame
with the GPU at 7-9 ms, the kind of scene earlier ports found PGO cannot help (port-lessons: one CPU thread of game
code). The installer ships the PGO NRO.
