# ERF build options of Matrix (CMake initial cache).
include(${CMAKE_CURRENT_LIST_DIR}/../erfCommon.cmake)
set(ERF_ENABLE_CUDA ON CACHE BOOL "")
set(CMAKE_CUDA_ARCHITECTURES 90 CACHE STRING "")
set(MPIEXEC_EXECUTABLE srun CACHE STRING "")
set(MPIEXEC_PREFLAGS "--exclusive --mpibind=off" CACHE STRING "")
