#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
base=${1:-/tmp/taperoom-build}
tools=${BUILD_TOOLS:-"$base/android-15"}
jar=${ANDROID_JAR:-"$base/android-35/android.jar"}
export PATH="$JAVA_HOME/bin:$tools:$PATH"
dir=$(mktemp -d)
mkdir -p "$dir"/{classes,lib/arm64-v8a,dex}
src="$base/src/com/serenegiant/usb"
javac -encoding UTF-8 --release 8 -classpath "$jar" -d "$dir/classes" Main.java Quality.java UVCCamera.java "$src"/{UVCControl,IFrameCallback,IButtonCallback,IStatusCallback}.java
jar cf "$dir/java.jar" -C "$dir/classes" .
d8 --min-api 33 --lib "$jar" --output "$dir/dex" "$dir/java.jar"
aapt2 compile --dir res -o "$dir/res.zip"
aapt2 link -I "$jar" --manifest AndroidManifest.xml -o "$dir/app.apk" "$dir/res.zip"
cp "$base"/uvc/jni/arm64-v8a/*.so "$dir/lib/arm64-v8a"
(cd "$dir"; cp dex/classes.dex .; zip -q -r app.apk classes.dex lib)
zipalign -f -p 4 "$dir/app.apk" "$dir/aligned.apk"
keys="${XDG_DATA_HOME:-$HOME/.local/share}/tape-room"
mkdir -p "$keys"; chmod 700 "$keys"
umask 077
if ! test -f "$keys/tape.p12"; then
 openssl rand -hex 24 > "$keys/pass"
 keytool -genkeypair -alias tape -keystore "$keys/tape.p12" -storepass:file "$keys/pass" -keyalg RSA -keysize 3072 -validity 10000 -dname "CN=Tape Room Local"
fi
apksigner sign --ks "$keys/tape.p12" --ks-pass "file:$keys/pass" --out "$dir/TapeRoom.apk" "$dir/aligned.apk"
apksigner verify --verbose "$dir/TapeRoom.apk"
aapt dump badging "$dir/TapeRoom.apk" | head -18 || true
cp "$dir/TapeRoom.apk" TapeRoom.apk
