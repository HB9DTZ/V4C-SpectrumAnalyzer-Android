#!/usr/bin/env python3
"""
Test simple SCPI commands one at a time
"""

import socket
import time
import struct

def test_command(sock, cmd, is_binary=False):
    """Send command and read response"""
    
    print(f"\nCommand: {cmd}")
    print("-" * 60)
    
    # Send command
    sock.sendall(f"{cmd}\r\n".encode('utf-8'))
    
    # Wait a bit
    time.sleep(0.3)
    
    if is_binary:
        # Read binary data
        data = b''
        try:
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                data += chunk
        except socket.timeout:
            pass
        
        print(f"Received {len(data)} bytes")
        print(f"First 100 bytes (hex): {data[:100].hex()}")
        print(f"First 100 bytes (repr): {repr(data[:100])}")
        
        # Try to parse as big-endian floats
        if len(data) >= 4:
            try:
                float_val = struct.unpack('>f', data[:4])[0]
                print(f"First value as float: {float_val}")
            except:
                pass
        
        return data
    else:
        # Read text response
        response = b''
        try:
            while True:
                char = sock.recv(1)
                if not char or char == b'\n':
                    break
                if char != b'\r':
                    response += char
        except socket.timeout:
            pass
        
        print(f"Response (bytes): {response}")
        print(f"Response (text): {response.decode('utf-8', errors='ignore')}")
        
        return response

def main():
    host = '192.168.27.236'
    port = 5025
    
    print("SCPI Command Test")
    print("="*60)
    
    # Connect
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2.0)
    
    try:
        sock.connect((host, port))
        print(f"[OK] Connected to {host}:{port}")
        
        # Test simple commands
        test_command(sock, "*IDN?")
        test_command(sock, "FREQ:CENT?")
        test_command(sock, "FREQ:SPAN?")
        test_command(sock, "DISP:WIND:TRAC:Y:RLEV?")
        test_command(sock, "TRACE?", is_binary=True)
        
    except Exception as e:
        print(f"[ERROR] {e}")
    
    finally:
        sock.close()
        print("\n[OK] Connection closed")

if __name__ == '__main__':
    main()
