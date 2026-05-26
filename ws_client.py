#!/usr/bin/env python3
"""
WebSocket client for MagicPodsCore
Connects to ws://172.0.1.0:2020/ and handles device communication
"""

import json
import threading
import traceback
import gi
gi.require_version('GObject', '2.0')
from gi.repository import GObject, GLib

try:
    import websocket
    WEBSOCKET_AVAILABLE = True
except ImportError:
    WEBSOCKET_AVAILABLE = False
    print("[MagicPods] Warning: websocket-client not installed, pip install websocket-client")


class MagicPodsWebSocketClient(GObject.Object):
    """
    WebSocket client that connects to MagicPodsCore
    Emits signals: 'connected', 'disconnected', 'device-updated', 'battery-updated', 'error'
    """
    
    __gsignals__ = {
        'connected': (GObject.SIGNAL_RUN_FIRST, None, ()),
        'disconnected': (GObject.SIGNAL_RUN_FIRST, None, ()),
        'device-updated': (GObject.SIGNAL_RUN_FIRST, None, (dict,)),
        'battery-updated': (GObject.SIGNAL_RUN_FIRST, None, (dict,)),
        'error': (GObject.SIGNAL_RUN_FIRST, None, (str,)),
    }
    
    def __init__(self, host='172.0.1.0', port=2020):
        super().__init__()
        self.host = host
        self.port = port
        self.uri = f'ws://{host}:{port}/'
        self.ws = None
        self.running = False
        self._reconnect_timeout = None
        self._reconnect_delay = 2  # seconds
        self._max_reconnect_delay = 60
        self._devices = {}
        
    def connect_to_host(self):
        """Start connection to MagicPodsCore"""
        if not WEBSOCKET_AVAILABLE:
            self.emit('error', 'websocket-client library not installed')
            return
            
        self.running = True
        thread = threading.Thread(target=self._run_client, daemon=True)
        thread.start()
    
    def _run_client(self):
        """Run WebSocket client in background thread"""
        while self.running:
            try:
                print(f"[MagicPods] Connecting to {self.uri}")
                self.ws = websocket.WebSocketApp(
                    self.uri,
                    on_open=self._on_open,
                    on_message=self._on_message,
                    on_error=self._on_error,
                    on_close=self._on_close
                )
                self.ws.run_forever(ping_interval=30, ping_timeout=10)
            except Exception as e:
                print(f"[MagicPods] WebSocket error: {e}")
                traceback.print_exc()
            
            if self.running:
                print(f"[MagicPods] Reconnecting in {self._reconnect_delay}s...")
                GLib.idle_add(self.emit, 'disconnected')
                self._schedule_reconnect()
                # Simple sleep in thread
                import time
                time.sleep(self._reconnect_delay)
                self._reconnect_delay = min(self._reconnect_delay * 2, self._max_reconnect_delay)
    
    def _on_open(self, ws):
        print("[MagicPods] WebSocket connected")
        self._reconnect_delay = 2  # Reset delay on successful connection
        GLib.idle_add(self.emit, 'connected')
        
        # Request initial status
        self.send({'method': 'GetAll'})
    
    def _on_message(self, ws, message):
        try:
            data = json.loads(message)
            print(f"[MagicPods] Received: {data}")
            self._handle_message(data)
        except json.JSONDecodeError as e:
            print(f"[MagicPods] JSON decode error: {e}")
    
    def _on_error(self, ws, error):
        print(f"[MagicPods] WebSocket error: {error}")
        GLib.idle_add(self.emit, 'error', str(error))
    
    def _on_close(self, ws, close_code, close_msg):
        print(f"[MagicPods] WebSocket closed: {close_code} - {close_msg}")
        GLib.idle_add(self.emit, 'disconnected')
    
    def _handle_message(self, data):
        """Process message from MagicPodsCore"""
        # Extract device info from the response
        if 'result' in data:
            result = data['result']
            
            # Handle device info
            if 'headphones' in result:
                for device in result['headphones']:
                    device_id = device.get('address', device.get('name', 'unknown'))
                    self._devices[device_id] = device
                    GLib.idle_add(self.emit, 'device-updated', device)
            
            # Handle active device info (battery, ANC, etc.)
            if 'info' in result:
                info = result['info']
                if 'capabilities' in info:
                    caps = info['capabilities']
                    if 'battery' in caps:
                        GLib.idle_add(self.emit, 'battery-updated', caps['battery'])
    
    def _schedule_reconnect(self):
        """Schedule reconnection with exponential backoff"""
        if self._reconnect_timeout:
            return
        
        def do_reconnect():
            self._reconnect_timeout = None
            if self.running:
                self._run_client()
        
        self._reconnect_timeout = GLib.timeout_add(
            GLib.PRIORITY_DEFAULT, 
            self._reconnect_delay * 1000, 
            do_reconnect
        )
    
    def send(self, message):
        """Send message to MagicPodsCore"""
        if self.ws:
            try:
                self.ws.send(json.dumps(message))
                print(f"[MagicPods] Sent: {message}")
            except Exception as e:
                print(f"[MagicPods] Send error: {e}")
                self.emit('error', str(e))
    
    def set_anc_mode(self, mode):
        """
        Set ANC mode on connected device
        mode: 0 = off, 2 = transparency, 16 = noise cancellation
        """
        # Find connected device
        for device_id, device in self._devices.items():
            if device.get('connected'):
                self.send({
                    'method': 'SetCapabilities',
                    'arguments': {
                        'address': device_id,
                        'capabilities': {
                            'anc': {'selected': mode}
                        }
                    }
                })
                return
        
        print("[MagicPods] No connected device found for ANC control")
    
    def connect_device(self, device_id):
        """Connect to a device"""
        self.send({
            'method': 'ConnectDevice',
            'address': device_id
        })
    
    def disconnect_device(self, device_id):
        """Disconnect from a device"""
        self.send({
            'method': 'DisconnectDevice',
            'address': device_id
        })
    
    def disconnect(self):
        """Disconnect and stop reconnecting"""
        self.running = False
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
        if self._reconnect_timeout:
            GLib.source_remove(self._reconnect_timeout)
            self._reconnect_timeout = None