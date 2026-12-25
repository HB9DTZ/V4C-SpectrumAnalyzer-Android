# 📡 V4-C SCPI Query Commands - Read Analyzer Settings

## Overview

The V4-C Spectrum Analyzer supports SCPI query commands (ending with `?`) to read the current settings and measurement data.

---

## 🔍 Frequency Commands

### Read Current Center Frequency

**SCPI Command:**
```
FREQ:CENT?
```

**What It Does:**
- Queries the current center frequency of the analyzer
- Returns the frequency value (typically in MHz)

**Example Response:**
```
100.00
```

**Usage in App:**
```kotlin
val frequency = scpiClient.getFrequency()  // Returns frequency in MHz
// or
val response = scpiClient.sendCommand("FREQ:CENT?")
```

---

## 📏 Span Commands

### Read Current Span

**SCPI Command:**
```
FREQ:SPAN?
```

**What It Does:**
- Queries the current frequency span (bandwidth)
- Returns the span value (typically in MHz)

**Example Response:**
```
20.00
```

**Usage in App:**
```kotlin
val span = scpiClient.getSpan()  // Returns span in MHz
// or
val response = scpiClient.sendCommand("FREQ:SPAN?")
```

---

## 📊 Amplitude Commands

### Read Current Reference Level

**SCPI Command:**
```
DISP:WIND:TRAC:Y:RLEV?
```

**What It Does:**
- Queries the current reference level (top of display)
- Returns the level value in dBm

**Example Response:**
```
-50.0
```

**Usage in App:**
```kotlin
val refLevel = scpiClient.getReferenceLevel()  // Returns in dBm
// or
val response = scpiClient.sendCommand("DISP:WIND:TRAC:Y:RLEV?")
```

---

## 🔊 Attenuator Commands

### Read Current Attenuator

**SCPI Command:**
```
INP:ATT?
```

**What It Does:**
- Queries the current attenuator value
- Returns the attenuation in dB

**Example Response:**
```
0
```

**Usage in App:**
```kotlin
val attenuation = scpiClient.sendCommand("INP:ATT?")
```

---

## 🎯 Measurement Commands

### Read Spectrum Trace

**SCPI Command:**
```
TRAC:DATA?
```

**What It Does:**
- Queries the current spectrum trace data
- Returns 501 measurement points as binary IEEE 32-bit floats (big-endian)
- Format: `#2501` followed by binary data

**Example Usage:**
```kotlin
val traceData = scpiClient.getTraceData()  // Returns FloatArray(501)
// or
val response = scpiClient.sendCommand("TRAC:DATA?")
```

---

## 🔎 Device Identification Commands

### Read Device Model & Information

**SCPI Command:**
```
*IDN?
```

**What It Does:**
- Queries device identification
- Returns manufacturer, model, serial, and firmware version

**Example Response:**
```
Aaronia,SPECTRAN V4,123456,1.0.0
```

**Usage:**
```kotlin
val info = scpiClient.sendCommand("*IDN?")
```

---

## ⚙️ Advanced Query Commands

### Read Measurement State

**SCPI Command:**
```
STAT:OPER?
```

**What It Does:**
- Queries operational status
- Returns status byte indicating if measurement is in progress

---

### Read Detector Type

**SCPI Command:**
```
DET?
```

**What It Does:**
- Queries the current detector mode
- Returns: SAMPLE, PEAK, AVERAGE, etc.

---

### Read Bandwidth (RBW)

**SCPI Command:**
```
SENS:BAND:RES?
```

**What It Does:**
- Queries the resolution bandwidth
- Returns bandwidth in Hz

---

### Read Video Bandwidth (VBW)

**SCPI Command:**
```
SENS:BAND:VID?
```

**What It Does:**
- Queries the video bandwidth
- Returns bandwidth in Hz

---

## 🎓 All Query Commands Cheat Sheet

| Command | Purpose | Returns |
|---------|---------|---------|
| `FREQ:CENT?` | Center frequency | MHz value |
| `FREQ:SPAN?` | Frequency span | MHz value |
| `DISP:WIND:TRAC:Y:RLEV?` | Reference level | dBm value |
| `INP:ATT?` | Attenuator value | dB value |
| `TRAC:DATA?` | Spectrum trace | 501 float points |
| `*IDN?` | Device ID | Manufacturer,Model,Serial,FW |
| `STAT:OPER?` | Operation status | Status byte |
| `DET?` | Detector type | SAMPLE, PEAK, AVERAGE |
| `SENS:BAND:RES?` | Resolution BW | Hz value |
| `SENS:BAND:VID?` | Video BW | Hz value |

