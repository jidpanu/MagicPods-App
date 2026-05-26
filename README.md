name: MagicPods App
description: Desktop app to control MagicPodsCore - AirPods, Beats, Galaxy Buds
homepage: https://github.com/jidpanu/MagicPods-gnome
version: 1.0.0
license: MIT

dependencies:
  python3
  python3-gobject
  python3-websockets
  gtk3
  
features:
  - Connect to MagicPodsCore WebSocket
  - Show device status
  - Control ANC (Off, Transparency, Noise Cancellation)
  - Show battery levels
  - Device connect/disconnect
  - Reconnection logic
  - System tray icon
  - Settings panel