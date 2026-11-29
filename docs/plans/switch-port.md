# PokeDaisy on a modified Nintendo Switch (homebrew)

Started 2026-11-30, the user's call: "let's be careful with it". Not released, not announced: no line in the manual,
README, website or release notes until the user decides it ships (then `docs/manual-drafts/switch.md` moves into
`docs/manual/`, with the `legal.md` lines below).

## What it is

`pokedaisy.nro`: the Linux host (`linux/main.c`, an SDL2 libretro frontend) built with devkitPro's devkitA64 and libnx,
run from the Homebrew Menu. It plays Game Boy, Game Boy Color and Game Boy Advance ROMs with the companion, HUD, quick
menu, FLY / PC and EXPAND, and DS games on the DSperate core with the DS companion, exactly as the Linux build does,
because those are the cores' own.

How it differs from Linux:

- **The cores are linked in, not loaded.** A `.nro` is one static program with no dynamic loader. Each core (mGBA's,
  `libretro/`, and the DS one, `linux/libretro-ds`) is built as one relocatable object (`libretro/core_object.cmake`:
  `ld -r` over its archives as its `.so` would link them, every global made local but its entry points and the C++
  standard library's instantiations, then the entry points renamed `pd_gbc_retro_*` / `pd_ds_retro_*`), the static
  twin of the `.so`'s version script: each keeps its emulator and its copy of `3ds/core` to itself, and the two
  cores' `retro_init` never meet. The DS core's C++ is built with `-fno-gnu-unique` (objcopy can't make GNU unique
  symbols local). `linux/static_dl.h` stands in for `dlfcn.h`: `dlopen` knows each linked core by its file name and
  `dlsym` looks the entry points up in a table (`linux/static_cores.c`).
- **mGBA plays `.gba` too.** armGBA's recompiler would need the Switch's code-memory calls (JIT), so `.gba` goes to
  the mGBA core, which runs GBA games already (mGBA is `pd_backend.h`'s default backend). GameCube / Wii and PC games
  are left out.
- **DS games on DSperate without its recompiler** (2026-11-30, the user's call). DSperate's JIT maps executable memory
  (`mmap` RWX) and its fast memory path maps guest RAM from a `memfd` and catches faults with `SIGSEGV`; libnx gives
  homebrew none of those. Built with `DSPERATE_JIT=OFF` (which also leaves fast memory off), it runs on its
  interpreter. Two stand-in headers answer the rest (`switch/include/`): `sys/mman.h` (an anonymous block from the
  heap, a file mapping refused so DSperate reads the ROM into memory, as it does on a filesystem that can't map) and
  `sys/auxv.h` (no AES instructions reported: the plain C cipher); `_GNU_SOURCE` uncovers newlib's POSIX names, and
  `linux/switch_host.c` gives libnx the `sysconf` it lacks. Memory: both page tables are allocated outright (2 x 16 MB,
  Linux only backs what's touched) and the ROM sits in memory (Platinum / HeartGold 128 MB), so a DS game in applet
  mode (~440 MB) is the tightest case to watch.
- **The interpreter's speed on the Switch's CPU is the open question.** Linux checks prove the path, not the speed. If
  DS games run slow, step 7 is the recompiler on libnx's own JIT API (`jitCreate`: a code-memory pair, or one region
  switched between writable and executable), which needs a console to try.
- **One folder**: `sdmc:/switch/pokedaisy/` holds the `.nro` and `DATA/` (roms, saves, states, host.ini), as the
  Linux build keeps `DATA/` beside itself.
- **No network**, in this first version: no cover downloads (the Linux host runs `curl`), no web companion. It
  doesn't open a socket or start any of the console's network services.
- The screen is 1280x720 (handheld) or 1920x1080 (docked), the core told so through `pokedaisy_panel` as on Linux.

## Legal rules (keep them true)

Nintendo has gone after Switch emulators (Yuzu's $2.4M settlement in 2024; GitHub anti-circumvention notices against
Ryujinx, Citron, Eden, MeloNX in February 2026 and ~400 Suyu forks on 2026-08-17) because they decrypt Switch games
with Nintendo's keys, and after piracy tools (signature patches, modchips, piracy guides). Homebrew that plays other
systems' games (RetroArch's and mGBA's own Switch builds) hasn't been reported as a target. So PokeDaisy's Switch build must stay a plain
homebrew program:

1. **It never touches Nintendo's keys, firmware or anything encrypted.** No `prod.keys`, no title keys, no reading
   the console's NAND or system titles, no decryption of any kind. It plays GB / GBC / GBA ROM files only, never a
   Switch game (`.nsp`, `.xci`, `.nca` are not opened).
2. **`.nro` only, never an `.nsp`** (a forwarder or an installable title). Installing an NSP needs signature patches,
   which is what Nintendo calls a piracy tool. We don't make, link or describe one.
3. **We don't help anyone modify a console.** No guide, no link to a CFW / modding guide, no names of exploits,
   payload injectors or patch packs, on the site, the manual, Discord posts or release notes. The install page says
   to copy the `.nro` to `sdmc:/switch/` and open it from the Homebrew Menu, and that we don't explain how to set up
   a modified console.
4. **Players are warned**: a modified console can be banned from Nintendo's online services, and Nintendo's user
   agreement (since May 2025) lets it make a modified console unusable. Modifying one is the player's own choice and
   risk.
5. **No testing on Switch emulators.** Every Switch emulator wants `prod.keys`, and without a console of our own the
   only way to get them is a download, exactly what Nintendo pursues (and the user's rule: no console keys in
   anything we do). No Switch emulator in CI either. Testing: the shared code headless on Linux (the same static-core
   build, `POCKET_STATIC_CORES`), then players with their own modified consoles on a beta, or a console the user
   owns.
6. **Our own name and art only**: "PokeDaisy", the flower icon. No Nintendo logo, no Switch-style icon or branding;
   "for Nintendo Switch" only as plain words saying what it runs on (as the site says "Nintendo DS").
7. The usual ones still hold: no games, BIOS or art bundled or linked (`legal.md`); the code under GPL v3 on GitLab;
   the `.nro` hosted on pokedaisy.com like the other downloads.

When it ships, `docs/manual/legal.md` gains:

- Nintendo Switch in the trademark sentence.
- Under "No games included": "The Nintendo Switch build comes with no Switch firmware, keys or patches, and doesn't
  help you modify a console."
- DS games run on DSperate's own FreeBIOS and generated firmware unless the player puts their own dumps in the system
  folder, as on every other platform: no DS BIOS or firmware is bundled or linked.

## Steps

1. [x] This plan; the Switch draft page; CLAUDE.md's paragraph.
2. [x] `linux/static_dl.h` + `POCKET_STATIC_CORES` in `linux/CMakeLists.txt`: the Linux host with the mGBA core
   linked in, checked by `static-host` (`linux/test_static_host.py`) on the diagnostic ROMs, the same code path the
   Switch takes: no core file anywhere, the GB save written, a GBA game drawn by mGBA, a zipped game, a DS file turned
   away, and the core object's only defined globals `retro_*`.
3. [x] `switch/CMakeLists.txt`: `pokedaisy.nro` (2026-11-30: 13 MB, no warnings from our files) with its NACP (PokeDaisy /
   PokeDaisy / the app's versionName) and our icon (`switch/icon.jpg` from `switch/make_icon.py`). Its ELF links none
   of libnx's network, key, system-file or account services (checked with `nm`: no `socketInitialize`, `nifm*`, `spl*`,
   `es*`, `fsOpenBis*`, `setcal*`).
4. [x] The Switch host bits (`PD_SWITCH`): `DATA` beside the `.nro`, stderr into `DATA/host.log`, the whole screen,
   no web companion, no cover downloads (`library.c`'s `PD_CURL`), A/B swapped by default (devkitPro's SDL maps the
   Joy-Con by position: SDL's A is the button labelled B), every game in a fresh start of the program through the
   Homebrew Menu's loader (`pd_switch_relaunch`, as RetroArch does: the linked core's statics never carry over), and
   saves written through `pd_rename`'s Switch way (the old file steps aside as `.old` until the new one is in;
   `pd_rename_recover` brings it back after a power cut).
5. [x] CI: `switch` (the devkitA64 image pinned by digest) and `linux-static-core` (the test above), on `ci/*`, a web
   run and `dev` when their files change; never on a tag, never staged into a release.
6. [x] DS (2026-11-30): the DSperate core linked in too (`POCKET_STATIC_DS`), no recompiler. Linux checks: both core
   objects keep only their renamed entry points (and the C++ library's), the DS diagnostic cart's green screen reaches
   the window in two runs, the GB / GBA cases as before. The `.nro` is 19 MB and still links none of libnx's network,
   key, system-file or account services.
7. [ ] A beta for players with their own consoles; the FPS line and memory in applet mode vs a game's (title
   override) noted here, DS games' speed above all.
8. [ ] If DS is too slow: DSperate's recompiler on libnx's JIT API (above), needs a console.

## What the build needed

- The core: EXPAND's fault guard uses POSIX signals libnx doesn't have, so it's left out (`PK_WIDE_NO_GUARD`, as the
  3DS port does), and mGBA's `vfs-fd.c` is added by hand (mGBA adds it only for Windows and Unix).
- Not tried on hardware yet. Things to watch in the beta: speed (mGBA, not armGBA: the 3DS port's `PK_WIDE_CACHE` may
  help EXPAND there), whether the SD card really refuses a rename onto a file (the fallback works either way), the
  Joy-Con layout in handheld vs a single Joy-Con, docking while a game runs, sleep, and the Homebrew Menu's loader
  restarting us with a ROM name that has spaces.
