# ERF build options of Tuolumne (CMake initial cache).
include(${CMAKE_CURRENT_LIST_DIR}/../erfCommon.cmake)
set(ERF_ENABLE_HIP ON CACHE BOOL "")
set(AMReX_AMD_ARCH gfx942 CACHE STRING "")
set(MPIEXEC_EXECUTABLE "flux run" CACHE STRING "")
set(MPIEXEC_NUMPROC_FLAG "-n" CACHE STRING "")
set(MPIEXEC_PREFLAGS "--exclusive --gpus-per-task=1" CACHE STRING "")
