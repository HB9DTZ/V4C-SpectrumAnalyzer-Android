#!/usr/bin/env python3
"""
V4C SCPI Client - Command-line tool for testing SCPI commands
Provides direct access to analyzer settings and trace data.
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
    """SCPI protocol client for V4C Spectrum Analyzer"""
    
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
            return True
        except Exception as e:
            print(f"ERROR: Connection failed: {e}")
            return False
    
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
    
    def read_response(self, binary=False, raw=False):
        """Read response from analyzer
        
        Note: For TRACE? queries, we need to read all data at once because
        the response includes both the echo and binary data in the same stream.
        """
        if not self.connected:
            raise RuntimeError("Not connected")
        
        if raw:
            # For TRACE? - read all data at once
            import time
            time.sleep(0.1)
            all_data = b''
            while True:
                try:
                    chunk = self.socket.recv(4096)
                    if not chunk:
                        break
                    all_data += chunk
                except socket.timeout:
                    break
            return all_data
        
        if binary:
            # Binary format: #[digits][length][data]
            header = self.socket.recv(2).decode('utf-8')
            if header[0] != '#':
                raise RuntimeError(f"Invalid binary header: {header}")
            
            num_digits = int(header[1])
            length_str = self.socket.recv(num_digits).decode('utf-8')
            data_length = int(length_str)
            
            # Read the actual data
            data = b''
            while len(data) < data_length:
                chunk = self.socket.recv(min(4096, data_length - len(data)))
                if not chunk:
                    break
                data += chunk
            
            return data
        else:
            # Text response
            response = b''
            while True:
                char = self.socket.recv(1)
                if not char or char == b'\n':
                    break
                if char != b'\r':
                    response += char
            return response.decode('utf-8', errors='ignore').strip()
    
    def query(self, cmd):
        """Send query and read response"""
        self.send_command(cmd)
        return self.read_response()
    
    def read_trace(self):
        """Read spectrum trace (501 floats)
        
        Returns list of 501 amplitude values in dBm (little-endian floats)
        """
        try:
            # Send TRACE? command
            self.send_command("TRACE?")
            
            # Read complete response (echo + binary data)
            all_data = self.read_response(raw=True)
            
            # Find binary header (#42004)
            header_pos = all_data.find(b'#4')
            if header_pos < 0:
                raise ValueError("Binary header not found in response")
            
            # Extract binary data (after #42004)
            binary_start = header_pos + 6  # Skip "#42004"
            binary_data = all_data[binary_start : binary_start + 2004]
            
            if len(binary_data) < 2004:
                raise ValueError(f"Insufficient binary data: {len(binary_data)} bytes (expected 2004)")
            
            # Parse as little-endian floats (501 points)
            floats = struct.unpack('<501f', binary_data)
            return list(floats)
        except Exception as e:
            raise RuntimeError(f"Trace read failed: {e}")
    
    def get_frequency(self):
        """Get center frequency in MHz"""
        try:
            response = self.query("FREQ:CENT?")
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


def print_menu():
    """Print command menu"""
    print("\n" + "="*60)
    print("V4C SCPI Client - Menu")
    print("="*60)
    print("DEVICE INFO:")
    print("  1  - Get device identity (*IDN?)")
    print("\nFREQUENCY SETTINGS:")
    print("  2  - Get center frequency (FREQ:CENT?)")
    print("  3  - Get span (FREQ:SPAN?)")
    print("\nAMPLITUDE SETTINGS:")
    print("  4  - Get reference level (DISP:WIND:TRAC:Y:RLEV?)")
    print("  5  - Get attenuator (INP:ATT?)")
    print("\nSENSOR SETTINGS:")
    print("  6  - Get resolution bandwidth (SENS:BAND:RES?)")
    print("  7  - Get video bandwidth (SENS:BAND:VID?)")
    print("  8  - Get detector type (DET?)")
    print("\nTRACE OPERATIONS:")
    print("  9  - Read single trace")
    print("  10 - Read multiple traces (10x)")
    print("  11 - Continuous monitoring (30 reads)")
    print("  12 - Export trace to file (trace.txt)")
    print("\nTESTING:")
    print("  13 - Run full analyzer diagnostics")
    print("  14 - Ping analyzer")
    print("\nCONNECTION:")
    print("  c  - Connect")
    print("  d  - Disconnect")
    print("  s  - Show status")
    print("  q  - Quit")
    print("="*60)


def run_diagnostics(client):
    """Run full analyzer diagnostics"""
    print("\n" + "="*60)
    print("ANALYZER DIAGNOSTICS")
    print("="*60)
    
    tests = [
        ("Device Identity", lambda: client.get_identity()),
        ("Center Frequency", lambda: f"{client.get_frequency():.2f} MHz" if client.get_frequency() else None),
        ("Frequency Span", lambda: f"{client.get_span():.2f} MHz" if client.get_span() else None),
        ("Reference Level", lambda: f"{client.get_ref_level():.1f} dBm" if client.get_ref_level() else None),
        ("Attenuator", lambda: f"{client.get_attenuator():.1f} dB" if client.get_attenuator() else None),
        ("Detector Type", lambda: client.get_detector()),
        ("Resolution Bandwidth", lambda: f"{client.get_resolution_bandwidth()/1e3:.1f} kHz" if client.get_resolution_bandwidth() else None),
        ("Video Bandwidth", lambda: f"{client.get_video_bandwidth()/1e3:.1f} kHz" if client.get_video_bandwidth() else None),
    ]
    
    for name, func in tests:
        try:
            result = func()
            status = "✓ OK" if result else "✗ FAIL"
            print(f"{status:8} {name:30} {result if result else '(no response)'}")
        except Exception as e:
            print(f"✗ ERROR {name:30} {str(e)[:40]}")
    
    print("="*60)


def read_trace_data(client, count=1, filename=None):
    """Read and optionally save trace data"""
    print(f"\nReading {count} trace(s)...")
    
    traces = []
    timestamps = []
    
    try:
        for i in range(count):
            print(f"  [{i+1}/{count}] Reading trace...", end='', flush=True)
            trace = client.read_trace()
            timestamps.append(datetime.now())
            traces.append(trace)
            print(f" OK ({len(trace)} points, peak={max(trace):.1f} dBm)")
            
            if i < count - 1:
                time.sleep(0.5)
        
        # Save to file if requested
        if filename:
            print(f"\nSaving to {filename}...")
            with open(filename, 'w') as f:
                f.write("Index,Amplitude(dBm)\n")
                for i, amplitude in enumerate(trace):
                    f.write(f"{i},{amplitude:.6f}\n")
            print(f"✓ Saved {len(trace)} points")
        
        # Print statistics
        print(f"\nTrace Statistics (last read):")
        print(f"  Count:  {len(trace)} points")
        print(f"  Min:    {min(trace):.2f} dBm")
        print(f"  Max:    {max(trace):.2f} dBm")
        print(f"  Mean:   {sum(trace)/len(trace):.2f} dBm")
        
        return traces
        
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        return []


def main():
    """Main function"""
    client = SCPIClient()
    
    print("\n" + "="*60)
    print("V4C Spectrum Analyzer - SCPI Test Client")
    print("="*60)
    print(f"Target: {client.host}:{client.port} (timeout: {client.timeout}s)")
    print("Type 'h' or '?' for help")
    
    while True:
        try:
            # Show connection status
            status = "CONNECTED" if client.connected else "DISCONNECTED"
            print(f"\n[{status}] >> ", end='', flush=True)
            cmd = input().strip().lower()
            
            if not cmd or cmd in ['h', '?']:
                print_menu()
            
            elif cmd == 'c':
                if client.connect():
                    print("✓ Connected")
                    # Try to get identity
                    try:
                        idn = client.get_identity()
                        print(f"  Device: {idn}")
                    except:
                        pass
            
            elif cmd == 'd':
                client.disconnect()
                print("✓ Disconnected")
            
            elif cmd == 's':
                print(f"Status: {'Connected' if client.connected else 'Disconnected'}")
                if client.connected:
                    try:
                        freq = client.get_frequency()
                        span = client.get_span()
                        ref = client.get_ref_level()
                        print(f"  Freq:  {freq:.2f} MHz")
                        print(f"  Span:  {span:.2f} MHz")
                        print(f"  Ref:   {ref:.1f} dBm")
                    except Exception as e:
                        print(f"  Error reading settings: {e}")
            
            elif cmd == '1':
                if client.connected:
                    idn = client.get_identity()
                    print(f"Device: {idn}")
            
            elif cmd == '2':
                if client.connected:
                    freq = client.get_frequency()
                    print(f"Center Frequency: {freq:.2f} MHz")
            
            elif cmd == '3':
                if client.connected:
                    span = client.get_span()
                    print(f"Span: {span:.2f} MHz")
            
            elif cmd == '4':
                if client.connected:
                    ref = client.get_ref_level()
                    print(f"Reference Level: {ref:.1f} dBm")
            
            elif cmd == '5':
                if client.connected:
                    att = client.get_attenuator()
                    print(f"Attenuator: {att:.1f} dB")
            
            elif cmd == '6':
                if client.connected:
                    rbw = client.get_resolution_bandwidth()
                    print(f"Resolution Bandwidth: {rbw/1e3:.1f} kHz")
            
            elif cmd == '7':
                if client.connected:
                    vbw = client.get_video_bandwidth()
                    print(f"Video Bandwidth: {vbw/1e3:.1f} kHz")
            
            elif cmd == '8':
                if client.connected:
                    det = client.get_detector()
                    print(f"Detector: {det}")
            
            elif cmd == '9':
                if client.connected:
                    read_trace_data(client, count=1)
            
            elif cmd == '10':
                if client.connected:
                    read_trace_data(client, count=10)
            
            elif cmd == '11':
                if client.connected:
                    read_trace_data(client, count=30)
            
            elif cmd == '12':
                if client.connected:
                    read_trace_data(client, count=1, filename='trace.txt')
            
            elif cmd == '13':
                if client.connected:
                    run_diagnostics(client)
            
            elif cmd == '14':
                print("Pinging analyzer...")
                import subprocess
                result = subprocess.run(['ping', '-n', '1', client.host], 
                                      capture_output=True, timeout=5)
                if result.returncode == 0:
                    print("✓ Ping successful")
                else:
                    print("✗ Ping failed")
            
            elif cmd == 'q':
                print("Exiting...")
                client.disconnect()
                break
            
            else:
                print(f"Unknown command: {cmd}")
        
        except KeyboardInterrupt:
            print("\n\nInterrupted")
            client.disconnect()
            break
        except Exception as e:
            print(f"ERROR: {e}")


if __name__ == '__main__':
    main()
