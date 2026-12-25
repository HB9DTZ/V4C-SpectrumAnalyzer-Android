# 🎯 Command Card - V4-C Android App & Real Analyzer
## Quick Reference - Copy/Paste Ready

**Analyzer Status:** ✅ **192.168.27.236:5025 - ONLINE**

---

## 🏗️ BUILD COMMANDS

### Full Build Cycle
```bash
# Navigate to project
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"

# Clean previous build
.\gradlew clean

# Build debug APK
.\gradlew assembleDebug

# Expected: app\build\outputs\apk\debug\app-debug.apk (~15 MB)
```

### Quick Build (after first build)
```bash
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"
.\gradlew assembleDebug
```

### Build Release APK
```bash
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"
.\gradlew assembleRelease

# Output: app\build\outputs\apk\release\app-release-unsigned.apk
```

---

## 📱 DEVICE/EMULATOR COMMANDS

### Check Connected Devices
```bash
adb devices
# Shows all connected physical devices and emulators
```

### Install APK
```bash
adb install -r app\build\outputs\apk\debug\app-debug.apk
# -r flag reinstalls if app already exists
```

### Launch App
```bash
adb shell am start -n com.example.spectrumcontrol/.MainActivity
# Starts the app on the device/emulator
```

### View Real-Time Logs
```bash
adb logcat | findstr "SpectrumAnalyzer"
# Shows app logs (keep this running during testing)
```

### Uninstall App
```bash
adb uninstall com.example.spectrumcontrol
```

### Take Screenshot
```bash
adb shell screencap -p /sdcard/screenshot.png
adb pull /sdcard/screenshot.png
```

---

## 🔍 ANALYZER CONNECTIVITY CHECKS

### Test Ping
```bash
ping 192.168.27.236
# Should respond if analyzer is on network
```

### Test SCPI Port (Windows)
```bash
# Using PowerShell to test port
$tcpClient = New-Object System.Net.Sockets.TcpClient
$tcpClient.ConnectAsync("192.168.27.236", 5025).Wait(2000)
$tcpClient.Connected
# Should return True if port is open
```

### Manual SCPI Test (Telnet)
```bash
telnet 192.168.27.236 5025
# Then type SCPI commands:
*IDN?
# Should return device identification
```

---

## 🧪 TESTING QUICK COMMANDS

### Full Test Workflow
```bash
# 1. Build
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"
.\gradlew clean assembleDebug

# 2. Install
adb install -r app\build\outputs\apk\debug\app-debug.apk

# 3. Launch
adb shell am start -n com.example.spectrumcontrol/.MainActivity

# 4. View logs
adb logcat | findstr "SpectrumAnalyzer"

# 5. In app UI:
#    - IP: 192.168.27.236
#    - Port: 5025
#    - Click Connect
#    - Set Freq: 2437 MHz
#    - Set Span: 20 MHz
#    - Click Measure
```

### Continuous Log Monitoring
```bash
# In separate PowerShell window, keep this running:
adb logcat | findstr "SpectrumAnalyzer"

# Shows every app action:
# - Connected successfully to 192.168.27.236:5025
# - Frequency set: 2.437E9 Hz
# - Span set: 2.0E7 Hz
# - Reference level set: -50.0 dBm
# - Measurement complete: 501 points, min=-65.3, max=-20.1
```

---

## 🔧 TROUBLESHOOTING COMMANDS

### Clean Everything & Rebuild
```bash
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"
.\gradlew clean build --info
```

### Force Reinstall
```bash
adb uninstall com.example.spectrumcontrol
adb install app\build\outputs\apk\debug\app-debug.apk
adb shell am start -n com.example.spectrumcontrol/.MainActivity
```

### Restart ADB Server
```bash
adb kill-server
adb start-server
adb devices
```

### View Full Device Logs
```bash
adb logcat
# View everything (not just SpectrumAnalyzer)
# Press Ctrl+C to stop
```

### Save Logs to File
```bash
adb logcat > logfile.txt
# Runs until Ctrl+C
# Then review logfile.txt
```

---

## 📝 TESTING PARAMETERS

### WiFi Analysis (Most Common First Test)
```
IP: 192.168.27.236
Port: 5025
Center Frequency: 2437 MHz
Span: 20 MHz
Reference Level: -50 dBm
Expected: WiFi signals visible (if WiFi on)
```

### UHF Band
```
IP: 192.168.27.236
Port: 5025
Center Frequency: 450 MHz
Span: 50 MHz
Reference Level: -60 dBm
```

### Cellular Band
```
IP: 192.168.27.236
Port: 5025
Center Frequency: 900 MHz
Span: 50 MHz
Reference Level: -55 dBm
```

---

## 📂 KEY FILE LOCATIONS

```bash
# Project root
C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl

# Source code
app\src\main\kotlin\com\example\spectrumcontrol\
  - MainActivity.kt         (UI)
  - SCPIClient.kt          (Protocol)
  - SpectrumAnalyzerViewModel.kt (Logic)

# Build output
app\build\outputs\apk\debug\
  - app-debug.apk          (Ready to install)

# Documentation
README.md                   (Features & overview)
BUILD_GUIDE.md             (Build instructions)
HARDWARE_TESTING.md        (Real device testing)
QUICK_REFERENCE.md         (Developer reference)
GETTING_STARTED.md         (Step-by-step)
```

