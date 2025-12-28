# Flight Tracker for Kids 🛫

An engaging, educational flight tracking system designed for children (ages 3-6) that automatically detects aircraft flying overhead and displays colorful animations with educational content on your TV or computer.

## Features

- ✈️ **Real-time Flight Tracking** - Monitors flights using OpenSky Network API
- 🎨 **Kid-Friendly Animations** - Colorful, engaging animations when flights are detected
- 📚 **Educational Content** - Age-appropriate facts about aircraft, airlines, and aviation
- 🗺️ **Interactive Map** - Visual route map showing flight paths
- 📊 **Flight History** - Track recent flights that passed by
- 📺 **TV Integration** - Automatically switches Samsung TV to dashboard (optional)
- 🐳 **Dockerized** - Easy setup and deployment

## Prerequisites

- Docker and Docker Compose installed
- OpenSky Network API credentials (free at https://opensky-network.org/)
- (Optional) Samsung TV for automatic TV takeover
- (Optional) OpenWeatherMap API key for weather display

## Quick Start

### 1. Clone or Download

```bash
cd Network
```

### 2. Run Setup

```bash
python3 setup.py
```

This interactive script will:
- Check Docker installation
- Guide you through configuration
- Create a `.env` file with your settings

### 3. Start the Application

```bash
docker compose up -d
```

### 4. Access the Dashboard

Open your browser and navigate to:
```
http://localhost:8000/dashboard.html
```

## Configuration

### Environment Variables

Create a `.env` file (or use `setup.py`) with the following variables:

```bash
# OpenSky Network API Credentials
OPENSKY_CLIENT_ID=your-client-id
OPENSKY_CLIENT_SECRET=your-client-secret

# Your Location (REQUIRED - get coordinates from https://www.latlong.net/)
YOUR_LAT=0.0
YOUR_LON=0.0

# Flight Tracking Settings
SEARCH_RADIUS_NM=10
CHECK_INTERVAL_SECONDS=20
START_HOUR=8
END_HOUR=20
MIN_ALTITUDE_FT=3000

# TV Controller (Optional)
TV_IP=                    # Leave empty for auto-discovery
TV_AUTO_ENABLED=false

# Weather API (Optional)
OPENWEATHERMAP_API_KEY=your-key-here
```

### Using OpenSky Credentials File

Alternatively, you can use `opensky_credentials.json` (copy from `opensky_credentials.json.example`):
```json
{
  "clientId": "your-client-id",
  "clientSecret": "your-client-secret"
}
```

**Note:** The `opensky_credentials.json` file is git-ignored for security. Copy the example file and add your credentials.

## Services

The application consists of three Docker services:

### 1. Web Server (`web`)
- Serves the dashboard HTML
- Handles flight data and history
- Port: 8000 (configurable)

### 2. Flight Tracker (`tracker`)
- Monitors flights using OpenSky Network API
- Enriches flight data with aircraft metadata
- Updates dashboard when flights are detected

### 3. TV Controller (`tv-controller`) - Optional
- Monitors for new flights
- Automatically switches Samsung TV to dashboard
- Only runs when explicitly enabled

## 📺 TV Auto-Launch Setup

The TV controller **automatically discovers** Samsung TVs on your network and launches the dashboard when flights are detected!

### 🚀 Quick Start (Easiest Method)

**Option 1: Use the enable script**
```bash
./enable_tv.sh
# Or with TV IP:
# TV IP will be auto-discovered, or set TV_IP in .env
```

**Option 2: Manual setup**
```bash
# 1. Enable TV controller
echo "TV_AUTO_ENABLED=true" >> .env

# 2. Start with TV profile
docker compose --profile tv up -d

# 3. Watch logs
docker compose logs -f tv-controller
```

### 🔄 How It Works

**Complete Flow:**
```
1. Flight detected → flight.json updated
   ↓
2. TV controller monitors flight.json (checks every 5 seconds)
   ↓
3. New flight detected (within 2 minutes)
   ↓
4. TV controller connects to Samsung TV
   ↓
5. TV browser opens dashboard automatically
   ↓
6. Dashboard shows flight animation + speech
```

### ⚙️ Configuration

**Environment Variables:**
```bash
TV_AUTO_ENABLED=true          # Enable TV auto-launch
TV_IP=                    # Optional: Manual TV IP (auto-discovered if not set)
DASHBOARD_HOST=           # Optional: Server IP (auto-detected if not set)
TV_CHECK_INTERVAL=5          # Seconds between flight checks (default: 5)
```

### 🔍 First-Time TV Setup

**Important Steps:**
1. ✅ Make sure TV is **powered on** and on the **same network**
2. ✅ Start the TV controller service
3. ✅ Within 30 seconds, a popup will appear on your TV
4. ✅ **Accept the connection** using your TV remote
5. ✅ Token saved to `tv_token.txt` for future connections

### 🧪 Testing TV Connection

**Test manually:**
```bash
python3 test_tv_connection.py [TV_IP]
```

**Test full flow:**
```bash
# Send test flight
python3 test_flight_send.py

# Watch your TV - it should automatically:
# 1. Switch to browser
# 2. Open dashboard
# 3. Show flight animation
```

### 🔧 Auto-Discovery

The TV controller uses multiple methods to find your TV:

1. **SSDP Discovery** (fast, preferred)
   - Uses network discovery protocol
   - Finds Samsung TVs automatically
   
2. **Network Scanning** (fallback)
   - Scans common IP addresses
   - Checks for TV WebSocket port (8002)
   
3. **Auto-Reconnect**
   - Re-discovers TV every 5 minutes if connection lost
   - Falls back to manual IP if `TV_IP` is set

### 🐛 Troubleshooting

**TV Not Found?**
- Check TV is on same network
- Manually set `TV_IP` in `.env`
- Verify TV is powered on

**Connection Refused?**
- Enable Developer Mode on TV: Settings > General > External Device Manager
- First-time: Accept connection popup on TV screen
- Check TV model supports WebSocket API (2016+)

**Dashboard Not Loading?**
- Set `DASHBOARD_HOST` to your server's IP
- Verify dashboard accessible: `curl http://YOUR_IP:8000/dashboard.html`
- Check TV and server on same network

**Full troubleshooting guide:** See `TV_SETUP_GUIDE.md`

## Local Development

### Running Without Docker

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables or use `opensky_credentials.json`

3. Run services:
```bash
# Terminal 1: Web server
python web_server.py

# Terminal 2: Flight tracker
python flight_tracker.py

# Terminal 3: TV controller (optional)
python tv_auto_controller.py
```

## Server Deployment

For deployment on a server:

1. Set `DASHBOARD_HOST` to your server's IP or domain
2. Update firewall rules to allow port 8000
3. Use environment variables instead of `.env` file:

```bash
export OPENSKY_CLIENT_ID="your-id"
export OPENSKY_CLIENT_SECRET="your-secret"
export YOUR_LAT="28.7036025"
export YOUR_LON="77.4167825"
# ... etc

docker compose up -d
```

## API Endpoints

- `GET /dashboard.html` - Main dashboard
- `POST /flight` - Update flight data (used by tracker)
- `GET /flight-history?limit=10` - Get recent flights
- `POST /tv-trigger` - Notify TV controller
- `POST /educational-content` - Get educational facts for a flight

## File Structure

```
.
├── dashboard.html          # Main dashboard UI
├── flight_tracker.py       # Flight monitoring service
├── web_server.py          # Web server with API endpoints
├── tv_auto_controller.py  # TV takeover service
├── flight_history.py      # Flight history management
├── educational_content.py # Educational facts database
├── samsung_tv_controller.py # TV control library
├── opensky_credentials.json # API credentials
├── docker-compose.yml     # Docker orchestration
├── Dockerfile.*           # Docker build files
├── requirements.txt       # Python dependencies
├── setup.py              # Interactive setup script
└── README.md             # This file
```

## Troubleshooting

### Flights Not Detected

1. Check your location coordinates (`YOUR_LAT`, `YOUR_LON`)
2. Verify OpenSky API credentials
3. Check search radius (`SEARCH_RADIUS_NM`)
4. Ensure minimum altitude is reasonable (`MIN_ALTITUDE_FT`)
5. Check tracker logs: `docker compose logs tracker`

### TV Not Connecting

1. Verify TV IP address is correct
2. Ensure TV is on the same network
3. Check TV is powered on
4. First connection requires TV screen approval
5. Check TV controller logs: `docker compose logs tv-controller`

### Dashboard Not Loading

1. Check web server is running: `docker compose ps`
2. Verify port 8000 is not in use
3. Check web server logs: `docker compose logs web`
4. Try accessing `http://localhost:8000` directly

### API Rate Limits

OpenSky Network has rate limits. If you hit limits:
- Increase `CHECK_INTERVAL_SECONDS` (default: 20)
- Reduce `SEARCH_RADIUS_NM` if possible
- Check OpenSky status: https://opensky-network.org/

## Customization

### Changing Animation Duration

Edit `dashboard.html` and modify the timeout in `triggerFlightAnimation()`:
```javascript
setTimeout(() => { ... }, 18000); // 18 seconds
```

### Adding Educational Content

Edit `educational_content.py` to add more aircraft types, airlines, or facts.

### Customizing Colors

Edit the CSS in `dashboard.html` to change the color scheme.

## License

This project is for personal/educational use.

## Credits

- Flight data: [OpenSky Network](https://opensky-network.org/)
- Map tiles: [OpenStreetMap](https://www.openstreetmap.org/)
- Map library: [Leaflet.js](https://leafletjs.com/)

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review Docker logs: `docker compose logs`
3. Verify configuration in `.env` file

---

**Enjoy tracking flights with your kids!** ✈️👶

