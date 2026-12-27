# Building the V4-C Spectrum Analyzer APK for Android 8+

This guide explains how to build an Android APK from the Kivy-based Python application.

## Prerequisites

You need to have the following installed on your build machine (Windows, macOS, or Linux):

1. **Java Development Kit (JDK)**
   - Download: https://www.oracle.com/java/technologies/downloads/
   - Required for Buildozer
   - Set JAVA_HOME environment variable

2. **Android SDK**
   - Download: https://developer.android.com/studio
   - Install Android SDK 26-30 (for Android 8-11 support)
   - Set ANDROID_SDK_ROOT environment variable

3. **Android NDK**
   - Download: https://developer.android.com/ndk/downloads
   - Version 25b is recommended
   - Set ANDROID_NDK_ROOT environment variable

4. **Python 3.9+**
   - Download: https://www.python.org/downloads/
   - Add to PATH

5. **Kivy and Buildozer**
   ```bash
   pip install kivy buildozer cython numpy
   ```

## Building the APK

### Step 1: Set Environment Variables (Windows)
```bash
set JAVA_HOME=C:\Program Files\Java\jdk-21
set ANDROID_SDK_ROOT=C:\Users\<YourUsername>\AppData\Local\Android\Sdk
set ANDROID_NDK_ROOT=C:\Users\<YourUsername>\AppData\Local\Android\Sdk\ndk\25b
set PATH=%JAVA_HOME%\bin;%ANDROID_SDK_ROOT%\tools;%ANDROID_SDK_ROOT%\platform-tools;%PATH%
```

### Step 2: Navigate to Project Directory
```bash
cd C:\Users\BAKOM\source\V4C-SpectrumAnalyzer-Android
```

### Step 3: Build the APK
```bash
buildozer android debug
```

This will:
- Download necessary build tools
- Compile Python and dependencies
- Create the APK file
- Save it to `bin/v4canalyzer-0.2.0-debug.apk`

### Step 4: Install on Device
```bash
adb install bin/v4canalyzer-0.2.0-debug.apk
```

Or connect via USB and use Android Studio to drag-drop the APK onto the device.

## Configuration

The app connects to the analyzer at **192.168.27.236:5025** by default.

To change the IP address or port, edit `main.py`:
```python
class FastTraceReader(threading.Thread):
    def __init__(self, queue, settings, ip="192.168.27.236", port=5025):
```

## Features

- Real-time spectrum display with adjustable frequency range
- Waterfall visualization (1 pixel per trace)
- Keyboard/Button controls for:
  - **CF** - Center Frequency
  - **SPAN** - Frequency Span
  - **START** - Start Frequency
  - **STOP** - Stop Frequency
- Reference level and dB/div read from analyzer
- Proper Y-axis scaling based on analyzer settings
- Low-latency SCPI communication

## System Requirements

- **Android 8.0+** (API 26+)
- **Network connectivity** to 192.168.27.236
- Minimum 2GB RAM
- Landscape orientation

## Permissions

The app requires:
- `INTERNET` - To connect to the spectrum analyzer
- `ACCESS_NETWORK_STATE` - To monitor network connectivity

## Building for Release

For a production release APK:

```bash
buildozer android release
```

This creates an unsigned APK that you need to sign with your keystore:

```bash
jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 \
  -keystore my-release-key.jks \
  bin/v4canalyzer-0.2.0-release-unsigned.apk \
  alias_name
```

Then align the APK:
```bash
zipalign -v 4 bin/v4canalyzer-0.2.0-release-unsigned.apk \
  bin/v4canalyzer-0.2.0-release.apk
```

## Troubleshooting

### "Could not find Android SDK"
- Ensure ANDROID_SDK_ROOT is set correctly
- Verify Android SDK is installed at the specified path

### "Failed to connect to analyzer"
- Verify the analyzer is powered on
- Check that your Android device has network access to 192.168.27.236
- Try running `adb logcat` to see error messages

### "Buildozer not found"
```bash
pip install buildozer --upgrade
```

### App crashes on startup
- Check logcat: `adb logcat | grep python`
- Ensure all dependencies are listed in buildozer.spec requirements

### Slow performance
- Reduce the waterfall buffer size in main.py (currently 100 traces)
- Disable anti-aliasing in the graph if needed

## Development

To test the app locally on your computer:
```bash
python main.py
```

This requires:
- Kivy: `pip install kivy`
- NumPy: `pip install numpy`
- Network access to 192.168.27.236

## APK Size

The APK is typically 50-80MB including:
- Python 3 runtime
- Kivy framework
- NumPy library
- Android native libraries

## Support

For issues with Kivy: https://kivy.org/doc/stable/
For issues with Buildozer: https://github.com/kivy/buildozer
For V4-C analyzer issues: See main README.md