---

## 🎯 ONE-LINER COMMANDS

### Build & Install in One Shot
```bash
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl" && .\gradlew assembleDebug && adb install -r app\build\outputs\apk\debug\app-debug.apk
```

### Build, Install & Launch
```bash
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl" && .\gradlew assembleDebug && adb install -r app\build\outputs\apk\debug\app-debug.apk && adb shell am start -n com.example.spectrumcontrol/.MainActivity
```

### Just Launch With Logs
```bash
adb shell am start -n com.example.spectrumcontrol/.MainActivity && adb logcat | findstr "SpectrumAnalyzer"
```

---

## 🔄 TYPICAL WORKFLOW

**Day 1 - Initial Setup:**
```bash
# Navigate
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"

# Build (takes 3-5 min first time)
.\gradlew assembleDebug

# Install (take 30 sec)
adb install -r app\build\outputs\apk\debug\app-debug.apk

# Launch (takes 2 sec)
adb shell am start -n com.example.spectrumcontrol/.MainActivity

# Test manually in app UI
# (See HARDWARE_TESTING.md for phases)
```

**Subsequent Days - Code Changes:**
```bash
# Edit code, then rebuild (takes 1-2 min)
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"
.\gradlew assembleDebug

# Reinstall (30 sec)
adb install -r app\build\outputs\apk\debug\app-debug.apk

# Launch again (2 sec)
adb shell am start -n com.example.spectrumcontrol/.MainActivity

# Test changes
```

---

## 🆘 COMMON ISSUES & QUICK FIXES

| Issue | Command |
|-------|---------|
| Build fails | `.\gradlew clean build` |
| Device not found | `adb kill-server && adb start-server` |
| App won't install | `adb uninstall com.example.spectrumcontrol && adb install app-debug.apk` |
| Connection fails | `ping 192.168.27.236` |
| Analyzer not responding | Check 192.168.27.236 is correct analyzer IP |
| App crashes | `adb logcat \| findstr "SpectrumAnalyzer"` to see logs |

---

## 📊 GRADLE COMMANDS

```bash
# Navigate to project first
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"

# Check project structure
.\gradlew projects

# List all tasks
.\gradlew tasks

# Build debug
.\gradlew build

# Build release  
.\gradlew build -x release

# Run tests
.\gradlew test

# Clean build artifacts
.\gradlew clean

# Check dependencies
.\gradlew dependencies
```

---

## 📱 APP INFO

```
Package Name: com.example.spectrumcontrol
Main Activity: com.example.spectrumcontrol.MainActivity
Target SDK: 34 (Android 14)
Min SDK: 24 (Android 7.0)
Build System: Gradle 8.5+
Language: Kotlin 1.9+
```

---

## 🌐 ANALYZER INFO

```
Device: Aaronia V4-C Spectrum Analyzer
IP Address: 192.168.27.236
SCPI Port: 5025
Protocol: IEEE 488.2 (SCPI over TCP/IP)
Status: ✅ ONLINE
```

---

## 📚 DOCUMENTATION QUICK LINKS

| Guide | Purpose | Read Time |
|-------|---------|-----------|
| [README.md](README.md) | Features & architecture | 10 min |
| [BUILD_GUIDE.md](BUILD_GUIDE.md) | Build & installation | 20 min |
| [HARDWARE_TESTING.md](HARDWARE_TESTING.md) | Real device testing | 25 min |
| [GETTING_STARTED.md](GETTING_STARTED.md) | Step-by-step | 30 min |
| [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | Developer reference | 5 min |

---

## ⏱️ TIMING EXPECTATIONS

| Task | Time |
|------|------|
| First full build | 3-5 minutes |
| Subsequent builds | 1-2 minutes |
| Install APK | 30 seconds |
| Launch app | 2-3 seconds |
| Connect to analyzer | 1-3 seconds |
| Send SCPI command | <1 second |
| Measurement (trace) | 2-5 seconds |
| **Total test cycle** | **~15 minutes** |

---

## 🎯 SUCCESS INDICATORS

✅ **Build Successful:**
```
> Task :app:assembleDebug
BUILD SUCCESSFUL
```

✅ **Install Successful:**
```
Success
```

✅ **App Launched:**
```
App appears on device/emulator with UI
```

✅ **Connected to Analyzer:**
```
Status: ✓ Connected
```

✅ **Measurement Complete:**
```
Status: Measurement complete (501 points)
Min: XX.X dBm, Max: YY.Y dBm
```

---

## 💡 PRO TIPS

1. **Keep logs running in separate window**
   ```bash
   adb logcat | findstr "SpectrumAnalyzer"
   ```

2. **Use WiFi for first test**
   - 2437 MHz center frequency
   - Should show visible WiFi signals

3. **Test rapid parameter changes**
   - Stresses app reliability
   - Verify no crashes

4. **Document min/max values**
   - Helps verify data is reasonable
   - Track performance

5. **Monitor network with ping**
   - `ping 192.168.27.236` during testing
   - Verify stable connection

---

**Last Updated:** December 25, 2026
**Status:** Ready for Production Testing
**Analyzer:** 192.168.27.236:5025 ✅ ONLINE
