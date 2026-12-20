cmake_minimum_required(VERSION 3.16)
project({{PKG}})

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
  set(CMAKE_CXX_STANDARD_REQUIRED ON)
endif()
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)

# Pure C++ logic: unit-tested without ROS.
add_library(${PROJECT_NAME}_core src/angles.cpp)
target_include_directories(${PROJECT_NAME}_core PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)

# Thin ROS node.
add_executable(heartbeat_node src/heartbeat_node.cpp)
target_link_libraries(heartbeat_node ${PROJECT_NAME}_core rclcpp::rclcpp ${std_msgs_TARGETS})

install(TARGETS ${PROJECT_NAME}_core
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin)
install(TARGETS heartbeat_node DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY include/ DESTINATION include)

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_angles test/test_angles.cpp)
  target_link_libraries(test_angles ${PROJECT_NAME}_core)

  find_package(launch_testing_ament_cmake REQUIRED)
  add_launch_test(test/test_heartbeat_launch.py TIMEOUT 60)
endif()

ament_package()
