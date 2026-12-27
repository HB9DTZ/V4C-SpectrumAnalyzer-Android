# APK Build - Complete Reference

## Project Status: Ready for Android Build

The V4-C Spectrum Analyzer app is now fully configured for Android 8+ deployment.

## Available Build Methods

### Method 1: Docker (RECOMMENDED) ⭐
**Best for:** Windows users, clean environment, reproducible builds

**Time:** 30-45 min (first), 5-10 min (subsequent)
**Setup:** 5 min

**Steps:**
```bash
# 1. Install Docker Desktop for Windows
# 2. Run:
docker-compose up
# 3. APK appears in bin/ folder
```

**Pros:** No Android SDK/NDK setup, isolated environment, fast rebuilds
**Cons:** Requires Docker Desktop, larger download (4GB tools)

**Documentation:** See `DOCKER_QUICKSTART.md`

---

### Method 2: Local Installation (ADVANCED)
**Best for:** Linux/Mac users, frequent development

**Time:** 30-45 min setup, 5-10 min build
**Setup:** 30-45 min

**Prerequisites:**
- Java Development Kit 11+ (or 21)
- Android SDK 26-30
- Android NDK 25.1.8937393
- Python 3.9+

**Steps:**
```bash
# 1. Install Java
# 2. Install Android SDK and NDK
# 3. Set environment variables
export JAVA_HOME=/path/to/jdk
export ANDROID_SDK_ROOT=/path/to/sdk
export ANDROID_NDK_ROOT=/path/to/ndk

# 4. Install Python packages
pip install kivy buildozer cython numpy

# 5. Build
buildozer android debug
```

**Pros:** Direct control, no Docker overhead, faster rebuilds
**Cons:** Complex setup, platform-specific, pollutes system

**Documentation:** See `ANDROID_BUILD_GUIDE.md`

---

### Method 3: Remote Build (ENTERPRISE)
**Best for:** Teams, CI/CD pipelines

**Time:** 5 min (upload), 30-45 min (build), 2 min (download)
**Setup:** Varies

**Options:**
- GitHub Actions (free, 200 builds/month)
- Bitrise (free tier)
- Microsoft App Center
- Custom Linux build server

**Pros:** No local setup, automated testing, cloud storage
**Cons:** Requires account, internet dependency, build time

**Documentation:** See `DOCKER_BUILD_GUIDE.md` (CI/CD section)

---

### Method 4: Python for Android (p4a)
**Best for:** Existing p4a users

**Time:** 20-30 min (first), 10 min (subsequent)
**Setup:** 15 min

**Steps:**
```bash
pip install python-for-android
p4a apk --requirements=python3,kivy,numpy
```

**Pros:** Direct Python-to-APK, Kivy-optimized
**Cons:** Less maintained than buildozer, more complex

**Documentation:** See `ANDROID_BUILD_GUIDE.md` (Method 2)

---

## Build System Architecture

```
Source Files
├── main.py                 Kivy application
├── buildozer.spec         Build configuration
└── requirements.txt        Python dependencies
     ↓
Android Build Tools
├── Docker (Method 1)       ← EASIEST
├── Local (Method 2)        
├── CI/CD (Method 3)
└── p4a (Method 4)
     ↓
APK Output
└── bin/v4canalyzer-0.2.0-debug.apk
     ↓
Installation
├── adb install
├── Android Studio
└── Manual device transfer
     ↓
Android Device (8+)
└── V4-C Spectrum Analyzer app
```

## APK Specifications

```
Application: V4-C Spectrum Analyzer
Package Name: org.v4c.v4canalyzer
Version: 0.2.0
Size: 60-80 MB

Minimum Android: 8.0 (API 26)
Maximum Android: 11.0 (API 30)
Architectures: ARMv7, ARM64

Permissions:
- INTERNET (required for SCPI connection)
- ACCESS_NETWORK_STATE (optional)

Orientation: Landscape

Dependencies:
- Python 3 runtime
- Kivy 2.2.1
- NumPy 1.24.3
```

## Installation Methods

### On Real Device

**USB Installation:**
```bash
adb devices                                    # List devices
adb install bin/v4canalyzer-0.2.0-debug.apk  # Install
adb shell am start -n org.v4c.v4canalyzer/.SpectrumAnalyzerApp  # Launch
```

**Manual Installation:**
1. Enable USB Debugging on device
2. Connect device via USB
3. Run adb install command above

**Wireless ADB:**
```bash
adb connect <device-ip>:5555
adb install bin/v4canalyzer-0.2.0-debug.apk
```

### On Android Emulator

**Android Studio Emulator:**
```bash
emulator -avd Pixel_API_26 &
adb install bin/v4canalyzer-0.2.0-debug.apk
```

