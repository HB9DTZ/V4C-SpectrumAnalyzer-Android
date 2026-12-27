# Quick Start: Building Android APK on Windows

## Prerequisites Installation (5 minutes)

### 1. Java Development Kit (JDK)
```
Download: https://www.oracle.com/java/technologies/downloads/
Install to: C:\Program Files\Java\jdk-21
```

### 2. Android SDK
```
Download: https://developer.android.com/studio
Install to: C:\Users\<YourUsername>\AppData\Local\Android\Sdk
```
In Android Studio SDK Manager, install:
- Android SDK 26, 27, 28, 29, 30
- Android SDK Tools

### 3. Android NDK 25b
```
In Android Studio SDK Manager > SDK Tools:
Check "Show Package Details"
Select: NDK (Side by side) 25.1.8937393
```

### 4. Python Dependencies
```bash
pip install kivy buildozer cython numpy
```

## Build Instructions (10 minutes)

### Step 1: Set Environment Variables
On Windows, open Command Prompt and run:
```bash
set JAVA_HOME=C:\Program Files\Java\jdk-21
set ANDROID_SDK_ROOT=C:\Users\<YourUsername>\AppData\Local\Android\Sdk
set ANDROID_NDK_ROOT=C:\Users\<YourUsername>\AppData\Local\Android\Sdk\ndk\25.1.8937393
```

### Step 2: Navigate to Project
```bash
cd C:\Users\BAKOM\source\V4C-SpectrumAnalyzer-Android
```

### Step 3: Build APK
```bash
buildozer android debug
```

Expected output:
```
...
[INFO] Build the .apk
[INFO] Create the APK
...
[INFO] Done (took XXs)
[INFO] APK created at: bin\v4canalyzer-0.2.0-debug.apk
```

### Step 4: Install on Device
Connect Android device via USB with Developer Mode enabled:
```bash
adb install bin\v4canalyzer-0.2.0-debug.apk
```

## First Run

1. Launch app on Android device
2. Connect to network where analyzer is at 192.168.27.236
3. Wait for "Connected" status
4. Spectrum should appear in real-time

## Troubleshooting

### "JAVA_HOME not found"
```bash
# Verify Java installed:
java -version

# If not found, add to PATH:
set PATH=C:\Program Files\Java\jdk-21\bin;%PATH%
```

### "Android SDK not found"
```bash
# Check folder exists:
dir C:\Users\<YourUsername>\AppData\Local\Android\Sdk
# Should contain: platforms, tools, ndk, etc.
```

### "adb: command not found"
```bash
# Add SDK platform-tools to PATH:
set PATH=C:\Users\<YourUsername>\AppData\Local\Android\Sdk\platform-tools;%PATH%
```

### Build hangs for 30+ minutes
This is normal! First build downloads ~2GB of files:
- Python 3 runtime
- Kivy framework
- Build tools
- Native libraries

Subsequent builds are much faster (~2-5 minutes).

### App crashes on startup
Check logs:
```bash
adb logcat | grep python
```

Common issues:
- Missing numpy (check requirements in buildozer.spec)
- Network permission not granted (check AndroidManifest)
- Incompatible Python version

## Configuration

### Change Analyzer IP Address
Edit main.py line ~27:
```python
def __init__(self, queue, settings, ip="192.168.27.236", port=5025):
                                      ^^^^^^^^^^^^^^^^^^^^^^
                                      Change this IP
```

### Adjust Update Rate
Edit main.py line ~258:
```python
Clock.schedule_interval(self.update_display, 0.05)  # 50ms = 20 FPS
                                            ^^^^
                                            Change this value
```

## Success Indicators

✓ APK file created: `bin\v4canalyzer-0.2.0-debug.apk`
✓ App installs without errors
✓ App launches and shows "Connecting to analyzer..."
✓ Status changes to connection status
✓ Spectrum trace appears in real-time

## Next Steps

1. Test with actual V4-C analyzer hardware
2. Adjust colors and fonts for screen readability
3. Add waterfall display for Android
4. Build release version for distribution

## Support

For build issues: Check ANDROID_BUILD_GUIDE.md
For app issues: Check adb logcat output
For V4-C issues: Check main README.md

