# Flight Tracker - Build, Run & TV Validation Guide

## 🚀 Building and Running Locally

### Step 1: Build Docker Images

```bash
cd /Users/sagar/Documents/Development/Labs/Network
docker compose build
```

This will build all three services:
- `web` - Web server and dashboard
- `tracker` - Flight tracking service
- `tv-controller` - TV takeover service (optional)

### Step 2: Start the Services

**Basic setup (without TV):**
```bash
docker compose up -d
```

**With TV controller enabled:**
```bash
# First, update .env file with your TV IP:
# TV_IP=192.168.1.XXX  (your Samsung TV IP address)
# TV_AUTO_ENABLED=true

docker compose --profile tv up -d
```

### Step 3: Verify Services are Running

```bash
docker compose ps
```

You should see:
- `web` - running on port 8000
- `tracker` - running (background service)
- `tv-controller` - running (only if TV profile is enabled)

### Step 4: Check Logs

```bash
# View all logs
docker compose logs -f

# View specific service logs
docker compose logs -f web
docker compose logs -f tracker
docker compose logs -f tv-controller
```

### Step 5: Access the Dashboard

Open your browser and navigate to:
```
http://localhost:8000/dashboard.html
```

You should see:
- The colorful flight tracker dashboard
- Clock and weather (if API key is set)
- Message of the day
- Flight history section
- Interactive map

## 📺 TV Validation Guide

### Prerequisites for TV Validation

1. **Samsung TV Requirements:**
   - TV must be on the same network as your computer
   - TV must be powered on
   - TV should be a Samsung Smart TV (2016 or newer)
   - TV should have the Smart Hub enabled

2. **Find Your TV's IP Address:**
   ```bash
   # On your TV: Settings > Network > Network Status > IP Settings
   # Or use network scanner on your computer
   ```

### Step 1: Update Configuration for TV

Edit the `.env` file:
```bash
TV_IP=192.168.1.XXX  # Replace with your TV's IP address
TV_AUTO_ENABLED=true
```

Or set environment variables:
```bash
export TV_IP=192.168.1.XXX
export TV_AUTO_ENABLED=true
```

### Step 2: Get Your Computer's Local IP

```bash
# On macOS/Linux:
ifconfig | grep "inet " | grep -v 127.0.0.1

# Or:
ipconfig getifaddr en0  # macOS
```

Note this IP address - you'll need it for the dashboard URL.

### Step 3: Update Dashboard Host

In `.env` file, set:
```bash
DASHBOARD_HOST=YOUR_COMPUTER_IP  # e.g., 192.168.1.100
```

Or if running locally and TV can access your computer:
```bash
DASHBOARD_HOST=192.168.1.100  # Your computer's local IP
```

### Step 4: Restart Services with TV Profile

```bash
docker compose down
docker compose --profile tv up -d
```

### Step 5: First-Time TV Connection

**Important:** The first time you connect, you MUST:

1. Make sure your TV is ON and showing the Smart Hub
2. The TV will display a connection request popup
3. **Accept the connection on your TV screen**
4. The TV token will be saved in `tv_token.txt`

### Step 6: Test TV Connection

**Option A: Manual Test (Recommended First)**
```bash
# Test TV connection manually
python3 samsung_tv_controller.py
# Then type: dashboard
```

**Option B: Automatic (After manual test works)**
The `tv-controller` service will automatically:
- Monitor for new flights
- Switch TV to browser when flight detected
- Launch dashboard URL

### Step 7: Validate TV Takeover

1. **Wait for a flight to be detected** (or use test flight):
   ```bash
   # Send a test flight (if test_flight.py still exists or create one)
   python3 -c "
   import requests, json
   from datetime import datetime
   flight = {
       'timestamp': datetime.now().isoformat(),
       'flight_name': 'TEST-123',
       'airline': 'Test Airlines',
       'from': 'New York',
       'to': 'Delhi',
       'altitude': 35000,
       'icao_hex': 'test123',
       'aircraft_type': 'Boeing 737',
       'speed_knots': 450,
       'distance_nm': 5.2
   }
   requests.post('http://localhost:8000/flight', json=flight)
   print('Test flight sent!')
   "
   ```

