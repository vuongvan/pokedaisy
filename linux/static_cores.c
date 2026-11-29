/* The cores a POCKET_STATIC_CORES host has linked in (static_dl.h): the mGBA core alone, which plays .gb, .gbc and
 * .gba there. Its entry points are the only global symbols of its object (static_cores.cmake), so naming them here
 * reaches nothing else of it. */
#define POCKET_STATIC_CORES 1
#include "libretro.h"
#include "static_dl.h"

#define PD_SYM(n) {#n, (void *)n}
static const struct pd_static_sym mgbaSyms[] = {
  PD_SYM(retro_init), PD_SYM(retro_deinit), PD_SYM(retro_api_version), PD_SYM(retro_set_environment),
  PD_SYM(retro_set_video_refresh), PD_SYM(retro_set_audio_sample), PD_SYM(retro_set_audio_sample_batch),
  PD_SYM(retro_set_input_poll), PD_SYM(retro_set_input_state), PD_SYM(retro_set_controller_port_device),
  PD_SYM(retro_get_system_info), PD_SYM(retro_get_system_av_info), PD_SYM(retro_load_game), PD_SYM(retro_unload_game),
  PD_SYM(retro_run), PD_SYM(retro_reset), PD_SYM(retro_serialize_size), PD_SYM(retro_serialize),
  PD_SYM(retro_unserialize), PD_SYM(retro_get_memory_data), PD_SYM(retro_get_memory_size), PD_SYM(retro_cheat_reset),
  PD_SYM(retro_cheat_set), {NULL, NULL},
};
const struct pd_static_core pd_static_cores[] = {
  {"pokedaisy_gbc_libretro.so", mgbaSyms},
  {NULL, NULL},
};
