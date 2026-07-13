import math
from nav_msgs.msg import Odometry

class VehicleTracker:
    def __init__(self, node):
        self.node = node
        self.x = 0.0
        self.y = 0.0
        self.z = 0.0

        # Subscribe directly to the Autoware vehicle state topic
        self.subscription = node.create_subscription(
            Odometry,
            "/localization/kinematic_state",
            self.callback,
            10
        )

    def callback(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        self.z = msg.pose.pose.position.z

    def distance_to(self, goal):
        """Calculates metric distance to the current goal pose"""
        return math.sqrt((goal["x"] - self.x)**2 + (goal["y"] - self.y)**2)