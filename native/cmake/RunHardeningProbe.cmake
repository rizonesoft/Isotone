# Run an MSVC STL hardening probe executable for CTest (D00 T05 §12).
#
# The probe reads past a short std::span inside a larger live array. Under _MSVC_STL_HARDENING=1,
# the out-of-bounds span check terminates the child with Windows fast-fail (STATUS_STACK_BUFFER_OVERRUN,
# 0xC0000409). Without hardening, the read stays inside the live array, prints its marker, and exits 0.
# Only an exact 0xC0000409 child termination passes; exit 0, launch failure, or any other exit code fails.

if(NOT DEFINED PROBE OR NOT EXISTS "${PROBE}")
    message(FATAL_ERROR "RunHardeningProbe: PROBE executable not found: '${PROBE}'")
endif()

execute_process(
    COMMAND "${PROBE}"
    WORKING_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}"
    RESULT_VARIABLE probe_rc
    OUTPUT_VARIABLE probe_out
    ERROR_VARIABLE probe_err
)

if(NOT probe_out STREQUAL "")
    message(STATUS "RunHardeningProbe stdout: ${probe_out}")
endif()
if(NOT probe_err STREQUAL "")
    message(STATUS "RunHardeningProbe stderr: ${probe_err}")
endif()
message(STATUS "RunHardeningProbe exit: ${probe_rc}")

string(TOLOWER "${probe_rc}" probe_rc_lower)
if(probe_rc_lower STREQUAL "exit code 0xc0000409"
   OR probe_rc_lower STREQUAL "0xc0000409"
   OR probe_rc STREQUAL "-1073740791"
   OR probe_rc STREQUAL "3221226505")
    message(STATUS "RunHardeningProbe: PASS (fast-fail 0xC0000409)")
else()
    message(FATAL_ERROR "RunHardeningProbe: FAIL (expected fast-fail 0xC0000409, got '${probe_rc}')")
endif()
