# 🚀 Getting Started Checklist
## V4-C Spectrum Analyzer Control App

**Purpose:** Step-by-step checklist to get from zero to working app in ~1 hour

**Estimated Time:** 60 minutes total

---

## ✅ Pre-Build Checklist (10 minutes)

### System Requirements
- [ ] Windows 10/11 or Mac/Linux with PowerShell
- [ ] Minimum 20 GB free disk space
- [ ] Internet connection (for downloading dependencies)
- [ ] Administrator access (for USB driver installation)

### Required Software
- [ ] **Android Studio** installed (2023.1 or newer)
  - Verify: Open Android Studio → Help → About
  - Expected: Version 2023.1 or higher
  
- [ ] **Java/JDK 11+** installed
  - Verify: Open PowerShell, run: `java -version`
  - Expected: "Java version 11.0.x" or higher

- [ ] **Android SDK 34** installed
  - Verify: Android Studio → SDK Manager → Android 14 (API 34)
  - Expected: "Installed" status shown

- [ ] **ADB** (Android Debug Bridge) working
  - Verify: PowerShell, run: `adb --version`
  - Expected: Version 1.0.40 or higher

### Device/Emulator Setup
- [ ] Physical Android device connected via USB, OR
- [ ] Android emulator available
  - Verify: Run: `adb devices`
  - Expected: See device listed

### Network Setup
- [ ] Analyzer IP address known
  - Find: Check analyzer's network settings
  - Example: `192.168.1.100`
  
- [ ] Android device on same network as analyzer
  - Verify: `ping <analyzer-ip>` should respond

---

## 📋 Documentation Review (15 minutes)

### Essential Reading
- [ ] Read [README.md](README.md) - 10 minutes
  - Understand what app does
  - Review architecture diagram
  - See SCPI command reference