---

## 🛠️ Implementation in SCPIClient.kt

Currently implemented query functions:

```kotlin
// Frequency queries
suspend fun getFrequency(): Result<Double>      // FREQ:CENT?
suspend fun getSpan(): Result<Double>           // FREQ:SPAN?
suspend fun getReferenceLevel(): Result<Double> // DISP:WIND:TRAC:Y:RLEV?
suspend fun getTraceData(): Result<FloatArray>  // TRAC:DATA?
```

---

## 📝 How to Add More Query Commands

### Example: Add Get Attenuator

```kotlin
/**
 * Get current attenuator value in dB
 */
suspend fun getAttenuator(): Result<Double> {
    return try {
        val response = sendCommand("INP:ATT?").getOrThrow()
        val attenuation = response.trim().toDoubleOrNull()
            ?: throw Exception("Invalid attenuator response: $response")
        Result.success(attenuation)
    } catch (e: Exception) {
        Result.failure(e)
    }
}
```

### Example: Add Get Device Info

```kotlin
/**
 * Get device identification information
 */
suspend fun getDeviceInfo(): Result<String> {
    return sendCommand("*IDN?")
}
```

---

## 🧪 Testing Query Commands

### Manual Test from Command Line

**Connect to analyzer via telnet/netcat:**
```powershell
# Using PowerShell
$conn = New-Object System.Net.Sockets.TcpClient("192.168.27.236", 5025)
$stream = $conn.GetStream()
$writer = New-Object System.IO.StreamWriter($stream)
$reader = New-Object System.IO.StreamReader($stream)

# Send query
$writer.WriteLine("FREQ:CENT?")
$writer.Flush()

# Read response
$response = $reader.ReadLine()
Write-Host "Response: $response"

$writer.Close()
$reader.Close()
$conn.Close()
```

### Test from App

Add buttons to MainActivity to query values:

```kotlin
// In MainActivity
Button(onClick = {
    scope.launch {
        try {
            val freq = viewModel.getFrequency()
            statusText.value = "Frequency: $freq MHz"
        } catch (e: Exception) {
            statusText.value = "Error: ${e.message}"
        }
    }
}) {
    Text("Read Frequency")
}
```

---

## ⚠️ Important Notes

### Response Format
- Simple values (frequency, span, etc.) come as text with optional units
- Example: `100.00` or `100 MHz` or `100.000000`
- **Parser strips whitespace and handles both formats**

### Trace Data Format
- Starts with `#2501` (binary header)
- Followed by 501 × 4 bytes = 2004 bytes of binary data
- IEEE 32-bit floats in big-endian byte order
- **SCPIClient automatically parses this into FloatArray(501)**

### Timing
- Queries typically return within 100-500 ms
- Trace data may take 1-2 seconds
- Timeout is set to 5 seconds per command

### Error Handling
- All query functions return `Result<T>` type
- Use `.getOrThrow()` or `.onSuccess()/.onFailure()` for handling
- Failed queries throw exceptions with descriptive messages

---

## 🔧 Troubleshooting Query Issues

### Query Returns Empty String
- Verify analyzer is connected
- Check SCPI port 5025 is accessible
- Confirm command is exactly correct (case-sensitive)
- Try `*IDN?` as a test (simplest query)

### Query Times Out
- Increase timeout value in SCPIClient
- Check analyzer isn't busy with measurement
- Verify network connection is stable

### Query Returns Invalid Format
- May need to parse response string
- Some commands return units (e.g., "100 MHz")
- Use `.trim().split()` to parse if needed

---

## ✅ Ready to Implement

You can immediately use any of these query commands in the app:

```kotlin
// In SpectrumAnalyzerViewModel
suspend fun readAllSettings() {
    val freq = scpiClient.getFrequency()
    val span = scpiClient.getSpan()
    val refLevel = scpiClient.getReferenceLevel()
    val info = scpiClient.sendCommand("*IDN?")
    
    // Update UI with values
}
```

---

## 📚 Reference

**SCPI Standard:** IEEE 488.2 / SCPI-1999  
**V4-C Analyzer:** Aaronia SPECTRAN V4-C  
**Default Port:** 5025 (standard SCPI)  
**Command Terminator:** CR+LF (0x0D 0x0A)  

---

**Last Updated:** December 25, 2026  
**Status:** Ready for Implementation ✅
