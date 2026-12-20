# What is not exact in Plankton's Robotic Revenge, by census

Step 1's census run of the porting prompt: `tools/cg13_census.ps1` on the PC build, `cg13_level1b` (2026-12-21, 1200 s:
title, character select, intro movie, opening scene, then gameplay in the first level from about 900 s, random sticks;
the census build runs at a fraction of the plain build's speed). Keys: `--ssasr_renut_host50_census=true
--ssasr_submit_worker=true --banjo_renut_snapshot_deltas_verify=true --renut_delta_layout_guard_looks=32
--audio_channel_census=true --banjo_diag_indirect_census=...`. Step 7 decides the switches from these numbers.

## CG-13: one flush mode (BLUR_FPCR_ONE_MODE, on in the Switch build)

- 119 windows of 10 s; about 29,000-38,000 flush-mode switches a second in the game code (each an `msr fpcr` the Switch
  build leaves out). 107 windows met a denormal (at most 194 regions and 14 any-mode cold paths a second).
- The sites (24, 154,142 switches): 91.8 % at two `vmsum4fp128` (`sub_822CB1E8`, `sub_822CB0E0`) and one `vpkd3d128`
  (`sub_823757E0`), all switches into the flush mode: VMX code, which the Xenon's VMX unit runs with denormals flushed
  anyway, so the Switch's single mode gives its results. 7.9 % are `banjo::FormsSelfCheck`'s own deliberate denormals at
  start-up.
- The one scalar site: `stfs f31,0(r3)` in `sub_82265B98` (388 switches in 20 minutes). The function sets a float
  property: it looks up the key's slot (`sub_822881D8`) and stores the caller's float there. A denormal argument is
  stored as 0 in the flush mode. A value below 1.2e-38 and 0 give the same result in any product or sum the game makes
  of a property; only a division by it would differ, and a property that small is a value that has decayed. Judged
  harmless: **the one flush mode stays on.**

## The relaxed floats and the float copies' flush

- "denormal singles through float copies": 6,043 (cumulative). Not 0, so the float copies' flush (step 7 h) stays
  **off** for this game.
- Single operations with an input that is not a single: 204 of 1.97 billion; the relaxed result against the exact one:
  36 within one ulp, 0 more than one ulp, 0 NaN or infinite where the exact one is finite (step 7 g).
- near-exact #57 / #34: single-object waits that succeeded 133.5 M, polls with a zero timeout 122.4 M, of them timed out
  (then a yield) 41,680.

## The delta chain

- Delta layout guard: 32 clean looks (4,096 marked groups, 1,549 changed, every change marked), retired. The device
  layout of step 3 (Watch Dogs' XDK 21256 one) holds.
- host50 census: about 11,000-12,000 deltas a second, 4.5 chunks marked and compared a delta, marks checked 43-48 times,
  0 misses; 55 constant groups dirty a delta, 92 % the same as the shadow.
- Device snapshots: 111,594 draws, 632 bytes kept a draw (the device is 13,088); 13,491 Begin*Vertices draws narrowed to
  their shaders' float constants, 13,496 checked on the render thread, 0 drawn with other shaders. The submit worker
  finished every staged delta. This build's log has no line in the "verify: N draws checked, N differ" form, so the
  snapshot verify's own count is not recorded here.

## The calls

- r1 mirror checked after 11.4 billion calls: 0 differences. Stack forwards checked against the real load: 264.6 M,
  0 differences. Call reload forwards and the generated-code self-checks: 0 differences (verify_natives1 too).
- Indirect calls: 1.12 M a second, 1,802 sites, 1,534 always to one target, 91.2 % of the calls to their site's most
  frequent target. `tools/indirect_promotions.py` made app/indirect_promotions.txt (256 sites, 89.5 % of the calls caught;
  33 with two or three targets), `tools/indirect_no_cache.py` app/indirect_no_cache.txt (14 polymorphic sites). Both
  take effect at the next code generation; each promotion is guarded.
- Calls from the title into the two modules (targets 0x88xxxxxx: global.xex's functions and lvloader's) are outside the
  title's dispatch range, so each goes through `ResolveIndirectFunction`. The census names each such target once
  (app/src/cpu/banjo_codegen_checks.cpp; it was every call, 100 MB of log in 20 minutes).

## The audio

- Channels with sound in 3,754 frames (speaker config 00010001): FL 1877, FR 1877, C 0, LFE 0, RL 1877, RR 1877. The game
  fills the four corners, not the centre or LFE (step 5's stereo check, first half; the second half, audio_speaker_config
  = 1, is a run of its own).

## The threading keys (ports 401-404; step 7 k)

- Handle lookups 228,646 a second (750 found the lock taken), critical-section waits 6,838, mutant waits 102,884;
  PulseEvent and SignalObjectAndWait on an event 0.
- The script's verdict, census fine for: `kernel_handle_lookup_striped`, `kernel_critsec_direct_futex`,
  `thread_mutant_acquire_fast`. Each is turned on in the toml only after its own check run with it on is clean (PC, then
  Ryujinx).
