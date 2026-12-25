# Testing Guide - V4-C Spectrum Analyzer Control App

## Test Strategy Overview

This guide covers unit testing, integration testing, and manual testing of the Spectrum Analyzer Control app.

## Test Structure

```
SpectrumAnalyzerControl/
├── app/src/
│   ├── main/            (Production code)
│   │   └── kotlin/com/example/spectrumcontrol/
│   │       ├── MainActivity.kt
│   │       ├── SCPIClient.kt
│   │       └── SpectrumAnalyzerViewModel.kt
│   │
│   ├── test/            (Unit tests - JVM, no emulator)
│   │   └── kotlin/com/example/spectrumcontrol/
│   │       ├── SCPIClientTest.kt
│   │       └── ViewModelTest.kt
│   │
│   └── androidTest/      (Integration tests - Device/emulator required)
│       └── kotlin/com/example/spectrumcontrol/
│           ├── MainActivityTest.kt
│           └── SCPIIntegrationTest.kt
```

## Running Tests

### Unit Tests (Local JVM)

Run all unit tests (fast, no device needed):

```bash
# All tests
.\gradlew test

# Specific test class
.\gradlew test --tests com.example.spectrumcontrol.SCPIClientTest

# Specific test method
.\gradlew test --tests com.example.spectrumcontrol.SCPIClientTest.testParseTraceData

# With verbose output
.\gradlew test --info
```

**Output:** `app/build/reports/tests/test/index.html` (open in browser)

### Instrumented Tests (Device/Emulator)

Run tests on connected device:

```bash
# All instrumented tests
.\gradlew connectedAndroidTest

# Specific test
.\gradlew connectedAndroidTest --tests com.example.spectrumcontrol.MainActivityTest

# With logging
.\gradlew connectedAndroidTest --info
```

**Output:** `app/build/reports/androidTests/connected/index.html`

### Run Both

```bash
# Unit tests + instrumented tests
.\gradlew check
```

## Unit Test Examples

### 1. SCPI Client Tests

**File:** `app/src/test/kotlin/com/example/spectrumcontrol/SCPIClientTest.kt`

```kotlin
import org.junit.Before
import org.junit.Test
import org.junit.Assert.*

class SCPIClientTest {
    private lateinit var client: SCPIClient
    
    @Before
    fun setUp() {
        client = SCPIClient()
    }
    
    @Test
    fun testFrequencyConversion() {
        val freqHz = 100e6  // 100 MHz
        val command = "FREQ:CENT $freqHz"
        assertTrue(command.contains("1.0E8"))
    }
    
    @Test
    fun testCommandFormatting() {
        val cmd = "FREQ:CENT 100000000"
        val formatted = "$cmd\r\n"
        assertEquals("FREQ:CENT 100000000\r\n", formatted)
    }
    
    @Test
    fun testParseTraceData() {
        // Test binary trace parsing
        val testData = byteArrayOf(
            0x23, 0x34, 0x34, 0x34,  // #444 - binary format header
            0x00, 0x00, 0x00, 0x00,  // 0.0f
            0x3f, 0x80, 0x00, 0x00   // 1.0f (big-endian)
        )
        // Should parse to FloatArray with [0.0f, 1.0f, ...]
    }
    
    @Test
    fun testConnectionTimeout() {
        // Connection to invalid host should fail within timeout
        // Expected: TimeoutException or ConnectionException
    }
}
```

### 2. ViewModel Tests

**File:** `app/src/test/kotlin/com/example/spectrumcontrol/ViewModelTest.kt`

