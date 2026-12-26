#!/usr/bin/env python3
"""
V4-C SCPI Test - Simple and Direct
Based on previous successful implementation
"""

import socket
import struct
import time


def read_trace_simple():
    """Read one TRACE from analyzer - simple direct method"""
    
    print("Connecting to analyzer...")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect(("192.168.27.236", 5025))
        print("  [OK] Connected")
        
        # Send TRACE? command
        print("Sending TRACE? command...")
        sock.sendall(b"TRACE?\r\n")
        
        # Receive all data
        time.sleep(0.3)
        all_data = b''
        while True:
            try:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                all_data += chunk
            except socket.timeout:
                break
        
        sock.close()
        
        print(f"  [OK] Received {len(all_data)} bytes")
        
        # Parse response
        # Format: [echo] CR LF #42004 [2004 bytes of data] CR LF
        
        # Find binary header
        header_pos = all_data.find(b'#4')
        if header_pos < 0:
            print("  [ERROR] Binary header not found")
            return None
        
        # Extract binary data (after #42004)
        binary_start = header_pos + 6  # Skip "#42004"
        binary_data = all_data[binary_start : binary_start + 2004]
        
        if len(binary_data) < 2004:
            print(f"  [ERROR] Insufficient binary data: {len(binary_data)} bytes (expected 2004)")
            return None
        
        print(f"  [OK] Binary data extracted: {len(binary_data)} bytes")
        
        # Parse as little-endian floats (501 points)
        amplitudes = []
        for i in range(501):
            offset = i * 4
            float_val = struct.unpack('<f', binary_data[offset:offset+4])[0]
            amplitudes.append(float_val)
        
        print(f"  [OK] Parsed {len(amplitudes)} amplitude values")
        
        # Statistics
        peak = max(amplitudes)
        minimum = min(amplitudes)
        average = sum(amplitudes) / len(amplitudes)
        
        print()
        print("AMPLITUDE STATISTICS:")
        print("=" * 50)
        print(f"Peak:      {peak:8.2f} dBm")
        print(f"Minimum:   {minimum:8.2f} dBm")
        print(f"Average:   {average:8.2f} dBm")
        print(f"Range:     {peak - minimum:8.2f} dB")
        print(f"Points:    {len(amplitudes):8d}")
        print()
        
        # First 10 values
        print("First 10 amplitude values:")
        for i in range(10):
            print(f"  Point {i:3d}: {amplitudes[i]:8.2f} dBm")
        
        return amplitudes
        
    except socket.timeout:
        print("  [ERROR] Connection timeout")
        return None
    except ConnectionRefusedError:
        print("  [ERROR] Connection refused")
        return None
    except Exception as e:
        print(f"  [ERROR] {e}")
        return None


if __name__ == "__main__":
    print("V4-C SCPI Test - Simple Direct Method")
    print("=" * 50)
    print()
    
    trace = read_trace_simple()
    
    if trace:
        print()
        print("[OK] SUCCESS - Trace read successfully!")
    else:
        print()
        print("[ERROR] FAILED - Could not read trace")
