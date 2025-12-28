
import websocket
import json
import base64
import time
import socket
import ssl
import os
import sys

class SamsungTVController:
    def __init__(self, ip, name="PythonRemote"):
        self.ip = ip
        self.name = base64.b64encode(name.encode()).decode()
        self.token = None
        self.ws = None

    def connect(self):
        """Connects to the TV and handles authentication."""
        try:
            # The connection URL for modern Samsung TVs (2016+)
            # Use wss for secure connection if the TV supports it.
            url = f"wss://{self.ip}:8002/api/v2/channels/samsung.remote.control?name={self.name}"
            
            # Try to load token from file
            try:
                with open("tv_token.txt", "r") as f:
                    self.token = f.read()
                url += f"&token={self.token}"
            except FileNotFoundError:
                print("No token file found. Will request a new one.")

            self.ws = websocket.create_connection(url, sslopt={"cert_reqs": ssl.CERT_NONE})
            
            # The first message from the TV contains authentication details
            response = self.ws.recv()
            message = json.loads(response)

            if message['event'] == 'ms.channel.connect':
                print("Successfully connected to the TV.")
                if 'data' in message and 'token' in message['data']:
                    self.token = message['data']['token']
                    with open("tv_token.txt", "w") as f:
                        f.write(self.token)
                    print(f"New token received and saved: {self.token}")
                return True
            else:
                print(f"Connection failed. TV response: {message}")
                return False

        except websocket.WebSocketException as e:
            print(f"WebSocket connection failed: {e}")
            print("Please ensure the TV is on and connected to the network.")
            print("The first time you connect, you must accept the connection on the TV screen.")
            return False
        except Exception as e:
            print(f"An error occurred: {e}")
            return False

    def send_key(self, key):
        """Sends a key press command to the TV."""
        if not self.ws:
            print("Not connected to the TV.")
            return

        payload = {
            "method": "ms.remote.control",
            "params": {
                "Cmd": "Click",
                "DataOfCmd": key,
                "Option": "false",
                "TypeOfRemote": "SendRemoteKey"
            }
        }
        try:
            self.ws.send(json.dumps(payload))
            # Short delay to prevent overwhelming the TV
            time.sleep(0.1)
            print(f"Sent key: {key}")
        except websocket.WebSocketException as e:
            print(f"Failed to send key: {e}")

    def get_app_list(self):
        """Retrieves the list of installed applications."""
        if not self.ws:
            print("Not connected to the TV.")
            return None

        payload = {
            "method": "ms.channel.emit",
            "params": {
                "event": "ed.installedApp.get",
                "to": "host"
            }
        }
        try:
            self.ws.send(json.dumps(payload))
            response = self.ws.recv()
            apps = json.loads(response)
            
            # Handle different response formats
            if isinstance(apps, dict):
                if 'data' in apps:
                    data = apps['data']
                    if isinstance(data, dict) and 'data' in data:
                        return data['data']
                    elif isinstance(data, list):
                        return data
                elif 'result' in apps:
                    return apps['result']
            
            # If we can't parse, return None (will use fallback)
            print(f"Unexpected app list format: {type(apps)}")
            return None
        except websocket.WebSocketException as e:
            print(f"Failed to get app list: {e}")
        except (KeyError, json.JSONDecodeError, TypeError) as e:
            print(f"Could not parse app list from TV response: {e}")
        except Exception as e:
            print(f"Unexpected error getting app list: {e}")
        return None

    def launch_browser(self, url):
        """Launches the TV's web browser and navigates to a URL."""
        if not self.ws:
            print("Not connected to the TV.")
            return False
            
        print("Getting application list to find browser...")
        apps = self.get_app_list()
        if not apps:
            print("Could not get app list. Trying direct browser launch...")
            # Fallback: Try launching browser directly with known app ID
            browser_app_id = "org.tizen.browser"
        else:
            browser_app = None
            # Common browser app IDs for Tizen. Find the first match.
            browser_ids = ["org.tizen.browser"]
            for app in apps:
                if isinstance(app, dict) and app.get('appId', '').lower() in browser_ids:
                    browser_app = app
                    break
            
            if not browser_app:
                print("Could not find a browser application on the TV. Trying direct launch...")
                browser_app_id = "org.tizen.browser"
            else:
                print(f"Found browser: {browser_app.get('name', 'Unknown')} (ID: {browser_app.get('appId')})")
                browser_app_id = browser_app.get('appId', 'org.tizen.browser')
        
        payload = {
            "method": "ms.channel.emit",
            "params": {
                "event": "ed.apps.launch",
                "to": "host",
                "data": {
                    "appId": browser_app_id,
                    "action_type": "NATIVE_LAUNCH",
                    "content_id": url
                }
            }
        }
        
        try:
            self.ws.send(json.dumps(payload))
            print(f"Sent request to launch browser with URL: {url}")
            return True
        except websocket.WebSocketException as e:
            print(f"Failed to launch browser: {e}")
            return False
        except Exception as e:
            print(f"Unexpected error launching browser: {e}")
            return False

    def close(self):
        """Closes the WebSocket connection."""
        if self.ws:
            self.ws.close()
            print("Connection closed.")

def get_local_ip():
    """Gets the local IP address of the machine."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # doesn't even have to be reachable
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

if __name__ == '__main__':
    # --- Configuration ---
    # Get TV IP from environment variable or prompt user
    TV_IP = os.getenv('TV_IP', '')
    if not TV_IP:
        TV_IP = input("Enter your Samsung TV IP address: ").strip()
        if not TV_IP:
            print("TV IP is required. Set TV_IP environment variable or enter it when prompted.")
            sys.exit(1)
    
    LOCAL_IP = get_local_ip()
    DASHBOARD_URL = f"http://{LOCAL_IP}:8000/dashboard.html"

    # --- Available Keys ---
    # Navigation: KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_ENTER, KEY_RETURN
    # Numbers: KEY_0, KEY_1, ..., KEY_9
    # Volume: KEY_VOLUP, KEY_VOLDOWN, KEY_MUTE
    # Channel: KEY_CHUP, KEY_CHDOWN
    # Playback: KEY_PLAY, KEY_PAUSE, KEY_STOP, KEY_FF, KEY_REWIND
    # Other: KEY_MENU, KEY_HOME, KEY_SOURCE, KEY_POWER, KEY_INFO
    
    print("--- Samsung TV Controller ---")
    print("This script requires the 'websocket-client' library.")
    print("Install it with: pip install websocket-client")
    print(f"Your dashboard should be running at: {DASHBOARD_URL}")
    
    tv = SamsungTVController(TV_IP)
    
    if tv.connect():
        print("\n--- Interactive Mode ---")
        print("Enter a key to send (e.g., KEY_MENU, KEY_VOLUP), or:")
        print("  'apps' to list installed applications.")
        print("  'dashboard' to launch the family dashboard on the TV.")
        print("  'exit' to quit.")

        while True:
            command = input("> ").strip().lower()
            
            if command == 'exit':
                break
            elif command == 'apps':
                app_list = tv.get_app_list()
                if app_list:
                    print("Installed Applications:")
                    for app in app_list:
                        print(f"- {app['name']} (ID: {app['appId']})")
            elif command == 'dashboard':
                tv.launch_browser(DASHBOARD_URL)
            elif command.startswith("key_"):
                tv.send_key(command.upper())
            else:
                print("Invalid command. Please enter a valid key (e.g., KEY_VOLUP), 'apps', 'dashboard', or 'exit'.")

        tv.close()
    else:
        print("\nCould not connect to the TV. Please check the IP address and network connection.")
