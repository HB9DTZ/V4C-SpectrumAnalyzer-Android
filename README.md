# V4-C Spectrum Analyzer Control App

A simple Android application to control the Aaronia V4-C Spectrum Analyzer remotely using SCPI (Standard Commands for Programmable Instruments) protocol.

## 🎉 Key Discovery & Enhancement

**The V4-C Spectrum Analyzer runs Android 8.1.0 (API 27)!**

This is a full Android device, so our control app can run **directly on the analyzer itself**. See [ANALYZER_ANDROID_INFO.md](ANALYZER_ANDROID_INFO.md) for details.

## 🚀 Two Deployment Options

### Option 1: Deploy on Analyzer (Recommended) ⭐
Run the app directly on the V4-C analyzer hardware:
- **Advantages:** Native performance, no external device needed, integrated UI
- **Quick Start:** See [QUICK_DEPLOY.md](QUICK_DEPLOY.md) (5-10 minutes)
- **Full Guide:** See [ANALYZER_DEPLOYMENT.md](ANALYZER_DEPLOYMENT.md)

### Option 2: Run on Separate Device
Control analyzer remotely from phone/tablet:
- **Advantages:** Separate control interface, flexible deployment
- **Testing:** Use network connection to 192.168.27.236:5025
- **Guide:** See [HARDWARE_TESTING.md](HARDWARE_TESTING.md)

## Overview

This app provides a minimal, easy-to-use interface to:
- **Connect** to V4-C analyzer via WiFi/Ethernet (192.168.27.236:5025)
- **Set Frequency** (center frequency and span)
- **Configure Amplitude** (reference level)
- **Trigger Measurements** and retrieve spectrum trace data
- **Display** measurement results

## Project Structure

```
SpectrumAnalyzerControl/
├── app/
│   ├── src/
│   │   ├── main/
│   │   │   ├── kotlin/com/example/spectrumcontrol/
│   │   │   │   ├── MainActivity.kt         # Main UI (Jetpack Compose)
│   │   │   │   ├── SCPIClient.kt          # SCPI protocol handler
│   │   │   │   └── SpectrumAnalyzerViewModel.kt  # State management
│   │   │   ├── res/
│   │   │   │   ├── values/
│   │   │   │   │   ├── strings.xml
│   │   │   │   │   └── themes.xml
│   │   │   │   └── layout/
│   │   │   └── AndroidManifest.xml
│   │   └── test/
│   └── build.gradle.kts
├── build.gradle.kts
├── settings.gradle.kts
├── README.md
├── QUICK_DEPLOY.md                 # ⭐ NEW: 5-min analyzer deployment
├── ANALYZER_DEPLOYMENT.md          # ⭐ NEW: Full deployment guide
├── ANALYZER_ANDROID_INFO.md        # Android 8.1.0 discovery details
└── [other documentation files]
```

## Technology Stack

- **Language:** Kotlin
- **UI Framework:** Jetpack Compose (Material Design 3)
- **Networking:** Java Sockets for TCP/IP
- **Build System:** Gradle with Kotlin DSL
- **Target:** Android 7.0+ (API 24+)  ✅ **Compatible with Analyzer's Android 8.1.0**
- **Compile:** Android 14 (API 34)

## Key Features

### 1. SCPI Protocol Implementation (`SCPIClient.kt`)

Implements the SCPI command protocol for V4-C communication:

```kotlin
// Connect to analyzer at 192.168.27.236:5025
client.connect()

// Set frequency (100 MHz center, 20 MHz span)
client.setFrequency(100e6)  // Hz
client.setSpan(20e6)        // Hz

// Set amplitude
client.setReferenceLevel(-50.0)  // dBm

// Get measurements
val traceData = client.getTraceData()  // FloatArray of spectrum values

// Disconnect
client.disconnect()
```

### 2. Main UI Activity (`MainActivity.kt`)

Modern Material Design 3 interface using Jetpack Compose with:
- **Connection Panel:** IP address, port, Connect/Disconnect button
- **Frequency Settings:** Center frequency and span controls
- **Amplitude Settings:** Reference level adjustment
- **Measurement Controls:** Trigger measurements and view results
- **Status Display:** Real-time connection and operation status

### 3. State Management (`SpectrumAnalyzerViewModel.kt`)

Handles all business logic and state using Kotlin coroutines:
- Connection lifecycle
- Command execution
- Trace data management
- Error handling

## SCPI Command Reference

### Connection
- **Host:** Analyzer IP address (default: 192.168.1.100)
- **Port:** 5025 (standard SCPI port)
- **Protocol:** TCP/IP with text commands
- **Line Terminator:** CR+LF (0x0d 0x0a)

### Core Commands

**Frequency Control:**
```
FREQ:CENT <freq>      - Set center frequency (Hz, kHz, MHz, GHz)
FREQ:CENT?            - Read center frequency
FREQ:SPAN <freq>      - Set frequency span
FREQ:SPAN?            - Read span
FREQ:START <freq>     - Set start frequency
FREQ:STOP <freq>      - Set stop frequency
```

