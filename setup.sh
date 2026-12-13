#!/usr/bin/env bash
# One-time setup inside the cloud container (safe to run again).
set -e
# skia needs libEGL/libGL even for CPU rendering
if ! ldconfig -p 2>/dev/null | grep -q libEGL.so.1; then
  (apt-get update -qq && apt-get install -y -qq libegl1 libgl1 libfontconfig1) >/dev/null 2>&1 || \
  (sudo -n apt-get update -qq && sudo -n apt-get install -y -qq libegl1 libgl1 libfontconfig1) >/dev/null 2>&1 || echo "WARN: could not install libegl1"
fi
python3 -m pip install -q -r requirements.txt
if ! command -v ffmpeg >/dev/null 2>&1; then
  (sudo -n apt-get install -y -qq ffmpeg >/dev/null 2>&1 || apt-get install -y -qq ffmpeg >/dev/null 2>&1) || echo "apt ffmpeg not available, using imageio-ffmpeg"
fi
python3 -c "import sys; sys.path.insert(0,'daily/lib'); import common, skia; print('ffmpeg:', common.FF); print('skia OK', skia.__version__)"
