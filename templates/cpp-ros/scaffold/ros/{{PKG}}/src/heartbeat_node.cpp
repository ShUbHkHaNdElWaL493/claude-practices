#include <chrono>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;

class HeartbeatNode : public rclcpp::Node {
 public:
  HeartbeatNode() : Node("heartbeat_node") {
    const auto period_ms = declare_parameter<int>("period_ms", 100);
    publisher_ = create_publisher<std_msgs::msg::String>("heartbeat", 10);
    timer_ = create_wall_timer(std::chrono::milliseconds(period_ms), [this]() {
      std_msgs::msg::String msg;
      msg.data = "heartbeat " + std::to_string(count_++);
      publisher_->publish(msg);
    });
  }

 private:
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
  rclcpp::TimerBase::SharedPtr timer_;
  std::size_t count_{0};
};

int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<HeartbeatNode>());
  rclcpp::shutdown();
  return 0;
}