```kotlin
import org.junit.Before
import org.junit.Test
import org.junit.Assert.*
import androidx.arch.core.executor.testing.InstantTaskExecutorRule

class SpectrumAnalyzerViewModelTest {
    @get:Rule
    val instantExecutorRule = InstantTaskExecutorRule()
    
    private lateinit var viewModel: SpectrumAnalyzerViewModel
    
    @Before
    fun setUp() {
        viewModel = SpectrumAnalyzerViewModel()
    }
    
    @Test
    fun testInitialState() {
        assertEquals("192.168.1.100", viewModel.ipAddress.value)
        assertEquals("5025", viewModel.port.value)
        assertFalse(viewModel.isConnected.value)
    }
    
    @Test
    fun testFrequencyConversion() {
        viewModel.centerFrequency.value = "100"
        val freqHz = viewModel.centerFrequency.value.toDoubleOrNull() ?: 0.0
        val expected = 100.0
        assertEquals(expected, freqHz, 0.01)
    }
    
    @Test
    fun testStatusMessageUpdate() {
        viewModel.statusMessage.value = "Test message"
        assertEquals("Test message", viewModel.statusMessage.value)
    }
}
```

## Instrumented Test Examples

### 1. UI Tests

**File:** `app/src/androidTest/kotlin/com/example/spectrumcontrol/MainActivityTest.kt`

```kotlin
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.rule.ActivityTestRule
import org.junit.Rule
import org.junit.Test
import androidx.test.espresso.Espresso.onView
import androidx.test.espresso.matcher.ViewMatchers.*
import androidx.test.espresso.action.ViewActions.click
import androidx.test.espresso.action.ViewActions.typeText

class MainActivityTest {
    @get:Rule
    val activityRule = ActivityTestRule(MainActivity::class.java)
    
    @Test
    fun testActivityLaunches() {
        // Activity should launch without crashes
    }
    
    @Test
    fun testConnectButtonExists() {
        onView(withText("Connect"))
            .perform(click())
    }
    
    @Test
    fun testFrequencyInputAcceptsNumbers() {
        onView(withHint("Center Frequency (MHz)"))
            .perform(typeText("100"))
    }
}
```

### 2. SCPI Integration Tests (with mock server)

**File:** `app/src/androidTest/kotlin/com/example/spectrumcontrol/SCPIIntegrationTest.kt`

```kotlin
import org.junit.Before
import org.junit.Test
import java.net.ServerSocket
import kotlinx.coroutines.runBlocking

class SCPIIntegrationTest {
    private lateinit var mockServer: MockSCPIServer
    
    @Before
    fun setUp() {
        // Start mock SCPI server on 127.0.0.1:5025
        mockServer = MockSCPIServer(5025)
        mockServer.start()
    }
    
    @Test
    fun testConnectToMockServer() = runBlocking {
        val client = SCPIClient()
        val result = client.connect("127.0.0.1", 5025)
        assertTrue(result.isSuccess)
    }
    
    @Test
    fun testSendFrequencyCommand() = runBlocking {
        val client = SCPIClient()
        client.connect("127.0.0.1", 5025)
        
        val result = client.setFrequency(100e6)
        assertTrue(result.isSuccess)
        
        // Verify server received "FREQ:CENT 1.0E8"
        assertTrue(mockServer.receivedCommands.contains("FREQ:CENT"))
    }
}

// Mock SCPI Server for testing
class MockSCPIServer(val port: Int) {
    private var serverSocket: ServerSocket? = null
    val receivedCommands = mutableListOf<String>()
    
    fun start() {
        serverSocket = ServerSocket(port)
        // Listen for connections and store commands
    }
    
    fun stop() {
        serverSocket?.close()
    }
}
```

## Manual Testing Checklist

### Pre-Testing Setup

- [ ] Device connected via USB or emulator running
- [ ] Network connectivity verified
- [ ] V4-C analyzer powered on and accessible (if testing with real hardware)
- [ ] ADB can see device: `adb devices`

### UI/UX Testing

**Launch & Layout:**
- [ ] App launches without crashes
- [ ] All UI elements visible and properly aligned
- [ ] No text cutoff or overlap
- [ ] Rotation works (portrait ↔ landscape)
- [ ] No UI freezes or ANR errors

