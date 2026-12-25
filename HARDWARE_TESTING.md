# 🎯 Hardware Testing Guide - V4-C Live Device
## Real Device Testing at 192.168.27.236:5025

**Status:** ✅ **ANALYZER LIVE AND RESPONDING**

---

## 🔌 Analyzer Information

| Property | Value |
|----------|-------|
| **IP Address** | 192.168.27.236 |
| **SCPI Port** | 5025 |
| **Operating System** | Android 8.1.0 (API 27) 🎉 |
| **Connection** | ✅ Online |
| **Response** | ✅ Responding to SCPI commands |
| **Device Type** | Aaronia V4-C Spectrum Analyzer |

---

## 📋 Pre-Testing Checklist

Before running the app against real hardware:

- [ ] Analyzer is powered on (at 192.168.27.236)
- [ ] Android device on same network
- [ ] USB debugging enabled on device (if physical)
- [ ] ADB can see device: `adb devices`
- [ ] Analyzer SCPI port 5025 is accessible
- [ ] Project location: `C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl`

---

## 🏗️ Build & Deploy Steps

### Step 1: Build the App

```bash
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"
.\gradlew clean
.\gradlew assembleDebug
```

**Expected Output:**
```
> Task :app:assembleDebug
BUILD SUCCESSFUL
app/build/outputs/apk/debug/app-debug.apk created
```

**Time:** 2-5 minutes (first build includes dependency download)

### Step 2: Verify Build Artifact

```bash
# Check APK was created and get size
dir app\build\outputs\apk\debug\app-debug.apk

# Expected: ~15 MB
```

### Step 3: Verify Device Connection

```bash
# List connected devices
adb devices

# Expected output:
# List of attached devices
# device-name        device
# (or emulator-5554 for emulator)
```

**If no devices shown:**
- Physical device: Enable USB debugging, reconnect USB cable
- Emulator: Start emulator first
- Then try: `adb kill-server` and `adb start-server`

### Step 4: Install APK

```bash
adb install -r app\build\outputs\apk\debug\app-debug.apk

# Expected: 
# Success
```

### Step 5: Launch App

```bash
adb shell am start -n com.example.spectrumcontrol/.MainActivity

# Expected: App appears on device/emulator screen
```

---

## 🧪 Testing Workflow

### Test Phase 1: Connection Test

**Objective:** Verify app can connect to real analyzer

**Steps:**

1. **Wait for app to launch** (~3-5 seconds)
2. **On device screen, verify UI elements:**
   - IP Address field showing `192.168.1.100` (default)
   - Port field showing `5025`
   - Connect button visible
   - Status showing `Disconnected`

3. **Clear IP Address field:**
   - Tap the IP field
   - Select all text (Ctrl+A or triple-tap)
   - Delete: `192.168.1.100` → (empty)

4. **Enter correct analyzer IP:**
   - Type: `192.168.27.236`
   - Verify no typos

5. **Verify port:**
   - Should show `5025` (correct default)

6. **Click [Connect] button:**
   - Wait 1-3 seconds
   - Watch status change

**Expected Behavior:**

```
Before:  Status: Disconnected
         [Connect] button active

Click:   [Connect]
         ↓
During:  Status: Connecting...
         (1-3 second wait)
         ↓
After:   Status: ✓ Connected
         [Connect] changes to [Disconnect]
```

**Success Criteria:**
- ✅ Status shows "✓ Connected"
- ✅ No error messages
- ✅ Logs show "Connected successfully"

**If Connection Fails:**

| Error Message | Solution |
|---------------|----------|
| "Connection refused" | Verify IP 192.168.27.236 is correct, ping it first |
| "No route to host" | Device not on same network as analyzer |
| "Connection timeout" | Analyzer not reachable, try `ping 192.168.27.236` |
| "Network unreachable" | WiFi not connected to analyzer's network |

---

### Test Phase 2: SCPI Command Test - Frequency

**Objective:** Verify app can send frequency commands to analyzer

**Prerequisites:** App must be connected (Phase 1 passed)

**Steps:**

1. **Locate "Center Frequency (MHz)" field**
   - Look for input field with label
   - Current value may be `100` or empty

2. **Clear and enter test frequency:**
   - Delete current value
   - Type: `2437` (WiFi channel 6)

3. **Click [Set Frequency] button**
   - Wait 1 second for confirmation

**Expected Behavior:**

```
Status: (before)
   ↓
Click: [Set Frequency]
   ↓
Status: Frequency set to 2437 MHz
```

