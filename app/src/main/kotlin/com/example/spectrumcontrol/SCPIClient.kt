package com.example.spectrumcontrol

import java.io.BufferedReader
import java.io.BufferedWriter
import java.io.InputStreamReader
import java.io.OutputStreamWriter
import java.net.Socket
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * SCPI Protocol handler for communicating with V4-C Spectrum Analyzer
 * 
 * Uses TCP/IP socket connection with SCPI command protocol
 * Commands end with CR+LF (0x0d 0x0a)
 */
class SCPIClient(val host: String, val port: Int = 5025) {
    
    private var socket: Socket? = null
    private var reader: BufferedReader? = null
    private var writer: BufferedWriter? = null
    private val commandTimeout = 5000L  // 5 second timeout

    /**
     * Connect to spectrum analyzer
     */
    suspend fun connect(): Result<String> = withContext(Dispatchers.IO) {
        try {
            socket = Socket(host, port).apply {
                soTimeout = commandTimeout.toInt()
            }
            reader = BufferedReader(InputStreamReader(socket!!.inputStream))
            writer = BufferedWriter(OutputStreamWriter(socket!!.outputStream))
            Result.success("Connected to $host:$port")
        } catch (e: Exception) {
            socket = null
            Result.failure(e)
        }
    }

    /**
     * Disconnect from spectrum analyzer
     */
    suspend fun disconnect() = withContext(Dispatchers.IO) {
        try {
            writer?.close()
            reader?.close()
            socket?.close()
        } catch (e: Exception) {
            // Ignore errors during disconnect
        }
        socket = null
    }