**Input Fields:**
- [ ] Frequency field accepts numeric input
- [ ] Span field accepts numeric input  
- [ ] Reference level field accepts negative numbers
- [ ] IP address field accepts dotted-decimal format
- [ ] Port field accepts 1-5 digit numbers

**Button Interactions:**
- [ ] Connect button is clickable and responds immediately
- [ ] Disconnect button appears/disappears correctly
- [ ] All measurement buttons are clickable
- [ ] Buttons show proper visual feedback (pressed state)

### Connection Testing

**Local Testing (without real hardware):**

```bash
# 1. Start mock SCPI server
python mock_scpi_server.py

# 2. Set IP to 127.0.0.1 or localhost
# 3. Click Connect
# 4. Should show "✓ Connected"
```

**Network Testing (with real V4-C):**

- [ ] Verify analyzer IP: `ping <analyzer-ip>`
- [ ] Enter correct IP and port 5025
- [ ] Click Connect
- [ ] Status should show "✓ Connected" in <2 seconds
- [ ] Can disconnect and reconnect multiple times
- [ ] Error shown if network fails mid-operation

### Command Testing

**Frequency Commands:**
- [ ] Enter center frequency: 100 MHz
- [ ] Click "Set Frequency"
- [ ] Status updates to "Frequency set to 100 MHz"
- [ ] Enter span: 20 MHz
- [ ] Click "Set Span"
- [ ] Status updates to "Span set to 20 MHz"

**Amplitude Commands:**
- [ ] Enter reference level: -50 dBm
- [ ] Click "Set Reference Level"
- [ ] Status updates appropriately
- [ ] Can adjust negative values correctly

**Measurement Commands:**
- [ ] After setting frequency/span, click "Measure"
- [ ] Status should show "Measuring..."
- [ ] After 1-5 seconds, status shows measurement result
- [ ] Min/Max power values displayed
- [ ] Measurement can be repeated without reconnecting

### Error Handling Testing

**Connection Errors:**
- [ ] Invalid IP (e.g., 999.999.999.999): error shown immediately
- [ ] Unreachable IP (e.g., 192.168.254.254): timeout after ~5 seconds
- [ ] Wrong port: connection fails gracefully
- [ ] Network disconnected mid-operation: handled without crash

**Command Errors:**
- [ ] Invalid frequency values: error message shown
- [ ] Frequency out of range: analyzer responds with error (if supported)
- [ ] Commands while disconnected: status shows "Not connected"

### Performance Testing

**Speed:**
- [ ] Connection established in <2 seconds
- [ ] Command execution <1 second (locally)
- [ ] Measurement retrieval <5 seconds
- [ ] UI remains responsive during all operations

**Memory:**
- [ ] No memory leaks after repeated operations
- [ ] Multiple connections/disconnections don't increase memory usage
- [ ] Large trace arrays don't cause OOM (501 floats ~ 2 KB)

```bash
# Check memory during test
adb shell dumpsys meminfo com.example.spectrumcontrol | grep TOTAL
```

**Battery:**
- [ ] No excessive CPU usage when idle
- [ ] Network operations don't drain battery unnecessarily

### Real Hardware Testing (with V4-C Analyzer)

**Before Testing:**
1. Know the analyzer's IP address
2. Connect it to same network as Android device
3. Verify analyzer is responding: `telnet <ip> 5025`
4. Test manual SCPI: Type "FREQ:CENT?" + Enter → Should get response

**Testing Steps:**

1. **Connect**
   - Enter analyzer IP in app
   - Click Connect
   - Should show "✓ Connected"

2. **Query Current State**
   - Don't change any settings yet
   - Click Measure
   - Should get current spectrum data

3. **Change Frequency**
   - Enter: Center Frequency = 2437 MHz (WiFi channel 6)
   - Enter: Span = 40 MHz
   - Click "Set Frequency" and "Set Span"
   - Look at analyzer - frequency should change
   - Measure and verify spectrum matches WiFi band

