/* switch_host.h on libnx. */
#include "switch_host.h"
#include <stdio.h>
#include <string.h>
#include <switch.h>
#include <unistd.h>

#define PD_SWITCH_DIR "sdmc:/switch/pokedaisy"
static char self[512];

void pd_switch_init(void) {
  // What the host has to work with, for the beta's reports: an applet (the Homebrew Menu from the album) gets far less
  // memory than a program started over a game.
  AppletType type = appletGetAppletType();
  u64 total = 0, used = 0;
  svcGetInfo(&total, InfoType_TotalMemorySize, CUR_PROCESS_HANDLE, 0);
  svcGetInfo(&used, InfoType_UsedMemorySize, CUR_PROCESS_HANDLE, 0);
  fprintf(stderr, "Switch: %s, %llu of %llu MB in use\n",
          type == AppletType_Application || type == AppletType_SystemApplication ? "started over a game (full memory)"
                                                                                  : "started as an applet (less memory)",
          (unsigned long long)(used >> 20), (unsigned long long)(total >> 20));
}

void pd_switch_exit(void) {
  pd_switch_boost(false);
}

/* ---- a DS game: melonDS with its recompiler, or the build without it ----
 * The recompiler's code memory is the one thing of this program that no other platform tries first, so a start with it
 * leaves a marker (DATA/ds-recompiler-starting) that only a game that got going (pd_switch_ds_running, about 10 s in)
 * or ended normally takes away. Found at the next start, that start goes without the recompiler, once; holding L while
 * starting a DS game does the same. */
static char dsMarker[1024];

bool pd_switch_ds_recompiler(const char *dataDir) {
  snprintf(dsMarker, sizeof dsMarker, "%s/ds-recompiler-starting", dataDir);
  PadState pad;
  padConfigureInput(1, HidNpadStyleSet_NpadStandard);
  padInitializeDefault(&pad);
  padUpdate(&pad);
  if (padGetButtons(&pad) & HidNpadButton_L) {
    fprintf(stderr, "DS: L held, without the recompiler this time\n");
    dsMarker[0] = 0;
    return false;
  }
  if (!access(dsMarker, F_OK)) {
    remove(dsMarker);
    fprintf(stderr, "DS: the last start with the recompiler didn't get going: without it this time\n");
    dsMarker[0] = 0;
    return false;
  }
  FILE *f = fopen(dsMarker, "wb");
  if (f)
    fclose(f);
  fprintf(stderr, "DS: with the recompiler\n");
  return true;
}

void pd_switch_ds_running(void) {
  if (dsMarker[0]) {
    remove(dsMarker);
    dsMarker[0] = 0;
  }
}

/* ---- the CPU boost while a DS game runs ----
 * The processor at 1785 MHz (the speed the console itself boosts to while a game loads) and the memory at 1600 MHz (the
 * docked speed), through the clock service: one short session per change, closed at once (the service has few, and the
 * console stops when they run out). The speeds before are put back when the game ends or the program leaves. No change
 * where the clocks are already that fast, or on a system older than 8.0.0 (no clkrst). */
static u32 cpuBefore, memBefore;
static bool boosted;

static void clock_set(PcvModuleId module, u32 fast, u32 *before, bool on) {
  ClkrstSession s;
  if (R_FAILED(clkrstOpenSession(&s, module, 3)))
    return;
  if (on) {
    u32 cur = 0;
    if (R_SUCCEEDED(clkrstGetClockRate(&s, &cur)) && cur && cur < fast && R_SUCCEEDED(clkrstSetClockRate(&s, fast))) {
      *before = cur;
      fprintf(stderr, "boost: %s %u -> %u MHz\n", module == PcvModuleId_CpuBus ? "processor" : "memory", cur / 1000000,
              fast / 1000000);
    }
  } else if (*before) {
    clkrstSetClockRate(&s, *before);
    fprintf(stderr, "boost: %s back to %u MHz\n", module == PcvModuleId_CpuBus ? "processor" : "memory",
            *before / 1000000);
    *before = 0;
  }
  clkrstCloseSession(&s);
}

void pd_switch_boost(bool on) {
  if (on == boosted || !hosversionAtLeast(8, 0, 0) || R_FAILED(clkrstInitialize()))
    return;
  boosted = on;
  clock_set(PcvModuleId_CpuBus, 1785000000u, &cpuBefore, on);
  clock_set(PcvModuleId_EMC, 1600000000u, &memBefore, on);
  clkrstExit();
}

long pd_switch_self(const char *argv0, char *out, size_t size) {
  if (argv0 && !strncmp(argv0, "sdmc:/", 6))
    snprintf(self, sizeof self, "%s", argv0);
  else
    snprintf(self, sizeof self, "%s/pokedaisy.nro", PD_SWITCH_DIR);
  return snprintf(out, size, "%s", self);
}

bool pd_switch_relaunch(const char *rom) {
  if (!envHasNextLoad() || !self[0])
    return false;
  static char args[1536];
  // The loader splits the line at spaces outside quotes: each argument is quoted, since a ROM's name may hold spaces.
  // A name with a quote in it can't be passed that way, so that game runs in this program instead.
  if (rom && strchr(rom, '"'))
    return false;
  if (rom)
    snprintf(args, sizeof args, "\"%s\" --from-list \"%s\"", self, rom);
  else
    snprintf(args, sizeof args, "\"%s\"", self);
  return R_SUCCEEDED(envSetNextLoad(self, args));
}

/* libnx's newlib declares sysconf but has none: the DS core (DSperate) asks it for the page size before mapping a ROM,
 * which switch/include/sys/mman.h then refuses, so it reads the ROM into memory. */
long sysconf(int name) {
  return name == _SC_PAGESIZE ? 4096 : -1;
}
