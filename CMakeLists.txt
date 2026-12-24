cmake_minimum_required(VERSION 3.20)
project(PESIF VERSION 0.1.0 LANGUAGES CXX)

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
  set_tests_properties(cpp_reject_invalid_horizon PROPERTIES WILL_FAIL TRUE)
endif()
