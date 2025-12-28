# 🎉 Your Flight Tracker is Running! Next Steps

## ✅ Current Status

All services are running successfully:
- ✅ **Web Server** - Dashboard accessible
- ✅ **Flight Tracker** - Detecting flights (already found: AXB1671!)
- ✅ **TV Controller** - Running and ready

## 🚀 Step 1: View the Dashboard

Open your browser and go to:

```
http://localhost:8000/dashboard.html
```

**What you'll see:**
- Colorful kid-friendly dashboard
- Clock and date
- Message of the day
- Recent flights section
- Interactive map
- When a flight is detected, you'll see a full-screen animation!

## 🧪 Step 2: Test with a Mock Flight

To see the animation immediately, send a test flight:

```bash
curl -X POST http://localhost:8000/flight \
  -H "Content-Type: application/json" \
  -d '{
    "timestamp": "'$(date -u +"%Y-%m-%dT%H:%M:%S")'",
    "flight_name": "TEST-123",
    "airline": "Test Airlines",
    "from": "New York (JFK)",
    "to": "New Delhi (DEL)",
    "altitude": 35000,
    "icao_hex": "test123",
    "aircraft_type": "Boeing 777",
    "speed_knots": 500,
    "distance_nm": 3.5
  }'
```

Then refresh your dashboard - you should see the animation!

## 📺 Step 3: Test TV Functionality (Optional)

### Check if TV was discovered:

```bash
docker compose logs tv-controller | grep -i "discovered\|found\|TV IP"
```

### If TV was found:
- The TV controller will automatically switch your TV when flights are detected
- Make sure your TV is **powered on** and on the **same network**
- First connection requires **accepting on TV screen**

### If TV not found:
1. Make sure TV is powered on
2. Check TV is on same network
3. You can manually set TV IP in `.env`:
   ```bash
   TV_IP=192.168.1.XXX  # Your TV's IP
   ```
4. Restart: `docker compose restart tv-controller`

## 📊 Step 4: Monitor the System

### View all logs:
```bash
docker compose logs -f
```

### View specific service:
```bash
docker compose logs -f tracker    # Flight detection
docker compose logs -f web        # Web server
docker compose logs -f tv-controller  # TV control
```

### Check flight history:
```bash
curl http://localhost:8000/flight-history | python3 -m json.tool
```

## 🎯 What Happens Next

### Automatic Behavior:
1. **Every 20 seconds**: Tracker checks for flights overhead
2. **When flight found**: 
   - Dashboard shows animation
   - Flight saved to history
   - TV switches automatically (if enabled)
3. **Educational content**: Shows fun facts about the aircraft

### Real Flights:
- The tracker is already finding real flights! (e.g., AXB1671)
- Flights must be:
  - Within 10 nautical miles
  - Above 3000 feet
  - Between 8 AM - 8 PM (configurable)

## 🔧 Useful Commands

### Restart services:
```bash
docker compose restart
```

### Stop services:
```bash
docker compose down
```

### Start with TV:
```bash
docker compose --profile tv up -d
```

### Check service health:
```bash
docker compose ps
```

### View recent flights:
```bash
docker compose logs tracker | grep "FOUND"
```

## 🎨 Customization

### Change message of the day:
```bash
echo "Have a great day!" > message.txt
# Or POST to /message endpoint
```

### Adjust flight detection:
Edit `.env`:
- `SEARCH_RADIUS_NM=10` - How far to search
- `MIN_ALTITUDE_FT=3000` - Minimum altitude
- `CHECK_INTERVAL_SECONDS=20` - How often to check
- `START_HOUR=8` / `END_HOUR=20` - Active hours

## 🐛 Troubleshooting

### No flights detected?
- Check tracker logs: `docker compose logs tracker`
- Verify your location coordinates are correct
- Increase search radius if needed
- Check if you're in active hours (8 AM - 8 PM)

### Dashboard not loading?
- Check: `curl http://localhost:8000/dashboard.html`
- View web logs: `docker compose logs web`
- Verify port 8000 is not in use

### TV not connecting?
- Check TV controller logs: `docker compose logs tv-controller`
- Verify TV is on and on same network
- Try manual IP if auto-discovery fails
- First connection needs TV screen approval

## 🎉 You're All Set!

Your flight tracker is running and ready to show your son amazing flights passing overhead!

**Enjoy tracking flights! ✈️👶**

