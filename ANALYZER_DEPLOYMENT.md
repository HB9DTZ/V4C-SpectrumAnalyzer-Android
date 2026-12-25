# 🚀 Deploy Control App to V4-C Analyzer (Android 8.1.0)

## Objective
Run the control app **directly on the V4-C analyzer hardware** (Android 8.1.0 device at 192.168.27.236).

The app will communicate with the analyzer's own SCPI server via network connection.

---

## 📋 Prerequisites

- ✅ **Analyzer:** Aaronia V4-C running Android 8.1.0 at 192.168.27.236
- ✅ **Network ADB:** Enabled on analyzer
- ✅ **USB Debugging:** Enabled on analyzer
- ✅ **ADB Port:** 5555 (standard)
- ✅ **Physical Access:** To analyzer settings/menus
- ✅ **Network:** Analyzer on same WiFi/network as development machine

---

## 🔧 Step 1: Prepare Analyzer for ADB

### On the Analyzer Device

1. **Enable Developer Options** (if not already enabled):
   - Settings → About Device → Tap "Build Number" 7 times
   - Developer options will appear in Settings

2. **Enable USB Debugging**:
   - Settings → Developer Options → USB Debugging → **ON**

3. **Enable Network ADB** (optional but recommended):
   - Settings → Developer Options → ADB over Network (or TCP/IP) → **ON**
   - Note the port (default 5555)

4. **Confirm IP Address**:
   - Verify analyzer is at **192.168.27.236**
   - Settings → Network & Internet → WiFi → View IP Address

---

## 💻 Step 2: Connect ADB from Development Machine

### Option A: Network ADB (Recommended - No USB Cable Needed)

```powershell
# 1. Connect via network ADB
adb connect 192.168.27.236:5555

# Expected output:
# connected to 192.168.27.236:5555
```

**Verify connection:**
```powershell
adb devices
```

**Expected output:**
```
List of attached devices
192.168.27.236:5555    device
```

### Option B: USB ADB (if USB cable available)

```powershell
# 1. Connect USB cable to analyzer
# 2. Verify connection
adb devices

# Expected output:
# List of attached devices
# (device_id)              device
```

---

## 🏗️ Step 3: Build the APK

```powershell
# Navigate to project directory
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"

# Clean previous build
.\gradlew clean

# Build debug APK
.\gradlew assembleDebug
```

**Expected output:**
```
BUILD SUCCESSFUL
app/build/outputs/apk/debug/app-debug.apk
```

**Build time:** 2-5 minutes (first time), 1-2 minutes (subsequent)

---

## 📱 Step 4: Install APK on Analyzer

```powershell
# Install the app
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

**Expected output:**
```
Success
```

If installation fails, see **Troubleshooting** section below.

---

## ▶️ Step 5: Launch App on Analyzer

### Method 1: Command Line (Recommended)

```powershell
# Launch the app
adb shell am start -n com.example.spectrumcontrol/.MainActivity

