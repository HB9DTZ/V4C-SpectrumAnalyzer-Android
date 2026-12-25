package com.example.spectrumcontrol

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            SpectrumAnalyzerControlApp()
        }
    }
}

@Composable
fun SpectrumAnalyzerControlApp() {
    val viewModel = remember { SpectrumAnalyzerViewModel() }
    
    MaterialTheme {
        Surface(
            modifier = Modifier.fillMaxSize(),
            color = MaterialTheme.colorScheme.background
        ) {
            SpectrumAnalyzerScreen(viewModel)
        }
    }
}

@Composable
fun SpectrumAnalyzerScreen(viewModel: SpectrumAnalyzerViewModel) {
    var ipAddress by remember { mutableStateOf("192.168.1.100") }
    var port by remember { mutableStateOf("5025") }
    var centerFreq by remember { mutableStateOf("100") }  // MHz
    var span by remember { mutableStateOf("20") }  // MHz
    var refLevel by remember { mutableStateOf("-50") }  // dBm
    
    val connectionStatus by viewModel.connectionStatus.collectAsState()
    val lastMessage by viewModel.lastMessage.collectAsState()
    val traceData by viewModel.traceData.collectAsState()

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        // Header
        Text(
            "V4-C Spectrum Analyzer Control",
            style = MaterialTheme.typography.headlineSmall,
            modifier = Modifier.align(Alignment.CenterHorizontally)
        )

        // Connection Status
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .padding(vertical = 8.dp),
            colors = CardDefaults.cardColors(
                containerColor = if (connectionStatus) 
                    MaterialTheme.colorScheme.primaryContainer 
                else 
                    MaterialTheme.colorScheme.errorContainer
            )
        ) {
            Text(
                text = if (connectionStatus) "✓ Connected" else "✗ Disconnected",
                modifier = Modifier.padding(12.dp),
                style = MaterialTheme.typography.labelLarge
            )
        }

        // Connection Settings
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .padding(vertical = 4.dp)
        ) {
            Column(
                modifier = Modifier.padding(12.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Text("Connection Settings", style = MaterialTheme.typography.labelLarge)
                
                OutlinedTextField(
                    value = ipAddress,
                    onValueChange = { ipAddress = it },
                    label = { Text("IP Address") },
                    modifier = Modifier.fillMaxWidth(),
                    enabled = !connectionStatus,
                    singleLine = true
                )

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    OutlinedTextField(
                        value = port,
                        onValueChange = { port = it },
                        label = { Text("Port") },
                        modifier = Modifier.weight(1f),
                        enabled = !connectionStatus,
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        singleLine = true
                    )

                    Button(
                        onClick = {
                            if (connectionStatus) {
                                viewModel.disconnect()
                            } else {
                                viewModel.connect(ipAddress, port.toIntOrNull() ?: 5025)
                            }
                        },
                        modifier = Modifier
                            .height(56.dp)
                            .align(Alignment.CenterVertically)
                    ) {
                        Text(if (connectionStatus) "Disconnect" else "Connect")
                    }
                }
            }
        }

        // Frequency Controls
        if (connectionStatus) {
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 4.dp)
            ) {
                Column(
                    modifier = Modifier.padding(12.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Text("Frequency Settings", style = MaterialTheme.typography.labelLarge)
                    
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        OutlinedTextField(
                            value = centerFreq,
                            onValueChange = { centerFreq = it },
                            label = { Text("Center (MHz)") },
                            modifier = Modifier.weight(1f),
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                            singleLine = true
                        )

                        OutlinedTextField(
                            value = span,
                            onValueChange = { span = it },
                            label = { Text("Span (MHz)") },
                            modifier = Modifier.weight(1f),
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                            singleLine = true
                        )
                    }

                    Button(
                        onClick = {
                            val freq = centerFreq.toDoubleOrNull() ?: return@Button
                            val spanVal = span.toDoubleOrNull() ?: return@Button
                            viewModel.setFrequency(freq * 1e6)
                            viewModel.setSpan(spanVal * 1e6)
                        },
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Text("Set Frequency")
                    }
                }
            }

            // Amplitude Controls
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 4.dp)
            ) {
                Column(
                    modifier = Modifier.padding(12.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Text("Amplitude Settings", style = MaterialTheme.typography.labelLarge)
                    
                    OutlinedTextField(
                        value = refLevel,
                        onValueChange = { refLevel = it },
                        label = { Text("Reference Level (dBm)") },
                        modifier = Modifier.fillMaxWidth(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        singleLine = true
                    )

                    Button(
                        onClick = {
                            val level = refLevel.toDoubleOrNull() ?: return@Button
                            viewModel.setReferenceLevel(level)
                        },
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Text("Set Reference Level")
                    }
                }
            }

            // Measurement Controls
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 4.dp)
            ) {
                Column(
                    modifier = Modifier.padding(12.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Button(
                        onClick = { viewModel.getTraceData() },
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Text("Measure")
                    }

                    // Display trace info if available
                    if (traceData.isNotEmpty()) {
                        Text(
                            "Trace data: ${traceData.size} points",
                            style = MaterialTheme.typography.labelSmall
                        )
                        Text(
                            "Min: ${traceData.minOrNull()?.toInt() ?: "N/A"} dBm, " +
                            "Max: ${traceData.maxOrNull()?.toInt() ?: "N/A"} dBm",
                            style = MaterialTheme.typography.labelSmall
                        )
                    }
                }
            }
        }

        // Status Message
        if (lastMessage.isNotEmpty()) {
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 4.dp),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant
                )
            ) {
                Text(
                    text = lastMessage,
                    modifier = Modifier.padding(12.dp),
                    style = MaterialTheme.typography.labelSmall
                )
            }
        }

        Spacer(modifier = Modifier.weight(1f))
    }
}

