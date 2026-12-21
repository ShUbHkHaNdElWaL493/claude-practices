---
name: ros-dev
description: ROS 2 development practices for this workspace. Use when creating or changing ROS packages, C++ or Python nodes, launch files (py/xml/yaml), URDF/xacro, YAML parameter files, msg/srv/action interfaces, package.xml/CMakeLists/setup.py, or ROS tests.
---
# ROS 2 practices (this workspace)

Global naming applies to code: `my_variable`, `myFunction`/methods, `MyClass`, `UPPER_SNAKE` constants
and enum values. ROS-facing names are snake_case (package, node, topic, service, parameter, frame,
msg/srv field). Interface *types* are PascalCase files (`RobotState.msg`, `SetMode.srv`).

## New packages
- `cd src && ros2 pkg create --build-type ament_cmake --license Apache-2.0 <pkg_name> [--dependencies rclcpp std_msgs]`
- Python: `--build-type ament_python`. Interfaces: a separate `<name>_interfaces` ament_cmake package.
- Keep the generated `ament_lint_auto` block. In CMake packages add `set(ament_cmake_uncrustify_FOUND TRUE)`
  (clang-format is our formatter). Fill in description, maintainer and license in package.xml.
- Declare every dependency in package.xml (`depend`, `exec_depend`, `test_depend`), then check with `rosdep check --from-paths src --ignore-src`.

## C++ (ament_cmake)
- Logic in a plain C++ library (`include/<pkg>/`, `src/`) with no rclcpp, so it can be unit-tested; nodes stay thin.
- Node classes derive from `rclcpp::Node`; callbacks are methods (`onTimer`, `onScan`); members snake_case.
  Declare parameters with defaults in the constructor (`declare_parameter`).
- Link with `target_link_libraries(<tgt> rclcpp::rclcpp ${std_msgs_TARGETS})` (modern targets).
- Format: clang-format (the hook does it); naming and bugs: `.clang-tidy` (checked by /check).
- Tests (CMakeLists `if(BUILD_TESTING)`):
  - unit: `find_package(ament_cmake_gtest REQUIRED)` + `ament_add_gtest(test_x test/test_x.cpp)`, link the library
  - launch smoke (one per package): `find_package(launch_testing_ament_cmake REQUIRED)` + `add_launch_test(test/test_<pkg>_launch.py TIMEOUT 60)`
  - package.xml: `<test_depend>ament_cmake_gtest</test_depend>`, `launch_testing_ament_cmake`, `launch_ros`, `rclpy`

## Python (ament_python)
- Code in `<pkg>/<pkg>/`; entry points in setup.py `console_scripts` (`'node_name = pkg.module:main'`).
- Install launch/config/urdf via `data_files` in setup.py.
- Style is set by ament_flake8 (run by `colcon test`): **single quotes**, Google import order, max 99
  columns, and the docstring rules pep257 enforces. Don't run ruff format on ROS packages.
  Functions/methods still use camelCase (`def onMessage(self, msg)`) and variables snake_case.
- Unit tests: `test/test_<module>.py` (pytest, plain functions `def testParsesEmptyScan():`), a few per module.
  Keep `test_flake8.py`, `test_pep257.py` (and `test_copyright.py` once a license header is used).

## Launch smoke test (one per package with nodes)
`test/test_<pkg>_launch.py`: a `@pytest.mark.launch_test` `generate_test_description()` that starts the
package's main node(s) (with their params YAML) plus `ReadyToTest()`; a test that waits (spin_once with a deadline, never a
fixed sleep) until the node publishes or advertises what it should; and a `post_shutdown_test` with
`launch_testing.asserts.assertExitCodes(proc_info, allowable_exit_codes=[0, -2, -15])`.

## Launch files
- Prefer Python launch (`<name>.launch.py`) for logic. XML (`.launch.xml`) and YAML are fine for simple
  composition. Install the `launch/` dir to share.
- Use `DeclareLaunchArgument` for everything configurable. Find files with `FindPackageShare`/`$(find-pkg-share pkg)`, never absolute paths.

## URDF / xacro
- The top-level model is `urdf/<robot>.urdf.xacro`; macros go in `urdf/*.xacro` (`<xacro:macro>`), dimensions
  in `<xacro:property>` or a YAML loaded with `xacro.load_yaml`. Every link needs inertial values (gazebo) and
  collision geometry; joint names `<parent>_to_<child>_joint` or `<name>_joint`, link names `<name>_link`.
- Validate: `xacro urdf/robot.urdf.xacro > /tmp/robot.urdf && check_urdf /tmp/robot.urdf`
  (tools/check_ros_files.py does this for every *.urdf / *.urdf.xacro).
- Publish with robot_state_publisher (`robot_description` = `Command(['xacro ', path])`).

## YAML parameters
- `config/<node>.yaml` with `<node_name>:` → `ros__parameters:` → keys (snake_case). Use `/**:` for all nodes.
- Every parameter in the YAML must be declared by the node with a matching type. Keep units in the key or a comment.

## Interfaces (msg/srv/action)
- File names PascalCase; fields snake_case; constants UPPER_SNAKE. Include units in comments.
- Use `rosidl_generate_interfaces` in a dedicated package; add `<member_of_group>rosidl_interface_packages</member_of_group>`.

## Before finishing
Run /check. It runs colcon build and test, clang-format, clang-tidy, and the XML/YAML/URDF checks.
