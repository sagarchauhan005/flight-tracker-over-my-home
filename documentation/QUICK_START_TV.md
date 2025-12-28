# 🚀 Quick Start: TV Auto-Launch

## One-Command Setup

```bash
./enable_tv.sh
```

That's it! The TV will automatically open the dashboard when flights are detected.

## Complete Flow

```
┌─────────────────────────────────────────────────────────┐
│  1. Flight Tracker detects flight approaching          │
│     (within 20 miles, 300-2000 ft altitude)            │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│  2. Flight data saved to flight.json                   │
│     - Flight name, airline, altitude, speed            │
│     - Aircraft type, distance, coordinates              │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│  3. TV Controller monitors flight.json                  │
│     (checks every 5 seconds)                            │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│  4. New flight detected (within 2 minutes)              │
│     - TV controller connects to Samsung TV              │
│     - Auto-discovers TV if not configured              │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│  5. TV Browser Opens Dashboard                          │
│     - Automatically launches browser                    │
│     - Navigates to dashboard URL                        │
│     - Activates fullscreen                              │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│  6. Dashboard Displays Flight                          │
│     ✓ Full-width animation (plane flying left→right)   │
│     ✓ Automatic speech announcement                     │
│     ✓ Educational content                               │
│     ✓ Flight information                                │
│     ✓ Journey path visualization                        │
└─────────────────────────────────────────────────────────┘
```

## Enable TV Auto-Launch

### Method 1: Quick Script (Recommended)
```bash
./enable_tv.sh
```

### Method 2: Manual
```bash
# 1. Enable in .env
echo "TV_AUTO_ENABLED=true" >> .env

# 2. Start with TV profile
docker compose --profile tv up -d

# 3. Watch logs
docker compose logs -f tv-controller
```

### Method 3: With TV IP
```bash
# If auto-discovery doesn't work
./enable_tv.sh 192.168.1.100
# Or in .env:
echo "TV_IP=192.168.1.100" >> .env
```

## First-Time Setup

1. **Power on your Samsung TV**
2. **Start TV controller:**
   ```bash
   docker compose --profile tv up -d
   ```
3. **Accept connection on TV:**
   - Within 30 seconds, a popup appears on TV
   - Use TV remote to **accept/allow** the connection
   - Token saved automatically

## Test It

```bash
# Send test flight
python3 test_flight_send.py

# Watch your TV - it should automatically:
# ✅ Switch to browser
# ✅ Open dashboard
# ✅ Show flight animation
# ✅ Play speech announcement
```

## Verify It's Working

```bash
# Check TV controller is running
docker compose ps tv-controller

# Check logs
docker compose logs tv-controller

# Test TV connection manually
python3 test_tv_connection.py
```

## Troubleshooting

**TV not found?**
- Set `TV_IP` manually in `.env`
- Check TV is on same network
- Verify TV is powered on

**Connection refused?**
- Enable Developer Mode on TV
- Accept connection popup on TV screen
- Check TV model (2016+ required)

**Dashboard not loading?**
- Set `DASHBOARD_HOST` to server IP
- Verify network connectivity
- Check firewall settings

**Full guide:** See `TV_SETUP_GUIDE.md`

