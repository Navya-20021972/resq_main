def get_location_info(latitude, longitude):
    if latitude and longitude:
        return f"Detected near ({latitude}, {longitude})"
    return "Location unavailable"
