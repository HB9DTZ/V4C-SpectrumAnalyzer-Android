# Building APK with Docker (Easiest Method)

## Why Docker?

Building Android APK requires:
- Java Development Kit (JDK)
- Android SDK (2GB+)
- Android NDK (1GB+)
- Specific Python packages

Docker handles all of this automatically without polluting your Windows system.

## Quick Start (5 minutes)

### 1. Install Docker Desktop for Windows

Download and install:
https://www.docker.com/products/docker-desktop

Verify installation:
```bash
docker --version
docker run hello-world
```

### 2. Build the APK

Navigate to project folder:
```bash
cd C:\Users\BAKOM\source\V4C-SpectrumAnalyzer-Android
```

Run Docker build:
```bash
docker-compose up
```

The build will:
- Download Ubuntu 22.04 image (~100MB)
- Install Java, Android SDK, Android NDK (~4GB - one-time)
- Compile your Kivy app to APK
- Save APK to `bin/` folder

Expected build time:
- **First build**: 30-45 minutes (downloads/installs tools)
- **Subsequent builds**: 5-10 minutes (cached)

### 3. Find Your APK

After build completes:
```bash
ls bin/*.apk
```

Result:
```
bin/v4canalyzer-0.2.0-debug.apk
```

## Installing on Device

### Using adb

```bash
# Check connected devices
adb devices

# Install APK
adb install bin/v4canalyzer-0.2.0-debug.apk

# Launch app
adb shell am start -n org.v4c.v4canalyzer/.SpectrumAnalyzerApp
```

### Using Android Studio

1. Open Android Emulator or connect real device
2. Drag and drop APK onto the emulator/device
3. App will install automatically

### Manual Install (on device)

1. Connect device via USB
2. Enable "USB Debugging" in Developer Options
3. Run: `adb install bin/v4canalyzer-0.2.0-debug.apk`

## Docker Commands

### View build output in real-time
```bash
docker-compose logs -f apk-builder
```

### Force rebuild (clear cache)
```bash
docker-compose build --no-cache
docker-compose up
```

### Stop running build
```bash
docker-compose down
```

### Clean up Docker resources
```bash
docker system prune -a
```

## Troubleshooting

### "Docker daemon is not running"
Start Docker Desktop application

### "Cannot connect to Docker daemon"
Restart Docker Desktop

### "Insufficient disk space"
Docker build needs ~6GB free space
Check: Settings > Resources > Disk image size

### Build hangs
Press Ctrl+C and check logs:
```bash
docker-compose logs apk-builder
```

### Permission denied on Windows
Run PowerShell or CMD as Administrator

## Alternative: Manual Step-by-Step

If you prefer to see more details:

```bash
# Build image
docker build -f Dockerfile.build -t v4c-apk-builder .

# Run build with verbose output
docker run -it -v %cd%\bin:/app/bin v4c-apk-builder

# View available images
docker images

# View containers
docker ps -a
```

## Alternative: Use WSL 2

If Docker Desktop has issues, use Windows Subsystem for Linux 2:

```bash
# In WSL 2 terminal:
wsl --install
wsl

# Then follow Linux build instructions:
sudo apt-get install openjdk-11-jdk
# ... (see DOCKER_BUILD_GUIDE.md)
buildozer android debug
```

## Success Indicators

✓ Docker image builds successfully
✓ APK file appears in `bin/` folder (~70MB)
✓ APK filename: `v4canalyzer-0.2.0-debug.apk`
✓ File size reasonable (~60-80MB)

## APK File Information

```
Filename: v4canalyzer-0.2.0-debug.apk
Size: ~70 MB
Minimum Android: 8.0 (API 26)
Maximum Android: 11.0 (API 30)
Architectures: ARM v7, ARM64
Target Device: Aaronia V4-C / Deviser E80
Network: Requires WiFi/Ethernet to 192.168.27.236:5025
```

## Post-Build Options

### Sign APK for Release

```bash
# Generate keystore (one-time)
keytool -genkey -v -keystore my-release-key.jks \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -alias my-key

# Sign debug APK
jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 \
  -keystore my-release-key.jks \
  bin/v4canalyzer-0.2.0-debug.apk my-key

# Align APK
zipalign -v 4 bin/v4canalyzer-0.2.0-debug.apk \
  bin/v4canalyzer-0.2.0-signed.apk
```

### Distribute APK

Upload to:
- Google Play Store (requires signing & account)
- GitHub Releases
- Your own website
- Internal distribution server

## Next Steps

1. Build APK using Docker
2. Install on Android 8+ device
3. Connect device to analyzer network
4. Launch app and verify connection
5. Test frequency controls (CF, SPAN, START, STOP)

## Support

Docker documentation:
- https://docs.docker.com/

Buildozer documentation:
- https://buildozer.readthedocs.io/

Kivy for Android:
- https://github.com/kivy/python-for-android

For V4-C Spectrum Analyzer issues:
- See main README.md

