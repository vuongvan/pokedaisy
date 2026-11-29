/* The Switch build's calls into libnx (switch_host.c), apart from the host so <switch.h>'s names stay out of main.c.
 * Only the program's own business: where it is, starting itself again, and the applet it runs in. Nothing here reads
 * the console's system files, keys or titles (docs/plans/switch-port.md's legal rules). */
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

#endif
