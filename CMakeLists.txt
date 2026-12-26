cmake_minimum_required(VERSION 3.20)
project(PESIF VERSION 0.3.0 LANGUAGES CXX)

add_executable(pesif-cpp main.cpp)
target_compile_features(pesif-cpp PRIVATE cxx_std_17)
set_target_properties(pesif-cpp PROPERTIES CXX_EXTENSIONS OFF)

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_options(pesif-cpp PRIVATE -Wall -Wextra -Wpedantic -Wconversion -Wshadow)
endif()

include(CTest)
if(BUILD_TESTING)
  add_test(NAME cpp_cli_smoke COMMAND pesif-cpp --years 2 --emissions 40)
  add_test(NAME cpp_reject_invalid_horizon COMMAND pesif-cpp --years 0)
  add_test(NAME cpp_reject_calendar_overflow COMMAND pesif-cpp --start-year 9999 --years 2)
  add_test(NAME cpp_reject_large_start_year COMMAND pesif-cpp --start-year 2147483647 --years 500)
  set_tests_properties(
    cpp_reject_invalid_horizon
    cpp_reject_calendar_overflow
    cpp_reject_large_start_year
    PROPERTIES WILL_FAIL TRUE
  )
endif()


# Add a cross-language regression check when a Python interpreter is available.
find_package(Python3 QUIET COMPONENTS Interpreter)
if(BUILD_TESTING AND Python3_Interpreter_FOUND)
  add_test(
    NAME cpp_python_reference_parity
    COMMAND ${CMAKE_COMMAND} -E env
      "PYTHONPATH=${CMAKE_CURRENT_SOURCE_DIR}/src"
      "${Python3_EXECUTABLE}"
      "${CMAKE_CURRENT_SOURCE_DIR}/tests/test_cpp_parity.py"
      "$<TARGET_FILE:pesif-cpp>"
  )
endif()
