cmake_minimum_required(VERSION 3.16)
project({{PKG}} VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

add_library({{PKG}} src/running_stats.cpp)
target_include_directories({{PKG}} PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)

add_executable({{PKG}}_app src/main.cpp)
target_link_libraries({{PKG}}_app PRIVATE {{PKG}})

include(CTest)
if(BUILD_TESTING)
  # Use the system GoogleTest if installed (libgtest-dev), otherwise download it.
  find_package(GTest QUIET)
  if(NOT GTest_FOUND)
    include(FetchContent)
    FetchContent_Declare(googletest
      URL https://github.com/google/googletest/archive/refs/tags/v1.15.2.tar.gz)
    set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)
    FetchContent_MakeAvailable(googletest)
  endif()
  include(GoogleTest)

  add_executable(test_running_stats tests/test_running_stats.cpp)
  target_link_libraries(test_running_stats PRIVATE {{PKG}} GTest::gtest_main)
  gtest_discover_tests(test_running_stats)
endif()
