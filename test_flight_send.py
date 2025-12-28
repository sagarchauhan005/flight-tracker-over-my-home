#!/usr/bin/env python3
"""
Test Flight Data Sender
Sends mock flight data to test the dashboard animation and TV takeover.

Usage:
    python3 test_flight_send.py
    OR
    docker compose exec web python3 test_flight_send.py
"""

import json
import subprocess
import sys
from datetime import datetime

WEB_SERVER_URL = "http://localhost:8000/flight"

def send_test_flight():
    """Send a test flight to trigger the dashboard animation."""
    
    # Create realistic test flight data
    test_flight = {
        "timestamp": datetime.now().isoformat(),
        "flight_name": "TEST-789",
        "airline": "Test Airlines",
        "from": "New York (JFK)",
        "to": "New Delhi (DEL)",
        "altitude": 875,  # Low altitude like your tower flights
        "icao_hex": "test789",
        "aircraft_type": "Boeing 737",
        "speed_knots": 180,
        "distance_nm": 2.5,  # Close by
        "heading": 90,
        "latitude": float(os.getenv('YOUR_LAT', '0.0')),
        "longitude": float(os.getenv('YOUR_LON', '0.0'))
    }
    
    print("=" * 60)
    print("Sending Test Flight Data")
    print("=" * 60)
    print(json.dumps(test_flight, indent=2))
    print()
    
    try:
        # Use curl to send the request (works without Python requests library)
        json_data = json.dumps(test_flight)
        cmd = ['curl', '-X', 'POST', WEB_SERVER_URL, 
               '-H', 'Content-Type: application/json',
               '-d', json_data,
               '-s', '-w', '\nHTTP Status: %{http_code}\n']
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0 and '200' in result.stdout:
            print("✅ SUCCESS: Test flight sent!")
            print()
            print("📺 What to expect:")
            print("   1. Dashboard should show full-screen animation")
            print("   2. Plane should fly from left to right across screen")
            print("   3. Automatic speech should describe the flight")
            print("   4. Animation lasts 25 seconds")
            print("   5. TV should switch automatically (if TV controller enabled)")
            print()
            print("🌐 Open dashboard: http://localhost:8000/dashboard.html")
            print("   The animation should trigger within 5 seconds!")
            print()
            print("💡 To test again, run this script again or use:")
            print("   curl -X POST http://localhost:8000/flight -H 'Content-Type: application/json' -d '...'")
        else:
            print(f"❌ ERROR: Could not send test flight.")
            print(f"   Make sure the web server is running:")
            print(f"   docker compose ps")
            print(f"   Response: {result.stdout}")
            print(f"   Error: {result.stderr}")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        print(f"   Make sure curl is installed and web server is running")

if __name__ == "__main__":
    send_test_flight()

