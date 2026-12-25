# Spectrum Analyzer Control App - Build & Testing Guide

## Quick Start

This guide walks through building, testing, and deploying the V4-C Spectrum Analyzer Control Android app.

## Prerequisites Checklist

Before building, verify you have:

- [ ] **Android Studio** (2023.1 or newer)
- [ ] **Android SDK 34** (Android 14)
- [ ] **Java 11+** (JDK)
- [ ] **Gradle 8.0+**
- [ ] **Git** (optional, for version control)
- [ ] **A connected Android device or emulator** (Android 7.0+)

Verify installations:

```bash
# Check Java
java -version

# Check Gradle (from project directory)
.\gradlew --version

# Check Android SDK
adb devices
```

## Project Structure

```
SpectrumAnalyzerControl/
│
├── app/
│   ├── src/main/
│   │   ├── kotlin/com/example/spectrumcontrol/
│   │   │   ├── MainActivity.kt              # Main Compose UI activity
│   │   │   ├── SCPIClient.kt                # SCPI protocol implementation
│   │   │   └── SpectrumAnalyzerViewModel.kt # State management (ViewModel)
│   │   ├── res/
│   │   │   └── values/
│   │   │       ├── strings.xml              # UI string resources
│   │   │       └── themes.xml               # Material Design 3 theme
│   │   └── AndroidManifest.xml
│   └── build.gradle.kts
│
├── build.gradle.kts                    # Root build configuration
├── settings.gradle.kts                 # Project settings
├── gradle/wrapper/gradle-wrapper.jar   # Gradle wrapper (auto-downloaded)
│
└── README.md                           # Feature & usage documentation
```

## Building the App

### Step 1: Verify Project Setup

Navigate to project directory:

```bash
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"
```

Check that Android SDK is configured:

```bash
# On Windows
echo %ANDROID_SDK_ROOT%
# or
echo %ANDROID_HOME%
```

If not set, configure it:

```bash
# PowerShell
$env:ANDROID_HOME = "C:\Users\BAKOM\AppData\Local\Android\Sdk"
# or add to Windows environment variables
```

### Step 2: Sync Gradle Dependencies

```bash
# Download dependencies (runs automatically on first build)
.\gradlew build --info
```

This may take 2-5 minutes on first run. Expected output:

```
> Task :app:preBuild
> Task :app:preDebugBuild
> Task :app:compileDebugKotlin
> Task :app:compileDebugJava
...
BUILD SUCCESSFUL
```

### Step 3: Build Debug APK

```bash
# Build debug APK (faster, for development)
.\gradlew assembleDebug
```

**Output:** `app/build/outputs/apk/debug/app-debug.apk`

### Step 4: Build Release APK

```bash
# Build release APK (optimized, for production)
.\gradlew assembleRelease
```

**Output:** `app/build/outputs/apk/release/app-release-unsigned.apk`

**Note:** Release APK needs signing. For testing, use debug APK.

## Installing on Device/Emulator

### Method 1: Using Android Studio (GUI)

1. Open project in Android Studio
2. Select device/emulator from dropdown (top toolbar)
3. Click green **Run** button (or Shift+F10)
4. Wait for build to complete and app to launch

### Method 2: Using Command Line (adb)

First, verify device is connected:

```bash
adb devices
# Output should show device with "device" status
```

Install debug APK:

```bash
# Install
adb install app\build\outputs\apk\debug\app-debug.apk

# Or reinstall (overwrites existing)
adb install -r app\build\outputs\apk\debug\app-debug.apk

# Or uninstall then install
adb uninstall com.example.spectrumcontrol
adb install app\build\outputs\apk\debug\app-debug.apk
```

Launch app:

```bash
adb shell am start -n com.example.spectrumcontrol/.MainActivity
```

View logs:

```bash
adb logcat | findstr "SpectrumAnalyzer"
```

### Method 3: Android Emulator Setup (if needed)

Create emulator:

```bash
# List available device definitions
emulator -list-avds

# Create new emulator (if none exist)
# Option A: Use GUI
# File > Settings > Device Manager > Create Device

# Option B: Command line
avdmanager create avd -n SpectrumAnalyzer_Emulator -k "system-images;android-34;default;x86_64" -d phone
```

Start emulator:

```bash
emulator -avd SpectrumAnalyzer_Emulator
```

## Testing the App

### Test Environment Setup

Before testing against real V4-C analyzer:

1. **Network Configuration**
   - Ensure Android device on same network as analyzer
   - Or connect via USB and use `adb reverse` for port forwarding

2. **Identify Analyzer IP**
   - Check analyzer network settings
   - Or scan network: `nmap -p 5025 192.168.1.0/24`

3. **Verify Connectivity**
   ```bash
   # From development machine
   telnet <analyzer-ip> 5025
   # Should connect (not show "Connection refused")
   
   # Send test SCPI command
   FREQ:CENT? <ENTER>
   # Should return current frequency
   ```

### Unit Testing (Local)

Run unit tests (no device needed):

```bash
# Run all tests
.\gradlew test

# Run specific test class
.\gradlew test --tests com.example.spectrumcontrol.*
```

### Integration Testing (Device Required)

Connect device and run instrumented tests:

```bash
# Install and run on device
.\gradlew connectedAndroidTest

# Or specific test
.\gradlew connectedAndroidTest --tests com.example.spectrumcontrol.*
```

### Manual Testing Checklist

**Before Hardware Testing:**

