from geometry_msgs.msg import PoseStamped


class GoalPublisher:

    def __init__(self, node):
        self.node = node

        self.publisher = node.create_publisher(
            PoseStamped,
            "/goal_pose",
            10
        )

    def publish(self, waypoint):

        msg = PoseStamped()

        msg.header.stamp = self.node.get_clock().now().to_msg()
        msg.header.frame_id = waypoint["frame_id"]

        msg.pose.position.x = waypoint["x"]
        msg.pose.position.y = waypoint["y"]
        msg.pose.position.z = waypoint["z"]

        # Identity quaternion
        msg.pose.orientation.x = 0.0
        msg.pose.orientation.y = 0.0
        msg.pose.orientation.z = 0.0
        msg.pose.orientation.w = 1.0

        self.publisher.publish(msg)

        self.node.get_logger().info(
            f"Published Goal: ({waypoint['x']:.2f}, {waypoint['y']:.2f})"
        )