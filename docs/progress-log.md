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
