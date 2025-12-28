# Flight Tracker for Kids 🛫

> An intelligent, educational flight tracking system that automatically detects aircraft flying overhead and creates an engaging learning experience for children by displaying colorful animations and educational content on your TV.

## 🌟 Inspiration

This project was born from a simple observation: a child's fascination with airplanes passing overhead. Living in a 13-story building near an airport approach path, flights frequently pass very close—sometimes just 2-3 times the building height (around 500-2000 feet). 

**The Vision:** Instead of just pointing at planes, what if we could automatically:
- Detect when a flight is approaching
- Take over the TV screen with an engaging animation
- Teach the child about the flight (airline, aircraft type, speed, altitude)
- Make it educational and fun with colorful visuals and speech

**The Result:** A fully automated system that transforms every passing flight into a learning opportunity, sparking curiosity about aviation, geography, and technology.

---

## ✨ What It Does

This system continuously monitors the airspace around your location and automatically:

1. **Detects Flights** - Scans for aircraft within a configurable radius (default: 20 nautical miles) at low altitudes (300-2000 feet)
2. **Enriches Data** - Fetches detailed information about each flight (airline, aircraft type, route, speed)
3. **Triggers TV** - Automatically switches your Samsung TV to the dashboard (optional)
4. **Displays Animation** - Shows a full-width, colorful flight animation across the screen
5. **Speaks Aloud** - Announces flight details using text-to-speech (e.g., "A Boeing 737 from Air India is flying overhead at 1,200 feet!")
6. **Educates** - Provides age-appropriate facts about the aircraft and aviation

**Perfect for:**
- Parents who want to make learning fun
- Aviation enthusiasts
- Educational settings
- Anyone fascinated by the planes overhead

---

## 🏗️ How It Works

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         OpenSky Network                         │
│                    (Public Flight Data API)                     │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Flight States Data
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Flight Tracker Service                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ • Polls OpenSky API every 10 seconds                     │  │
│  │ • Filters flights by altitude (300-2000 ft)              │  │
│  │ • Calculates distance from your location                 │  │
│  │ • Enriches with aircraft metadata                        │  │
│  │ • Writes to flight.json                                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Updates flight.json
                             ▼
        ┌────────────────────┴────────────────────┐
        │                                         │
        ▼                                         ▼
┌──────────────────┐                  ┌──────────────────────┐
│  Web Server      │                  │  TV Auto Controller  │
│  ┌────────────┐  │                  │  ┌────────────────┐  │
│  │ • Serves   │  │                  │  │ • Monitors     │  │
│  │   dashboard│  │                  │  │   flight.json  │  │
│  │ • TTS API  │  │                  │  │ • Auto-discovers│  │
│  │ • Flight   │  │                  │  │   Samsung TV    │  │
│  │   data API │  │                  │  │ • Launches      │  │
│  └────────────┘  │                  │  │   browser      │  │
│                  │                  │  └────────────────┘  │
│  Port: 8000      │                  │                      │
└────────┬─────────┘                  └──────────┬───────────┘
         │                                       │
         │                                       │ WebSocket
         │                                       │ Connection
         │                                       ▼
         │                            ┌──────────────────┐
         │                            │   Samsung TV     │
         │                            │   (Browser)       │
         │                            └──────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Dashboard (HTML)                        │
│  ┌──────────────────────────────────────────────────────┐ │
│  │ • Real-time clock & weather                           │ │
│  │ • Interactive map (Leaflet.js)                        │ │
│  │ • Flight animation overlay                            │ │
│  │ • Text-to-speech announcements                        │ │
│  │ • Educational content display                         │ │
│  └──────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Flight Detection**
   ```
   Flight Tracker → OpenSky API → Filter by altitude/distance → flight.json
   ```

2. **TV Trigger**
   ```
   TV Controller → Monitors flight.json → Detects new flight → Connects to TV → Launches browser
   ```

3. **Dashboard Display**
   ```
   Browser → Loads dashboard.html → Fetches flight data → Triggers animation → Plays TTS
   ```

4. **Speech Generation**
   ```
   Dashboard → Requests /tts?text=... → Server generates MP3 → Browser plays audio
   ```

### Key Technologies

- **OpenSky Network API** - Free, public flight tracking data (no authentication required)
- **Docker & Docker Compose** - Containerized services for easy deployment
- **WebSockets** - Real-time communication with Samsung TV
- **gTTS (Google Text-to-Speech)** - Server-side speech generation
- **Leaflet.js** - Interactive map visualization
- **SSDP (Simple Service Discovery Protocol)** - Automatic TV discovery

---

## 🚀 Quick Setup with Docker

