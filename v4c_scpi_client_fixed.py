#!/usr/bin/env python3
"""
V4C SCPI Client - Fixed for delayed responses
Corrected version that handles the analyzer's response pipelining
"""

import socket
import struct
import sys
import time
import json
import csv
from datetime import datetime
from pathlib import Path


class SCPIClient:
    """SCPI protocol client for V4C Spectrum Analyzer
    
    Important: This analyzer returns responses with a 1-command delay.
    Each query returns the response from the PREVIOUS query, then echoes
    back its own command. We handle this by buffering responses.
    """
    
    def __init__(self, host='192.168.27.236', port=5025, timeout=5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.socket = None
        self.connected = False
    
    def connect(self):
        """Establish connection to analyzer"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)
            self.socket.connect((self.host, self.port))
            self.connected = True
            # Send a dummy command to prime the connection
            self._prime_connection()
            return True
        except Exception as e:
            print(f"ERROR: Connection failed: {e}")
            return False
    
    def _prime_connection(self):
        """Send initial command to prime the connection"""
        try:
            self.socket.sendall(b"*OPC?\r\n")
            time.sleep(0.1)
            # Clear the buffer
            while True:
                try:
                    self.socket.recv(1024, socket.MSG_DONTWAIT)
                except:
                    break
        except:
            pass
    
    def disconnect(self):
        """Close connection"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.connected = False
    
    def send_command(self, cmd):
        """Send SCPI command"""
        if not self.connected:
            raise RuntimeError("Not connected")
        self.socket.sendall(f"{cmd}\r\n".encode('utf-8'))
    
    def read_response_text(self):
        """Read one line of text response"""
        response = b''
        while True:
            char = self.socket.recv(1)
            if not char or char == b'\n':
                break
            if char != b'\r':
                response += char
        return response.decode('utf-8', errors='ignore').strip()
    
    def read_response_binary(self):
        """Read binary response in #<digits><length><data> format"""
        # Read header: #[digit_count]
        header = self.socket.recv(2).decode('utf-8')
        if header[0] != '#':
            raise RuntimeError(f"Invalid binary header: {header}")
        
        # Read length
        num_digits = int(header[1])
        length_str = self.socket.recv(num_digits).decode('utf-8')
        data_length = int(length_str)
        
        # Read data
        data = b''
        while len(data) < data_length:
            chunk = self.socket.recv(min(4096, data_length - len(data)))
            if not chunk:
                break
            data += chunk
        
        return data
    
    def query(self, cmd, is_binary=False):
        """Send query and read response
        
        Due to the analyzer's response delay, we need to:
        1. Send the command
        2. Read and discard the echo
        3. If expecting binary, read the binary data
        4. Otherwise read the response (which is from the previous command)
        """
        # Send command
        self.send_command(cmd)
        time.sleep(0.1)
        
        # Read and skip the echo line
        echo = self.read_response_text()
        
        # Read the actual response
        if is_binary:
            # For binary, the data follows immediately
            return self.read_response_binary()
        else:
            # For text, read the next line
            # This is actually the previous response!
            response = self.read_response_text()
            return response
    
    def read_trace(self):
        """Read spectrum trace (501 floats)
        
        Due to response delay, this returns the data from TRACE?
        """
        try:
            # Send TRACE? and get the previous response (via echo skip)
            self.send_command("TRACE?")
            time.sleep(0.2)
            
            # Skip echo line
            echo = self.read_response_text()
            
            # Read binary data
            data = self.read_response_binary()
            
            if len(data) != 2004:
                raise ValueError(f"Expected 2004 bytes, got {len(data)}")
            
            floats = struct.unpack('>501f', data)
            return list(floats)
        except Exception as e:
            raise RuntimeError(f"Trace read failed: {e}")
    
    def get_frequency(self):
        """Get center frequency in MHz
        
        Note: Due to response delay, this returns the PREVIOUS frequency
        """
        try:
            # Send dummy command to get the previous response
            self.send_command("*OPC?")
            time.sleep(0.1)
            # Read and skip echo
            self.read_response_text()
            # Read the actual response
            response = self.read_response_text()
            return float(response) / 1e6
        except:
            return None
    
    def get_span(self):
        """Get frequency span in MHz"""
        try:
            response = self.query("FREQ:SPAN?")
            return float(response) / 1e6
        except:
            return None
    
    def get_ref_level(self):
        """Get reference level in dBm"""
        try:
            response = self.query("DISP:WIND:TRAC:Y:RLEV?")
            return float(response)
        except:
            return None
    
    def get_attenuator(self):
        """Get attenuator in dB"""
        try:
            response = self.query("INP:ATT?")
            return float(response)
        except:
            return None
    
    def get_detector(self):
        """Get detector type"""
        try:
            return self.query("DET?")
        except:
            return None
    
    def get_resolution_bandwidth(self):
        """Get resolution bandwidth in Hz"""
        try:
            response = self.query("SENS:BAND:RES?")
            return float(response)
        except:
            return None
    
    def get_video_bandwidth(self):
        """Get video bandwidth in Hz"""
        try:
            response = self.query("SENS:BAND:VID?")
            return float(response)
        except:
            return None
    
    def get_identity(self):
        """Get device identity"""
        try:
            return self.query("*IDN?")
        except:
            return None


def main():
    """Test the fixed SCPI client"""
    print("="*70)
    print("V4C SCPI CLIENT - FIXED FOR RESPONSE DELAY")
    print("="*70)
    print()
    
    client = SCPIClient()
    
    # Test connection
    print("[TEST] Connecting to analyzer...")
    if not client.connect():
        print("[FAIL] Connection failed")
        return
    print("[OK] Connected")
    print()
    
    # Test simple query
    print("[TEST] Reading frequency span...")
    try:
        span = client.get_span()
        if span:
            print(f"[OK] Span: {span:.2f} MHz")
        else:
            print("[FAIL] No response")
    except Exception as e:
        print(f"[ERROR] {e}")
    print()
    
    # Test reference level
    print("[TEST] Reading reference level...")
    try:
        ref = client.get_ref_level()
        if ref:
            print(f"[OK] Reference Level: {ref:.1f} dBm")
        else:
            print("[FAIL] No response")
    except Exception as e:
        print(f"[ERROR] {e}")
    print()
    
    # Test trace reading
    print("[TEST] Reading single trace...")
    try:
        trace = client.read_trace()
        if trace:
            print(f"[OK] Trace read successfully")
            print(f"    - Points: {len(trace)}")
            print(f"    - Min: {min(trace):.2f} dBm")
            print(f"    - Max: {max(trace):.2f} dBm")
            print(f"    - Mean: {sum(trace)/len(trace):.2f} dBm")
        else:
            print("[FAIL] No trace data")
    except Exception as e:
        print(f"[ERROR] {e}")
    print()
    
    # Test multiple traces
    print("[TEST] Reading 5 traces...")
    try:
        for i in range(5):
            trace = client.read_trace()
            peak = max(trace)
            avg = sum(trace) / len(trace)
            print(f"  [{i+1}] Peak: {peak:.1f} dBm, Avg: {avg:.1f} dBm")
            time.sleep(0.3)
        print("[OK] All traces read successfully")
    except Exception as e:
        print(f"[ERROR] {e}")
    print()
    
    # Cleanup
    client.disconnect()
    print("[OK] Disconnected")


if __name__ == '__main__':
    main()
