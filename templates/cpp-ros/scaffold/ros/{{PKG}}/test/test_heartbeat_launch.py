"""Launch test: the heartbeat node starts and publishes on /heartbeat."""

import time
import unittest

import launch
import launch_ros.actions
import launch_testing.actions
import launch_testing.asserts
import pytest
import rclpy
from std_msgs.msg import String


@pytest.mark.launch_test
def generate_test_description():
    node = launch_ros.actions.Node(
        package="{{PKG}}",
        executable="heartbeat_node",
        parameters=[{"period_ms": 50}],
    )
    return launch.LaunchDescription([node, launch_testing.actions.ReadyToTest()])


class TestHeartbeat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def test_publishes_heartbeat(self):
        node = rclpy.create_node("heartbeat_listener")
        received = []
        sub = node.create_subscription(String, "heartbeat", received.append, 10)
        try:
            deadline = time.monotonic() + 15.0
            while time.monotonic() < deadline and len(received) < 3:
                rclpy.spin_once(node, timeout_sec=0.1)
            self.assertGreaterEqual(len(received), 3, "expected at least 3 heartbeat messages")
            self.assertTrue(all(m.data.startswith("heartbeat ") for m in received))
        finally:
            node.destroy_subscription(sub)
            node.destroy_node()


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_exit_code(self, proc_info):
        launch_testing.asserts.assertExitCodes(proc_info, allowable_exit_codes=[0, -2, -15])
