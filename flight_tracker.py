
print("--- SCRIPT EXECUTION STARTED ---")
import requests
import json
import time
from datetime import datetime
import math
import os
import sys

# --- Configuration ---
# OpenSky Network supports anonymous access (no authentication required!)
# This is perfect for personal/hobby projects and avoids 403 errors
USE_AUTHENTICATION = os.getenv('OPENSKY_USE_AUTH', 'false').lower() == 'true'

def load_credentials():
    """Load OpenSky credentials if authentication is enabled."""
    if not USE_AUTHENTICATION:
        return None, None
    
    client_id = os.getenv('OPENSKY_CLIENT_ID')
    client_secret = os.getenv('OPENSKY_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        try:
            with open('opensky_credentials.json', 'r') as f:
                creds = json.load(f)
                client_id = creds.get('clientId') or creds.get('client_id')
                client_secret = creds.get('clientSecret') or creds.get('client_secret')
        except FileNotFoundError:
            print("Warning: Authentication enabled but credentials not found. Using anonymous access.")
            return None, None
    
    return client_id, client_secret

CLIENT_ID, CLIENT_SECRET = load_credentials()

# Location coordinates - MUST be set via environment variables
YOUR_LAT = float(os.getenv('YOUR_LAT', '0.0'))
YOUR_LON = float(os.getenv('YOUR_LON', '0.0'))
if YOUR_LAT == 0.0 or YOUR_LON == 0.0:
    print("WARNING: YOUR_LAT and YOUR_LON must be set via environment variables!")
    print("Set them in .env file or as environment variables before running.")
SEARCH_RADIUS_NM = int(os.getenv('SEARCH_RADIUS_NM', '20'))  # Increased to detect flights earlier
CHECK_INTERVAL_SECONDS = int(os.getenv('CHECK_INTERVAL_SECONDS', '10'))  # Check more frequently for low-altitude flights
START_HOUR = int(os.getenv('START_HOUR', '8'))
END_HOUR = int(os.getenv('END_HOUR', '20'))
MIN_ALTITUDE_FT = int(os.getenv('MIN_ALTITUDE_FT', '300'))  # Lowered for low-altitude approach flights
MAX_ALTITUDE_FT = int(os.getenv('MAX_ALTITUDE_FT', '2000'))  # Focus on low-altitude flights near landing

# --- Globals ---
TOKEN_URL = "https://opensky-network.org/api/auth/token"
API_URL = "https://opensky-network.org/api/states/all"
METADATA_URL = "https://opensky-network.org/api/metadata/aircraft/icao"
WEB_SERVER_URL = os.getenv('WEB_SERVER_URL', 'http://web:8000/flight')

access_token = None
recent_flights = set()
aircraft_cache = {}  # Cache for aircraft metadata

# Global flag for authentication (can be changed at runtime if auth fails)
_use_auth = USE_AUTHENTICATION

def get_access_token():
    """Fetches a new access token from the OpenSky Auth server (only if auth enabled)."""
    global access_token
    
    if not USE_AUTHENTICATION or not CLIENT_ID or not CLIENT_SECRET:
        return True  # Anonymous access, no token needed
    
    print("Requesting new OpenSky access token...")
    data = {
        'grant_type': 'client_credentials',
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET
    }
    try:
        response = requests.post(TOKEN_URL, data=data, timeout=10)
        response.raise_for_status()
        token_data = response.json()
        access_token = token_data['access_token']
        print("Successfully obtained new access token.")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Warning: Could not get access token. Falling back to anonymous access. Details: {e}")
        return False  # Fall back to anonymous

def get_bounding_box_values(lat, lon, radius_nm):
    """Calculates bounding box values for the OpenSky API query."""
    lat_rad = math.radians(lat)
    lon_rad = math.radians(lon)
    radius_rad = (radius_nm / 60.0) * (math.pi / 180.0)
    
    lat_min = math.degrees(lat_rad - radius_rad)
    lat_max = math.degrees(lat_rad + radius_rad)
    lon_min = math.degrees(lon_rad - radius_rad / math.cos(lat_rad))
    lon_max = math.degrees(lon_rad + radius_rad / math.cos(lat_rad))
    
    return lat_min, lat_max, lon_min, lon_max

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points in nautical miles using Haversine formula."""
    R = 3440.065  # Earth radius in nautical miles
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def calculate_speed(velocity_x, velocity_y):
    """Calculate ground speed from velocity components in m/s, convert to knots."""
    if velocity_x is None or velocity_y is None:
        return None
    speed_ms = math.sqrt(velocity_x**2 + velocity_y**2)
    speed_knots = speed_ms * 1.94384  # Convert m/s to knots
    return round(speed_knots)

def get_aircraft_metadata(icao24):
    """Get aircraft metadata from OpenSky API, with caching."""
    global aircraft_cache
    
    if icao24 in aircraft_cache:
        return aircraft_cache[icao24]
    
    if not access_token:
        return None
    
    try:
        url = f"{METADATA_URL}/{icao24}"
        headers = {'Authorization': f'Bearer {access_token}'}
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            metadata = response.json()
            aircraft_cache[icao24] = metadata
            return metadata
    except Exception as e:
        print(f"Error fetching aircraft metadata for {icao24}: {e}")
    
    return None

def get_flight_data():
    """Fetches flight data from the OpenSky Network API (anonymous or authenticated)."""
    global _use_auth, access_token
    
    # Try authentication if enabled, otherwise use anonymous access
    if _use_auth and CLIENT_ID and CLIENT_SECRET:
        if not access_token:
            if not get_access_token():
                print("Falling back to anonymous access...")
                _use_auth = False
    
    # Build query parameters
    lat_min, lat_max, lon_min, lon_max = get_bounding_box_values(YOUR_LAT, YOUR_LON, SEARCH_RADIUS_NM)
    params = {
        'lamin': lat_min,
        'lomin': lon_min,
        'lamax': lat_max,
        'lomax': lon_max
    }
    
    # Use authentication if available, otherwise anonymous
    headers = {}
    if _use_auth and access_token:
        headers['Authorization'] = f'Bearer {access_token}'
    
    try:
        response = requests.get(API_URL, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        parsed_aircraft = []
        if data.get('states'):
            for state in data['states']:
                # OpenSky states array structure:
                # [0] icao24, [1] callsign, [2] origin_country, [3] time_position,
                # [4] last_contact, [5] longitude, [6] latitude, [7] baro_altitude,
                # [8] on_ground, [9] velocity, [10] true_track, [11] vertical_rate,
                # [12] sensors, [13] geo_altitude, [14] squawk, [15] spi, [16] position_source
                
                icao24 = state[0].strip() if state[0] else None
                callsign = state[1].strip() if state[1] else 'N/A'
                latitude = state[6] if len(state) > 6 and state[6] else None
                longitude = state[5] if len(state) > 5 and state[5] else None
                geo_altitude_m = state[13] if len(state) > 13 and state[13] else None
                velocity = state[9] if len(state) > 9 and state[9] is not None else None
                true_track = state[10] if len(state) > 10 and state[10] is not None else None
                vertical_rate = state[11] if len(state) > 11 and state[11] is not None else None
                on_ground = state[8] if len(state) > 8 else True
                
                # Calculate distance if we have position
                distance_nm = None
                if latitude and longitude:
                    distance_nm = calculate_distance(YOUR_LAT, YOUR_LON, latitude, longitude)
                
                # Calculate speed (velocity is in m/s, convert to knots)
                speed_knots = None
                if velocity is not None and isinstance(velocity, (int, float)):
                    speed_knots = round(velocity * 1.94384)  # m/s to knots
                
                parsed_aircraft.append({
                    'icao24': icao24,
                    'callsign': callsign,
                    'origin_country': state[2] if len(state) > 2 else 'Unknown',
                    'latitude': latitude,
                    'longitude': longitude,
                    'geo_altitude_m': geo_altitude_m,
                    'on_ground': on_ground,
                    'speed_knots': speed_knots,
                    'true_track': true_track,
                    'vertical_rate': vertical_rate,
                    'distance_nm': distance_nm
                })
        return parsed_aircraft
        
    except requests.exceptions.RequestException as e:
        if hasattr(e, 'response') and e.response:
            status_code = e.response.status_code
            if status_code in [401, 403]:
                if _use_auth:
                    print("Authorization error. Falling back to anonymous access.")
                    _use_auth = False
                    access_token = None
                    # Retry with anonymous access
                    return get_flight_data()
                else:
                    print(f"Error: OpenSky API returned {status_code}. Check your query parameters.")
            else:
                print(f"Error fetching flight data from OpenSky (status {status_code}): {e}")
        else:
            print(f"Error fetching flight data from OpenSky: {e}")
    except Exception as e:
        print(f"Unexpected error parsing flight data: {e}")
    return []

def post_to_dashboard(flight_info):
    """Posts the formatted flight info to our local web server."""
    try:
        requests.post(WEB_SERVER_URL, json=flight_info, timeout=5)
        print(f"SUCCESS: Sent flight {flight_info['flight_name']} to dashboard.")
    except requests.exceptions.RequestException as e:
        print(f"Error posting to web server: {e}")

def main():
    """Main loop for the flight tracker."""
    global _use_auth
    auth_mode = "Authenticated" if _use_auth else "Anonymous (Free)"
    print(f"--- Flight Tracker Started (using OpenSky Network - {auth_mode}) ---")
    print(f"Monitoring for flights near Lat: {YOUR_LAT}, Lon: {YOUR_LON}")
    print(f"Search radius: {SEARCH_RADIUS_NM} NM (detecting flights early)")
    print(f"Altitude range: {MIN_ALTITUDE_FT}-{MAX_ALTITUDE_FT} ft (low-altitude approach flights)")
    print(f"Check interval: {CHECK_INTERVAL_SECONDS} seconds")
    if not _use_auth:
        print("Using anonymous access - no credentials needed, completely free!")
    
    while True:
        current_hour = datetime.now().hour
        if not (START_HOUR <= current_hour < END_HOUR):
            print(f"Outside of active hours ({START_HOUR}:00 - {END_HOUR}:00). Sleeping for 15 minutes.")
            time.sleep(900)
            continue

        print("\nChecking for flights...")
        aircraft_list = get_flight_data()
        
        if not aircraft_list:
            print("No aircraft found in the area.")
        else:
            found_new_flight = False
            for ac in aircraft_list:
                # Filter criteria
                if ac['on_ground']:
                    continue
                if not ac['icao24'] or ac['icao24'] in recent_flights:
                    continue
                if ac['callsign'] == 'N/A' or not ac['callsign']:
                    continue
                
                # Check altitude filter - focus on low-altitude approach flights
                altitude_ft = round(ac['geo_altitude_m'] * 3.28084) if ac['geo_altitude_m'] else 0
                if altitude_ft < MIN_ALTITUDE_FT:
                    continue
                if altitude_ft > MAX_ALTITUDE_FT:
                    continue  # Only track low-altitude flights near landing

                found_new_flight = True
                recent_flights.add(ac['icao24'])
                
                # Get aircraft metadata
                metadata = get_aircraft_metadata(ac['icao24'])
                aircraft_type = None
                aircraft_model = None
                if metadata:
                    aircraft_type = metadata.get('model') or metadata.get('type')
                    aircraft_model = metadata.get('manufacturerName', '')
                    if aircraft_model and aircraft_type:
                        aircraft_model = f"{aircraft_model} {aircraft_type}"
                    elif aircraft_type:
                        aircraft_model = aircraft_type

                # Build enriched flight info
                flight_info = {
                    "timestamp": datetime.now().isoformat(),
                    "flight_name": ac['callsign'],
                    "airline": ac['callsign'].split()[0] if ac['callsign'] else 'Unknown',
                    "from": ac.get('origin_country', 'Unknown'),
                    "to": "Unknown",  # OpenSky doesn't provide this directly
                    "altitude": altitude_ft,
                    "icao_hex": ac['icao24'],
                    "speed_knots": ac.get('speed_knots'),
                    "distance_nm": round(ac['distance_nm'], 1) if ac.get('distance_nm') else None,
                    "heading": round(ac['true_track']) if ac.get('true_track') else None,
                    "aircraft_type": aircraft_model or "Unknown Aircraft",
                    "latitude": ac.get('latitude'),
                    "longitude": ac.get('longitude')
                }
                
                print(f"FOUND: {flight_info['flight_name']} - {flight_info['aircraft_type']} at {altitude_ft}ft")
                post_to_dashboard(flight_info)
                
                # Trigger TV controller if enabled
                try:
                    requests.post(f"{WEB_SERVER_URL.replace('/flight', '')}/tv-trigger", 
                                json={"flight_detected": True}, timeout=2)
                except:
                    pass  # TV controller may not be available
                
                break 
            
            if not found_new_flight:
                print("No new interesting flights found.")

        # Clean up cache periodically
        if len(aircraft_cache) > 100:
            aircraft_cache.clear()

        if len(recent_flights) > 50:
            recent_flights.clear()

        time.sleep(CHECK_INTERVAL_SECONDS)

if __name__ == "__main__":
    main()