# Expected output:
# Starting: Intent { cmp=com.example.spectrumcontrol/.MainActivity }
```

### Method 2: Analyzer Menu

1. On analyzer screen, navigate to **Apps**
2. Find **"Spectrum Analyzer Control"**
3. Tap to launch

---

## 🎯 Step 6: Configure App on Analyzer

When app starts on the analyzer:

1. **IP Address:** Keep as **192.168.27.236** (localhost)
   - Or use `127.0.0.1` if localhost not supported
   - Or use the analyzer's actual IP if needed

2. **Port:** Keep as **5025** (SCPI port)

3. **Click "Connect"**

4. **Set Frequency & Span:**
   - Center Frequency: 100 MHz (or your desired frequency)
   - Span: 20 MHz

5. **Click "Measure"** to retrieve spectrum trace

---

## ✅ Verification Checklist

| Step | Expected Result | Status |
|------|-----------------|--------|
| ADB connection | `adb devices` shows analyzer | ☐ Verify |
| APK installation | No errors, app installed | ☐ Verify |
| App launch | App appears on analyzer screen | ☐ Verify |
| IP/Port config | Shows 192.168.27.236:5025 | ☐ Verify |
| Connection | "Connected" status shown | ☐ Verify |
| Frequency set | Frequency accepted | ☐ Verify |
| Measurement | Trace data retrieved | ☐ Verify |

---

## 🧪 Testing on Analyzer

### Test 1: Basic Connectivity

```
1. Launch app on analyzer
2. Set IP: 192.168.27.236
3. Set Port: 5025
4. Click "Connect"
5. Wait for "Connected" status
```

**Expected:** Connection succeeds, app can communicate with SCPI server

### Test 2: Frequency Control

```
1. Set Center Frequency: 100 MHz
2. Click "Set Frequency"
3. Wait for confirmation
```

**Expected:** Analyzer tunes to 100 MHz

### Test 3: Span Control

```
1. Set Span: 20 MHz
2. Click "Set Span"
3. Wait for confirmation
```

**Expected:** Display span changes to 20 MHz

### Test 4: Amplitude Control

```
1. Set Reference Level: -50 dBm
2. Click "Set Level"
3. Wait for confirmation
```

**Expected:** Reference level updates to -50 dBm

### Test 5: Spectrum Measurement

```
1. Click "Measure"
2. Wait for trace data
3. Observe spectrum display
```

**Expected:** 501-point spectrum trace retrieved and displayed

---

## 🔄 Development Workflow

**To test code changes on analyzer:**

```powershell
# 1. Make code changes in IDE
# 2. Build new APK
.\gradlew assembleDebug

# 3. Reinstall on analyzer
adb install -r app\build\outputs\apk\debug\app-debug.apk

# 4. Restart app (option A: command line)
adb shell am force-stop com.example.spectrumcontrol
adb shell am start -n com.example.spectrumcontrol/.MainActivity

# 4. Restart app (option B: manual on analyzer)
# Just tap the app again on analyzer screen
```

---

## 🐛 Troubleshooting

### Issue 1: ADB Can't Connect

**Error:** `unable to connect to 192.168.27.236:5555`

**Solutions:**
1. Verify analyzer is on same network
2. Ping analyzer: `ping 192.168.27.236`
3. Enable Network ADB in analyzer settings
4. Try USB connection instead
5. Check ADB port (default 5555)

**Advanced:**
```powershell
# Reset ADB connection
adb disconnect
adb connect 192.168.27.236:5555

# Check ADB status
adb devices -l
```

---

### Issue 2: Installation Fails

**Error:** `INSTALL_FAILED_*`

**Solutions:**
1. Uninstall previous version:
```powershell
adb uninstall com.example.spectrumcontrol
```

2. Rebuild APK:
```powershell
.\gradlew clean assembleDebug
```

3. Reinstall:
```powershell
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

4. Check storage on analyzer:
```powershell
adb shell df -h
```

---

### Issue 3: App Crashes on Launch

**Error:** App appears then immediately closes

**Solutions:**
1. Check logs:
```powershell
adb logcat | findstr "spectrumcontrol"
```

2. Verify app installed:
```powershell
adb shell pm list packages | findstr "spectrumcontrol"
```

3. Try launching with verbose output:
```powershell
adb shell am start -n com.example.spectrumcontrol/.MainActivity -v
```

4. Check Android version:
```powershell
adb shell getprop ro.build.version.release
```

Should show: `8.1` or similar

---

### Issue 4: Connection to SCPI Server Fails

**Error:** "Failed to connect to analyzer"

**Solutions:**
1. Verify SCPI server is running on analyzer
2. Test from development machine:
```powershell
Test-NetConnection -ComputerName 192.168.27.236 -Port 5025 -InformationLevel Detailed
```

3. Try different IP formats in app:
   - `192.168.27.236` (external IP)
   - `127.0.0.1` (localhost)
   - `localhost`

4. Check firewall on analyzer:
   - Disable if blocking port 5025

---

### Issue 5: Trace Data Not Received

**Error:** "Failed to retrieve measurement data"

**Solutions:**
1. Ensure connection is established first
2. Set frequency and span before measuring
3. Wait longer for trace data (may take 2-3 seconds)
4. Check SCPI trace command support:
```powershell
# From development machine, test manually
Test-NetConnection -ComputerName 192.168.27.236 -Port 5025
```

