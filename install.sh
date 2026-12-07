#!/bin/sh
set -eu
cd "$(dirname "$0")"
[ "$(id -u)" = 0 ] || { echo 'Run as root'; exit 1; }
for c in python3 dvbsnoop gst-launch-1.0 pkill; do command -v "$c" >/dev/null || { echo "Missing: $c"; exit 1; }; done
[ ! -d /usr/lib/enigma2/python/Plugins/Extensions/PolskieRadioSAT ] || { echo "Remove old PolskieRadioSAT plugin first"; exit 1; }
P=usr/lib/enigma2/python/Plugins/Extensions/SatRadioPL
B=$(mktemp -d /home/root/satradiopl-backup.XXXXXX)
for f in "$P/plugin.py" "$P/__init__.py" usr/bin/satradiopl-live usr/bin/satradiopl-demux.py; do
 if [ -f "/$f" ]; then mkdir -p "$B/$(dirname "$f")"; cp -p "/$f" "$B/$f"; fi
done
mkdir -p "/$P"
cp "$P/plugin.py" "$P/__init__.py" "/$P/"
cp usr/bin/satradiopl-live usr/bin/satradiopl-demux.py /usr/bin/
chmod 755 /usr/bin/satradiopl-live /usr/bin/satradiopl-demux.py
 echo "Backup: $B. Restart Enigma2 GUI."
