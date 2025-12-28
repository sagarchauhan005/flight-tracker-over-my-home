"""
Automatic TV Takeover Service
Monitors for new flights and automatically switches TV to dashboard.
Automatically discovers Samsung TVs on the network.
"""

import os
import json
import time
import socket
import struct
import re
from datetime import datetime
from samsung_tv_controller import SamsungTVController

# Configuration
TV_IP = os.getenv('TV_IP', '')  # Can be manually set, otherwise auto-discovered
ENABLED = os.getenv('TV_AUTO_ENABLED', 'false').lower() == 'true'
FLIGHT_FILE = os.getenv('FLIGHT_FILE', 'flight.json')
CHECK_INTERVAL = int(os.getenv('TV_CHECK_INTERVAL', '5'))  # Check every 5 seconds
WEB_SERVER_PORT = int(os.getenv('WEB_SERVER_PORT', '8000'))
DISCOVERY_INTERVAL = int(os.getenv('TV_DISCOVERY_INTERVAL', '300'))  # Re-discover every 5 minutes

def get_local_ip():
    """Gets the local IP address of the machine."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

def get_network_subnet(ip):
    """Get network subnet from IP address."""
    parts = ip.split('.')
    if len(parts) == 4:
        return f"{parts[0]}.{parts[1]}.{parts[2]}"
    return None

def discover_samsung_tvs(timeout=3):
    """
    Discover Samsung TVs on the network using SSDP (Simple Service Discovery Protocol).
    Returns list of discovered TV IP addresses.
    """
    discovered_tvs = []
    
    try:
        # SSDP M-SEARCH message for Samsung TVs
        ssdp_message = (
            "M-SEARCH * HTTP/1.1\r\n"
            "HOST: 239.255.255.250:1900\r\n"
            "MAN: \"ssdp:discover\"\r\n"
            "ST: urn:samsung.com:device:RemoteControlReceiver:1\r\n"
            "MX: 3\r\n"
            "\r\n"
        ).encode('utf-8')
        
        # Create UDP socket for SSDP
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
        sock.settimeout(timeout)
        
        # Send M-SEARCH
        sock.sendto(ssdp_message, ('239.255.255.250', 1900))
        
        # Listen for responses
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                data, addr = sock.recvfrom(1024)
                response = data.decode('utf-8', errors='ignore')
                
                # Check if it's a Samsung TV response
                if 'samsung' in response.lower() or 'ST: urn:samsung.com' in response:
                    # Extract IP from response
                    ip = addr[0]
                    if ip not in discovered_tvs:
                        discovered_tvs.append(ip)
                        print(f"Discovered Samsung TV at: {ip}")
            except socket.timeout:
                break
            except Exception as e:
                continue
        
        sock.close()
        
    except Exception as e:
        print(f"Error during SSDP discovery: {e}")
    
    # Fallback: Try scanning common IP ranges if SSDP doesn't work
    if not discovered_tvs:
        print("SSDP discovery found no TVs. Trying alternative discovery...")
        discovered_tvs = scan_network_for_tv()
    
    return discovered_tvs

def scan_network_for_tv():
    """
    Alternative discovery: Try to connect to common IP ranges.
    This is slower but more reliable if SSDP is blocked.
    """
    discovered = []
    local_ip = get_local_ip()
    subnet = get_network_subnet(local_ip)
    
    if not subnet:
        return discovered
    
    print(f"Scanning network {subnet}.x for Samsung TVs (this may take a moment)...")
    
    # Prioritize common TV IPs (often .100, .101, etc.)
    priority_ips = [f"{subnet}.{i}" for i in [100, 101, 102, 103, 200, 201, 202, 50, 51, 52]]
    
    # Test priority IPs first
    for ip in priority_ips:
        if ip == local_ip:
            continue
        
        try:
            # Quick port check for Samsung TV WebSocket port (8002)
            test_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            test_sock.settimeout(0.3)
            result = test_sock.connect_ex((ip, 8002))
            test_sock.close()
            
            if result == 0:  # Port is open - likely a Samsung TV
                discovered.append(ip)
                print(f"Found potential Samsung TV at: {ip} (port 8002 open)")
                break  # Found one, stop scanning
        except:
            continue
    
    return discovered

def find_samsung_tv():
    """
    Main function to find a Samsung TV.
    Tries manual IP first, then SSDP discovery, then network scan.
    """
    # If TV_IP is manually set, use it
    if TV_IP:
        print(f"Using manually configured TV IP: {TV_IP}")
        return TV_IP
    
    print("Auto-discovering Samsung TV on network...")
    
    # Try SSDP discovery first (fastest)
    discovered = discover_samsung_tvs(timeout=5)
    
    if discovered:
        print(f"Found {len(discovered)} Samsung TV(s). Using: {discovered[0]}")
        return discovered[0]
    
    print("No TV found via SSDP. Trying network scan...")
    discovered = scan_network_for_tv()
    
    if discovered:
        print(f"Found TV via network scan: {discovered[0]}")
        return discovered[0]
    
    return None

def get_dashboard_url():
    """Get the dashboard URL based on environment."""
    # In Docker with host network, use detected IP
    if os.getenv('DOCKER_ENV'):
        # If DASHBOARD_HOST is set, use it; otherwise auto-detect
        host = os.getenv('DASHBOARD_HOST', '')
        if host:
            return f"http://{host}:{WEB_SERVER_PORT}/dashboard.html"
        else:
            # Auto-detect local IP (works with host network mode)
            local_ip = get_local_ip()
            return f"http://{local_ip}:{WEB_SERVER_PORT}/dashboard.html"
    else:
        # Running locally
        local_ip = get_local_ip()
        return f"http://{local_ip}:{WEB_SERVER_PORT}/dashboard.html"

def get_last_flight_time():
    """Get the timestamp of the last flight from flight.json."""
    try:
        if os.path.exists(FLIGHT_FILE):
            with open(FLIGHT_FILE, 'r') as f:
                flight_data = json.load(f)
                timestamp_str = flight_data.get('timestamp')
                if timestamp_str:
                    # Parse ISO format timestamp
                    try:
                        return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                    except:
                        # Fallback for different formats
                        return datetime.fromisoformat(timestamp_str)
    except Exception as e:
        print(f"Error reading flight file: {e}")
    return None

def launch_dashboard_on_tv(tv_controller, dashboard_url):
    """Launch the dashboard on the TV."""
    try:
        print(f"\n{'='*60}")
        print(f"🚀 FLIGHT DETECTED - Launching Dashboard on TV!")
        print(f"{'='*60}")
        print(f"Dashboard URL: {dashboard_url}")
        
        # Launch browser with dashboard URL
        tv_controller.launch_browser(dashboard_url)
        time.sleep(3)  # Give TV time to switch to browser
        
        # Try to make it fullscreen - press Enter to confirm/activate
        print("Activating fullscreen mode...")
        tv_controller.send_key("KEY_ENTER")
        time.sleep(1)
        
        # Optional: Send another Enter to ensure it's active
        tv_controller.send_key("KEY_ENTER")
        
        print("✅ Dashboard launched successfully on TV!")
        print(f"{'='*60}\n")
        return True
    except Exception as e:
        print(f"❌ Error launching dashboard on TV: {e}")
        return False

def main():
    """Main loop for TV auto controller."""
    if not ENABLED:
        print("TV auto controller is disabled. Set TV_AUTO_ENABLED=true to enable.")
        return
    
    # Auto-discover TV if not manually configured
    tv_ip = find_samsung_tv()
    
    if not tv_ip:
        print("Could not find Samsung TV on network.")
        print("Options:")
        print("  1. Make sure TV is powered on and connected to the same network")
        print("  2. Set TV_IP environment variable manually")
        print("  3. TV will be re-discovered automatically every 5 minutes")
        # Don't exit - keep trying to discover
        tv_ip = None
    
    print("--- TV Auto Controller Started ---")
    if tv_ip:
        print(f"TV IP: {tv_ip}")
    else:
        print("TV IP: Auto-discovering...")
    print(f"Monitoring flight file: {FLIGHT_FILE}")
    print(f"Dashboard URL: {get_dashboard_url()}")
    
    last_processed_time = None
    tv_controller = None
    tv_connected = False
    last_connection_attempt = 0
    last_discovery_attempt = 0
    connection_cooldown = 60  # Wait 60 seconds between connection attempts
    
    while True:
        try:
            current_time = datetime.now()
            current_timestamp = current_time.timestamp()
            
            # Re-discover TV if not found or every DISCOVERY_INTERVAL
            if not tv_ip or (current_timestamp - last_discovery_attempt) > DISCOVERY_INTERVAL:
                if not tv_ip or not tv_connected:
                    print("Attempting to discover/rediscover Samsung TV...")
                    discovered_ip = find_samsung_tv()
                    if discovered_ip:
                        tv_ip = discovered_ip
                        tv_connected = False  # Force reconnection with new IP
                    last_discovery_attempt = current_timestamp
            
            # Try to connect to TV if not connected
            if tv_ip and not tv_connected:
                if (current_timestamp - last_connection_attempt) > connection_cooldown:
                    print(f"Attempting to connect to TV at {tv_ip}...")
                    tv_controller = SamsungTVController(tv_ip)
                    tv_connected = tv_controller.connect()
                    last_connection_attempt = current_timestamp
                    
                    if not tv_connected:
                        print(f"Could not connect to TV. Will retry in {connection_cooldown} seconds.")
                        time.sleep(CHECK_INTERVAL)
                        continue
                else:
                    time.sleep(CHECK_INTERVAL)
                    continue
            
            # If no TV found, just wait and try discovery again
            if not tv_ip:
                time.sleep(CHECK_INTERVAL)
                continue
            
            # Check for new flights
            flight_time = get_last_flight_time()
            
            if flight_time:
                # Check if this is a new flight (within last 2 minutes and different from last processed)
                time_diff = (current_time - flight_time.replace(tzinfo=None)).total_seconds()
                
                if time_diff < 120 and (last_processed_time is None or flight_time != last_processed_time):
                    print(f"New flight detected! Timestamp: {flight_time}")
                    last_processed_time = flight_time
                    
                    # Launch dashboard on TV
                    dashboard_url = get_dashboard_url()
                    if launch_dashboard_on_tv(tv_controller, dashboard_url):
                        print("Successfully launched dashboard on TV!")
                    else:
                        print("Failed to launch dashboard on TV.")
            
            time.sleep(CHECK_INTERVAL)
            
        except KeyboardInterrupt:
            print("\nShutting down TV auto controller...")
            if tv_controller and tv_connected:
                tv_controller.close()
            break
        except Exception as e:
            print(f"Error in TV auto controller: {e}")
            tv_connected = False
            time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()

