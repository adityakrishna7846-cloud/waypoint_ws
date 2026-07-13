import threading
import requests
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseArray, Pose
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from coordinate_converter import CoordinateConverter

# 1. Framework Initialization & Instances
app = FastAPI()
converter = CoordinateConverter()
ros_node_instance = None 

class DirectRoutePayload(BaseModel):
    start_lat: float
    start_lon: float
    end_lat: float
    end_lon: float

@app.post("/generate_route")
async def generate_route_path(payload: DirectRoutePayload):
    global ros_node_instance
    if ros_node_instance is None:
        raise HTTPException(status_code=503, detail="ROS 2 Bridge Node not active yet")

    # Step A: Hit the local OSRM routing server matrix directly using the raw coordinate pairs
    osrm_url = f"https://router.project-osrm.org/route/v1/driving/{payload.start_lon},{payload.start_lat};{payload.end_lon},{payload.end_lat}?overview=full&geometries=geojson"
    try:
        response = requests.get(osrm_url, timeout=5.0).json()
        if response.get("code") != "Ok":
            raise HTTPException(status_code=400, detail="OSRM failed to find a valid driving path between coordinates")
        
        # Extract the continuous sequence of road waypoints [[lon1, lat1], [lon2, lat2], ...]
        road_nodes = response["routes"][0]["geometry"]["coordinates"]
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"OSRM engine communication failure: {str(e)}")

    # Step B: Transform every point along that path array from GPS into local metric poses
    processed_poses = []
    for lon, lat in road_nodes:
        x, y = converter.gps_to_meters(lat, lon)
        
        pose = Pose()
        pose.position.x = x
        pose.position.y = y
        pose.position.z = 0.0
        pose.orientation.w = 1.0  # Default facing alignment scalar
        processed_poses.append(pose)

    # Step C: Publish the full point string directly to the vehicle navigation stack
    ros_node_instance.publish_route_array(processed_poses)
    
    return {
        "status": "ROUTE_DISPATCHED",
        "total_metric_waypoints": len(processed_poses),
        "start_xy": [processed_poses[0].position.x, processed_poses[0].position.y],
        "end_xy": [processed_poses[-1].position.x, processed_poses[-1].position.y]
    }


# 2. Native ROS 2 Execution Wrapper
class WaypointManagerNode(Node):
    def __init__(self):
        super().__init__('waypoint_manager')
        self.route_pub = self.create_publisher(
            PoseArray, 
            '/planning/mission_planning/route_points', 
            10
        )
        self.get_logger().info("Direct Point-to-Point Waypoint Bridge online. Awaiting coordinates...")

    def publish_route_array(self, poses_list):
        msg = PoseArray()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'map'  # Georeferenced Cartesian tracking map frame
        msg.poses = poses_list
        
        self.route_pub.publish(msg)
        self.get_logger().info(f"Broadcasted path track array with {len(poses_list)} nodes directly to Autoware!")


# 3. Parallel Running Context Setup
def launch_web_server():
    uvicorn.run(app, host="0.0.0.0", port=5000, log_level="warning")

def main(args=None):
    global ros_node_instance
    rclpy.init(args=args)
    
    # Run the web listener loop asynchronously completely out of the way of rclpy
    threading.Thread(target=launch_web_server, daemon=True).start()
    
    ros_node_instance = WaypointManagerNode()
    try:
        rclpy.spin(ros_node_instance)
    except KeyboardInterrupt:
        pass
    finally:
        ros_node_instance.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()