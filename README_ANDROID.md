# V4-C Spectrum Analyzer - Android App Implementation Guide

## Overview

This document provides a complete guide for converting the Python spectrum analyzer application to run natively on Android 8+ devices, specifically optimized for the Aaronia V4-C / Deviser E80 analyzer.

## Architecture

```
V4-C Android App
├── Kivy UI Layer
│   ├── Spectrum Graph (MeshLinePlot)
│   ├── Status Display
│   └── Control Buttons (CF, SPAN, START, STOP)
├── Background Thread
│   ├── SCPI Communication (Socket)
│   ├── Trace Reading
│   └── Settings Management
└── Android System
    ├── Network Access
    ├── Storage (optional logging)
    └── Power Management
```

## Files

### Core Files

- **main.py** - Main Kivy application
  - `SpectrumAnalyzerApp` class - Main application
  - `FastTraceReader` class - Background socket thread
  - `AnalyzerSettings` class - Settings management
  - Kivy UI build and event handling

### Build Files

- **buildozer.spec** - Buildozer configuration for APK building
  - Android API level 26-30 (Android 8+)
  - Required permissions (INTERNET)
  - Architecture selection (ARM)
  - Dependency list

- **requirements.txt** - Python dependencies
  - kivy==2.2.1
  - numpy==1.24.3

### Documentation

- **ANDROID_BUILD_GUIDE.md** - Complete build instructions
- **README_ANDROID.md** - User guide for Android version

## Installation Methods

### Method 1: Buildozer (Recommended)

```bash
pip install buildozer cython
buildozer android debug
adb install bin/v4canalyzer-0.2.0-debug.apk
```

### Method 2: Python for Android (p4a)

```bash
pip install python-for-android
p4a apk --requirements=python3,kivy,numpy
```

### Method 3: Manual APK in Android Studio

Create a new Android project and embed Python runtime using:
- Chaquopy for Android Studio
- Or PyDroid 3 (simpler but slower)

## Network Configuration

The app connects to the spectrum analyzer via TCP/IP socket:

```python
# Default configuration (in main.py)
IP = "192.168.27.236"
PORT = 5025
```

### SCPI Protocol

Commands sent:
- `TRACE?\r\n` - Read spectrum trace (binary response)
- `DISP:WIND:TRAC:Y:RLEV?\r\n` - Read reference level
- `DISP:WIND:TRAC:Y:PDIV?\r\n` - Read dB/division
- `FREQ:CENT <MHz> MHZ\r\n` - Set center frequency
- `FREQ:SPAN <MHz> MHZ\r\n` - Set span
- `FREQ:START <MHz> MHZ\r\n` - Set start frequency
- `FREQ:STOP <MHz> MHZ\r\n` - Set stop frequency

## UI Components

### Spectrum Display
- Real-time line graph showing current trace
- Frequency axis in MHz
- Amplitude axis in dBm
- Dynamic scaling based on analyzer settings

### Status Bar
- Current center frequency
- Frequency span
- Reference level
- dB/division
- Trace reading time (ms)

### Control Buttons
Four buttons with popup dialogs for frequency input:
- **CF** - Center Frequency (MHz)
- **SPAN** - Frequency Span (MHz)
- **START** - Start Frequency (MHz)
- **STOP** - Stop Frequency (MHz)

## Performance Optimizations

1. **Fast Socket Reading**
   - Persistent connection to avoid reconnection overhead
   - Non-blocking receive with timeout
   - 50ms update interval (20 FPS)

2. **Background Threading**
   - Separate thread for SCPI communication
   - Queue-based data delivery to UI thread
   - Non-blocking updates

3. **Memory Management**
   - Circular buffer for waterfall (100 traces max)
   - Numpy arrays for efficient data handling
   - Minimal data copying

4. **Graphics**
   - MeshLinePlot for efficient rendering
   - Landscape orientation only
   - No animations, static layout

## Android Permissions

Required in AndroidManifest.xml (automatically configured by buildozer):

```xml
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
```

## Minimum Specifications

- **OS Version**: Android 8.0 (API 26)
- **RAM**: 512 MB minimum, 1-2 GB recommended
- **Storage**: 100 MB for APK and dependencies
- **Network**: WiFi or Ethernet to reach 192.168.27.236
- **Screen**: Landscape orientation, 7" or larger recommended

## Threading Model

```
Main Thread (Kivy)
├── UI Rendering (60 Hz)
├── Event Handling
└── Clock.schedule_interval() -> update_display() [50ms]

Background Thread (FastTraceReader)
├── Socket Connection
├── SCPI Commands
├── Trace Reading
└── Queue.put() -> data_queue

Data Flow:
Analyzer -> Socket -> FastTraceReader -> data_queue -> update_display() -> Graph
```

## Buildozer Configuration Details

### Key Settings

```ini
[app]
title = V4-C Spectrum Analyzer
package.name = v4canalyzer
package.domain = org.v4c
version = 0.2.0

[app:android]
android.minapi = 26          # Android 8.0
android.api = 30             # Android 11
android.permissions = INTERNET,ACCESS_NETWORK_STATE
android.archs = armeabi-v7a,arm64-v8a
orientation = landscape
```

### Build Output

```
bin/
├── v4canalyzer-0.2.0-debug.apk          (unsigned debug build)
└── v4canalyzer-0.2.0-release.apk        (signed release build)
```

## Troubleshooting

### Common Issues

1. **"Cannot connect to analyzer"**
   - Verify network connectivity to 192.168.27.236
   - Check firewall settings
   - Ensure analyzer is powered and running
   - Try `ping 192.168.27.236` on Android device

2. **"App crashes on startup"**
   - Check logcat: `adb logcat | grep python`
   - Verify all dependencies in buildozer.spec
   - Ensure main.py has no syntax errors

3. **"Slow performance"**
   - Reduce waterfall buffer size
   - Increase Clock.schedule_interval() interval
   - Reduce graph resolution

4. **"Build fails"**
   - Update Java, Android SDK, Android NDK
   - Clear buildozer cache: `buildozer android clean`
   - Verify ANDROID_SDK_ROOT and ANDROID_NDK_ROOT paths

## Future Enhancements

1. **Features**
   - Waterfall display scrolling (1 pixel per trace)
   - Marker/Peak finding
   - Trace storage and playback
   - Measurement tools (bandwidth, power)
   - Recording to file

2. **Performance**
   - GPU acceleration for waterfall
   - OpenGL rendering
   - Compressed trace storage

3. **UI/UX**
   - Touch gesture controls
   - Pinch-to-zoom
   - Long-press for data export
   - Configuration file storage

4. **Network**
   - Configurable analyzer IP address
   - Multiple analyzer support
   - Logging to network

## References

- Kivy Documentation: https://kivy.org/doc/stable/
- Buildozer Documentation: https://buildozer.readthedocs.io/
- Python for Android: https://github.com/kivy/python-for-android
- Android Documentation: https://developer.android.com/docs
- SCPI Protocol: https://en.wikipedia.org/wiki/Standard_Commands_for_Programmable_Instruments

## Version History

- **v0.1** - Python desktop version with matplotlib
- **v0.2** - Proper Y-axis scaling, keyboard frequency controls
- **v0.3** (Android) - Kivy-based Android app for Android 8+