**Logs should show:**
```
D/SpectrumAnalyzer: Frequency set: 2.437E9 Hz
```

**Success Criteria:**
- ✅ Status updates to "Frequency set to 2437 MHz"
- ✅ No error messages
- ✅ App remains responsive

**Test Additional Frequencies:**

| Frequency | Band | Notes |
|-----------|------|-------|
| 100 MHz | Low | General test |
| 450 MHz | UHF | Communications |
| 900 MHz | Cellular | GSM 900 |
| 2437 MHz | 2.4 GHz | WiFi Channel 6 |
| 5500 MHz | 5 GHz | WiFi UNII-2 |

---

### Test Phase 3: SCPI Command Test - Span

**Objective:** Verify frequency span command

**Prerequisites:** Connected and frequency set

**Steps:**

1. **Locate "Span (MHz)" field**
2. **Enter span value:**
   - Type: `20` (20 MHz span around center frequency)
3. **Click [Set Span] button**

**Expected:**
```
Status: Span set to 20 MHz
```

**Success Criteria:**
- ✅ Status updates correctly
- ✅ Command sent without error
- ✅ Analyzer frequency window narrows on device

**Test Multiple Spans:**

| Span | Scenario |
|------|----------|
| 1 MHz | Narrow band analysis |
| 10 MHz | Medium band |
| 20 MHz | Standard analysis |
| 50 MHz | Wide band |
| 100 MHz | Very wide band |

---

### Test Phase 4: SCPI Command Test - Reference Level

**Objective:** Verify amplitude control

**Prerequisites:** Connected

**Steps:**

1. **Locate "Reference Level (dBm)" field**
2. **Enter reference level:**
   - Type: `-50` (typical reference)
3. **Click [Set Reference Level] button**

**Expected:**
```
Status: Reference level set to -50 dBm
```

**Success Criteria:**
- ✅ Negative number accepted
- ✅ Command sent successfully
- ✅ Analyzer sensitivity adjusted on device

**Test Reference Levels:**

| Level | Usage |
|-------|-------|
| -30 dBm | Strong signals |
| -50 dBm | Medium signals (default) |
| -70 dBm | Weak signals |
| -90 dBm | Very weak signals |

---

### Test Phase 5: Measurement Test

**Objective:** Retrieve actual spectrum trace from analyzer

**Prerequisites:** 
- ✅ Connected
- ✅ Frequency set (2437 MHz recommended)
- ✅ Span set (20 MHz recommended)
- ✅ Reference level set (-50 dBm recommended)

**Steps:**

1. **Verify all parameters are set**
2. **Click [Measure] button**
3. **Wait 2-5 seconds for measurement**
4. **Observe results on device**

**Expected Behavior:**

```
Before:  [Measure] button enabled

Click:   [Measure]
         ↓
During:  Status: Measuring...
         [Measure] button disabled
         (2-5 second wait)
         ↓
After:   Status: Measurement complete (501 points)
                 Min: XX.X dBm, Max: YY.Y dBm
         [Measure] button enabled again
```

**Success Criteria:**
- ✅ Status shows "Measurement complete"
- ✅ 501 data points retrieved
- ✅ Min/Max power values displayed
- ✅ Values are reasonable:
  - Min should be lower than Max
  - Range typically 30-50 dBm spread
  - Values near reference level if signals present

**Example Results (WiFi 2.4 GHz with active WiFi):**
```
Measurement complete (501 points)
Min: -65.3 dBm, Max: -20.1 dBm
(Range: ~45 dBm, indicating WiFi signals detected)
```

**Example Results (Empty band):**
```
Measurement complete (501 points)  
Min: -89.5 dBm, Max: -85.2 dBm
(Range: ~4 dBm, indicating noise floor)
```

**Logs should show:**
```
D/SpectrumAnalyzer: Measurement complete: 501 points, min=-XX, max=-YY
```

---

### Test Phase 6: Repeated Measurements

**Objective:** Verify app remains stable over multiple measurements

**Prerequisites:** Previous tests passed

**Steps:**

1. **Click [Measure] 5+ times in succession**
2. **Vary frequency/span between measurements**
3. **Change reference level during testing**
4. **Watch for crashes or errors**

**Expected:**
- ✅ All measurements complete successfully
- ✅ No crashes or ANR errors
- ✅ Results vary as parameters change
- ✅ App remains responsive

**Test Scenario - WiFi Spectrum Scan:**

