#!/bin/bash
# macOS: restore the original settings after flashing (en13 was manual 192.168.1.2, Wi-Fi on).
set -euo pipefail
SERVICE="USB 10/100/1000 LAN"
sudo networksetup -setmanual "$SERVICE" 192.168.1.2 255.255.255.0
sudo networksetup -setairportpower en0 on
echo "en13 IP: $(ipconfig getifaddr en13 || echo MISSING)"
