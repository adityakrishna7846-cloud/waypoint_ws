import csv


class WaypointLoader:
    def __init__(self):
        self.waypoints = []

    def load_csv(self, filename):
        self.waypoints = []

        with open(filename, "r") as file:
            reader = csv.DictReader(file)

            for row in reader:
                self.waypoints.append({
                    "latitude": float(row["latitude"]),
                    "longitude": float(row["longitude"]),
                    "altitude": float(row["altitude"])
                })

        return self.waypoints