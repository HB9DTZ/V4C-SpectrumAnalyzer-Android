#!/usr/bin/env python3
"""
V4-C SCPI - Continuous Trace Reader with Live Display
Reads traces continuously and displays real-time statistics
"""

import socket
import struct
import time
import numpy as np
from collections import deque


def read_trace():
    """Read one TRACE from analyzer"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect(("192.168.27.236", 5025))
        
        sock.sendall(b"TRACE?\r\n")
        time.sleep(0.2)
        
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
        
        header_pos = all_data.find(b'#4')
        if header_pos < 0:
            return None
        
        binary_start = header_pos + 6
        binary_data = all_data[binary_start : binary_start + 2004]
        
        if len(binary_data) < 2004:
            return None
        
        amplitudes = struct.unpack('<501f', binary_data)
        return np.array(amplitudes)
        
    except Exception as e:
        print(f"  Error: {e}")
        return None


def display_live(trace, read_num, peak_history, avg_history):
    """Display trace statistics"""
    if trace is None:
        print("  [ERROR] Failed to read trace")
        return
    
    peak = np.max(trace)
    minimum = np.min(trace)
    average = np.mean(trace)
    peak_idx = np.argmax(trace)
    
    peak_history.append(peak)
    avg_history.append(average)
    
    # Clear screen and display
    print(f"\n{'='*70}")
    print(f"READ #{read_num:3d} | Time: {time.strftime('%H:%M:%S')}")
    print(f"{'='*70}")
    
    print(f"Peak Amplitude:    {peak:8.2f} dBm (at point {peak_idx:3d})")
    print(f"Minimum:           {minimum:8.2f} dBm")
    print(f"Average:           {average:8.2f} dBm")
    print(f"Range:             {peak - minimum:8.2f} dB")
    
    # Trend analysis
    if len(peak_history) > 1:
        peak_trend = peak_history[-1] - peak_history[-2]
        avg_trend = avg_history[-1] - avg_history[-2]
        trend_char_peak = "UP" if peak_trend > 0.1 else "DN" if peak_trend < -0.1 else "="
        trend_char_avg = "UP" if avg_trend > 0.1 else "DN" if avg_trend < -0.1 else "="
        print(f"Peak Trend:        {trend_char_peak} {peak_trend:+7.2f} dB")
        print(f"Avg Trend:         {trend_char_avg} {avg_trend:+7.2f} dB")
    
    # Statistics
    if len(peak_history) > 1:
        peak_max = max(peak_history)
        peak_min = min(peak_history)
        peak_avg = sum(peak_history) / len(peak_history)
        print(f"\nHistory ({len(peak_history)} reads):")
        print(f"  Peak Range:      {peak_max:.2f} to {peak_min:.2f} dBm")
        print(f"  Peak Average:    {peak_avg:.2f} dBm")
    
    # Mini histogram
    print(f"\nAmplitude Distribution:")
    bins = [-140, -130, -120, -110, -100]
    for i in range(len(bins)-1):
        count = sum(1 for v in trace if bins[i] <= v < bins[i+1])
        pct = (count / len(trace)) * 100
        bar = "#" * int(pct / 2)
        print(f"  {bins[i]:4d} to {bins[i+1]:3d} dBm: {bar:25s} {pct:5.1f}% ({count:3d})")
    
    # Last count in highest bin
    count = sum(1 for v in trace if v >= bins[-1])
    pct = (count / len(trace)) * 100
    bar = "#" * int(pct / 2)
    print(f"  {bins[-1]:4d}+ dBm:        {bar:25s} {pct:5.1f}% ({count:3d})")
    
    print(f"{'='*70}\n")


def main():
    """Main continuous reader"""
    print("\n" + "="*70)
    print("V4-C SPECTRUM ANALYZER - CONTINUOUS TRACE READER")
    print("="*70)
    print("Analyzer: 192.168.27.236:5025")
    print("Command: TRACE?")
    print("Format: 501 amplitude values (little-endian floats)")
    print()
    print("Press Ctrl+C to stop")
    print("="*70 + "\n")
    
    peak_history = deque(maxlen=100)
    avg_history = deque(maxlen=100)
    read_count = 0
    start_time = time.time()
    
    try:
        while True:
            read_count += 1
            print(f"Reading trace {read_count}...", end=" ", flush=True)
            start = time.time()
            
            trace = read_trace()
            elapsed = time.time() - start
            
            if trace is not None:
                print(f"OK ({elapsed:.2f}s)")
                display_live(trace, read_count, peak_history, avg_history)
            else:
                print("FAILED")
            
            # Wait before next read
            time.sleep(0.5)
    
    except KeyboardInterrupt:
        elapsed_total = time.time() - start_time
        print(f"\n\n{'='*70}")
        print("STOPPED BY USER")
        print(f"{'='*70}")
        print(f"Total reads:       {read_count}")
        print(f"Elapsed time:      {elapsed_total:.1f} seconds")
        print(f"Read rate:         {read_count/elapsed_total:.2f} reads/sec")
        
        if peak_history:
            print(f"\nOverall Statistics:")
            print(f"Peak range:        {max(peak_history):.2f} to {min(peak_history):.2f} dBm")
            print(f"Peak average:      {sum(peak_history)/len(peak_history):.2f} dBm")
            print(f"Avg range:         {max(avg_history):.2f} to {min(avg_history):.2f} dBm")
            print(f"Overall average:   {sum(avg_history)/len(avg_history):.2f} dBm")
        
        print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