class SpectrumAnalyzerViewModel : ViewModel() {
    private val scpiClient = SCPIClient("192.168.1.100")
    
    private val _connectionStatus = mutableStateOf(false)
    val connectionStatus: State<Boolean> = _connectionStatus

    private val _lastMessage = mutableStateOf("")
    val lastMessage: State<String> = _lastMessage

    private val _traceData = mutableStateOf(FloatArray(0))
    val traceData: State<FloatArray> = _traceData

    fun connect(host: String, port: Int) {
        viewModelScope.launch {
            val result = scpiClient.connect()
            _connectionStatus.value = result.isSuccess
            _lastMessage.value = result.getOrElse { it.message ?: "Connection failed" }
        }
    }

    fun disconnect() {
        viewModelScope.launch {
            scpiClient.disconnect()
            _connectionStatus.value = false
            _lastMessage.value = "Disconnected"
        }
    }

    fun setFrequency(freqHz: Double) {
        viewModelScope.launch {
            val result = scpiClient.setFrequency(freqHz)
            _lastMessage.value = result.getOrElse { it.message ?: "Failed to set frequency" }
        }
    }

    fun setSpan(spanHz: Double) {
        viewModelScope.launch {
            val result = scpiClient.setSpan(spanHz)
            _lastMessage.value = result.getOrElse { it.message ?: "Failed to set span" }
        }
    }

    fun setReferenceLevel(dBm: Double) {
        viewModelScope.launch {
            val result = scpiClient.setReferenceLevel(dBm)
            _lastMessage.value = result.getOrElse { it.message ?: "Failed to set reference level" }
        }
    }

    fun getTraceData() {
        viewModelScope.launch {
            val result = scpiClient.getTraceData()
            if (result.isSuccess) {
                _traceData.value = result.getOrThrow()
                _lastMessage.value = "Got ${_traceData.value.size} trace points"
            } else {
                _lastMessage.value = result.exceptionOrNull()?.message ?: "Failed to get trace"
            }
        }
    }
}