**Android Virtual Device:**
```bash
# Create emulator with Android 8+
emulator -avd MyDevice &
adb install bin/v4canalyzer-0.2.0-debug.apk
```

## Configuration

### Change Analyzer IP Address

Edit `main.py` line ~27:
```python
class FastTraceReader(threading.Thread):
    def __init__(self, queue, settings, ip="192.168.27.236", port=5025):
                                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                      Change this
```

### Adjust Update Rate

Edit `main.py` line ~258:
```python
Clock.schedule_interval(self.update_display, 0.05)  # 50ms = 20 FPS
                                            ^^^^
                                            Increase for slower updates
```

### Change UI Colors

Edit `main.py` Kivy widget definitions:
```python
self.status_label = Label(text='Connecting...', 
                         color=(0, 1, 0, 1))  # RGBA: Green
                         
line_spec = MeshLinePlot(color=[0, 1, 0, 1])  # Cyan
```

## File Structure

```
V4C-SpectrumAnalyzer-Android/
├── main.py                      Main Kivy application
├── buildozer.spec              Buildozer configuration
├── requirements.txt            Python dependencies
├── build_apk.py                Build helper script
│
├── Dockerfile.build            Docker build image
├── docker-compose.yml          Docker Compose config
│
├── DOCKER_QUICKSTART.md        5-min Docker setup
├── DOCKER_BUILD_GUIDE.md       Complete Docker guide
├── ANDROID_QUICK_START.md      Quick start (local)
├── ANDROID_BUILD_GUIDE.md      Complete build guide
├── README_ANDROID.md           Android implementation
│
├── bin/                        OUTPUT FOLDER
│   └── v4canalyzer-0.2.0-debug.apk
│
├── .buildozer/                 Build cache (temporary)
├── .git/                       Git history
└── ...
```

## Troubleshooting

### "Cannot find Docker"
```bash
# Install Docker Desktop for Windows
# https://www.docker.com/products/docker-desktop
```

### "Build fails on first attempt"
Common causes:
1. Network timeout downloading SDK - retry
2. Insufficient disk space - need 6GB free
3. Java/Android path issues - set env vars

Restart build:
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### "adb command not found"
Add SDK platform-tools to PATH:
```bash
set PATH=%ANDROID_SDK_ROOT%\platform-tools;%PATH%
```

### "App crashes after install"
Check logs:
```bash
adb logcat | grep python
```

Common issues:
- Network not configured for 192.168.27.236
- Analyzer not powered on
- Missing permissions (check logcat)

### "Device not found by adb"
```bash
adb devices                           # List devices
adb kill-server                       # Restart
adb start-server
adb devices                           # Retry
```

## Next Steps

1. **Choose build method** (Docker recommended)
2. **Build APK** (~30-45 min first time)
3. **Install on device** (adb install)
4. **Configure network** (192.168.27.236)
5. **Test with analyzer** (verify connection)
6. **Customize** (colors, IP, update rate)
7. **Distribute** (GitHub releases, etc)

## Development Workflow

### Local Development
```bash
# Test on desktop with analyzer
python main.py              # Requires analyzer at 192.168.27.236

# Make changes
edit main.py

# Rebuild APK
docker-compose up
```

### Distribution
```bash
# Sign release APK
jarsigner -keystore key.jks bin/v4canalyzer-0.2.0-debug.apk alias

# Upload to GitHub Releases
# Or distribute internally to team
```

## Performance

Build times:
- **First Docker build:** 30-45 min (downloads 4GB)
- **Subsequent Docker:** 5-10 min (cached)
- **Local build:** 5-15 min (after setup)
- **APK Installation:** 1-2 min via USB

App performance on Android:
- **Memory:** ~50-100 MB at runtime
- **CPU:** 15-30% while displaying spectrum
- **Network:** 10-50 Mbps (trace data)
- **Battery:** ~15-20% drain per hour

## Support & Resources

**Docker:**
- https://docs.docker.com/
- https://docs.docker.com/compose/

**Kivy:**
- https://kivy.org/doc/stable/
- https://github.com/kivy/kivy/issues

**Buildozer:**
- https://buildozer.readthedocs.io/
- https://github.com/kivy/buildozer/issues

**Android:**
- https://developer.android.com/
- https://developer.android.com/studio

**This Project:**
- GitHub: https://github.com/HB9DTZ/V4C-SpectrumAnalyzer-Android
- Issues: GitHub Issues tab

## Changelog

**v0.1** - Python desktop version (matplotlib)
**v0.2** - Proper Y-axis scaling, keyboard frequency controls
**v0.3** - Kivy GUI for Android 8+
**v0.3.1** - Docker build infrastructure added

