# POCKET_STATIC_CORES: the cores built as one object each (libretro/core_object.cmake) and linked into the host, the way
# the Switch's .nro has to (no dynamic loader there; docs/plans/switch-port.md). mGBA's (.gb / .gbc / .gba, entry points
# pd_gbc_retro_*) always, and with POCKET_STATIC_DS the DSperate one (.nds, pd_ds_retro_*), built as for the Switch: no
# recompiler, so no fast-memory mapping either (the Switch gives homebrew neither mprotect nor signals). Each core is
# built as its own CMake project with this build's toolchain, as for every other host. Sets PD_STATIC_CORE_OBJECTS and
# PD_STATIC_CORE_TARGETS.
include(ExternalProject)
set(PD_CORE_ARGS -DPD_CORE_OBJECT=ON -DCMAKE_BUILD_TYPE=${CMAKE_BUILD_TYPE} -DBUILD_TESTING=OFF)
if(CMAKE_TOOLCHAIN_FILE)
  list(APPEND PD_CORE_ARGS -DCMAKE_TOOLCHAIN_FILE=${CMAKE_TOOLCHAIN_FILE})
endif()
set(PD_GBC_BIN ${CMAKE_BINARY_DIR}/static-core)
ExternalProject_Add(pd_static_core
  SOURCE_DIR ${CMAKE_CURRENT_LIST_DIR}/../libretro
  BINARY_DIR ${PD_GBC_BIN}
  CMAKE_ARGS ${PD_CORE_ARGS}
  BUILD_COMMAND ${CMAKE_COMMAND} --build ${PD_GBC_BIN} --target pokedaisy_gbc_core
  INSTALL_COMMAND ""
  BUILD_ALWAYS ON
  BUILD_BYPRODUCTS ${PD_GBC_BIN}/pokedaisy_gbc_core.o)
set(PD_STATIC_CORE_OBJECTS ${PD_GBC_BIN}/pokedaisy_gbc_core.o)
set(PD_STATIC_CORE_TARGETS pd_static_core)

option(POCKET_STATIC_DS "With POCKET_STATIC_CORES: link the DS core (DSperate, no recompiler) in too" OFF)
if(POCKET_STATIC_DS)
  enable_language(CXX) # the DS core is C++: the host links the C++ runtime for it
  set(PD_DS_BIN ${CMAKE_BINARY_DIR}/static-ds)
  ExternalProject_Add(pd_static_ds
    SOURCE_DIR ${CMAKE_CURRENT_LIST_DIR}/libretro-ds
    BINARY_DIR ${PD_DS_BIN}
    CMAKE_ARGS ${PD_CORE_ARGS} -DDSPERATE_JIT=OFF
    BUILD_COMMAND ${CMAKE_COMMAND} --build ${PD_DS_BIN} --target pokedaisy_ds_core
    INSTALL_COMMAND ""
    BUILD_ALWAYS ON
    BUILD_BYPRODUCTS ${PD_DS_BIN}/pokedaisy_ds_core.o)
  list(APPEND PD_STATIC_CORE_OBJECTS ${PD_DS_BIN}/pokedaisy_ds_core.o)
  list(APPEND PD_STATIC_CORE_TARGETS pd_static_ds)
endif()
