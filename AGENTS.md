# Tape Room development guide

Tape Room records composite video from a camcorder through a USB capture device. Start with README.md and BUILD.md. The Russian user interface is shared between Windows and Ubuntu. Android has a separate native UI.

- qt/app.py owns the PySide6 window, recording state, gallery and worker signals. Keep blocking I/O off the UI thread.
- qt/engine.py builds FFmpeg commands, probes devices and exports VHS. Match USB 18ec:5555 and never silently use the default webcam or microphone. Windows uses DirectShow. Linux uses V4L2 and ALSA.
- tape.c reads 640 × 480 planar YUV422 over stdin. Update the framing and size checks together if adding modes. Keep both pipes binary on Windows.
- android/Main.java handles USB host permission, TextureView, MediaRecorder, storage and audio routing. android/UVCCamera.java mirrors UVCAndroid JNI signatures.
- Preserve the original desktop MKV. VHS Classic creates a second file. VHS Soft on Android is applied during recording.
- Run python3 -m unittest discover -s tests. Use generated test patterns for reproductions. Check both audio and silent recording, device removal, closing during export and non-ASCII paths.
- Never commit recordings, local Python runtimes, keys, machine paths or private device logs. Use release assets for binaries. Keep Russian and English hardware support claims consistent. Distinguish real hardware tests from synthetic input and Wine.
