# Quick Reference - V4-C Spectrum Analyzer Control App

## Commands At a Glance

### Build Commands

```bash
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"

# Build debug APK
.\gradlew assembleDebug

# Build release APK
.\gradlew assembleRelease

# Clean cache
.\gradlew clean

# Check dependencies
.\gradlew dependencies
```

### Installation Commands

```bash
# Install on device
adb install -r app\build\outputs\apk\debug\app-debug.apk

# Launch app
adb shell am start -n com.example.spectrumcontrol/.MainActivity

# View logs
adb logcat | findstr "SpectrumAnalyzer"

# Check connected devices
adb devices
```

### Testing Commands

```bash
# Run unit tests
.\gradlew test

# Run device tests
.\gradlew connectedAndroidTest

# Run specific test
.\gradlew test --tests com.example.spectrumcontrol.SCPIClientTest
```

## Key Files

| File | Purpose |
|------|---------|
| `MainActivity.kt` | Main UI using Jetpack Compose |
| `SCPIClient.kt` | SCPI protocol implementation |
| `SpectrumAnalyzerViewModel.kt` | Business logic & state management |
| `AndroidManifest.xml` | App permissions & configuration |
| `build.gradle.kts` | Dependencies & build config |

## Project Configuration

**Key Settings in `build.gradle.kts` (app):**

```kotlin
// Target Android version
compileSdk = 34

// Minimum Android version
minSdk = 24

// App version
versionCode = 1
versionName = "1.0"

// Key dependencies
// - Jetpack Compose (UI)
// - Kotlin Coroutines (async)
// - Material3 (design system)
```

## SCPI Command Cheat Sheet

| Command | Purpose | Example |
|---------|---------|---------|
| `FREQ:CENT` | Set center frequency | `FREQ:CENT 100 MHz` |
| `FREQ:SPAN` | Set frequency span | `FREQ:SPAN 20 MHz` |
| `DISP:WIND:TRAC:Y:RLEV` | Set reference level | `DISP:WIND:TRAC:Y:RLEV -50 dBm` |
| `TRACE?` | Get spectrum data | Returns 501 float values |
| `*IDN?` | Query device identity | Returns manufacturer/model |

**All commands end with:** `\r\n` (CR+LF)

## Architecture Summary

```
┌─────────────────────┐
│   MainActivity      │  ◄── User Interface (Jetpack Compose)
│   (Compose UI)      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────────────────────┐
│  SpectrumAnalyzerViewModel          │  ◄── Business Logic & State
│  - manage connection state          │
│  - handle commands                  │
│  - update UI state                  │
└──────────┬──────────────────────────┘
           │
           ▼
┌──────────────────────┐
│   SCPIClient        │  ◄── Network Protocol Layer
│   - TCP/IP sockets  │
│   - SCPI commands   │
│   - Binary parsing  │
└──────────┬──────────┘
           │
           ▼
    ┌────────────────┐
    │  V4-C Analyzer │  ◄── Hardware
    │  (5025/TCP)    │
    └────────────────┘
```

## Common Workflows

### Setup New Development

```bash
# 1. Clone/navigate to project
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"

# 2. Sync Gradle
.\gradlew sync

# 3. Open in Android Studio
# File > Open > Select project folder
```

### Make a Code Change

```bash
# 1. Edit Kotlin file (e.g., SCPIClient.kt)
# In IDE, modify code

# 2. Build
.\gradlew build

# 3. Install
adb install -r app\build\outputs\apk\debug\app-debug.apk

# 4. Test
# Manual test on device or run unit tests
.\gradlew test
```

### Add New SCPI Command

```kotlin
// 1. Add to SCPIClient.kt:
suspend fun setMyCommand(value: Double): Result<String> {
    return sendCommand("MY:COMMAND $value")
}

// 2. Call from ViewModel
viewModelScope.launch {
    val result = scpiClient.setMyCommand(100.0)
    result.onSuccess { 
        updateStatus("Command sent") 
    }
}

// 3. Add UI button in MainActivity
Button(onClick = {
    viewModel.setMyCommand(100.0)
}) {
    Text("Send Command")
}
```

### Debug Connection Issues

```bash
# 1. Verify analyzer is reachable
ping <analyzer-ip>

# 2. Test port connectivity
telnet <analyzer-ip> 5025

# 3. Query device info
# Type: *IDN?
# Should return device info

# 4. Check logs on device
adb logcat | findstr "SpectrumAnalyzer"

# 5. Use Android Studio Debugger
# Set breakpoint in SCPIClient.connect()
# Run with Debug (Shift+F9)
```

## Performance Tips

- **Fast builds:** `./gradlew assembleDebug` (not release)
- **Incremental:** Android Studio rebuilds only changed files
- **Parallel builds:** Set `org.gradle.parallel=true` in gradle.properties
- **Offline:** `./gradlew build --offline` (after first build)

## Common Errors & Fixes

| Error | Fix |
|-------|-----|
| "SDK not found" | Set `ANDROID_SDK_ROOT=C:\Users\BAKOM\AppData\Local\Android\Sdk` |
| "Device not found" | Run `adb kill-server; adb start-server` |
| "Kotlin compilation failed" | Run `./gradlew clean build` |
| "No matching SDK" | Install Android 34 SDK in SDK Manager |
| "Gradle timeout" | Add `org.gradle.jvmargs=-Xmx2048m` to gradle.properties |

## Device Selection

**Connect Physical Device:**
```bash
# Enable USB debugging on phone (Settings > Developer Options)
adb devices
# Should show device as "device" (not "unauthorized")
```

**Use Emulator:**
```bash
emulator -avd SpectrumAnalyzer_Emulator &
# Wait for emulator to fully boot (~1 min)
adb devices
# Should show emulator-5554 (or similar)
```

## Project URLs & Locations

| Item | Location |
|------|----------|
| **Project Root** | `C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl` |
| **App Source** | `app\src\main\kotlin\com\example\spectrumcontrol\` |
| **Build Output** | `app\build\outputs\apk\` |
| **Resources** | `app\src\main\res\` |
| **Manifest** | `app\src\main\AndroidManifest.xml` |
| **Build Config** | `build.gradle.kts` |
| **SCPI Guide** | `C:\Users\BAKOM\Desktop\V4C\Documentation\V4-C SCPI Programming Guide V1.0.doc` |

## Support Resources

- **Android Developer Docs:** https://developer.android.com/
- **Kotlin Coroutines:** https://kotlinlang.org/docs/coroutines-overview.html
- **Jetpack Compose:** https://developer.android.com/jetpack/compose
- **Material 3 Components:** https://m3.material.io/
- **Gradle User Guide:** https://docs.gradle.org/current/userguide/
- **SCPI Standard:** IEEE 488.2

## Notes

- App package name: `com.example.spectrumcontrol`
- Main activity: `com.example.spectrumcontrol.MainActivity`
- Target Android: **14 (API 34)** / Min: **7.0 (API 24)**
- Build system: **Gradle 8.5**
- Language: **Kotlin 1.9+**

---

**Keep this open while developing for quick reference!**