2. **Watch your TV:**
   - TV should automatically switch to browser
   - Dashboard should load
   - Flight animation should play
   - Educational content should display

### Step 8: Troubleshooting TV Connection

**If TV doesn't connect:**

1. **Check TV IP:**
   ```bash
   ping YOUR_TV_IP
   ```

2. **Check TV controller logs:**
   ```bash
   docker compose logs tv-controller
   ```

3. **Verify TV is on same network:**
   ```bash
   # Your computer and TV should be on same subnet
   # e.g., both 192.168.1.x
   ```

4. **Check firewall:**
   - Make sure port 8002 (TV WebSocket) is not blocked
   - TV needs to access your computer on port 8000

5. **Manual connection test:**
   ```bash
   python3 samsung_tv_controller.py
   # Try: apps (to list apps)
   # Try: dashboard (to launch dashboard)
   ```

**If TV connects but dashboard doesn't load:**

1. **Check dashboard URL:**
   - TV needs to access: `http://YOUR_COMPUTER_IP:8000/dashboard.html`
   - Make sure port 8000 is accessible from TV

2. **Test from TV's browser manually:**
   - Open browser on TV
   - Navigate to: `http://YOUR_COMPUTER_IP:8000/dashboard.html`
   - If this works, the auto-launch should work too

3. **Check web server logs:**
   ```bash
   docker compose logs web
   ```

## 🧪 Testing Without Real Flights

To test the system without waiting for real flights:

1. **Send a mock flight:**
   ```bash
   curl -X POST http://localhost:8000/flight \
     -H "Content-Type: application/json" \
     -d '{
       "timestamp": "2025-12-28T18:30:00",
       "flight_name": "TEST-456",
       "airline": "Test Airlines",
       "from": "New York (JFK)",
       "to": "New Delhi (DEL)",
       "altitude": 35000,
       "icao_hex": "test456",
       "aircraft_type": "Boeing 777",
       "speed_knots": 500,
       "distance_nm": 3.5
     }'
   ```

2. **Check dashboard** - animation should trigger within 7 seconds

3. **Check TV** - if TV controller is enabled, TV should switch automatically

## ✅ Validation Checklist

- [ ] Docker containers build successfully
- [ ] Web server is accessible at http://localhost:8000/dashboard.html
- [ ] Dashboard displays correctly with all sections
- [ ] Flight tracker is running and checking for flights
- [ ] TV IP is configured correctly
- [ ] TV connection is established (first-time approval done)
- [ ] TV token is saved in `tv_token.txt`
- [ ] Manual TV control works (`samsung_tv_controller.py`)
- [ ] TV can access dashboard URL manually
- [ ] Test flight triggers animation on dashboard
- [ ] Test flight triggers TV takeover (if enabled)
- [ ] Flight history is being saved
- [ ] Educational content displays during animations

## 🛑 Stopping the Services

```bash
docker compose down
```

Or to stop and remove volumes:
```bash
docker compose down -v
```

## 📝 Notes

- **First flight detection:** May take up to 20 seconds (CHECK_INTERVAL_SECONDS)
- **TV connection:** First connection requires TV screen approval
- **Network:** TV and computer must be on same network
- **Ports:** Ensure port 8000 is not blocked by firewall
- **Active hours:** Tracker only runs between START_HOUR and END_HOUR (default: 8 AM - 8 PM)

## 🎯 Quick Validation Commands

```bash
# Check if services are running
docker compose ps

# View real-time logs
docker compose logs -f

# Test dashboard access
curl http://localhost:8000/dashboard.html

# Check flight history
curl http://localhost:8000/flight-history

# Test TV connection (if TV_IP is set)
python3 samsung_tv_controller.py
```

---

**Happy Flight Tracking! ✈️**

