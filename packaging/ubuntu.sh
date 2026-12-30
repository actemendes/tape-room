#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
dest=${1:-build}
mkdir -p "$dest"
pkg=$(mktemp -d)
lib="$pkg/usr/lib/tape-room"
mkdir -p "$pkg"/{DEBIAN,usr/bin,usr/share/applications,usr/share/icons/hicolor/scalable/apps,usr/share/doc/tape-room} "$lib"
cp qt/{engine.py,app.py,icon.svg,camera.svg} "$lib/"
gcc -O3 -ffast-math tape.c -o "$lib/tape" -lm
install -m 644 LICENSE "$pkg/usr/share/doc/tape-room/copyright"
cp qt/icon.svg "$pkg/usr/share/icons/hicolor/scalable/apps/local.tape.Room.svg"
cat > "$pkg/usr/bin/tape-room" <<'RUN'
#!/bin/sh
set -eu
video=$(xdg-user-dir VIDEOS || true)
export TAPE_ROOM_DIR="${video:-$HOME}/TapeRoom"
mkdir -p "$TAPE_ROOM_DIR"
exec /usr/bin/python3 -B /usr/lib/tape-room/app.py "$@"
RUN
chmod 755 "$pkg/usr/bin/tape-room"
cat > "$pkg/usr/share/applications/local.tape.Room.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Tape Room
Comment=Tapeless camcorder capture and VHS processing
Comment[ru]=Запись с видеокамеры без кассеты и обработка VHS
Exec=tape-room
Icon=local.tape.Room
Terminal=false
Categories=AudioVideo;Video;Recorder;
DESKTOP
cat > "$pkg/DEBIAN/control" <<'CONTROL'
Package: tape-room
Version: 0.2.0
Architecture: amd64
Maintainer: actemendes <actemendes@users.noreply.github.com>
Section: video
Priority: optional
Depends: libc6, python3 (>= 3.11), python3-pyside6.qtwidgets, python3-pyside6.qtsvg, ffmpeg, xdg-user-dirs
Homepage: https://github.com/actemendes/tape-room
Description: Tapeless camcorder recorder for ARKMICRO USB capture
 Record composite video and USB audio, browse clips and export VHS copies.
CONTROL
chmod 755 "$pkg"
dpkg-deb --root-owner-group --build "$pkg" "$dest/tape-room_0.2.0_amd64.deb"
