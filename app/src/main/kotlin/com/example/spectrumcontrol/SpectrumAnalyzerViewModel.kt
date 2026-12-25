package com.example.spectrumcontrol

import androidx.compose.runtime.mutableStateOf
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.launch
import android.util.Log

data class MeasurementResult(
    val frequency: Double = 0.0,
    val span: Double = 0.0,
    val referenceLevel: Double = 0.0,
    val traceData: FloatArray = FloatArray(0),
    val minPower: Float = 0f,
    val maxPower: Float = 0f,
    val timestamp: Long = System.currentTimeMillis()
)

class SpectrumAnalyzerViewModel : ViewModel() {
    private val scpiClient = SCPIClient()
    
    // UI State
    val ipAddress = mutableStateOf("192.168.1.100")
    val port = mutableStateOf("5025")
    val isConnected = mutableStateOf(false)
    val statusMessage = mutableStateOf("Disconnected")
    
    val centerFrequency = mutableStateOf("100")  // MHz
    val frequencySpan = mutableStateOf("20")     // MHz
    val referenceLevel = mutableStateOf("-50")   // dBm
    
    val lastMeasurement = mutableStateOf<MeasurementResult?>(null)
    val isLoading = mutableStateOf(false)
    
    companion object {
        private const val TAG = "SpectrumAnalyzerVM"
    }
    
    fun connect() {
        viewModelScope.launch {
            isLoading.value = true
            statusMessage.value = "Connecting..."
            
            val result = scpiClient.connect(
                host = ipAddress.value,
                port = port.value.toIntOrNull() ?: 5025
            )
            
            result.onSuccess {
                isConnected.value = true
                statusMessage.value = "✓ Connected"
                Log.d(TAG, "Connected successfully")
            }.onFailure { error ->
                isConnected.value = false
                statusMessage.value = "✗ Connection failed: ${error.message}"
                Log.e(TAG, "Connection failed", error)
            }
            
            isLoading.value = false
        }
    }
    
    fun disconnect() {
        viewModelScope.launch {
            scpiClient.disconnect()
            isConnected.value = false
            statusMessage.value = "Disconnected"
            Log.d(TAG, "Disconnected")
        }
    }
    
    fun setFrequency() {
        if (!isConnected.value) {
            statusMessage.value = "✗ Not connected"
            return
        }
        
        viewModelScope.launch {
            isLoading.value = true
            val freqMHz = centerFrequency.value.toDoubleOrNull() ?: return@launch
            val freqHz = freqMHz * 1e6
            
            val result = scpiClient.setFrequency(freqHz)
            
            result.onSuccess {
                statusMessage.value = "Frequency set to ${centerFrequency.value} MHz"
                Log.d(TAG, "Frequency set: $freqHz Hz")
            }.onFailure { error ->
                statusMessage.value = "✗ Failed to set frequency: ${error.message}"
                Log.e(TAG, "Set frequency failed", error)
            }
            
            isLoading.value = false
        }
    }
    
    fun setSpan() {
        if (!isConnected.value) {
            statusMessage.value = "✗ Not connected"
            return
        }
        
        viewModelScope.launch {
            isLoading.value = true
            val spanMHz = frequencySpan.value.toDoubleOrNull() ?: return@launch
            val spanHz = spanMHz * 1e6
            
            val result = scpiClient.setSpan(spanHz)
            
            result.onSuccess {
                statusMessage.value = "Span set to ${frequencySpan.value} MHz"
                Log.d(TAG, "Span set: $spanHz Hz")
            }.onFailure { error ->
                statusMessage.value = "✗ Failed to set span: ${error.message}"
                Log.e(TAG, "Set span failed", error)
            }
            
            isLoading.value = false
        }
    }
    
    fun setReferenceLevel() {
        if (!isConnected.value) {
            statusMessage.value = "✗ Not connected"
            return
        }
        
        viewModelScope.launch {
            isLoading.value = true
            val refLevel = referenceLevel.value.toDoubleOrNull() ?: return@launch
            
            val result = scpiClient.setReferenceLevel(refLevel)
            
            result.onSuccess {
                statusMessage.value = "Reference level set to ${referenceLevel.value} dBm"
                Log.d(TAG, "Reference level set: $refLevel dBm")
            }.onFailure { error ->
                statusMessage.value = "✗ Failed to set reference level: ${error.message}"
                Log.e(TAG, "Set reference level failed", error)
            }
            
            isLoading.value = false
        }
    }
    