    /**
     * Send SCPI command and receive response
     */
    suspend fun sendCommand(command: String): Result<String> = withContext(Dispatchers.IO) {
        try {
            if (socket == null || !socket!!.isConnected) {
                return@withContext Result.failure(Exception("Not connected"))
            }

            // Send command with CR+LF terminator
            writer?.write("$command\r\n")
            writer?.flush()

            // If command has '?', it's a query - read response
            if (command.contains("?")) {
                val response = reader?.readLine() ?: ""
                Result.success(response)
            } else {
                Result.success("OK")
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * Set frequency: center frequency in Hz
     * Example: setFrequency(100e6) sets 100 MHz
     */
    suspend fun setFrequency(frequencyHz: Double): Result<String> {
        val freqMHz = frequencyHz / 1e6
        return sendCommand("FREQ:CENT $freqMHz MHz")
    }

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

    /**
     * Set frequency span (bandwidth) in Hz
     * Example: setSpan(20e6) sets 20 MHz span
     */
    suspend fun setSpan(spanHz: Double): Result<String> {
        val spanMHz = spanHz / 1e6
        return sendCommand("FREQ:SPAN $spanMHz MHz")
    }

    /**
     * Get current span
     */
    suspend fun getSpan(): Result<Double> {
        return try {
            val response = sendCommand("FREQ:SPAN?").getOrThrow()
            val span = response.trim().toDoubleOrNull()
                ?: throw Exception("Invalid span response: $response")
            Result.success(span)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * Set reference level (amplitude) in dBm
     */
    suspend fun setReferenceLevel(dBm: Double): Result<String> {
        return sendCommand("DISP:WIND:TRAC:Y:RLEV $dBm")
    }

    /**
     * Get reference level
     */
    suspend fun getReferenceLevel(): Result<Double> {
        return try {
            val response = sendCommand("DISP:WIND:TRAC:Y:RLEV?").getOrThrow()
            val level = response.trim().toDoubleOrNull()
                ?: throw Exception("Invalid reference level response: $response")
            Result.success(level)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * Set attenuator value in dB
     */
    suspend fun setAttenuator(dB: Double): Result<String> {
        return sendCommand("POW:ATT $dB")
    }

    /**
     * Set amplifier gain: 0=Low, 1=Medium, 2=High
     */
    suspend fun setGain(level: Int): Result<String> {
        if (level !in 0..2) {
            return Result.failure(Exception("Invalid gain level: $level (must be 0, 1, or 2)"))
        }
        return sendCommand("POW:GAIN $level")
    }

    /**
     * Set continuous sweep mode (true) or single sweep (false)
     */
    suspend fun setContinuousSweep(continuous: Boolean): Result<String> {
        val value = if (continuous) "ON" else "OFF"
        return sendCommand("INIT:CONT $value")
    }

    /**
     * Get spectrum trace data
     * Returns array of float values (typically 501 points)
     */
    suspend fun getTraceData(): Result<FloatArray> = withContext(Dispatchers.IO) {
        try {
            if (socket == null || !socket!!.isConnected) {
                return@withContext Result.failure(Exception("Not connected"))
            }

            // Send trace query command
            writer?.write("TRACE?\r\n")
            writer?.flush()

            // Read binary data format
            // Format: #42004[2004 bytes of float data]
            val headerLine = reader?.readLine() ?: return@withContext Result.failure(Exception("No response"))
            
            if (headerLine.startsWith("#")) {
                // Parse binary header
                val lengthStr = headerLine.substring(2)
                val dataLength = lengthStr.toIntOrNull()
                    ?: return@withContext Result.failure(Exception("Invalid trace data format"))

                // Read binary float data (4 bytes per float)
                val floatCount = dataLength / 4
                val floatArray = FloatArray(floatCount)

                val bytes = ByteArray(dataLength)
                var totalRead = 0
                while (totalRead < dataLength) {
                    val read = socket!!.inputStream.read(bytes, totalRead, dataLength - totalRead)
                    if (read == -1) break
                    totalRead += read
                }

                // Convert bytes to floats (big-endian)
                for (i in floatArray.indices) {
                    val offset = i * 4
                    val bits = ((bytes[offset].toInt() and 0xFF) shl 24) or
                               ((bytes[offset + 1].toInt() and 0xFF) shl 16) or
                               ((bytes[offset + 2].toInt() and 0xFF) shl 8) or
                               (bytes[offset + 3].toInt() and 0xFF)
                    floatArray[i] = Float.fromBits(bits)
                }

                Result.success(floatArray)
            } else {
                // Try parsing as simple float array
                val values = headerLine.split(" ").mapNotNull { it.toFloatOrNull() }
                Result.success(values.toFloatArray())
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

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

    /**
     * Get device identification information
     */
    suspend fun getDeviceInfo(): Result<String> {
        return sendCommand("*IDN?")
    }

    /**
     * Get detector type
     */
    suspend fun getDetector(): Result<String> {
        return sendCommand("DET?")
    }

    /**
     * Get resolution bandwidth (RBW) in Hz
     */
    suspend fun getResolutionBandwidth(): Result<Double> {
        return try {
            val response = sendCommand("SENS:BAND:RES?").getOrThrow()
            val rbw = response.trim().toDoubleOrNull()
                ?: throw Exception("Invalid RBW response: $response")
            Result.success(rbw)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * Get video bandwidth (VBW) in Hz
     */
    suspend fun getVideoBandwidth(): Result<Double> {
        return try {
            val response = sendCommand("SENS:BAND:VID?").getOrThrow()
            val vbw = response.trim().toDoubleOrNull()
                ?: throw Exception("Invalid VBW response: $response")
            Result.success(vbw)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * Get operation status
     */
    suspend fun getOperationStatus(): Result<String> {
        return sendCommand("STAT:OPER?")
    }

    /**
     * Enter spectrum analysis mode
     */
    suspend fun setSpectrumAnalysisMode(): Result<String> {
        return sendCommand("CONFIGURE:SANALYZER")
    }

    /**
     * Check if connected
     */
    fun isConnected(): Boolean = socket?.isConnected == true

    /**
     * Get current connection status
     */
    suspend fun getStatus(): Result<String> {
        return sendCommand("*IDN?")  // Standard SCPI query for instrument ID
    }
}
