#!/usr/bin/env bash
# One-time setup inside the cloud container (safe to run again).
set -e
python3 -m pip install -q -r requirements.txt
if ! command -v ffmpeg >/dev/null 2>&1; then
  (sudo -n apt-get install -y -qq ffmpeg >/dev/null 2>&1 || apt-get install -y -qq ffmpeg >/dev/null 2>&1) || echo "apt ffmpeg not available, using imageio-ffmpeg"
fi
python3 -c "import sys; sys.path.insert(0,'daily/lib'); import common, skia; print('ffmpeg:', common.FF); print('skia OK', skia.__version__)"
