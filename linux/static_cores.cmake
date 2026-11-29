# POCKET_STATIC_CORES: the mGBA core built as one object (libretro/'s PD_CORE_OBJECT) and linked into the host, the way
# the Switch's .nro has to (no dynamic loader there; docs/plans/switch-port.md). The core is built as its own CMake
# project with this build's toolchain, as it is for every other host, and only its retro_* entry points are global.
include(ExternalProject)
set(PD_CORE_BIN ${CMAKE_BINARY_DIR}/static-core)
set(PD_STATIC_CORE_OBJECT ${PD_CORE_BIN}/pokedaisy_gbc_core.o)
set(PD_CORE_ARGS -DPD_CORE_OBJECT=ON -DCMAKE_BUILD_TYPE=${CMAKE_BUILD_TYPE})
if(CMAKE_TOOLCHAIN_FILE)
  list(APPEND PD_CORE_ARGS -DCMAKE_TOOLCHAIN_FILE=${CMAKE_TOOLCHAIN_FILE})
endif()
ExternalProject_Add(pd_static_core
  SOURCE_DIR ${CMAKE_CURRENT_LIST_DIR}/../libretro
  BINARY_DIR ${PD_CORE_BIN}
  CMAKE_ARGS ${PD_CORE_ARGS}
  BUILD_COMMAND ${CMAKE_COMMAND} --build ${PD_CORE_BIN} --target pokedaisy_gbc_core
  INSTALL_COMMAND ""
  BUILD_ALWAYS ON
  BUILD_BYPRODUCTS ${PD_STATIC_CORE_OBJECT})
