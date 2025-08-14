import websocket
import json
import time
import threading

class WebSocketClient:
    def __init__(self, url, origin):

        # Add bot origin (the website where Seezar is installed)
        headers = {
            "Origin": origin
        }
        
        self.url = url
        self.headers = headers
        self.ws = None
        self.ping_thread = None
        self.running = True

    def connect(self):
        self.ws = websocket.WebSocket()
        self.ws.connect(self.url, header=self.headers)

        # Start the ping thread once connection is established
        self.start_ping()  

    def start_ping(self):
        self.ping_thread = threading.Thread(target=self.ping_every_two_minutes)
        self.ping_thread.start()

    def ping_every_two_minutes(self):
        while self.running:
            
            # Wait for 1 minute
            time.sleep(60)

            if self.ws:

                # Attempt to send a ping
                try:
                    self.send_ping()
                except (websocket.WebSocketConnectionClosedException, ConnectionError):
                    
                    # Stop the ping thread if WebSocket is closed
                    print("WebSocket is closed. Stopping ping attempts.")
                    self.running = False
            else:
                print("WebSocket is not initialized. Stopping ping attempts.")
                self.running = False

    def send_handshake(self, client_id, bot_id, anonymous_id, seez_session_id):
        if not self.ws:
            raise ConnectionError("WebSocket is not connected.")
        
        # Handshake message detail
        handshake_message = {
            "operation": "handShake",
            "headers": {
                "client-id": client_id,
                "client-seezar-bot-id": bot_id,
                "seez-anonymous-id": anonymous_id,
                "seez-session-id": seez_session_id
            }
        }
        
        self.ws.send(json.dumps(handshake_message))

    def request_metadata(self):
        if not self.ws:
            raise ConnectionError("WebSocket is not connected.")
        
        # Request message detail
        request_message = {
            "operation": "metaData",
        }
        
        self.ws.send(json.dumps(request_message))

    def send_message(self, message):
        if not self.ws:
            raise ConnectionError("WebSocket is not connected.")

        # Message operation
        test_message = {
            "operation": "sendMessage",
            "message_in": message
        }

        self.ws.send(json.dumps(test_message))

    def send_ping(self):
        if not self.ws:
            raise ConnectionError("WebSocket is not connected.")
        
        # Ping operation
        ping_message = {
            "operation": "ping"
        }
        
        self.ws.send(json.dumps(ping_message))

    def receive_handshake(self):
        if not self.ws:
            raise ConnectionError("WebSocket is not connected.")
        return self.ws.recv()

    def receive_metadata(self):
        if not self.ws:
            raise ConnectionError("WebSocket is not connected.")
        return self.ws.recv()

    def receive_messages(self):

        # Collect all chunked messages until 'done' or more than twice 'timed out' is received

        if not self.ws:
            raise ConnectionError("WebSocket is not connected.")
        
        complete_message = ""

        # Initialize a counter for timeout messages
        timeout_count = 0

        while True:
        
            # Receive a chuck message
            chunk = self.ws.recv()

            # Clean chunk message from incoming "pong"
            chunk_cleaned = chunk.replace('pong', '')

            # Stitch chunk msgs together
            complete_message += chunk_cleaned

            # Check for "Endpoint request timed out" and increment the count if found
            if "Endpoint request timed out" in chunk_cleaned:
                timeout_count += 1
            
            # Stop collecting messages when "done" is present or when there are more than 2 "Endpoint request timed out"
            if '"done":true' in chunk_cleaned or timeout_count > 2:
                break

        return complete_message

    def close(self):

        # Stop the ping thread
        self.running = False

        if self.ws:
            self.ws.close()

        # Wait for the ping thread to finish
        if self.ping_thread:
            self.ping_thread.join()