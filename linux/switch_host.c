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
  fprintf(stderr, "Switch: %s\n", type == AppletType_Application || type == AppletType_SystemApplication
                                      ? "started over a game (full memory)"
                                      : "started as an applet (less memory)");
}

void pd_switch_exit(void) {}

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
