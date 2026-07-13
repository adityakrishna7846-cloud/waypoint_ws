# Waypoint Manager (Autoware.Universe Web Bridge)

A native ROS 2 node (`rclpy`) that bridges a web interface with the Autoware.Universe mission planning stack. It wraps an asynchronous FastAPI server alongside a standard ROS 2 executor loop to ingest external coordinates and translate them directly into native Autoware goals.

## Core Features
- **FastAPI Web Server:** Listens on port `5000` for target coordinate payloads.
- **Dynamic Conversion Engine:** Converts spherical GPS (Latitude/Longitude) degrees into flat metrics ($X, Y$) utilizing spatial projection (`pyproj`).
- **Native Autoware Alignment:** Publishes a standard `geometry_msgs/msg/PoseStamped` payload straight to the active routing engine.

## Prerequisites & Architecture Alignment
Before executing the bridge node, you must ensure that your spatial coordinate conversion parameters perfectly align with the local flat grid origin utilized by the active HD map configuration on the bench machine.

Verify the map configuration by running:
```bash
ros2 topic echo /map/map_projector_info --once