#!/bin/bash
# macOS: isolate the USB Ethernet (en13, SK-D847N) for U-Boot TFTP/initramfs.
set -euo pipefail
SERVICE="USB 10/100/1000 LAN"
sudo networksetup -setairportpower en0 off
sudo networksetup -setmanual "$SERVICE" 192.168.1.100 255.255.255.0 192.168.1.1
echo "en13 IP: $(ipconfig getifaddr en13 || echo MISSING)"
echo '--- route to 192.168.1.1 (must say interface: en13) ---'
route -n get 192.168.1.1 | sed -n '1,8p'
