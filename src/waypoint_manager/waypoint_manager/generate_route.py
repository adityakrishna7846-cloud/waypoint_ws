import csv
import os
import requests

# -----------------------------------------------------------------------------
# DEFINE MISSION ENDPOINTS (Format: Latitude, Longitude)
# -----------------------------------------------------------------------------
START_LAT, START_LON = 22.611273, 75.677240  # Point A
END_LAT, END_LON = 22.573949, 75.646791   # Point B

def generate_osrm_route():
    print("Connecting to public OSRM engine...")
    
    # CRITICAL: OSRM URL format strictly expects [Longitude,Latitude] ordering!
    url = (
        f"http://router.project-osrm.org/route/v1/driving/"
        f"{START_LON},{START_LAT};{END_LON},{END_LAT}"
        f"?overview=full&geometries=geojson"
    )
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"Network error: Failed to reach OSRM routing server. Details: {e}")
        return

    if "routes" not in data or not data["routes"]:
        print("Routing error: No valid drivable path found between those points.")
        return

    # Extract the high-density array of [lon, lat] coordinate pairs along the roads
    geojson_coordinates = data["routes"][0]["geometry"]["coordinates"]
    
    waypoints = []
    for lon, lat in geojson_coordinates:
        waypoints.append({
            "latitude": lat,
            "longitude": lon,
            "altitude": 0.0  # Safe default baseline metric
        })

    # Target path inside your package configuration directory
    csv_path = os.path.expanduser(
        "~/waypoint_ws/src/waypoint_manager/waypoint_manager/config/route.csv"
    )
    
    # Build directory structure if it's missing
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)

    # Overwrite route.csv with the new coordinates
    with open(csv_path, mode='w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["latitude", "longitude", "altitude"])
        writer.writeheader()
        writer.writerows(waypoints)

    print(f"\nSuccess! Generated {len(waypoints)} highly dense road waypoints.")
    print(f"File updated at: {csv_path}")

if __name__ == "__main__":
    generate_osrm_route()