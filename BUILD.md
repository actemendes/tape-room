# Build Tape Room

## Ubuntu 26.10, amd64

Install build dependencies and run from the project root.

```sh
sudo apt install gcc python3 python3-pyside6.qtwidgets python3-pyside6.qtsvg ffmpeg xdg-user-dirs
gcc -O3 -ffast-math tape.c -o qt/tape -lm
export TAPE_ROOM_DIR="$HOME/Videos/TapeRoom"
mkdir -p "$TAPE_ROOM_DIR"
python3 qt/app.py
```

Build a DEB with `bash packaging/ubuntu.sh`. Output goes to build/. The installed launcher uses the XDG Videos directory. Run `python3 -m unittest discover -s tests` for offline checks.

## Android 13+, ARM64

Use JDK 21, Android SDK Platform 35, build-tools 35.0.0, unzip, zip, curl and OpenSSL. Configure JAVA_HOME and ANDROID_HOME first.

```sh
base=$(mktemp -d)
url=https://repo.maven.apache.org/maven2/com/herohan/UVCAndroid/1.0.9/UVCAndroid-1.0.9
curl -fsSL "$url.aar" -o "$base/uvc.aar"
curl -fsSL "$url-sources.jar" -o "$base/src.jar"
unzip -q "$base/uvc.aar" -d "$base/uvc"
unzip -q "$base/src.jar" -d "$base/src"
export BUILD_TOOLS="$ANDROID_HOME/build-tools/35.0.0"
export ANDROID_JAR="$ANDROID_HOME/platforms/android-35/android.jar"
bash android/build.sh "$base"
```

Test the recording size estimates and saved profile fallback with a JDK. No Android device is needed for this check.

```sh
classes=$(mktemp -d)
javac -encoding UTF-8 -d "$classes" android/Quality.java tests/QualityTest.java
java -cp "$classes" local.tape.room.QualityTest
```

The script generates a local signing key in the user's data directory. Keep it private and back it up. Your build has a different signature from the public APK. Do not remove the existing app without backing up your files.

## Windows x64

For development use 64-bit Python 3.12, PySide6 6.8.3 and MinGW-w64. Put ffmpeg.exe, ffprobe.exe and ffplay.exe from Gyan Essentials in qt/. From the repository root, run `gcc -O3 -ffast-math -static tape.c -o qt/tape.exe -lm` and `python qt/app.py`.

To package on Ubuntu with MinGW-w64, create an empty absolute staging directory D and place these files directly inside it.

| Input | Source |
|---|---|
| python.zip | [Python embedded x64](https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip) |
| PySide6_Essentials.whl, shiboken6.whl | [PySide6 Essentials](https://pypi.org/project/PySide6-Essentials/6.8.3/#files) and [Shiboken6](https://pypi.org/project/shiboken6/6.8.3/#files), win_amd64 wheels |
| vc.whl | [msvc-runtime 14.51.36231](https://pypi.org/project/msvc-runtime/14.51.36231/#files), cp312 win_amd64 |
| ff.zip | [FFmpeg 9.1 Essentials](https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.1-essentials_build.zip) |

Verify downloads against upstream checksums. Copy the expected SHA-256 values into PySide6_Essentials.sha, shiboken6.sha, vc.sha and ff.sha, one digest per file. D must not contain a previous installation or personal files.

```sh
x86_64-w64-mingw32-gcc -static -s -O3 -ffast-math tape.c -lm -o "$D/tape.exe"
x86_64-w64-mingw32-gcc -static -s -municode -mwindows qt/launcher.c -o "$D/TapeRoom.exe"
python3 qt/portable.py "$D" --zip
```

For the launcher icon, compile a Windows resource containing icon.svg converted to ICO and pass the resource object to the launcher link step. Extract the entire generated ZIP before running. Run TapeRoom.exe --smoke only in a clean test directory. It saves test.png to Recordings and exits.
