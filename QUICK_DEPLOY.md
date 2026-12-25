# ⚡ Analyzer Deployment - 5-Minute Quick Start

## One-Shot Deployment Commands

Copy and paste these commands in sequence to deploy app directly to V4-C analyzer.

---

## 🔗 Step 1: Connect ADB (1 minute)

```powershell
# Connect to analyzer via network ADB
adb connect 192.168.27.236:5555

# Verify connection
adb devices
```

**Expected:** Shows `192.168.27.236:5555    device`

---

## 🏗️ Step 2: Build APK (3-5 minutes)

```powershell
# Navigate to project
cd "C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl"

# Build debug APK
.\gradlew assembleDebug
```

**Expected:** `BUILD SUCCESSFUL` message

---

## 📱 Step 3: Install APK (1 minute)

```powershell
# Install on analyzer
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

**Expected:** `Success` message

---

## ▶️ Step 4: Launch App (30 seconds)

```powershell
# Start app on analyzer
adb shell am start -n com.example.spectrumcontrol/.MainActivity
```

**Expected:** App appears on analyzer screen

---

## ✅ Step 5: Configure & Test (2-3 minutes)

**On analyzer screen:**

1. ✅ IP: `192.168.27.236` (pre-filled)
2. ✅ Port: `5025` (pre-filled)
3. ✅ Click **"Connect"** → Wait for connected status
4. ✅ Set Frequency: `100` MHz
5. ✅ Set Span: `20` MHz
6. ✅ Click **"Measure"** → Spectrum trace displays

---

## 🎉 Success!

App is now running directly on your V4-C analyzer! 🚀

---

## 🔄 Faster Redeploy (For Code Changes)

```powershell
# 1. Make code changes
# 2. Quick rebuild + reinstall
.\gradlew assembleDebug && adb install -r app\build\outputs\apk\debug\app-debug.apk && adb shell am force-stop com.example.spectrumcontrol && adb shell am start -n com.example.spectrumcontrol/.MainActivity
```

One command does: build → install → restart

---

## 🧪 Quick Tests

**Test connection:**
```powershell
Test-NetConnection -ComputerName 192.168.27.236 -Port 5025
```

**View app logs:**
```powershell
adb logcat | findstr "spectrumcontrol"
```

**Uninstall app:**
```powershell
adb uninstall com.example.spectrumcontrol
```

**Check if installed:**
```powershell
adb shell pm list packages | findstr "spectrumcontrol"
```

---

## ⚠️ If Connection Fails

```powershell
# Reset ADB
adb disconnect
adb connect 192.168.27.236:5555

# Verify
adb devices
```

If still fails, check:
- ✅ Analyzer is powered on
- ✅ USB Debugging enabled on analyzer
- ✅ Both devices on same network
- ✅ No firewall blocking port 5555

See **ANALYZER_DEPLOYMENT.md** for full troubleshooting.

---

## 📞 Reference

| Task | Command |
|------|---------|
| **Connect** | `adb connect 192.168.27.236:5555` |
| **Build** | `.\gradlew assembleDebug` |
| **Install** | `adb install -r app\build\outputs\apk\debug\app-debug.apk` |
| **Launch** | `adb shell am start -n com.example.spectrumcontrol/.MainActivity` |
| **Logs** | `adb logcat \| findstr "spectrumcontrol"` |
| **Uninstall** | `adb uninstall com.example.spectrumcontrol` |

---

**Total Time:** 10-15 minutes
**Status:** Ready to Deploy ✅
**Target:** V4-C Analyzer at 192.168.27.236
