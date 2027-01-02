# Tape Room — tapeless MiniDV capture

**[Download for Android, Windows or Ubuntu](https://github.com/actemendes/tape-room/releases/latest)** · [По-русски](README.ru.md) · [Build from source](BUILD.md) · [Telegram](https://t.me/actemendes)

Tape Room turns a phone or computer into a recorder for a camcorder with live composite video output. Connect a Sony Handycam through a USB video capture adapter and record straight to storage, even without a cassette if your camera outputs video in CAMERA mode. You can also play an existing MiniDV tape in PLAY/EDIT and capture its analog output.

**Запись с видеокамеры без кассеты.** Подключите Sony Handycam к смартфону через USB OTG или к ПК через карту захвата. [Инструкция на русском](README.ru.md).

![Tape Room desktop showing a synthetic video test pattern, VHS mode and gallery](docs/desktop.png)

## Choose a build

| Platform | Download and run | What has been tested |
|---|---|---|
| Android 13+, ARM64 | [APK](https://github.com/actemendes/tape-room/releases/latest/download/TapeRoom-Android-arm64.apk) · Open Tape Room and tap the plug | Galaxy S24 Ultra detected the adapter and displayed live video on the initial build. Check audio routing and recording on your phone. |
| Windows 10/11 x64 | [Portable ZIP](https://github.com/actemendes/tape-room/releases/latest/download/TapeRoom-Windows-x64.zip) · Extract the entire folder and run TapeRoom.exe | Launch, thumbnails and VHS export with audio tested under Wine. Native DirectShow capture needs a hardware test. |
| Ubuntu 26.10 amd64 | [DEB](https://github.com/actemendes/tape-room/releases/latest/download/tape-room_0.2.0_amd64.deb) · Run `sudo apt install ./tape-room_0.2.0_amd64.deb` | Physical capture tested on Ubuntu with the original capture pipeline. PySide6 tested with synthetic MJPEG. Extracted DEB passed a launch check. |

The app controls are in Russian. The Windows executable is unsigned. The APK is locally signed. Compare your download with [SHA256SUMS](https://github.com/actemendes/tape-room/releases/latest/download/SHA256SUMS).

## Android recording quality · 0.3.0

Tap **Высокое ▾** below the preview before recording. The menu shows free space and estimates based on the audio toggle. The app remembers your choice and locks it during recording.

| Preset | Video target | 60 min | 90 min |
|---|---:|---:|---:|
| Эконом (Economy) | 1.2 Mbps | 0.60 GB | 0.90 GB |
| Баланс (Balanced) | 2.5 Mbps | 1.18 GB | 1.77 GB |
| Высокое (High, original default) | 6.5 Mbps | 2.98 GB | 4.47 GB |

Estimates include 128 kbps AAC audio. Actual size depends on the encoder. Try Balanced or High for motion or VHS. The calculation tests passed. On-device testing of 0.3.0 is still pending.

## Connect the camera

    Sony DCR-HC35E → A/V OUT → yellow video + white/red audio
                   → Espada EUsbRca63 → USB on PC or USB-C OTG on Android

1. Check the adapter ID. The supported revision reports **ARKMICRO 18ec:5555** and **USB2.0 PC CAMERA**. Hardware sold under the same name can differ. The exact chip model is unknown.
2. Select CAMERA for live shooting or PLAY/EDIT for tape playback. Open the lens cover. On Android grant camera and USB access. Tap the microphone to disable audio or grant microphone access for USB audio.
3. Move your hand in front of the lens. A USB connection alone can still produce a solid blue or black picture. Check the camera LCD and yellow RCA connector if the image stays flat.
4. Choose **Видео** for a clean recording or **VHS** for a soft analog look. Press the red circle, wait 2–3 seconds, clap once and record 15 seconds. Press the square to stop. Check motion, sound and sync before a long take.
5. On Windows, use the waveform button to select the adapter's input if auto-detection fails. On Android, keep the app in the foreground and Espada as the only USB audio input. Leaving the app stops recording.

## Files and quality

Desktop saves MJPEG in MKV with optional 48 kHz mono PCM. VHS Classic creates a separate H.264 MP4 with optional AAC. Find clips in **Recordings** beside the Windows executable or **TapeRoom** in the Ubuntu Videos directory. Android writes MP4 to **Movies/TapeRoom**. VHS Soft is baked into the Android recording, so choose Видео to preserve a clean take.

This adapter exposes 640 × 480 MJPEG. With PAL playback the tested stream settled near 25 fps despite a nominal 30 fps request. This analog path loses detail and stereo compared with the original DV tape. Use digital DV transfer over i.LINK/FireWire when preserving the native tape stream matters. Tapeless operation depends on the camera's live output and standby behavior. Test your model without a cassette before relying on it.

## Contribute

[Report hardware results](https://github.com/actemendes/tape-room/issues) with your camera, adapter VID:PID, operating system, live picture, audio and sync results. Please omit private footage and identifiers. See [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) and [third-party notices](NOTICE.md).

Original Tape Room code © 2026 [actemendes](https://github.com/actemendes), released under the [MIT License](LICENSE). Feedback on Telegram: [@actemendes](https://t.me/actemendes).
