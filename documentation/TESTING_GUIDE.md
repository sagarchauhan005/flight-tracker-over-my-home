# Testing Guide - Flight Tracker Validation

## Quick Test Methods

### Method 1: Using the Test Script (Easiest)

```bash
python3 test_flight_send.py
```

This will:
- Send a test flight to the dashboard
- Trigger the animation immediately
- Show you what to expect

### Method 2: Using curl Command

```bash
curl -X POST http://localhost:8000/flight \
  -H "Content-Type: application/json" \
  -d '{
    "timestamp": "'$(date -u +"%Y-%m-%dT%H:%M:%S")'",
    "flight_name": "TEST-123",
    "airline": "Test Airlines",
    "from": "New York",
    "to": "Delhi",
    "altitude": 875,
    "icao_hex": "test123",
    "aircraft_type": "Boeing 737",
    "speed_knots": 180,
    "distance_nm": 2.5
  }'
```

### Method 3: Using Python Directly

```python
import requests
import json
from datetime import datetime

flight = {
    "timestamp": datetime.now().isoformat(),
    "flight_name": "TEST-456",
    "airline": "Test Airlines",
    "from": "New York",
    "to": "Delhi",
    "altitude": 875,
    "icao_hex": "test456",
    "aircraft_type": "Boeing 737",
    "speed_knots": 180,
    "distance_nm": 2.5
}

response = requests.post('http://localhost:8000/flight', json=flight)
print(response.json())
```

## What to Validate

### ✅ Dashboard Animation
1. **Open dashboard**: http://localhost:8000/dashboard.html
2. **Send test flight** using any method above
3. **Within 5 seconds**, you should see:
   - Full-screen overlay appears
   - Plane icon starts from left side
   - Plane flies across screen (left to right)
   - Journey path line animates
   - Educational content displays
   - Animation lasts 25 seconds

### ✅ Automatic Speech
1. **Enable sound** on your device
2. **Send test flight**
3. **Listen for**:
   - Automatic announcement after 2 seconds
   - Describes flight name, airline, distance, altitude, speed
   - Mid-journey update if close (after 12 seconds)
   - Kid-friendly language

### ✅ TV Takeover (if enabled)
1. **Make sure TV controller is running**:
   ```bash
   docker compose logs tv-controller
   ```
2. **Send test flight**
3. **TV should**:
   - Automatically switch to browser
   - Show dashboard
   - Display animation
   - Play speech

## Test Flight Data Examples

### Low-Altitude Flight (Like Your Tower)
```json
{
  "flight_name": "LOW-123",
  "altitude": 500,
  "distance_nm": 1.5,
  "speed_knots": 150
}
```

### Close Flight
```json
{
  "flight_name": "CLOSE-456",
  "altitude": 875,
  "distance_nm": 0.8,
  "speed_knots": 180
}
```

### Fast Flight
```json
{
  "flight_name": "FAST-789",
  "altitude": 1200,
  "distance_nm": 3.0,
  "speed_knots": 250
}
```

## Troubleshooting

### Animation Not Triggering?
1. Check dashboard is open: http://localhost:8000/dashboard.html
2. Check flight.json was updated:
   ```bash
   cat flight.json
   ```
3. Check browser console for errors (F12)
4. Verify timestamp is recent (within 3 minutes)

### Speech Not Working?
1. Check browser permissions for audio
2. Check system volume
3. Try in different browser
4. Check browser console for errors

### TV Not Switching?
1. Check TV controller logs:
   ```bash
   docker compose logs tv-controller
   ```
2. Verify TV was discovered or IP is set
3. Check TV is on and on same network
4. First connection needs TV screen approval

## Continuous Testing

To test repeatedly:

```bash
# Send test flight every 30 seconds
while true; do
  python3 test_flight_send.py
  sleep 30
done
```

## Expected Behavior

When test flight is sent:
1. ✅ Dashboard detects flight within 5 seconds
2. ✅ Full-screen animation starts
3. ✅ Plane flies left to right (25 seconds)
4. ✅ Automatic speech plays
5. ✅ Educational content shows
6. ✅ TV switches (if enabled)
7. ✅ Animation completes and dashboard returns

---

**Quick Test**: Run `python3 test_flight_send.py` and watch the dashboard!