**Amplitude Control:**
```
DISP:WIND:TRAC:Y:RLEV <ampl>  - Set reference level (dBm, dBuV, etc.)
DISP:WIND:TRAC:Y:RLEV?        - Read reference level
POW:ATT <dB>          - Set attenuator (dB)
POW:GAIN 0|1|2        - Set amplifier (0=Low, 1=Mid, 2=High)
```

**Measurement:**
```
TRACE?                - Get spectrum trace (501 float points)
INIT:CONT ON|OFF      - Continuous or single sweep
CONFIGURE:SANALYZER   - Set to Spectrum Analysis mode
```

## Building and Running

### Prerequisites
- Android Studio 2023.1+
- Kotlin 1.9+
- Android SDK 34
- Gradle 8.0+

### Build Steps

1. **Clone/Setup Project**
   ```bash
   cd C:\Data BAKOM\Android Projects\SpectrumAnalyzerControl
   ```

2. **Build APK**
   ```bash
   ./gradlew assembleRelease
   ```

3. **Install on Device/Emulator**
   ```bash
   ./gradlew installDebug
   ```

4. **Run in Android Studio**
   - Open in Android Studio
   - Select device/emulator
   - Click "Run" (Shift+F10)

## Usage

### Basic Workflow

1. **Launch App**
   - App opens with connection settings
   - Default IP: 192.168.1.100, Port: 5025

2. **Connect to Analyzer**
   - Ensure analyzer is on and connected to network
   - Enter analyzer IP address (if different)
   - Click "Connect"
   - Status should show "✓ Connected"

3. **Configure Measurement**
   - Set Center Frequency (MHz)
   - Set Span (MHz)
   - Set Reference Level (dBm)
   - Click appropriate "Set" buttons

4. **Trigger Measurement**
   - Click "Measure"
   - App retrieves 501-point spectrum trace
   - Min/Max values displayed

5. **Repeat or Adjust**
   - Change frequency/span as needed
   - Click "Measure" again
   - Trace data updates in real-time

### Example Scenarios

**UHF Band Scan (400-500 MHz):**
```
Center Frequency: 450 MHz
Span: 100 MHz
Reference Level: -60 dBm
```

**WiFi Channel Analysis (2.4 GHz):**
```
Center Frequency: 2437 MHz
Span: 40 MHz
Reference Level: -50 dBm
```

**Cellular Band (900 MHz):**
```
Center Frequency: 900 MHz
Span: 50 MHz
Reference Level: -55 dBm
```

## Architecture Notes

### Threading Model
- UI operations run on Main thread (Compose)
- Network operations run on IO thread (Coroutines)
- State updates marshaled back to Main thread

### Error Handling
- All SCPI operations return `Result<T>` for safe error propagation
- Connection errors handled gracefully
- Timeout: 5 seconds per command

### Data Format
- Commands: Text (ASCII)
- Trace data: Binary float array (big-endian)
- Automatic parsing of responses

## Extending the App

### Add More SCPI Commands

Add to `SCPIClient.kt`:
```kotlin
suspend fun setDetectionMode(mode: String): Result<String> {
    return sendCommand("DETECT:FUNC $mode")  // POSITIVE|NEGATIVE|SAMPLE
}

suspend fun getChanelPower(): Result<Double> {
    val response = sendCommand("FETCH:CHPOWER?").getOrThrow()
    return Result.success(response.toDouble())
}
```

### Add Graphing

Replace trace display with MPAndroidChart:
```kotlin
// In build.gradle.kts
implementation("com.github.PhilJay:MPAndroidChart:v3.1.0")

// Create LineChart composable with trace data
// Plot X-axis: Frequency, Y-axis: Power (dBm)
```

### Add Real-time Monitoring

Implement continuous sweep:
```kotlin
viewModelScope.launch {
    scpiClient.setContinuousSweep(true)
    while (isMonitoring) {
        val trace = scpiClient.getTraceData()
        updateGraph(trace)
        delay(100)  // 10 Hz update rate
    }
}
```

## Troubleshooting

### "Connection failed"
- Verify analyzer IP address
- Ensure analyzer is powered on
- Check network connectivity: `ping <analyzer-ip>`
- Verify port 5025 is open: `telnet <analyzer-ip> 5025`

### "No response from device"
- Check if SCPI interface is enabled on analyzer
- Verify network is properly configured
- Try setting a longer timeout in SCPIClient

### "Invalid trace data"
- Ensure measurement is triggered before reading trace
- Try setting explicit sweep time
- Verify trace command returns expected binary format

### "Frequency not changing"
- Check if analyzer is in Spectrum Analysis mode
- Verify frequency is in valid range for analyzer
- Use FREQ:CENT? to confirm current frequency

## References

- **SCPI Standard:** IEEE Standard 488.2-1987
- **V4-C Manual:** See Desktop\V4C\Documentation\
- **V4-C SCPI Guide:** V4-C SCPI Programming Guide V1.0.doc

## License

This project is provided as-is for controlling Aaronia V4-C Spectrum Analyzer.

## Author

Created for reverse engineering and control application development.

---

**Last Updated:** 2026-12-25
**Status:** Initial Release - Basic Functionality Complete
**Next Phase:** Add graphing, logging, and advanced measurements
