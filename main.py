#!/usr/bin/env python3
"""
MagicPods App - Desktop application to control MagicPodsCore
Connects to AirPods, Beats, Galaxy Buds via MagicPodsCore WebSocket
"""

import sys
import os

# Add lib to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('AppIndicator3', '0.1')
gi.require_version('Gdk', '3.0')

from gi.repository import Gtk, Gdk, GLib
from tray import MagicPodsTray
from ws_client import MagicPodsWebSocketClient
from settings import SettingsWindow

class MagicPodsApp:
    def __init__(self):
        self.ws_client = MagicPodsWebSocketClient()
        self.tray = MagicPodsTray(self.ws_client)
        self.settings_window = None
        
        # Connect signals
        self.ws_client.connect('connected', self._on_connected)
        self.ws_client.connect('disconnected', self._on_disconnected)
        self.ws_client.connect('device-updated', self._on_device_updated)
        self.ws_client.connect('battery-updated', self._on_battery_updated)
        self.ws_client.connect('error', self._on_error)
        
        # Start WebSocket connection
        self.ws_client.connect_to_host()
    
    def _on_connected(self, client):
        print("[MagicPods] Connected to MagicPodsCore")
        self.tray.set_connected(True)
    
    def _on_disconnected(self, client):
        print("[MagicPods] Disconnected from MagicPodsCore")
        self.tray.set_connected(False)
    
    def _on_device_updated(self, client, device):
        print(f"[MagicPods] Device updated: {device}")
        self.tray.update_device(device)
    
    def _on_battery_updated(self, client, battery):
        print(f"[MagicPods] Battery: {battery}")
        self.tray.update_battery(battery)
    
    def _on_error(self, client, error):
        print(f"[MagicPods] Error: {error}")
    
    def open_settings(self):
        if self.settings_window is None:
            self.settings_window = SettingsWindow()
        self.settings_window.show_all()
    
    def quit(self):
        self.ws_client.disconnect()
        Gtk.main_quit()


def main():
    app = MagicPodsApp()
    
    # Setup signal handlers
    signal_handler = lambda s, data: None
    try:
        from signal import signal, SIGINT, SIGTERM
        signal(SIGINT, lambda s, f: app.quit())
        signal(SIGTERM, lambda s, f: app.quit())
    except:
        pass
    
    print("[MagicPods] App started - look for the tray icon")
    Gtk.main()


if __name__ == '__main__':
    main()