5. Verify app has network permissions (should be in AndroidManifest.xml)

---

## 🔍 Debugging with ADB Logs

### View Real-Time Logs

```powershell
# All logs
adb logcat

# Filter for app logs
adb logcat | findstr "spectrumcontrol"

# Filter for errors
adb logcat *:E | findstr "spectrumcontrol"

# Save logs to file
adb logcat > logs.txt
```

### Common Log Messages

**Connection successful:**
```
D/spectrumcontrol: Connected to analyzer at 192.168.27.236:5025
```

**Command sent:**
```
D/spectrumcontrol: Sending command: SCPI:*IDN?
```

**Trace received:**
```
D/spectrumcontrol: Received trace data: 501 points
```

---

## 📊 Expected Performance

| Metric | Expected Value |
|--------|-----------------|
| **Connection time** | 1-2 seconds |
| **Frequency set time** | 0.5 seconds |
| **Span set time** | 0.5 seconds |
| **Trace retrieval** | 2-3 seconds |
| **UI responsiveness** | Immediate (non-blocking) |

---

## 🎯 Quick Command Reference

```powershell
# Connect ADB
adb connect 192.168.27.236:5555

# Check devices
adb devices

# Build APK
.\gradlew assembleDebug

# Install
adb install -r app\build\outputs\apk\debug\app-debug.apk

# Launch
adb shell am start -n com.example.spectrumcontrol/.MainActivity

# Uninstall
adb uninstall com.example.spectrumcontrol

# View logs
adb logcat | findstr "spectrumcontrol"

# Stop app
adb shell am force-stop com.example.spectrumcontrol

# Check app installed
adb shell pm list packages | findstr "spectrumcontrol"

# Get analyzer Android version
adb shell getprop ro.build.version.release

# Get analyzer IP
adb shell getprop dhcp.wlan0.ipaddress
```

---

## 🏆 Success Criteria

✅ **App successfully deployed when:**
1. App installs without errors
2. App launches on analyzer screen
3. App connects to SCPI server at 192.168.27.236:5025
4. Can set frequency and span
5. Can set reference level
6. Can retrieve and display spectrum trace
7. UI is responsive and shows status

✅ **All criteria met:** Deployment successful! 🎉

---

## 📝 Notes

### Why This Approach Is Powerful

1. **Native Performance:** App runs directly on analyzer hardware
2. **Local Control:** No external device needed
3. **Integrated UI:** Control interface on same device as hardware
4. **Familiar Platform:** Android interface users already know
5. **Extensible:** Can add more features leveraging analyzer's Android OS

### Advantages Over Network Control

| Aspect | Network | On-Device |
|--------|---------|-----------|
| **Latency** | Higher | Lower |
| **Devices needed** | 2+ | 1 |
| **Network dependency** | Yes | No* |
| **UI integration** | Separate | Native |
| **Extensibility** | Limited | Full |

*Except for networking with external devices

### Future Enhancements

Once deployed successfully:
1. Add direct access to analyzer's file system
2. Implement local data logging
3. Create persistent measurement history
4. Add advanced visualization
5. Integrate with analyzer's native services
6. Create firmware-level enhancements

---

## 🆘 Support Resources

| Resource | Location |
|----------|----------|
| **Build Issues** | BUILD_GUIDE.md |
| **Testing Guide** | TESTING_GUIDE.md |
| **Network Testing** | HARDWARE_TESTING.md |
| **Code Reference** | QUICK_REFERENCE.md |
| **Project Details** | PROJECT_SUMMARY.md |
| **Analyzer Info** | ANALYZER_ANDROID_INFO.md |

---

## ✨ You're Ready!

Your analyzer is configured for ADB, the app is built, and you're ready to deploy.

**Next step:** Follow the commands in **Step 1-6** above to get the app running on your analyzer.

**Expected time:** 10-15 minutes

**Questions?** Check troubleshooting section or review related documentation files.

---

**Last Updated:** December 25, 2026
**Status:** Ready for Deployment ✅
**Target Device:** V4-C Analyzer (Android 8.1.0 at 192.168.27.236)
