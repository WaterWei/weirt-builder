#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../firmware" 2>/dev/null || {
  echo "firmware/ 不存在；请先运行: python3 tools/fetch_firmware.py" >&2
  exit 1
}
shasum -a 256 -c SHA256SUMS
ls -lh
