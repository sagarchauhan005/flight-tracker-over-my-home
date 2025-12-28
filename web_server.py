
import http.server
import socketserver
import os
import json
import urllib.parse
# History disabled per user request
# from flight_history import add_flight, get_recent_flights
from educational_content import get_educational_content

# Try to import TTS libraries (optional)
try:
    from gtts import gTTS
    import io
    TTS_AVAILABLE = True
    print("gTTS available - server-side TTS enabled")
except ImportError:
    TTS_AVAILABLE = False
    print("gTTS not available - server-side TTS disabled. Install with: pip install gtts")

PORT = 8000
DIRECTORY = os.path.dirname(os.path.realpath(__file__))

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_GET(self):
        """Handle GET requests for API endpoints."""
        # TTS endpoint for text-to-speech
        if self.path.startswith('/tts?'):
            try:
                # Parse query parameters
                parsed_path = urllib.parse.urlparse(self.path)
                query_params = urllib.parse.parse_qs(parsed_path.query)
                text = query_params.get('text', [''])[0]
                
                if not text:
                    self.send_response(400)
                    self.send_header('Content-type', 'text/plain')
                    self.end_headers()
                    self.wfile.write(b"No text provided")
                    return
                
                # Generate speech audio
                if TTS_AVAILABLE:
                    try:
                        print(f"Generating TTS for: {text[:50]}...")
                        tts = gTTS(text=text, lang='en', slow=False)
                        audio_buffer = io.BytesIO()
                        tts.write_to_fp(audio_buffer)
                        audio_buffer.seek(0)
                        audio_data = audio_buffer.read()
                        print(f"Generated {len(audio_data)} bytes of MP3 audio")
                        
                        # Use MP3 format (widely supported, including TV browsers)
                        content_type = 'audio/mpeg'
                        
                        # Verify audio data is valid (should start with MP3 sync word)
                        if len(audio_data) > 0 and audio_data[:2] != b'\xff\xfb' and audio_data[:2] != b'\xff\xf3':
                            print(f"Warning: Audio data might not be valid MP3 (starts with: {audio_data[:4].hex()})")
                        else:
                            print(f"Audio data verified: Valid MP3 format, {len(audio_data)} bytes")
                        
                        self.send_response(200)
                        self.send_header('Content-type', content_type)
                        self.send_header('Content-Length', str(len(audio_data)))
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self.send_header('Cache-Control', 'no-cache')
                        self.send_header('Accept-Ranges', 'bytes')
                        self.end_headers()
                        self.wfile.write(audio_data)
                        print(f"Sent {len(audio_data)} bytes of {content_type}")
                    except Exception as e:
                        print(f"TTS generation error: {e}")
                        import traceback
                        traceback.print_exc()
                        raise
                else:
                    # Fallback: return text as JSON for client-side handling
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({"text": text, "tts_available": False}).encode())
            except Exception as e:
                print(f"TTS error: {e}")
                self.send_response(500)
                self.send_header('Content-type', 'text/plain')
                self.end_headers()
                self.wfile.write(f"TTS error: {str(e)}".encode())
            return
        
        # Flight history endpoint disabled per user request
        # For all other GET requests, use default file serving
        super().do_GET()

    def do_POST(self):
        if self.path == '/message':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            with open(os.path.join(DIRECTORY, 'message.txt'), 'w') as f:
                f.write(post_data.decode('utf-8'))
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"Message updated successfully")
        
        elif self.path == '/flight':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                flight_data = json.loads(post_data.decode('utf-8'))
                
                # Save to flight.json
                with open(os.path.join(DIRECTORY, 'flight.json'), 'w') as f:
                    json.dump(flight_data, f, indent=2)
                
                # History saving disabled - not needed per user request
                # add_flight(flight_data)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "success"}).encode())
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode())
        
        elif self.path == '/tv-trigger':
            # This endpoint is called by flight tracker to notify TV controller
            # The TV controller monitors the flight.json file, so this is just a notification
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "notified"}).encode())
        
        elif self.path == '/educational-content':
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length > 0:
                post_data = self.rfile.read(content_length)
                try:
                    flight_data = json.loads(post_data.decode('utf-8'))
                    edu_content = get_educational_content(flight_data)
                    # Return a simple fact for the animation
                    fact_text = edu_content.get('aircraft', {}).get('fact') or edu_content.get('general_fact', 'Airplanes are amazing!')
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({"fact": fact_text}).encode())
                except Exception as e:
                    self.send_response(500)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode())
            else:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "No data"}).encode())

        else:
            self.send_response(404)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"Not Found")

with socketserver.TCPServer(("0.0.0.0", PORT), CustomHandler) as httpd:
    print(f"Serving at port {PORT}")
    print("You can now access your dashboard at http://<YOUR_LAPTOP_IP>:{PORT}/dashboard.html")
    print("To update the message, send a POST request to http://<YOUR_LAPTOP_IP>:{PORT}/message")
    print("To update the flight data, send a POST request to http://<YOUR_LAPTOP_IP>:{PORT}/flight")
    httpd.serve_forever()
