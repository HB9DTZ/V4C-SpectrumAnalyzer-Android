#!/usr/bin/env python3
"""
Debug SCPI protocol - understand command/response pipelining
"""

import socket
import time

def debug_scpi_connection():
    """Connect and debug SCPI responses"""
    
    host = '192.168.27.236'
    port = 5025
    
    print("SCPI Protocol Debug - Understanding Pipelining")
    print("="*60)
    
    # Connect
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5.0)
    
    try:
        sock.connect((host, port))
        print(f"[OK] Connected to {host}:{port}")
        print()
        
        # Send 3 commands without reading responses
        print("Sending 3 commands without reading responses:")
        print("-" * 60)
        
        print("1. Sending: FREQ:CENT?")
        sock.sendall(b"FREQ:CENT?\r\n")
        
        print("2. Sending: FREQ:SPAN?")
        sock.sendall(b"FREQ:SPAN?\r\n")
        
        print("3. Sending: TRACE?")
        sock.sendall(b"TRACE?\r\n")
        
        time.sleep(0.5)
        print()
        
        # Now read all responses
        print("Reading responses:")
        print("-" * 60)
        
        # Response 1
        print("\nResponse 1 (should be from FREQ:CENT?):")
        response1 = b''
        while True:
            char = sock.recv(1)
            if not char or char == b'\n':
                break
            if char != b'\r':
                response1 += char
        print(f"  Raw: {response1}")
        print(f"  Decoded: {response1.decode('utf-8', errors='ignore')}")
        
        # Response 2
        print("\nResponse 2 (should be from FREQ:SPAN?):")
        response2 = b''
        while True:
            char = sock.recv(1)
            if not char or char == b'\n':
                break
            if char != b'\r':
                response2 += char
        print(f"  Raw: {response2}")
        print(f"  Decoded: {response2.decode('utf-8', errors='ignore')}")
        
        # Response 3 (binary)
        print("\nResponse 3 (should be from TRACE? - binary):")
        # Read header
        header = sock.recv(2).decode('utf-8')
        print(f"  Header: {repr(header)}")
        
        if header[0] == '#':
            num_digits = int(header[1])
            length_str = sock.recv(num_digits).decode('utf-8')
            data_length = int(length_str)
            print(f"  Format: #{num_digits}{length_str}")
            print(f"  Data length: {data_length} bytes")
            
            # Read a few bytes of data
            data = sock.recv(100)
            print(f"  First 100 bytes: {repr(data)}")
        
    except Exception as e:
        print(f"[ERROR] {e}")
    
    finally:
        sock.close()
        print()
        print("[OK] Connection closed")

if __name__ == '__main__':
    debug_scpi_connection()
