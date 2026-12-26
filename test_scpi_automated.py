#!/usr/bin/env python3
"""
Test script for V4C SCPI client
Automatically runs diagnostics and reads traces
"""

import sys
sys.path.insert(0, '.')

from v4c_scpi_client import SCPIClient
import time


def test_scpi_client():
    """Run automated SCPI tests"""
    print("="*70)
    print("V4C SCPI CLIENT - AUTOMATED TEST")
    print("="*70)
    print()
    
    client = SCPIClient()
    
    # Test 1: Connection
    print("[TEST 1] Connecting to analyzer...")
    if client.connect():
        print("  [OK] Connection successful")
    else:
        print("  [FAIL] Connection failed - stopping tests")
        return
    print()
    
    # Test 2: Device identity
    print("[TEST 2] Reading device identity...")
    try:
        idn = client.get_identity()
        print(f"  [OK] Device: {idn}")
    except Exception as e:
        print(f"  [FAIL] Failed: {e}")
    print()
    
    # Test 3: Frequency settings
    print("[TEST 3] Reading frequency settings...")
    try:
        freq = client.get_frequency()
        span = client.get_span()
        print(f"  [OK] Center Frequency: {freq:.2f} MHz")
        print(f"  [OK] Span: {span:.2f} MHz")
    except Exception as e:
        print(f"  [FAIL] Failed: {e}")
    print()
    
    # Test 4: Amplitude settings
    print("[TEST 4] Reading amplitude settings...")
    try:
        ref = client.get_ref_level()
        att = client.get_attenuator()
        print(f"  [OK] Reference Level: {ref:.1f} dBm")
        print(f"  [OK] Attenuator: {att:.1f} dB")
    except Exception as e:
        print(f"  [FAIL] Failed: {e}")
    print()
    
    # Test 5: Sensor settings
    print("[TEST 5] Reading sensor settings...")
    try:
        rbw = client.get_resolution_bandwidth()
        vbw = client.get_video_bandwidth()
        det = client.get_detector()
        print(f"  [OK] Resolution Bandwidth: {rbw/1e3:.1f} kHz")
        print(f"  [OK] Video Bandwidth: {vbw/1e3:.1f} kHz")
        print(f"  [OK] Detector: {det}")
    except Exception as e:
        print(f"  [FAIL] Failed: {e}")
    print()
    
    # Test 6: Single trace read
    print("[TEST 6] Reading single trace...")
    try:
        trace = client.read_trace()
        print(f"  [OK] Trace read successfully")
        print(f"    - Points: {len(trace)}")
        print(f"    - Min: {min(trace):.2f} dBm")
        print(f"    - Max: {max(trace):.2f} dBm")
        print(f"    - Mean: {sum(trace)/len(trace):.2f} dBm")
    except Exception as e:
        print(f"  [FAIL] Failed: {e}")
    print()
    
    # Test 7: Multiple trace reads
    print("[TEST 7] Reading 5 traces...")
    try:
        traces = []
        for i in range(5):
            trace = client.read_trace()
            traces.append(trace)
            peak = max(trace)
            avg = sum(trace) / len(trace)
            print(f"  [{i+1}] Peak: {peak:.1f} dBm, Avg: {avg:.1f} dBm")
            if i < 4:
                time.sleep(0.3)
        
        print(f"  [OK] All 5 traces read successfully")
    except Exception as e:
        print(f"  [FAIL] Failed: {e}")
    print()
    
    # Test 8: Save trace to file
    print("[TEST 8] Saving trace to file...")
    try:
        trace = client.read_trace()
        with open('test_trace.txt', 'w') as f:
            f.write("Index,Amplitude(dBm)\n")
            for i, amplitude in enumerate(trace):
                f.write(f"{i},{amplitude:.6f}\n")
        print(f"  [OK] Trace saved to test_trace.txt")
    except Exception as e:
        print(f"  [FAIL] Failed: {e}")
    print()
    
    # Cleanup
    print("[CLEANUP] Disconnecting...")
    client.disconnect()
    print("  [OK] Disconnected")
    print()
    
    print("="*70)
    print("TEST COMPLETE")
    print("="*70)


if __name__ == '__main__':
    test_scpi_client()
