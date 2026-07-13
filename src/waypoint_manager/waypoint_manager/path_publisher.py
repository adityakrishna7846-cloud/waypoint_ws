import math
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped


class PathPublisher:

    def __init__(self, node):
        self.node = node
        
        # Standardized visualization topic
        self.publisher = node.create_publisher(
            Path,
            "/mission_path",
            10
        )

    def publish(self, waypoints):
        """
        Takes the converted map metric waypoints, calculates true directional
        headings along the path segments, and broadcasts a continuous 3D path.
        """
        if not waypoints:
            return

        path = Path()
        path.header.stamp = self.node.get_clock().now().to_msg()
        path.header.frame_id = "map"

        num_points = len(waypoints)

        for i in range(num_points):
            wp = waypoints[i]
            pose = PoseStamped()
            pose.header.stamp = path.header.stamp
            pose.header.frame_id = path.header.frame_id

            pose.pose.position.x = wp["x"]
            pose.pose.position.y = wp["y"]
            pose.pose.position.z = wp["z"]

            # -----------------------------------------------------------------
            # Calculate Waypoint Heading (Yaw) based on the next path node
            # -----------------------------------------------------------------
            if i < num_points - 1:
                next_wp = waypoints[i + 1]
                dx = next_wp["x"] - wp["x"]
                dy = next_wp["y"] - wp["y"]
                yaw = math.atan2(dy, dx)
            else:
                # The final terminal coordinate inherits the angle of the preceding segment
                yaw = last_yaw if i > 0 else 0.0

            last_yaw = yaw

            # -----------------------------------------------------------------
            # Convert Scalar Yaw Angle to a 3D ROS Quaternion (z, w axes orientation)
            # -----------------------------------------------------------------
            pose.pose.orientation.x = 0.0
            pose.pose.orientation.y = 0.0
            pose.pose.orientation.z = math.sin(yaw / 2.0)
            pose.pose.orientation.w = math.cos(yaw / 2.0)

            path.poses.append(pose)

        self.publisher.publish(path)
        self.node.get_logger().info(
            f"Published mission path with {len(path.poses)} oriented waypoints."
        )