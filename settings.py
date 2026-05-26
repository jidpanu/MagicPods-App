#!/usr/bin/env python3
"""
Settings window for MagicPods App
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk


class SettingsWindow(Gtk.Window):
    def __init__(self):
        Gtk.Window.__init__(self, title='MagicPods Settings')
        self.set_default_size(400, 300)
        self.set_border_width(20)
        
        notebook = Gtk.Notebook()
        self.add(notebook)
        
        notebook.append_page(self._create_connection_tab(), Gtk.Label('Connection'))
        notebook.append_page(self._create_ui_tab(), Gtk.Label('UI'))
        notebook.append_page(self._create_about_tab(), Gtk.Label('About'))
    
    def _create_connection_tab(self):
        grid = Gtk.Grid()
        grid.set_row_spacing(12)
        grid.set_column_spacing(12)
        row = 0
        
        title = Gtk.Label()
        title.set_markup('<b>Connection Settings</b>')
        title.set_alignment(0, 0.5)
        grid.attach(title, 0, row, 2, 1)
        row += 1
        
        host_label = Gtk.Label(label='Host:')
        host_label.set_alignment(0, 0.5)
        grid.attach(host_label, 0, row, 1, 1)
        
        host_entry = Gtk.Entry()
        host_entry.set_text('172.0.1.0')
        host_entry.set_hexpand(True)
        grid.attach(host_entry, 1, row, 1, 1)
        row += 1
        
        port_label = Gtk.Label(label='Port:')
        port_label.set_alignment(0, 0.5)
        grid.attach(port_label, 0, row, 1, 1)
        
        port_entry = Gtk.Entry()
        port_entry.set_text('2020')
        port_entry.set_hexpand(True)
        grid.attach(port_entry, 1, row, 1, 1)
        row += 1
        
        reconnect_switch = Gtk.Switch()
        reconnect_switch.set_active(True)
        grid.attach(Gtk.Label(label='Auto Reconnect:'), 0, row, 1, 1)
        grid.attach(reconnect_switch, 1, row, 1, 1)
        row += 1
        
        save_btn = Gtk.Button(label='Save')
        save_btn.connect('clicked', self._on_save_connection, host_entry, port_entry)
        save_btn.set_halign(Gtk.Align.END)
        grid.attach(save_btn, 1, row, 1, 1)
        
        return grid
    
    def _create_ui_tab(self):
        grid = Gtk.Grid()
        grid.set_row_spacing(12)
        grid.set_column_spacing(12)
        row = 0
        
        title = Gtk.Label()
        title.set_markup('<b>UI Settings</b>')
        title.set_alignment(0, 0.5)
        grid.attach(title, 0, row, 2, 1)
        row += 1
        
        battery_switch = Gtk.Switch()
        battery_switch.set_active(True)
        grid.attach(Gtk.Label(label='Show Battery:'), 0, row, 1, 1)
        grid.attach(battery_switch, 1, row, 1, 1)
        row += 1
        
        anc_switch = Gtk.Switch()
        anc_switch.set_active(True)
        grid.attach(Gtk.Label(label='Show ANC Controls:'), 0, row, 1, 1)
        grid.attach(anc_switch, 1, row, 1, 1)
        
        return grid
    
    def _create_about_tab(self):
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        vbox.set_border_width(20)
        
        title = Gtk.Label()
        title.set_markup('<b>MagicPods App</b>\nVersion 1.0.0')
        vbox.pack_start(title, False, False, 0)
        
        desc = Gtk.Label()
        desc.set_text('Control AirPods, Beats, Galaxy Buds via MagicPodsCore')
        desc.set_line_wrap(True)
        vbox.pack_start(desc, False, False, 0)
        
        link = Gtk.Label()
        link.set_markup('<a href="https://github.com/jidpanu/MagicPods-gnome">GitHub Repository</a>')
        vbox.pack_start(link, False, False, 0)
        
        return vbox
    
    def _on_save_connection(self, button, host_entry, port_entry):
        host = host_entry.get_text()
        port = port_entry.get_text()
        print(f'[MagicPods] Connection settings saved: {host}:{port}')