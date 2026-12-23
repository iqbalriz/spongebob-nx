<p align=center><img src="docs/icon.jpg" width=256 alt=""></p>

<h1 align=center>spongebob-nx</h1>

<p align=center>SpongeBob SquarePants: Plankton's Robotic Revenge (Xbox 360) on the Nintendo Switch, as homebrew.<br>
Version 1.0.1 by Iqbalriz.</p>

## Install

Use the web installer with your own copy of the game (the disc, as an `.iso` or its extracted folder):
**https://iqbalriz.github.io/spongebob-nx-installer/**

It makes the whole `switch/spongebob-nx/` folder for your SD card, in your browser: nothing is uploaded. The NRO alone
is on the [releases page](https://github.com/iqbalriz/spongebob-nx/releases), for updating an installed copy.

Updating from 1.0.0: 1.0.1 has the same NRO, with more of the shaders compiled on the page instead of while you play.
Build the zip on the page again (untick the movie re-encoding: you will not copy those) and copy only
`deko3d_shaders.bin` over the one in your `switch/spongebob-nx/`.

## Features

- The game recompiled for the Switch: its executable and both of its code modules (`global.xex`, `lvloader.xex`).
- A native Switch renderer (Renut on deko3d): the 3D image at 1280x720 handheld and docked, up to 60 frames a second
  by default. MSAA and SMAA are there, off by default: the Xbox 360 shows no anti-aliasing.
- Local co-op for up to 4 players, as on the Xbox 360 (players drop in with their own pads or Joy-Cons).
- The release NRO built with profile-guided and link-time optimisation (PGO + LTO), trained on the console: in a
  console A/B it ran the levels 4 % faster than the plain build, with its render thread 43 % lighter. A few heavy
  scenes still dip below 60 (about 49 fps): there the game's own logic thread is the limit.
- The game menu (hold A+B+X+Y+L+R): language, frame cap, resolution for each mode, MSAA and SMAA, brightness, rumble,
  the button layout, sideways Joy-Cons and the menu's own look.
- Smaller on the SD card: the movies as H.265 (played by the Switch's video hardware) when the installer re-encodes
  them, and the level data packed with LZ4. The sound is FMOD's XMA, already compressed, and stays as it is.
- The shaders made from your own copy by the installer, with every recorded pipeline compiled ahead, so the game does
  not stop for a new shader.

## Building

This repository holds no game files: the build makes the recompiled code and the shaders from your own copy.
See [docs/building.md](docs/building.md) (the base's build, which this port follows); every finding of this port is in
[docs/spongebob-notes.md](docs/spongebob-notes.md), what is not exact and why in
[docs/spongebob-near-exact.md](docs/spongebob-near-exact.md), and its day-by-day log in
[docs/progress-log.md](docs/progress-log.md).

## Credits

- **Iqbalriz**: this port.
- **ChanseyIsTheBest**: the base it is built on,
  [renut_nx_ultimate_base](https://github.com/ChanseyIsTheBest/renut_nx_ultimate_base), and the ports whose fixes and
  tools it carries ([docs/ultimate-fixes.md](docs/ultimate-fixes.md)), among them
  [pgr4-nx](https://github.com/ChanseyIsTheBest/pgr4-nx) and blur-nx (the Bink movie hook and its H.265 path),
  watchdogs-nx (the Direct3D device layout of this XDK) and
  [pgr3-nx](https://github.com/ChanseyIsTheBest/pgr3-nx) (the installer's shaders and README).
- **reNut and [masterspike52](https://github.com/masterspike52/reNut)**: Renut's Direct3D-level renderer (reused with
  its author's permission).
- **[Tom Clay](https://github.com/rexglue/rexglue-sdk)**: the ReXGlue SDK, built on the work of the
  **[Xenia](https://xenia.jp)** team.
- **renut-nx**, **sa2-nx**, **NetherSX2_nx**, **battd_nx** and the **bejeweled3-nx** / **zuma** ports, whose fixes the
  base carries.
- **[StevensND](https://github.com/StevensND/nfsmw-nx)**, **[nebadasSwifty](https://github.com/nebadasSwifty/masseffect-nx)**,
  **[hedge-dev](https://github.com/hedge-dev/XenosRecomp)**, **[plume](https://github.com/renderbag/plume)**,
  **[deko3d](https://github.com/devkitPro/deko3d)** and **[uam](https://github.com/devkitPro/uam)** by fincs,
  **[devkitPro](https://devkitpro.org)**, **[switchbrew](https://github.com/switchbrew/libnx)**,
  **[KhronosGroup](https://github.com/KhronosGroup/SPIRV-Cross)**, **[FFmpeg](https://ffmpeg.org)**, and the other
  libraries in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Legal

No affiliation with Nickelodeon, Viacom, Activision, Behaviour Interactive, Microsoft or Nintendo. SpongeBob
SquarePants is a trademark of Viacom International. You must provide your own legally obtained copy of the game.
Running homebrew requires custom firmware, which violates Nintendo's terms of service and can get a console banned.

The source code is under the GPL-3.0 License ([LICENSE](LICENSE)), like the ports it builds on; the SDK keeps its
BSD-3-Clause license ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
