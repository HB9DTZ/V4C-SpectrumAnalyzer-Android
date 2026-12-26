#!/usr/bin/env python3
"""
Debug SCPI protocol responses
"""

import socket
import time

def debug_scpi_connection():
    """Connect and debug SCPI responses"""
    
    host = '192.168.27.236'
    port = 5025
    
    print("SCPI Protocol Debug")
    print("="*60)
    
    # Connect
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5.0)
    
    try:
        sock.connect((host, port))
        print(f"[OK] Connected to {host}:{port}")
        print()
        
        # Test 1: Identity query
        print("Test 1: *IDN? (Identity)")
        print("-" * 60)
        sock.sendall(b"*IDN?\r\n")
        time.sleep(0.1)
        
        response = b''
        while True:
            try:
                chunk = sock.recv(1)
                if not chunk or chunk == b'\n':
                    break
                response += chunk
            except socket.timeout:
                break
        
        print(f"Raw bytes: {response}")
        print(f"Decoded: {response.decode('utf-8', errors='ignore')}")
        print()
        
        # Test 2: Frequency query
        print("Test 2: FREQ:CENT? (Center Frequency)")
        print("-" * 60)
        sock.sendall(b"FREQ:CENT?\r\n")
        time.sleep(0.1)
        
        response = b''
        while True:
            try:
                chunk = sock.recv(1)
                if not chunk or chunk == b'\n':
                    break
                response += chunk
            except socket.timeout:
                break
        
        print(f"Raw bytes: {response}")
        print(f"Decoded: {response.decode('utf-8', errors='ignore')}")
        print()
        
        # Test 3: Span query
        print("Test 3: FREQ:SPAN? (Frequency Span)")
        print("-" * 60)
        sock.sendall(b"FREQ:SPAN?\r\n")
        time.sleep(0.1)
        
        response = b''
        while True:
            try:
                chunk = sock.recv(1)
                if not chunk or chunk == b'\n':
                    break
                response += chunk
            except socket.timeout:
                break
        
        print(f"Raw bytes: {response}")
        print(f"Decoded: {response.decode('utf-8', errors='ignore')}")
        print()
        
        # Test 4: Reference level query
        print("Test 4: DISP:WIND:TRAC:Y:RLEV? (Reference Level)")
        print("-" * 60)
        sock.sendall(b"DISP:WIND:TRAC:Y:RLEV?\r\n")
        time.sleep(0.1)
        
        response = b''
        while True:
            try:
                chunk = sock.recv(1)
                if not chunk or chunk == b'\n':
                    break
                response += chunk
            except socket.timeout:
                break
        
        print(f"Raw bytes: {response}")
        print(f"Decoded: {response.decode('utf-8', errors='ignore')}")
        print()
        
        # Test 5: Get trace (first few bytes)
        print("Test 5: TRACE? (Spectrum Trace - first 20 bytes)")
        print("-" * 60)
        sock.sendall(b"TRACE?\r\n")
        time.sleep(0.2)
        
        response = b''
        for i in range(100):  # Read up to 100 bytes to see the format
            try:
                chunk = sock.recv(1)
                if not chunk:
                    break
                response += chunk
            except socket.timeout:
                break
        
        print(f"Raw bytes (hex): {response.hex()}")
        print(f"Raw bytes (repr): {repr(response)}")
        print(f"First 20 chars decoded: {response[:20].decode('utf-8', errors='ignore')}")
        print()
        
        # Analyze the trace response
        if len(response) > 10:
            print("Analysis:")
            if response[0:1] == b'#':
                print("  - Starts with '#' (binary data format)")
                num_digits = int(chr(response[1]))
                print(f"  - Number of length digits: {num_digits}")
                length_str = response[2:2+num_digits].decode('utf-8', errors='ignore')
                print(f"  - Length string: {length_str}")
                try:
                    data_length = int(length_str)
                    print(f"  - Expected data length: {data_length} bytes")
                except:
                    pass
            else:
                print(f"  - Starts with: {chr(response[0])}")
        
    except Exception as e:
        print(f"[ERROR] {e}")
    
    finally:
        sock.close()
        print()
        print("[OK] Connection closed")

if __name__ == '__main__':
    debug_scpi_connection()
