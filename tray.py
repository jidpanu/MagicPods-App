#!/usr/bin/env python3
"""
System tray icon and menu for MagicPods App
"""

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('AppIndicator3', '0.1')

from gi.repository import Gtk, Gdk, GLib
from settings import SettingsWindow


class MagicPodsTray:
    def __init__(self, ws_client):
        self.ws_client = ws_client
        self.connected = False
        self.current_device = None
        self.battery = None
        self.anc_mode = 0
        self.settings_window = None
        
        # Create AppIndicator
        self.indicator = AppIndicator3.Indicator.new(
            'magicpods',
            'audio-headphones-symbolic',
            AppIndicator3.IndicatorCategory.APPLICATION_STATUS
        )
        self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
        
        # Build menu
        self._build_menu()
        self.indicator.set_menu(self.menu)
    
    def _build_menu(self):
        self.menu = Gtk.Menu()
        
        # Status item
        self.status_item = Gtk.MenuItem(label='Disconnected')
        self.status_item.set_sensitive(False)
        self.menu.append(self.status_item)
        
        self.menu.append(Gtk.SeparatorMenuItem())
        
        # Device section
        self.device_item = Gtk.MenuItem(label='No device')
        self.device_item.set_sensitive(False)
        self.menu.append(self.device_item)
        
        self.menu.append(Gtk.SeparatorMenuItem())
        
        # ANC section
        anc_label = Gtk.MenuItem(label='Noise Control')
        anc_label.set_sensitive(False)
        self.menu.append(anc_label)
        
        self.anc_off = Gtk.RadioMenuItem(label='Off')
        self.anc_off.connect('activate', lambda _: self._set_anc(0))
        self.menu.append(self.anc_off)
        
        self.anc_transp = Gtk.RadioMenuItem(group=self.anc_off, label='Transparency')
        self.anc_transp.connect('activate', lambda _: self._set_anc(2))
        self.menu.append(self.anc_transp)
        
        self.anc_nc = Gtk.RadioMenuItem(group=self.anc_off, label='Noise Cancellation')
        self.anc_nc.connect('activate', lambda _: self._set_anc(16))
        self.menu.append(self.anc_nc)
        
        self.menu.append(Gtk.SeparatorMenuItem())
        
        # Battery section
        self.battery_item = Gtk.MenuItem(label='Battery: --')
        self.battery_item.set_sensitive(False)
        self.menu.append(self.battery_item)
        
        self.menu.append(Gtk.SeparatorMenuItem())
        
        # Settings
        settings_item = Gtk.MenuItem(label='Settings')
        settings_item.connect('activate', self._open_settings)
        self.menu.append(settings_item)
        
        # Quit
        quit_item = Gtk.MenuItem(label='Quit')
        quit_item.connect('activate', self._quit)
        self.menu.append(quit_item)
        
        self.menu.show_all()
    
    def _set_anc(self, mode):
        self.ws_client.set_anc_mode(mode)
        self.anc_mode = mode
        # Update radio buttons
        self.anc_off.set_active(mode == 0)
        self.anc_transp.set_active(mode == 2)
        self.anc_nc.set_active(mode == 16)
    
    def _open_settings(self, widget=None):
        if self.settings_window is None:
            self.settings_window = SettingsWindow()
        self.settings_window.show_all()
        self.settings_window.present()
    
    def _quit(self, widget=None):
        Gtk.main_quit()
    
    def set_connected(self, connected):
        self.connected = connected
        if connected:
            self.status_item.set_label('Connected to MagicPodsCore')
            self.indicator.set_icon_full('audio-headphones-symbolic', 'MagicPods')
        else:
            self.status_item.set_label('Disconnected')
            self.indicator.set_icon_full('audio-headphones-disconnected-symbolic', 'MagicPods')
    
    def update_device(self, device):
        self.current_device = device
        name = device.get('name', 'Unknown')
        connected = device.get('connected', False)
        if connected:
            self.device_item.set_label(f'Device: {name}')
        else:
            self.device_item.set_label(f'{name} (disconnected)')
    
    def update_battery(self, battery):
        self.battery = battery
        parts = []
        if 'left' in battery:
            parts.append(f"L:{battery['left'].get('battery', '?')}%")
        if 'right' in battery:
            parts.append(f"R:{battery['right'].get('battery', '?')}%")
        if 'case' in battery:
            parts.append(f"C:{battery['case'].get('battery', '?')}%")
        
        if parts:
            self.battery_item.set_label(f"Battery: {' '.join(parts)}")
        else:
            self.battery_item.set_label('Battery: N/A')
    
    def update_anc(self, anc_state):
        """Update ANC mode display"""
        self.anc_mode = anc_state
        if anc_state == 0:
            self.anc_off.set_active(True)
        elif anc_state == 2:
            self.anc_transp.set_active(True)
        elif anc_state == 16:
            self.anc_nc.set_active(True)


# Import AppIndicator3
try:
    gi.require_version('AppIndicator3', '0.1')
    from gi.repository import AppIndicator3
except (ValueError, ImportError):
    AppIndicator3 = None
    print("[MagicPods] Warning: AppIndicator3 not available")