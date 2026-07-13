class WaypointQueue:

    def __init__(self):
        self._waypoints = []
        self._current_index = 0

    def load(self, waypoints):
        self._waypoints = waypoints
        self._current_index = 0

    def current(self):
        if self._current_index >= len(self._waypoints):
            return None
        return self._waypoints[self._current_index]

    def advance(self):

        if self._current_index < len(self._waypoints) - 1:
            self._current_index += 1
            return True

        # Move past the final waypoint
        self._current_index += 1
        return False
    
    def remaining(self):
        return len(self._waypoints) - self._current_index

    def current_index(self):
        return self._current_index

    def completed(self):
        return self._current_index >= len(self._waypoints)