/* The Switch build's calls into libnx (switch_host.c), apart from the host so <switch.h>'s names stay out of main.c.
 * Only the program's own business: where it is, starting itself again, the applet it runs in, which DS core starts and
 * the clock boost while a DS game runs. Nothing here reads the console's system files, keys or titles
 * (docs/plans/switch-port.md's legal rules). */
#ifndef PD_SWITCH_HOST_H
#define PD_SWITCH_HOST_H

#include <stdbool.h>
#include <stddef.h>

void pd_switch_init(void);
void pd_switch_exit(void);
/* The .nro's own path into out (argv[0] from the Homebrew Menu, else the install page's folder): its length. */
long pd_switch_self(const char *argv0, char *out, size_t size);
/* Asks the Homebrew Menu's loader to start this .nro again once it returns, with the game (the list started it, so
 * its QUIT goes back to the list), or with nothing (the game list). False when the loader can't (then the caller
 * goes on in this program). */
bool pd_switch_relaunch(const char *rom);
/* A DS game is starting: true = melonDS with its recompiler (a marker in dataDir until it gets going), false = the
 * build without it (the last start with it didn't get going, or L is held). */
bool pd_switch_ds_recompiler(const char *dataDir);
/* The DS game got going, or ended normally: its marker goes. */
void pd_switch_ds_running(void);
/* The processor and memory at their boost speeds while a DS game runs (on), the speeds before put back (off). */
void pd_switch_boost(bool on);

#endif