- [ ] App launches without crashes
- [ ] UI elements respond to touch
- [ ] Network dialogs appear
- [ ] No ANR (Application Not Responding) errors

**Connection Testing:**

- [ ] Connect button works with correct IP
- [ ] Status shows "Connected" when connected
- [ ] Connection button changes to "Disconnect"
- [ ] Error shown if IP/port invalid

**Command Testing:**

- [ ] Frequency set command sends SCPI "FREQ:CENT"
- [ ] Span set command sends "FREQ:SPAN"
- [ ] Reference level set sends proper command
- [ ] Measure button triggers trace read

**Data Display:**

- [ ] Trace data displayed (even as placeholder)
- [ ] Min/Max values calculated correctly
- [ ] No crashes when receiving data
- [ ] Status updates reflect operations

## Common Build Issues

### Issue: "SDK not found"

**Solution:**
```bash
# Set ANDROID_SDK_ROOT environment variable
# Windows (PowerShell):
$env:ANDROID_SDK_ROOT = "C:\Users\BAKOM\AppData\Local\Android\Sdk"

# Then rebuild
.\gradlew clean build --info
```

### Issue: "Gradle sync failed"

**Solution:**
```bash
# Clean cache and rebuild
.\gradlew clean
.\gradlew build --info --stacktrace
```

### Issue: "Kotlin compilation error"

**Solution:**
```bash
# Update Gradle and dependencies
.\gradlew --refresh-dependencies
.\gradlew build
```

### Issue: "Device not found" or "No devices connected"

**Solution:**
```bash
# Check device connection
adb devices

# If no devices shown, try:
# 1. Restart ADB
adb kill-server
adb start-server

# 2. Enable USB debugging on device
# 3. Accept authorization prompt on device
```

### Issue: "Build timeout"

**Solution:**
```bash
# Increase timeout in gradle.properties
echo org.gradle.jvmargs=-Xmx2048m >> gradle.properties

# Or rebuild with more verbose output
.\gradlew build --info
```

## Debugging the App

### Enable Verbose Logging

Add to `MainActivity.kt`:

```kotlin
private val TAG = "SpectrumControl"

// In any function:
Log.d(TAG, "Debug message: $value")
Log.e(TAG, "Error message", exception)
```

View logs:

```bash
adb logcat SpectrumControl:V
```

### Android Studio Debugger

1. Set breakpoint in code (click line number)
2. Run app with Debug (Shift+F9 or Run > Debug)
3. App pauses at breakpoint
4. Inspect variables in Variables panel
5. Step through code with Step Over/Into buttons

### Network Debugging

Inspect SCPI commands being sent:

```bash
# Enable Proxy on Android device (Settings > Network > Proxy)
# or use mitmproxy to capture traffic

# View raw TCP traffic (need root):
adb shell tcpdump -i any -s 0 'port 5025' -w /data/capture.pcap
adb pull /data/capture.pcap
# Open in Wireshark
```

## Performance Testing

### Check App Size

```bash
# Debug APK
dir /s app\build\outputs\apk\debug\app-debug.apk

# Release APK  
dir /s app\build\outputs\apk\release\app-release-unsigned.apk

# Expected: Debug ~15-20 MB, Release ~10-15 MB
```

### Memory Usage

```bash
# View memory stats while app running
adb shell dumpsys meminfo com.example.spectrumcontrol

# Expected: 100-200 MB for typical operation
```

### Network Performance

Connection to analyzer should complete in <2 seconds:

```bash
# Monitor on device
adb shell
# Then in device shell:
ping <analyzer-ip>
```

## Release Build & Distribution

### Sign APK for Release

```bash
# Generate signing key (one time)
keytool -genkey -v -keystore release.keystore -keyalg RSA -keysize 2048 -validity 10000 -alias v4c-analyzer

# Sign release APK
jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 -keystore release.keystore app\build\outputs\apk\release\app-release-unsigned.apk v4c-analyzer

# Align APK for optimization
zipalign -v 4 app\build\outputs\apk\release\app-release-unsigned.apk app\build\outputs\apk\release\app-release.apk
```

### Distribute APK

Options:
- **Google Play Store** (requires developer account)
- **Internal distribution** via email/file sharing
- **TestFlight-like** via Firebase App Distribution

For testing, distribute unsigned/unaligned release APK directly.

## Continuous Integration (Optional)

GitHub Actions workflow example:

```yaml
name: Build and Test

on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-java@v3
        with:
          java-version: '11'
      - run: ./gradlew build
      - run: ./gradlew test
```

## Next Steps

After successful build & test:

1. **Connect to real V4-C analyzer**
   - Configure analyzer IP in app
   - Test frequency/span commands
   - Verify trace data reception

2. **Add graphing library** (future enhancement)
   - Import MPAndroidChart
   - Render spectrum visualization
   - Add peak detection

3. **Enhance UI** (future enhancement)
   - Add measurement presets
   - Implement data export (CSV)
   - Add marker annotations

4. **Optimize performance**
   - Profile with Android Profiler
   - Optimize network operations
   - Reduce APK size

## Support & Resources

- **Android Docs:** https://developer.android.com/
- **Kotlin Docs:** https://kotlinlang.org/docs/
- **Jetpack Compose:** https://developer.android.com/jetpack/compose
- **SCPI Standard:** IEEE 488.2-1987
- **V4-C Manual:** See Desktop\V4C\Documentation\

---

**Last Updated:** 2026-12-25
**Build System:** Gradle 8.5+
**Target SDK:** 34 (Android 14)
**Min SDK:** 24 (Android 7.0)
