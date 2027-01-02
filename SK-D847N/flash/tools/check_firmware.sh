#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../firmware"
shasum -a 256 -c SHA256SUMS
ls -lh
