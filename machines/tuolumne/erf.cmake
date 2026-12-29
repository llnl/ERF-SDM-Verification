# ERF build options of Tuolumne (CMake initial cache).
include(${CMAKE_CURRENT_LIST_DIR}/../erfCommon.cmake)
set(ERF_ENABLE_HIP ON CACHE BOOL "")
set(AMReX_AMD_ARCH gfx942 CACHE STRING "")
set(MPIEXEC_EXECUTABLE "flux run" CACHE STRING "")
set(MPIEXEC_NUMPROC_FLAG "-n" CACHE STRING "")
set(MPIEXEC_PREFLAGS "--exclusive --nodes=1 --gpus-per-task=1" CACHE STRING "")
# Explicit compilers make ERF skip its Cray wrapper detection, which requires a craype-accel module.
set(CMAKE_C_COMPILER "$ENV{CC}" CACHE FILEPATH "")
set(CMAKE_CXX_COMPILER "$ENV{CXX}" CACHE FILEPATH "")
# ERF's stale-module check expects a Cray MPICH library name that the rocmcc wrappers do not use.
set(ERF_CHECK_MODULES OFF CACHE BOOL "")
