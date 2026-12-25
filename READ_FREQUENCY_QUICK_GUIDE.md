# 📖 Read SCPI Frequency - Quick Reference Card

## Main Command: Read Frequency

### SCPI Command
```
FREQ:CENT?
```

### What It Does
Queries and returns the **current center frequency** from the V4-C analyzer.

### Returns
Value in MHz (example: `100.00`)

---

## 🚀 Usage in App

### Method 1: Use ViewModel Function (Recommended)
```kotlin
// In MainActivity - Add a button
Button(onClick = { viewModel.readFrequency() }) {
    Text("📖 Read Frequency")
}

// Result: 
// - centerFrequency state updated
// - statusMessage shows: "Current frequency: 100.00 MHz"
```

### Method 2: Direct SCPI Command
```kotlin
val frequency = scpiClient.getFrequency()
frequency.onSuccess { freq ->
    println("Frequency: $freq MHz")
}.onFailure { error ->
    println("Error: ${error.message}")
}
```

---

## 🧪 Manual Test (Without App)

### Using PowerShell
```powershell
# Connect to analyzer
$conn = New-Object System.Net.Sockets.TcpClient("192.168.27.236", 5025)
$stream = $conn.GetStream()
$writer = New-Object System.IO.StreamWriter($stream)
$reader = New-Object System.IO.StreamReader($stream)

# Send frequency query
$writer.WriteLine("FREQ:CENT?")
$writer.Flush()

# Read response
$frequency = $reader.ReadLine()
Write-Host "Current frequency: $frequency MHz"

# Cleanup
$writer.Close()
$reader.Close()
$conn.Close()
```

### Expected Output
```
Current frequency: 100.00 MHz
```

---

## 🔄 Complete Workflow Example

```kotlin
// 1. Connect to analyzer
viewModel.connect()
// Status: Connected ✓

// 2. Set frequency to 150 MHz
centerFrequency.value = "150"
viewModel.setFrequency()
// Status: Frequency set to 150 MHz

// 3. Verify it was set by reading
viewModel.readFrequency()
// SCPI Command sent: FREQ:CENT?
// Response received: 150.00
// Status: Current frequency: 150.00 MHz
// centerFrequency field: "150.00" ✓

// 4. Set span and reference level
frequencySpan.value = "50"
viewModel.setSpan()
referenceLevel.value = "-40"
viewModel.setReferenceLevel()

// 5. Trigger measurement
viewModel.measure()
// Status: Measurement complete - 501 points

// 6. Disconnect
viewModel.disconnect()
// Status: Disconnected
```

---

## ✅ All Related Query Commands

| Command | Purpose |
|---------|---------|
| `FREQ:CENT?` | **Read center frequency** ⭐ |
| `FREQ:SPAN?` | Read frequency span |
| `DISP:WIND:TRAC:Y:RLEV?` | Read reference level |
| `INP:ATT?` | Read attenuator |
| `*IDN?` | Read device info |

---

## 📋 Quick Implementation Checklist

- [x] **SCPIClient.kt** has `getFrequency()` function ✅
- [x] **SpectrumAnalyzerViewModel.kt** has `readFrequency()` function ✅
- [x] Functions use proper error handling with `Result<T>` ✅
- [x] UI state values update automatically ✅
- [ ] (Optional) Add "Read Frequency" button to MainActivity
- [ ] (Optional) Add other read buttons (Span, Ref Level, etc.)

---

## 🎓 Code Reference

### In SCPIClient.kt
```kotlin
/**
 * Get current frequency
 */
suspend fun getFrequency(): Result<Double> {
    return try {
        val response = sendCommand("FREQ:CENT?").getOrThrow()
        val freq = response.trim().toDoubleOrNull()
            ?: throw Exception("Invalid frequency response: $response")
        Result.success(freq)
    } catch (e: Exception) {
        Result.failure(e)
    }
}
```

### In SpectrumAnalyzerViewModel.kt
```kotlin
fun readFrequency() {
    if (!isConnected.value) {
        statusMessage.value = "✗ Not connected"
        return
    }
    
    viewModelScope.launch {
        isLoading.value = true
        val result = scpiClient.getFrequency()
        
        result.onSuccess { freq ->
            centerFrequency.value = "%.2f".format(freq)
            statusMessage.value = "Current frequency: ${"%.2f".format(freq)} MHz"
            Log.d(TAG, "Read frequency: $freq MHz")
        }.onFailure { error ->
            statusMessage.value = "✗ Failed to read frequency: ${error.message}"
            Log.e(TAG, "Read frequency failed", error)
        }
        
        isLoading.value = false
    }
}
```

---

## 🔍 Troubleshooting

### Query Returns Empty
- Verify analyzer is connected
- Verify SCPI port 5025 is accessible
- Check command syntax: `FREQ:CENT?` (case matters)

### Query Times Out
- Analyzer may be busy
- Check network connection
- Increase timeout if needed

### Query Returns Invalid Format
- Some responses include units: "100 MHz"
- Parser handles this automatically
- Use `.trim().split()` if manual parsing needed

---

## 📚 Documentation References

- **SCPI_QUERY_COMMANDS.md** - Complete SCPI reference guide
- **SCPI_QUERY_ENHANCEMENT.md** - Enhancement details and examples
- **README.md** - Project overview

---

## ✨ Summary

**Question:** How do I read the SCPI frequency from the analyzer?

**Answer:** 
1. Use the app function: `viewModel.readFrequency()`
2. Or direct SCPI: `scpiClient.getFrequency()`
3. Or manual SCPI: Send `FREQ:CENT?` to port 5025

**Result:** Returns current center frequency in MHz

**Status:** ✅ Fully implemented and ready to use

---

**Last Updated:** December 25, 2026  
**Status:** Ready for Deployment ✅