```
Measurement 1:
  Freq: 2412 MHz (Channel 1)
  Span: 20 MHz
  Ref: -50 dBm
  Result: WiFi signal detected
  
Measurement 2:
  Freq: 2437 MHz (Channel 6)
  Span: 20 MHz
  Ref: -50 dBm
  Result: WiFi signal detected
  
Measurement 3:
  Freq: 2462 MHz (Channel 11)
  Span: 20 MHz
  Ref: -50 dBm
  Result: WiFi signal detected
  
Measurement 4:
  Freq: 2500 MHz (Out of band)
  Span: 20 MHz
  Ref: -50 dBm
  Result: Noise floor only
```

---

### Test Phase 7: Disconnect Test

**Objective:** Verify graceful disconnection

**Prerequisites:** App is connected

**Steps:**

1. **Verify status shows "✓ Connected"**
2. **Click [Disconnect] button**
3. **Wait 1 second**
4. **Observe status change**

**Expected:**
```
Before:  Status: ✓ Connected
         [Connect/Disconnect] button available

Click:   [Disconnect]
         ↓
After:   Status: Disconnected
         [Connect] button active
         [Disconnect] button inactive
```

**Success Criteria:**
- ✅ Status changes to "Disconnected"
- ✅ No errors
- ✅ App can reconnect after disconnect

---

## 📊 Real-World Test Scenarios

### Scenario 1: WiFi Analysis

```
Setup:
  Center Frequency: 2437 MHz (Channel 6)
  Span: 40 MHz
  Reference Level: -50 dBm
  
Expected Results:
  • WiFi signals visible in spectrum
  • Multiple peaks if nearby WiFi networks
  • Min/Max spread indicates active WiFi
  • Typical range: -60 to -20 dBm (40 dBm spread)
```

### Scenario 2: UHF Communications

```
Setup:
  Center Frequency: 450 MHz
  Span: 100 MHz
  Reference Level: -60 dBm
  
Expected Results:
  • Radio communication signals if any transmitting
  • Narrow peaks indicate FM transmitters
  • Multiple measurements show active channels
  • Typical quiet band: -85 to -80 dBm range
```

### Scenario 3: Cellular Band

```
Setup:
  Center Frequency: 900 MHz
  Span: 50 MHz
  Reference Level: -55 dBm
  
Expected Results:
  • GSM 900 band signals (if device has local coverage)
  • Pilot channels from base stations
  • Multiple peaks if near cell towers
  • Typical busy band: -50 to -20 dBm range
```

---

## 🔍 Monitoring & Debugging

### View Real-Time Logs

```bash
# Start log monitoring
adb logcat | findstr "SpectrumAnalyzer"

# Keep this window open during testing
# Shows: connections, commands, measurements, errors
```

**Example Log Output:**

```
D/SpectrumAnalyzer: Connected successfully to 192.168.27.236:5025
D/SpectrumAnalyzer: Frequency set: 2.437E9 Hz
D/SpectrumAnalyzer: Span set: 2.0E7 Hz
D/SpectrumAnalyzer: Reference level set: -50.0 dBm
D/SpectrumAnalyzer: Measurement complete: 501 points, min=-65.3, max=-20.1
```

### Check Device Network

```bash
# Verify device can reach analyzer
adb shell ping 192.168.27.236

# Verify WiFi connection
adb shell ifconfig

# Check IP address assigned to device
adb shell getprop dhcp.wlan0.ipaddress
```

---

## ✅ Full Test Checklist

Complete this checklist to verify all functionality:

**Connection:**
- [ ] App connects to 192.168.27.236
- [ ] Status shows "✓ Connected"
- [ ] No connection errors
- [ ] Can disconnect and reconnect

**Frequency Control:**
- [ ] "Set Frequency" button works
- [ ] Multiple frequencies accepted (100-5000+ MHz)
- [ ] Status confirms frequency set
- [ ] No errors in logs

**Span Control:**
- [ ] "Set Span" button works
- [ ] Various span values accepted (1-100+ MHz)
- [ ] Status confirms span set
- [ ] No errors

**Amplitude Control:**
- [ ] "Set Reference Level" button works
- [ ] Negative values accepted (-30 to -90 dBm)
- [ ] Status confirms level set
- [ ] No errors

**Measurement:**
- [ ] "Measure" button works
- [ ] 501 data points retrieved
- [ ] Min/Max values calculated and displayed
- [ ] Results vary with frequency/span changes
- [ ] Multiple measurements work in succession
- [ ] No crashes or hangs

**UI/UX:**
- [ ] All buttons responsive
- [ ] No ANR (Application Not Responding) errors
- [ ] Status messages update in real-time
- [ ] App handles network errors gracefully
- [ ] Rotation (landscape/portrait) works