- [ ] Scan [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - 5 minutes
  - Bookmark for later reference
  - Note key build commands

### Optional Deep Dives
- [ ] [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Full project details
- [ ] [INDEX.md](INDEX.md) - File manifest & navigation

---

## 🏗️ Build Phase (20 minutes)

### Step 1: Prepare Project
```bash
# Navigate to project directory
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"

# Verify directory exists
dir
# Should see: app/, build.gradle.kts, settings.gradle.kts, README.md, etc.
```

- [ ] Project directory accessible
- [ ] Can see source files

### Step 2: Set Up Environment
```bash
# Set Android SDK path (if not already set)
$env:ANDROID_SDK_ROOT = "C:\Users\BAKOM\AppData\Local\Android\Sdk"

# Verify
echo $env:ANDROID_SDK_ROOT
```

- [ ] Android SDK environment variable set
- [ ] No errors when running commands

### Step 3: Sync Dependencies
```bash
# Download and sync all dependencies
.\gradlew build --info
```

- [ ] No "SDK not found" error
- [ ] No compilation errors
- [ ] Download completes successfully
- [ ] "BUILD SUCCESSFUL" message shown

**Expected Time:** 3-5 minutes (first time is slower)

### Step 4: Build Debug APK
```bash
# Build debug APK (faster than release)
.\gradlew assembleDebug
```

- [ ] Build starts without errors
- [ ] "BUILD SUCCESSFUL" shown
- [ ] APK file created: `app\build\outputs\apk\debug\app-debug.apk`

**Expected Time:** 1-2 minutes

### Troubleshooting Build Issues
If build fails, check:

```bash
# Check for common issues
.\gradlew build --stacktrace

# Or try clean build
.\gradlew clean
.\gradlew assembleDebug
```

- [ ] No build errors
- [ ] APK file exists (verify size ~15 MB)

---

## 📱 Installation Phase (10 minutes)

### Step 1: Verify Device Connection
```bash
# List connected devices
adb devices

# Expected output:
# List of attached devices
# emulator-5554          device
# OR
# FA94K1A0381            device
```

- [ ] Device/emulator appears in list
- [ ] Status is "device" (not "unauthorized")

### Step 2: Install APK
```bash
# Install debug APK on device
adb install -r app\build\outputs\apk\debug\app-debug.apk

# Expected: "Success"
```

- [ ] No installation errors
- [ ] "Success" message shown

### Step 3: Verify Installation
```bash
# List installed packages
adb shell pm list packages | findstr "spectrumcontrol"

# Expected: com.example.spectrumcontrol
```

- [ ] Package appears in installed list

### Troubleshooting Installation
If installation fails:

```bash
# Try uninstalling first
adb uninstall com.example.spectrumcontrol

# Then reinstall
adb install app\build\outputs\apk\debug\app-debug.apk
```

- [ ] App installed successfully

---

## ✨ Launch Phase (10 minutes)

### Step 1: Launch App
```bash
# Method 1: From Android device
# Simply tap the app icon in launcher

# Method 2: Command line
adb shell am start -n com.example.spectrumcontrol/.MainActivity
```

- [ ] App launches without crashes
- [ ] Main screen appears
- [ ] UI elements visible (input fields, buttons)

### Step 2: Verify App State
On device screen, you should see:

```
┌─────────────────────────────┐
│ Spectrum Analyzer Control   │
├─────────────────────────────┤
│ IP Address: [192.168.1.100]│
│ Port: [5025]               │
│ [Connect Button]           │
├─────────────────────────────┤
│ Status: Disconnected        │
└─────────────────────────────┘
```

- [ ] App title visible
- [ ] Input fields show default values
- [ ] Connect button visible and clickable
- [ ] Status shows "Disconnected"

### Step 3: Monitor Logs
```bash
# View real-time app logs
adb logcat | findstr "SpectrumAnalyzer"

# Keep this window open while testing
```

- [ ] Can see logs output
- [ ] No error messages yet

---

## 🔗 Connection Phase (15 minutes)

### Step 1: Prepare Analyzer
Before connecting, ensure:

```bash
# From development machine, verify analyzer is accessible
ping <analyzer-ip>
# Expected: Replies from analyzer

# Optional: Test SCPI port
telnet <analyzer-ip> 5025
# Expected: Connection established (or no connection refused)
```

- [ ] Analyzer responds to ping
- [ ] Analyzer is powered on
- [ ] Network is stable

### Step 2: Configure App
On Android device:

```
1. Tap IP Address field
2. Clear existing text: [X] button or select all + delete
3. Enter your analyzer IP: 192.168.1.100 (or your IP)
4. Verify Port: 5025 (standard SCPI port)
```

- [ ] Correct IP entered
- [ ] Port is 5025
- [ ] No typos

### Step 3: Connect
On Android device:

```
1. Tap [Connect] button
2. Wait 1-3 seconds
3. Observe status changes
```

**Expected Progress:**
```
Status: Disconnected
  ↓ (button clicked)
Status: Connecting...
  ↓ (1-3 seconds)
Status: ✓ Connected
```

- [ ] "Connecting..." message shown briefly
- [ ] Final status is "✓ Connected"
- [ ] No error messages

**Logs should show:**
```
D/SpectrumAnalyzer: Connected successfully to <ip>:5025
```

### Troubleshooting Connection Failure

If connection fails:

**Check 1: IP Address**
```bash
# Verify analyzer IP
ping <analyzer-ip>
```
- [ ] Analyzer responds

**Check 2: Network Connectivity**
```bash
# On Android device, check WiFi/Network settings
# Verify same network as analyzer
```
- [ ] Device connected to network
- [ ] Same network as analyzer

**Check 3: SCPI Port**
```bash
# Verify port 5025 is open
# (requires network/security knowledge)
telnet <analyzer-ip> 5025
```
- [ ] Port 5025 is accessible

**Check 4: Analyzer Status**
- [ ] Analyzer is powered on
- [ ] Analyzer has network interface enabled
- [ ] Analyzer IP is static or DHCP is stable

If still failing, check logs:
```bash
adb logcat | findstr "SpectrumAnalyzer"
# Look for error messages with hints
```

---

## 🎯 Measurement Phase (10 minutes)

### Step 1: Verify Connected
On device, confirm:
- [ ] Status shows "✓ Connected"
- [ ] Connect button changed to "Disconnect"

### Step 2: Set Frequency
On Android device:

```
1. Find "Center Frequency (MHz)" field
2. Enter: 100  (or any frequency in analyzer's range)
3. Tap [Set Frequency]
4. Wait 1 second
```

**Expected:**
```
Status: Frequency set to 100 MHz
```

- [ ] Status updated
- [ ] No error messages

### Step 3: Set Span
On Android device:

```
1. Find "Span (MHz)" field
2. Enter: 20  (creates 100±10 MHz window)
3. Tap [Set Span]
4. Wait 1 second
```

**Expected:**
```
Status: Span set to 20 MHz
```

- [ ] Status updated
- [ ] No error messages

### Step 4: Set Reference Level
On Android device:

```
1. Find "Reference Level (dBm)" field
2. Enter: -50  (or typical level)
3. Tap [Set Reference Level]
4. Wait 1 second
```

**Expected:**
```
Status: Reference level set to -50 dBm
```

- [ ] Status updated
- [ ] No error messages

### Step 5: Trigger Measurement
On Android device:

```
1. Tap [Measure] button
2. Wait 2-5 seconds (measurement in progress)
3. Observe results
```

**Expected Progress:**
```
Status: Measuring...
  ↓ (2-5 seconds)
Status: Measurement complete (501 points)
         Min: XX.X dBm, Max: YY.Y dBm
```

- [ ] Status shows "Measuring..."
- [ ] After delay, status shows measurement complete
- [ ] Min/Max values displayed
- [ ] Values are reasonable for the frequency band

**Logs should show:**
```
D/SpectrumAnalyzer: Measurement complete: 501 points, min=XX, max=YY
```

---

## ✅ Post-Testing Checklist

### Verification
- [ ] App launches successfully
- [ ] Connects to analyzer
- [ ] Sends SCPI commands
- [ ] Receives trace data
- [ ] Displays measurements

### Optional: Advanced Testing
- [ ] Try different frequencies
- [ ] Try different frequency spans
- [ ] Try different reference levels
- [ ] Multiple measurements without reconnecting
- [ ] Disconnect and reconnect

### Logs Inspection
```bash
# Check for any warnings or errors
adb logcat | findstr "SpectrumAnalyzer"

# Should mainly show:
# - Connected successfully
# - Commands sent
# - Measurements completed
```

- [ ] No crash logs
- [ ] No error messages
- [ ] Only info/debug messages

---

## 🎉 Success Criteria

✅ **Application is working if:**
1. App launches without crashes
2. Successfully connects to analyzer
3. Status changes from "Disconnected" to "✓ Connected"
4. SCPI commands send without errors
5. Trace data received and displayed
6. Min/Max values calculated correctly
7. Multiple measurements work in succession
8. No unhandled exceptions in logs

---

## 📚 Next Steps After Success

### Immediate
1. Try different frequency ranges
2. Test with real signals (if analyzer has input)
3. Verify data accuracy

### Short-term
1. Read [BUILD_GUIDE.md](BUILD_GUIDE.md) for deeper understanding
2. Explore source code (see [INDEX.md](INDEX.md))
3. Try building release APK

### Development
1. Add new SCPI commands
2. Enhance UI
3. Add data logging
4. Create spectrum graph (see [README.md](README.md) - "Extending the App")

---

## 🆘 Help & Troubleshooting

### Quick Reference
| Problem | First Step |
|---------|-----------|
| App won't build | Run `.\gradlew clean build` |
| App won't install | Try `adb uninstall com.example.spectrumcontrol` first |
| App crashes on launch | Check logs: `adb logcat` |
| Connection fails | Verify analyzer IP: `ping <ip>` |
| No measurement data | Check analyzer is in correct mode |

### Detailed Help
- **Build Issues:** See [BUILD_GUIDE.md](BUILD_GUIDE.md#common-build-issues)
- **Connection Issues:** See [BUILD_GUIDE.md](BUILD_GUIDE.md#debugging-the-app)
- **Testing:** See [TESTING_GUIDE.md](TESTING_GUIDE.md)
- **Commands:** See [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

### Get Support
1. Check relevant guide (see above)
2. Search in [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - "Troubleshooting"
3. Review actual error messages carefully
4. Check application logs: `adb logcat | findstr "SpectrumAnalyzer"`

---

## ⏱️ Time Tracking

Expected timeline:

```
Pre-Build Check ............... 10 min
Documentation Review ......... 15 min
Build Phase ................... 20 min
Installation .................. 10 min
Launch & Verify ............... 10 min
Connection Test ............... 15 min
─────────────────────────────
TOTAL ......................... ~80 min
```

If you have all prerequisites installed, minimum time: **~45 minutes**

---

## ✨ Congratulations! 🎉

If you've completed all steps above, you have:

✅ Successfully built the Android app
✅ Installed it on a device/emulator
✅ Connected it to the V4-C Spectrum Analyzer
✅ Sent SCPI commands
✅ Received and displayed spectrum data
✅ Verified the complete workflow

**You're ready to:**
- Explore the source code
- Customize the app
- Add new features
- Contribute improvements

---

## 📖 Reference Documents

| Document | Purpose |
|----------|---------|
| [README.md](README.md) | Features & architecture overview |
| [BUILD_GUIDE.md](BUILD_GUIDE.md) | Detailed build instructions |
| [TESTING_GUIDE.md](TESTING_GUIDE.md) | Testing strategies & examples |
| [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | Developer quick reference |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Project completion details |
| [INDEX.md](INDEX.md) | File manifest & navigation |

---

**Last Updated:** December 25, 2026
**Status:** Complete & Ready
**Difficulty:** Beginner-friendly with prerequisites met

**🚀 Ready? Start with:** `cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl" && .\gradlew assembleDebug`