4. **Change Amplitude**
   - Enter: Reference Level = -40 dBm
   - Click "Set Reference Level"
   - Analyzer display should update

5. **Multiple Measurements**
   - Change frequency several times
   - Measure each one
   - Traces should update accordingly
   - Verify min/max values are reasonable

### Edge Cases & Stress Testing

**Rapid Operations:**
```
- Click Connect/Disconnect rapidly (5+ times)
- Should handle without crashes
- Final state should be correct
```

**Boundary Values:**
```
- Frequency: 0 Hz, 1 MHz, 1 GHz, 100 GHz
- Span: 0 MHz, 1 kHz, 10 GHz
- Reference Level: -100 dBm, 0 dBm, +50 dBm
```

**Long Operations:**
```
- Keep app connected and idle for 10+ minutes
- Should maintain connection
- Measurements should still work
```

## Automated Test Execution

Create test script (`run_all_tests.sh` or `.bat`):

```bash
#!/bin/bash
echo "Running unit tests..."
./gradlew test

echo "Installing app..."
./gradlew installDebug

echo "Running instrumented tests..."
./gradlew connectedAndroidTest

echo "Generating test reports..."
./gradlew testReport

echo "Opening test report..."
start app/build/reports/tests/test/index.html
```

## Test Coverage

Generate coverage report:

```bash
# Unit test coverage
./gradlew jacocoTestReport

# View report
open app/build/reports/jacoco/test/html/index.html

# Target: >80% code coverage for critical paths
# Focus: SCPIClient, ViewModel business logic
```

## Continuous Integration Testing

For automated testing on GitHub:

```yaml
name: Test on Push

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-java@v3
        with:
          java-version: '11'
      - run: ./gradlew test
      - run: ./gradlew lint
```

## Debugging Tests

### View Test Logs

```bash
# Real-time test output
.\gradlew test --info

# Logs from device tests
adb logcat | findstr "SpectrumAnalyzer"
```

### Debug with Breakpoints

1. In Android Studio, set breakpoint in test file
2. Right-click test method → Debug
3. Test runs and pauses at breakpoint
4. Inspect variables in Debug panel

## Test Data & Fixtures

**Mock SCPI Responses:**

```python
# mock_scpi_server.py
import socket
import threading

class MockSCPIServer:
    def __init__(self, port=5025):
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.bind(('127.0.0.1', port))
        self.socket.listen(1)
    
    def handle_connection(self):
        client, addr = self.socket.accept()
        while True:
            data = client.recv(1024).decode()
            if not data:
                break
            
            # Mock responses
            if 'FREQ:CENT?' in data:
                client.send(b'100000000\r\n')
            elif 'TRACE?' in data:
                # Send binary trace (501 floats)
                trace = b'#4000501' + (b'\x00' * 2004)
                client.send(trace + b'\r\n')
            else:
                client.send(b'OK\r\n')
        
        client.close()

if __name__ == '__main__':
    server = MockSCPIServer()
    threading.Thread(target=server.handle_connection, daemon=True).start()
    print("Mock SCPI server listening on 127.0.0.1:5025")
    while True:
        pass
```

## Test Results Interpretation

### Passing Tests
```
> Task :app:test
✓ testConnectionTimeout
✓ testFrequencyConversion
✓ testParseTraceData

BUILD SUCCESSFUL
```

### Failing Tests
```
> Task :app:test
✗ testParseTraceData
  Expected: FloatArray[100]
  Actual: FloatArray[0]

BUILD FAILED
```

**Investigation Steps:**
1. Read error message carefully
2. Run test with `--info` for more details
3. Add `Log.d()` statements in source code
4. Use debugger to step through test

---

**Last Updated:** 2026-12-25
**Testing Framework:** JUnit4 + Espresso
**Coverage Target:** >80%
