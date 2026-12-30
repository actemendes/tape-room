# Third-party notices

The root MIT license applies to original Tape Room code and documentation. Dependencies keep their respective licenses.

- Android uses [UVCAndroid 1.0.9](https://repo.maven.apache.org/maven2/com/herohan/UVCAndroid/1.0.9/) by shiyinghan and [UVCCamera](https://github.com/saki4510t/UVCCamera), copyright 2014–2017 saki t_saki@serenegiant.com and contributors. The JNI wrapper is adapted for direct access to an authorized USB file descriptor. See [Apache 2.0](android/LICENSE-APACHE). The APK includes upstream native libraries for USB, UVC, JPEG and YUV. See the [upstream sources and license notices](https://github.com/shiyinghan/UVCAndroid).
- Windows uses [CPython 3.12.10](https://www.python.org/downloads/release/python-31210/), dynamically loaded [Qt and PySide6 6.8.3](https://download.qt.io/archive/qt/6.8/6.8.3/) and [Shiboken](https://download.qt.io/official_releases/QtForPython/pyside6/). Qt libraries can be replaced in runtime. See the LGPLv3 text in the archive. Microsoft Visual C++ runtime DLLs are distributed under their own terms.
- [FFmpeg](https://ffmpeg.org/) runs as a separate process. The Windows ZIP includes Gyan Essentials 9.1 under GPLv3. See licenses/FFmpeg/README.txt for build configuration, [upstream source](https://github.com/FFmpeg/FFmpeg/tree/74e4393595) and [Gyan builds](https://www.gyan.dev/ffmpeg/builds/). Ubuntu resolves these components from distribution packages.
- Sony, Handycam, Espada and Samsung identify tested equipment. This independent project is unaffiliated with the manufacturers.
