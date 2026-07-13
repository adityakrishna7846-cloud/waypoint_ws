from pyproj import Transformer

class CoordinateConverter:
    def __init__(self):
        # EPSG:4326 is standard GPS degree coordinates (Lat/Lon)
        # EPSG:32643 is UTM Zone 43N (The official metric grid frame for the Indore/Pithampur region)
        self.transformer = Transformer.from_crs("EPSG:4326", "EPSG:32643", always_xy=True)

    def gps_to_meters(self, lat, lon):
        """
        Transforms standard WGS 84 GPS Lat/Lon coordinates into localized
        Cartesian grid measurements (Easting and Northing values in meters).
        """
        # pyproj expects (longitude, latitude) arrays when always_xy is set to True
        easting, northing = self.transformer.transform(lon, lat)
        return float(easting), float(northing)