**Network Reliability:**
- [ ] Connection survives 10+ measurements
- [ ] Can handle parameter changes rapidly
- [ ] Recovers from temporary network hiccups
- [ ] Clean disconnect and reconnect

---

## 🎯 Success Criteria - Full Test Pass

✅ **All tests pass if:**

1. ✓ App successfully connects to real analyzer
2. ✓ All SCPI commands send without error
3. ✓ Spectrum trace data retrieved (501 points)
4. ✓ Min/Max values calculated correctly
5. ✓ Multiple measurements work in succession
6. ✓ No crashes or unhandled exceptions
7. ✓ UI remains responsive during all operations
8. ✓ App can disconnect and reconnect cleanly
9. ✓ Results vary appropriately with parameter changes
10. ✓ Logs show expected messages (no errors)

---

## 🐛 Troubleshooting Hardware Issues

### Issue: "Connection refused at 192.168.27.236"

**Causes:**
- IP address is incorrect
- Analyzer not on network
- Port 5025 blocked by firewall
- Analyzer SCPI interface disabled

**Solutions:**

```bash
# 1. Verify analyzer IP
ping 192.168.27.236
# Should get replies

# 2. Check if port is open
# (need netcat or similar)
# Or try manually:
telnet 192.168.27.236 5025
# Should connect

# 3. Verify on analyzer:
# Check network settings
# Confirm SCPI interface enabled
# Confirm port 5025 configured
```

### Issue: "Connection timeout"

**Causes:**
- Analyzer responding slowly
- Network congestion
- Analyzer busy with other operations

**Solutions:**

```bash
# 1. Increase timeout in SCPIClient.kt:
# Change: const val TIMEOUT_MS = 5000
# To: const val TIMEOUT_MS = 10000

# 2. Rebuild and reinstall app

# 3. Wait for analyzer to finish current operations
```

### Issue: "Invalid trace data" or measurements showing zeros

**Causes:**
- Trace data format different than expected
- Analyzer in wrong mode
- Binary format incompatible

**Solutions:**

```bash
# 1. Check analyzer is in correct mode
# Should be: Spectrum Analysis mode

# 2. Verify trace command works manually
telnet 192.168.27.236 5025
Type: TRACE?
# Should return binary data

# 3. Check byte order (big-endian vs little-endian)
# Current code assumes big-endian (IEEE standard)
```

---

## 📝 Testing Log Template

Document your test results:

```
Test Date: _______________
Analyzer IP: 192.168.27.236
Device: _______________

Connection Test:
  Time to connect: _____ seconds
  Errors: _______________

Frequency Test (2437 MHz):
  Status: Pass / Fail
  Errors: _______________

Span Test (20 MHz):
  Status: Pass / Fail
  Errors: _______________

Reference Level Test (-50 dBm):
  Status: Pass / Fail
  Errors: _______________

Measurement Test:
  Status: Pass / Fail
  Points retrieved: 501 / other
  Min power: _____ dBm
  Max power: _____ dBm
  Range: _____ dBm
  Errors: _______________

Overall Assessment:
  ☐ All tests passed
  ☐ Minor issues (not blocking)
  ☐ Major issues (blocking)
  
Issues Found:
  1. _______________
  2. _______________
  3. _______________

Recommendations:
  _______________
```

---

## 📚 Quick Reference

**Key Files:**
- App UI: `app/src/main/kotlin/.../MainActivity.kt`
- Protocol: `app/src/main/kotlin/.../SCPIClient.kt`
- Logic: `app/src/main/kotlin/.../SpectrumAnalyzerViewModel.kt`

**Documentation:**
- [README.md](README.md) - Features & architecture
- [BUILD_GUIDE.md](BUILD_GUIDE.md) - Build instructions
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Commands

**Analyzer:**
- IP: `192.168.27.236`
- Port: `5025`
- Status: ✅ **Online & Responding**

---

**Next Steps:**
1. ✅ Verify analyzer connectivity (done)
2. Build the app: `.\gradlew assembleDebug`
3. Install: `adb install -r app-debug.apk`
4. Launch: `adb shell am start -n com.example.spectrumcontrol/.MainActivity`
5. Follow test phases above
6. Document results

**Expected Time:** ~30 minutes for full testing cycle

**Happy Testing!** 🚀

---

**Last Updated:** December 25, 2026
**Status:** Ready for Real Hardware Testing
**Analyzer:** Live at 192.168.27.236:5025