    fun measure() {
        if (!isConnected.value) {
            statusMessage.value = "✗ Not connected"
            return
        }
        
        viewModelScope.launch {
            isLoading.value = true
            statusMessage.value = "Measuring..."
            
            val result = scpiClient.getTraceData()
            
            result.onSuccess { traceData ->
                // Calculate statistics
                val minPower = if (traceData.isNotEmpty()) traceData.minOrNull() ?: 0f else 0f
                val maxPower = if (traceData.isNotEmpty()) traceData.maxOrNull() ?: 0f else 0f
                
                // Create measurement result
                lastMeasurement.value = MeasurementResult(
                    frequency = centerFrequency.value.toDoubleOrNull() ?: 0.0,
                    span = frequencySpan.value.toDoubleOrNull() ?: 0.0,
                    referenceLevel = referenceLevel.value.toDoubleOrNull() ?: 0.0,
                    traceData = traceData,
                    minPower = minPower,
                    maxPower = maxPower,
                    timestamp = System.currentTimeMillis()
                )
                
                statusMessage.value = "Measurement complete (${traceData.size} points) - Min: ${"%.1f".format(minPower)} dBm, Max: ${"%.1f".format(maxPower)} dBm"
                Log.d(TAG, "Measurement complete: ${traceData.size} points, min=$minPower, max=$maxPower")
            }.onFailure { error ->
                statusMessage.value = "✗ Measurement failed: ${error.message}"
                Log.e(TAG, "Measurement failed", error)
            }
            
            isLoading.value = false
        }
    }

    // Query/Read functions
    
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

    fun readSpan() {
        if (!isConnected.value) {
            statusMessage.value = "✗ Not connected"
            return
        }
        
        viewModelScope.launch {
            isLoading.value = true
            val result = scpiClient.getSpan()
            
            result.onSuccess { span ->
                frequencySpan.value = "%.2f".format(span)
                statusMessage.value = "Current span: ${"%.2f".format(span)} MHz"
                Log.d(TAG, "Read span: $span MHz")
            }.onFailure { error ->
                statusMessage.value = "✗ Failed to read span: ${error.message}"
                Log.e(TAG, "Read span failed", error)
            }
            
            isLoading.value = false
        }
    }

    fun readReferenceLevel() {
        if (!isConnected.value) {
            statusMessage.value = "✗ Not connected"
            return
        }
        
        viewModelScope.launch {
            isLoading.value = true
            val result = scpiClient.getReferenceLevel()
            
            result.onSuccess { level ->
                referenceLevel.value = "%.1f".format(level)
                statusMessage.value = "Current reference level: ${"%.1f".format(level)} dBm"
                Log.d(TAG, "Read reference level: $level dBm")
            }.onFailure { error ->
                statusMessage.value = "✗ Failed to read reference level: ${error.message}"
                Log.e(TAG, "Read reference level failed", error)
            }
            
            isLoading.value = false
        }
    }

    fun readAttenuator() {
        if (!isConnected.value) {
            statusMessage.value = "✗ Not connected"
            return
        }
        
        viewModelScope.launch {
            isLoading.value = true
            val result = scpiClient.getAttenuator()
            
            result.onSuccess { att ->
                statusMessage.value = "Current attenuator: ${"%.1f".format(att)} dB"
                Log.d(TAG, "Read attenuator: $att dB")
            }.onFailure { error ->
                statusMessage.value = "✗ Failed to read attenuator: ${error.message}"
                Log.e(TAG, "Read attenuator failed", error)
            }
            
            isLoading.value = false
        }
    }

    fun readDeviceInfo() {
        if (!isConnected.value) {
            statusMessage.value = "✗ Not connected"
            return
        }
        
        viewModelScope.launch {
            isLoading.value = true
            val result = scpiClient.getDeviceInfo()
            
            result.onSuccess { info ->
                statusMessage.value = "Device: ${info.trim()}"
                Log.d(TAG, "Device info: $info")
            }.onFailure { error ->
                statusMessage.value = "✗ Failed to read device info: ${error.message}"
                Log.e(TAG, "Read device info failed", error)
            }
            
            isLoading.value = false
        }
    }

    fun readAllSettings() {
        if (!isConnected.value) {
            statusMessage.value = "✗ Not connected"
            return
        }
        
        viewModelScope.launch {
            isLoading.value = true
            statusMessage.value = "Reading all settings..."
            
            try {
                // Read all values
                val freq = scpiClient.getFrequency().getOrThrow()
                val span = scpiClient.getSpan().getOrThrow()
                val refLevel = scpiClient.getReferenceLevel().getOrThrow()
                val att = scpiClient.getAttenuator().getOrThrow()
                val info = scpiClient.getDeviceInfo().getOrThrow()
                
                // Update UI
                centerFrequency.value = "%.2f".format(freq)
                frequencySpan.value = "%.2f".format(span)
                referenceLevel.value = "%.1f".format(refLevel)
                
                statusMessage.value = "Settings: Freq=${"%.2f".format(freq)} MHz, Span=${"%.2f".format(span)} MHz, RefLvl=${"%.1f".format(refLevel)} dBm, Att=${"%.1f".format(att)} dB"
                
                Log.d(TAG, "All settings read successfully")
            } catch (e: Exception) {
                statusMessage.value = "✗ Failed to read settings: ${e.message}"
                Log.e(TAG, "Read all settings failed", e)
            }
            
            isLoading.value = false
        }
    }
    
    override fun onCleared() {
        super.onCleared()
        viewModelScope.launch {
            disconnect()
        }
    }
}
