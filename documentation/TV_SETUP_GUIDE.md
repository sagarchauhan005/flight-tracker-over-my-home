# 📺 TV Auto-Launch Setup Guide

This guide will help you set up automatic TV takeover when flights are detected.

## 🎯 How It Works

1. **Flight Detection**: `flight_tracker.py` detects a flight approaching
2. **Flight Data Saved**: Flight data is written to `flight.json`
3. **TV Controller Monitors**: `tv_auto_controller.py` watches `flight.json` for new flights
4. **TV Auto-Launch**: When a new flight is detected, the TV automatically:
   - Opens the web browser
   - Navigates to the dashboard URL
   - Displays the flight animation and information

## 🔧 Setup Instructions

### Step 1: Enable TV Controller Service

The TV controller is disabled by default. To enable it:

**Option A: Using Environment Variables (Recommended)**

Create or update your `.env` file:

```bash
# Enable TV auto-launch
TV_AUTO_ENABLED=true

# Optional: Manually set TV IP (if auto-discovery doesn't work)
TV_IP=192.168.1.100

# Optional: Set dashboard host IP (if TV can't auto-detect)
DASHBOARD_HOST=192.168.1.50
```

**Option B: Using Docker Compose Command**

```bash
# Start all services including TV controller
TV_AUTO_ENABLED=true docker compose --profile tv up -d

# Or set in .env file and run:
docker compose --profile tv up -d
```

### Step 2: First-Time TV Connection

**Important**: The first time you connect to your Samsung TV, you must accept the connection on the TV screen.

1. Make sure your TV is **powered on** and connected to the **same network**
2. Start the TV controller service
3. Within 30 seconds, a popup will appear on your TV asking to allow the connection
4. **Accept the connection** using your TV remote
5. The token will be saved to `tv_token.txt` for future connections

### Step 3: Verify TV Discovery

The TV controller automatically discovers Samsung TVs on your network using:
- **SSDP Discovery** (fast, preferred)
- **Network Scanning** (fallback if SSDP is blocked)

Check the logs to see if your TV was discovered:

```bash
docker compose logs tv-controller
```

You should see:
```
Auto-discovering Samsung TV on network...
Discovered Samsung TV at: 192.168.1.100
Successfully connected to the TV.
```

### Step 4: Test the Setup

**Test TV Connection:**
```bash
# Test TV connection manually
python3 samsung_tv_controller.py
# Then type: dashboard
```

**Test Full Flow:**
```bash
# Send a test flight
python3 test_flight_send.py

# Watch the TV - it should automatically:
# 1. Switch to browser
# 2. Open dashboard
# 3. Show flight animation
```

## 🐛 Troubleshooting

### TV Not Discovered

**Problem**: TV controller can't find your TV

**Solutions**:
1. **Manually set TV IP**:
   ```bash
   # Find your TV's IP address (usually in TV Settings > Network)
   export TV_IP=192.168.1.100
   ```

2. **Check network connectivity**:
   ```bash
   # Test if TV is reachable
   ping 192.168.1.100
   ```

3. **Verify TV is on same network**:
   - TV and server must be on the same local network
   - Check TV network settings

### Connection Refused

**Problem**: Can't connect to TV WebSocket (port 8002)

**Solutions**:
1. **Enable Developer Mode** on Samsung TV:
   - Settings > General > External Device Manager > Device Connection Manager
   - Enable "Allow Access"

2. **Check TV model compatibility**:
   - Samsung Smart TVs (2016+) with Tizen OS
   - Older models may not support WebSocket API

3. **Firewall issues**:
   - Ensure port 8002 is not blocked
   - TV should allow incoming connections

### Dashboard Not Loading on TV

**Problem**: TV opens browser but dashboard doesn't load

**Solutions**:
1. **Set DASHBOARD_HOST explicitly**:
   ```bash
   # In .env or docker-compose.yml
   DASHBOARD_HOST=192.168.1.50  # Your server's IP
   ```

2. **Check dashboard URL is accessible**:
   ```bash
   # From another device on same network, test:
   curl http://YOUR_SERVER_IP:8000/dashboard.html
   ```

3. **Verify TV can reach server**:
   - TV and server must be on same network
   - No firewall blocking port 8000

### TV Doesn't Auto-Launch

**Problem**: Flights detected but TV doesn't switch

**Solutions**:
1. **Check TV controller is enabled**:
   ```bash
   docker compose logs tv-controller | grep "TV auto controller"
   # Should see: "TV Auto Controller Started"
   ```

2. **Verify TV controller is running**:
   ```bash
   docker compose ps tv-controller
   ```

3. **Check flight detection**:
   ```bash
   # Verify flight.json is being updated
   cat flight.json
   ```

4. **Check logs for errors**:
   ```bash
   docker compose logs tv-controller --tail=50
   ```

## 📋 Configuration Options

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `TV_AUTO_ENABLED` | `false` | Enable/disable TV auto-launch |
| `TV_IP` | (auto) | Manually set TV IP address |
| `TV_CHECK_INTERVAL` | `5` | Seconds between flight checks |
| `TV_DISCOVERY_INTERVAL` | `300` | Seconds between TV re-discovery |
| `DASHBOARD_HOST` | (auto) | Dashboard server IP address |
| `WEB_SERVER_PORT` | `8000` | Dashboard web server port |

### Docker Compose Profile

The TV controller uses a Docker profile (`tv`) so it only starts when explicitly enabled:

```bash
# Start with TV controller
docker compose --profile tv up -d

# Start without TV controller
docker compose up -d
```

## 🎬 Complete Flow Example

```
1. Flight tracker detects flight at 2.5 miles away, 875 ft altitude
   ↓
2. Flight data saved to flight.json
   ↓
3. TV controller detects new flight (within 2 minutes)
   ↓
4. TV controller connects to Samsung TV
   ↓
5. TV browser opens: http://192.168.1.50:8000/dashboard.html
   ↓
6. Dashboard loads and shows:
   - Flight information
   - Full-width animation (plane flying left to right)
   - Automatic speech announcement
   - Educational content
   ↓
7. Animation completes (25 seconds)
   ↓
8. Dashboard returns to normal view
```

## ✅ Verification Checklist

- [ ] TV is powered on and connected to network
- [ ] TV controller service is enabled (`TV_AUTO_ENABLED=true`)
- [ ] TV controller is running (`docker compose ps tv-controller`)
- [ ] TV was discovered (check logs)
- [ ] TV connection accepted (first time only)
- [ ] Dashboard URL is accessible from TV network
- [ ] Test flight triggers TV launch successfully

## 🚀 Quick Start

```bash
# 1. Enable TV controller in .env
echo "TV_AUTO_ENABLED=true" >> .env

# 2. Start all services with TV controller
docker compose --profile tv up -d

# 3. Watch logs
docker compose logs -f tv-controller

# 4. Test with mock flight
python3 test_flight_send.py

# 5. Watch your TV - it should automatically open the dashboard!
```

## 📞 Need Help?

- Check logs: `docker compose logs tv-controller`
- Test TV connection: `python3 samsung_tv_controller.py`
- Verify flight detection: `cat flight.json`
- Check network: `ping YOUR_TV_IP`