### Prerequisites

- **Docker** and **Docker Compose** installed
  - macOS: `brew install docker docker-compose`
  - Linux: `sudo apt-get install docker.io docker-compose`
  - Windows: Download from [docker.com](https://www.docker.com/)

- **Your Location Coordinates**
  - Get from [latlong.net](https://www.latlong.net/) or Google Maps
  - Right-click on your location → Copy coordinates

### Step 1: Clone or Download

```bash
cd Network
```

### Step 2: Configure Environment

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env

# Edit with your values
nano .env  # or use your preferred editor
```

**Minimum Required Configuration:**

```bash
# Your Location (REQUIRED)
YOUR_LAT=28.7036025    # Replace with your latitude
YOUR_LON=77.4167825    # Replace with your longitude

# OpenSky Network - Using Anonymous Access (No credentials needed!)
OPENSKY_USE_AUTH=false

# Flight Tracking Settings
SEARCH_RADIUS_NM=20           # Search radius in nautical miles
CHECK_INTERVAL_SECONDS=10     # How often to check for flights
MIN_ALTITUDE_FT=300           # Minimum altitude (feet)
MAX_ALTITUDE_FT=2000          # Maximum altitude (feet)
START_HOUR=8                  # Start monitoring at 8 AM
END_HOUR=20                   # Stop monitoring at 8 PM

# TV Controller (Optional)
TV_AUTO_ENABLED=true          # Enable automatic TV takeover
TV_IP=                        # Leave empty for auto-discovery
DASHBOARD_HOST=               # Leave empty for auto-detection

# Web Server
WEB_PORT=8000
```

**Optional Configuration:**

```bash
# OpenWeatherMap API (for weather display)
OPENWEATHERMAP_API_KEY=your-key-here

# TV Controller Advanced Settings
TV_CHECK_INTERVAL=5           # Seconds between flight checks
TV_DISCOVERY_INTERVAL=300     # Seconds between TV re-discovery attempts
```

### Step 3: Start the Services

**Basic Setup (Dashboard Only):**
```bash
docker compose up -d
```

**Full Setup (With TV Auto-Launch):**
```bash
docker compose --profile tv up -d
```

### Step 4: Verify It's Working

**Check Service Status:**
```bash
docker compose ps
```

**View Logs:**
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f tracker
docker compose logs -f web
docker compose logs -f tv-controller
```

**Access Dashboard:**
Open your browser and navigate to:
```
http://localhost:8000/dashboard.html
```

### Step 5: Test with Mock Flight

Send a test flight to verify everything works:

```bash
# From within Docker
docker compose exec web python3 test_flight_send.py

# Or from host (if you have requests installed)
python3 test_flight_send.py
```

You should see:
- Dashboard animation triggered
- Flight information displayed
- Speech announcement (click to enable audio if browser blocks autoplay)
- TV automatically switches to dashboard (if TV controller is enabled)

---

## 📁 Project Files Explained

| File | Purpose | Description |
|------|---------|-------------|
| **Core Application Files** |
| `flight_tracker.py` | Flight monitoring service | Main service that polls OpenSky Network API, filters flights by altitude/distance, enriches data with aircraft metadata, and writes to `flight.json`. Runs continuously in a loop. |
| `web_server.py` | HTTP server & API | Serves the dashboard HTML, handles flight data endpoints (`/flight` POST), provides TTS endpoint (`/tts` GET), and serves educational content. Uses Python's `http.server`. |
| `tv_auto_controller.py` | TV automation service | Monitors `flight.json` for new flights, automatically discovers Samsung TVs on the network using SSDP, connects via WebSocket, and launches the dashboard browser when flights are detected. |
| `samsung_tv_controller.py` | TV control library | Low-level library for Samsung TV WebSocket communication. Handles authentication, app launching, and TV control commands. Used by `tv_auto_controller.py`. |
| `educational_content.py` | Educational facts database | Contains age-appropriate facts about aircraft types, airlines, and aviation. Provides educational content based on flight data. |
| `dashboard.html` | Frontend dashboard | Single-page HTML application with real-time clock, weather display, interactive map (Leaflet.js), flight animation overlay, and TTS integration. The main user interface. |
| **Docker Configuration** |
| `docker-compose.yml` | Service orchestration | Defines three services (`web`, `tracker`, `tv-controller`), their dependencies, environment variables, volumes, and network configuration. |
| `Dockerfile.web` | Web server container | Builds the web server image with Python, dependencies, and FFmpeg (for audio processing). |
| `Dockerfile.tracker` | Tracker container | Builds the flight tracker service image with Python and dependencies. |
| `Dockerfile.tv-controller` | TV controller container | Builds the TV controller service image with Python, dependencies, and network tools for TV discovery. |
| **Configuration & Setup** |
| `.env` | Environment variables | Local configuration file (gitignored) containing your location, API keys, and service settings. Created from `.env.example`. |
| `.env.example` | Configuration template | Template file showing all available environment variables with descriptions. Copy to `.env` and fill in your values. |
| `opensky_credentials.json.example` | Credentials template | Example file for OpenSky credentials (if using authenticated access). Not needed for anonymous access. |
| `requirements.txt` | Python dependencies | Lists all Python packages needed: `requests`, `websocket-client`, `gtts`, `zeroconf`, `ifaddr`. |
| `setup.py` | Interactive setup script | Optional Python script that guides you through initial configuration, checks Docker installation, and creates `.env` file. |
| **Utility & Testing** |
| `test_flight_send.py` | Testing utility | Script to send mock flight data to the web server for testing dashboard animations and TV takeover without waiting for real flights. |
| **Generated Files (Runtime)** |
| `flight.json` | Current flight data | JSON file containing the most recent detected flight. Updated by `flight_tracker.py`, monitored by `tv_auto_controller.py`, read by `dashboard.html`. |
| `tv_token.txt` | TV authentication token | Token file saved after first TV connection approval. Used for subsequent connections without requiring TV screen approval. |
| **Documentation** |
| `README.md` | This file | Main project documentation with setup instructions, architecture, and file descriptions. |
| `documentation/` | Additional docs | Folder containing detailed guides: API comparison, TV setup, testing, validation, etc. |
| `Agents.md` | Agent instructions | Instructions for AI agents working on this project (development notes). |

---

## 🎯 Key Features

### ✈️ Intelligent Flight Detection
- **Low-Altitude Focus**: Specifically tuned for approach flights (300-2000 feet)
- **Early Detection**: 20 nautical mile radius catches flights well before they're overhead
- **Smart Filtering**: Only tracks flights during active hours (configurable)

### 🎨 Engaging Visual Experience
- **Full-Width Animation**: Plane flies across entire screen width
- **Colorful Design**: Kid-friendly colors and large, readable fonts
- **Interactive Map**: Shows flight location with Leaflet.js
- **Real-Time Updates**: Clock and weather information

### 🔊 Audio Announcements
- **Server-Side TTS**: Reliable speech generation using gTTS
- **Detailed Information**: Announces airline, aircraft type, altitude, speed, distance
- **Visual Text Overlay**: Speech text displayed on screen (even if audio fails)
- **Autoplay Handling**: Click-to-play mechanism for TV browser compatibility

### 📺 Automatic TV Integration
- **Auto-Discovery**: Finds Samsung TVs on your network automatically
- **Zero Configuration**: Works out of the box (just enable in `.env`)
- **Smart Reconnection**: Re-discovers TV if connection is lost
- **Seamless Experience**: TV switches to dashboard automatically when flights detected

### 📚 Educational Content
- **Age-Appropriate Facts**: Tailored for young children (3-6 years)
- **Aircraft Information**: Details about different plane types
- **Aviation Concepts**: Introduces speed, altitude, distance in fun ways

---

## 🔧 Configuration Details

### Flight Tracking Settings

| Variable | Default | Description |
|----------|---------|-------------|
| `SEARCH_RADIUS_NM` | 20 | Search radius in nautical miles. Larger = detect flights earlier |
| `CHECK_INTERVAL_SECONDS` | 10 | How often to poll OpenSky API. Lower = more frequent checks |
| `MIN_ALTITUDE_FT` | 300 | Minimum altitude in feet. Flights below this are ignored |
| `MAX_ALTITUDE_FT` | 2000 | Maximum altitude in feet. Flights above this are ignored |
| `START_HOUR` | 8 | Hour to start monitoring (24-hour format) |
| `END_HOUR` | 20 | Hour to stop monitoring (24-hour format) |

**Recommended Settings for Low-Altitude Approach Flights:**
```bash
SEARCH_RADIUS_NM=20          # Detect flights well in advance
CHECK_INTERVAL_SECONDS=10    # Check frequently for low-altitude flights
MIN_ALTITUDE_FT=300          # Very low altitude (near landing)
MAX_ALTITUDE_FT=2000         # Just above your building height
```

### TV Controller Settings

| Variable | Default | Description |
|----------|---------|-------------|
| `TV_AUTO_ENABLED` | `true` | Enable automatic TV takeover |
| `TV_IP` | (empty) | Manual TV IP address (leave empty for auto-discovery) |
| `TV_CHECK_INTERVAL` | 5 | Seconds between checking for new flights |
| `TV_DISCOVERY_INTERVAL` | 300 | Seconds between TV re-discovery attempts |
| `DASHBOARD_HOST` | (empty) | Server IP/hostname (auto-detected if empty) |

---

## 🐛 Troubleshooting

### Flights Not Detected

1. **Check Location Coordinates**
   ```bash
   # Verify in .env
   grep YOUR_LAT .env
   grep YOUR_LON .env
   ```

2. **Check Tracker Logs**
   ```bash
   docker compose logs tracker
   ```
   Look for:
   - "Monitoring for flights near Lat: X, Lon: Y"
   - "Found X flights in area"
   - Any API errors

3. **Verify Search Radius**
   - Increase `SEARCH_RADIUS_NM` if you're far from flight paths
   - Check altitude range matches your location

4. **Test API Connection**
   ```bash
   docker compose exec tracker python3 -c "import requests; print(requests.get('https://opensky-network.org/api/states/all').status_code)"
   ```

### TV Not Connecting

1. **Enable Developer Mode on TV**
   - Settings → General → External Device Manager → Developer Mode: ON

2. **First-Time Connection**
   - A popup will appear on TV screen within 30 seconds
   - Accept using TV remote
   - Token saved to `tv_token.txt`

3. **Check TV Discovery**
   ```bash
   docker compose logs tv-controller | grep -i "discover\|found\|tv"
   ```

4. **Manual TV IP**
   - Find TV IP: Settings → General → Network → Network Status
   - Set `TV_IP=192.168.1.X` in `.env`
   - Restart: `docker compose restart tv-controller`

5. **Network Issues**
   - Ensure TV and server on same network
   - Check firewall isn't blocking port 8002 (TV WebSocket)

### Dashboard Not Loading

1. **Check Web Server**
   ```bash
   docker compose ps web
   curl http://localhost:8000/dashboard.html
   ```

2. **Check Port**
   ```bash
   # Verify port 8000 is available
   lsof -i :8000
   ```

3. **View Web Logs**
   ```bash
   docker compose logs web
   ```

### Audio Not Playing

1. **Browser Autoplay Restriction**
   - Click anywhere on the animation overlay to enable audio
   - Or click the "Play Audio" button if visible

2. **Check TTS Endpoint**
   ```bash
   curl "http://localhost:8000/tts?text=Hello" -o test.mp3
   # Play test.mp3 to verify TTS works
   ```

3. **Check Browser Console**
   - Open browser developer tools (F12)
   - Check Console tab for audio errors

---

## 📊 Monitoring & Logs

### View All Logs
```bash
docker compose logs -f
```

### View Specific Service
```bash
docker compose logs -f tracker    # Flight tracker
docker compose logs -f web         # Web server
docker compose logs -f tv-controller  # TV controller
```

### Check Service Status
```bash
docker compose ps
```

### Restart Services
```bash
docker compose restart              # All services
docker compose restart tracker      # Specific service
```

### Stop Services
```bash
docker compose down                 # Stop and remove containers
docker compose stop                 # Stop but keep containers
```

---

## 🔒 Security Notes

- **`.env` file is gitignored** - Never commit credentials or personal location data
- **OpenSky uses anonymous access** - No credentials required for basic usage
- **TV token is local only** - `tv_token.txt` is gitignored and stored locally
- **No external dependencies** - All services run locally in Docker

---

## 🎓 Learning Outcomes

This project demonstrates:
- **Real-time API integration** (OpenSky Network)
- **Docker containerization** (multi-service architecture)
- **WebSocket communication** (Samsung TV control)
- **Text-to-speech** (server-side TTS)
- **Network discovery** (SSDP for TV auto-discovery)
- **Frontend-backend separation** (HTML dashboard + Python services)

---

## 📝 License

This project is for personal/educational use.

---

## 🙏 Credits

- **Flight Data**: [OpenSky Network](https://opensky-network.org/) - Free, public flight tracking
- **Map Tiles**: [OpenStreetMap](https://www.openstreetmap.org/)
- **Map Library**: [Leaflet.js](https://leafletjs.com/)
- **Text-to-Speech**: [gTTS (Google Text-to-Speech)](https://gtts.readthedocs.io/)

---

## 💡 Future Enhancements

Potential improvements:
- Support for multiple TVs
- Historical flight patterns visualization
- Customizable educational content per child
- Integration with weather APIs for flight conditions
- Mobile app for remote monitoring
- Flight prediction based on schedules

---

**Enjoy tracking flights with your kids!** ✈️👶

*Every passing plane is a learning opportunity.*
