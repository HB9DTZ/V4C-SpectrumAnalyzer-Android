#!/usr/bin/env python3
"""
V4-C Spectrum Analyzer - Trace Plotter
Real-time plotting of SCPI TRACE data
"""

import socket
import struct
import time
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque


class TraceReader:
    """Reads TRACE data from V4-C Analyzer"""
    
    def __init__(self, ip="192.168.27.236", port=5025, timeout=5):
        self.ip = ip
        self.port = port
        self.timeout = timeout
        self.last_error = None
        self.last_trace = None
        
    def read_trace(self):
        """Read one TRACE from analyzer"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            sock.connect((self.ip, self.port))
            
            # Send TRACE? command
            sock.sendall(b"TRACE?\r\n")
            
            # Receive all data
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
            
            # Parse response
            header_pos = all_data.find(b'#4')
            if header_pos < 0:
                self.last_error = "Binary header not found"
                return None
            
            # Extract binary data (after #42004)
            binary_start = header_pos + 6
            binary_data = all_data[binary_start : binary_start + 2004]
            
            if len(binary_data) < 2004:
                self.last_error = f"Insufficient data: {len(binary_data)} bytes"
                return None
            
            # Parse as little-endian floats
            amplitudes = struct.unpack('<501f', binary_data)
            self.last_trace = np.array(amplitudes)
            self.last_error = None
            return self.last_trace
            
        except socket.timeout:
            self.last_error = "Connection timeout"
            return None
        except ConnectionRefusedError:
            self.last_error = "Connection refused"
            return None
        except Exception as e:
            self.last_error = str(e)
            return None


def create_plotter():
    """Create real-time plotter"""
    
    reader = TraceReader()
    
    # Create figure
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle('V4-C Spectrum Analyzer - TRACE Data Plotter', fontsize=14, fontweight='bold')
    
    # Subplot 1: Current trace
    ax1.set_title('Current Spectrum Trace')
    ax1.set_xlabel('Frequency Point (0-500)')
    ax1.set_ylabel('Amplitude (dBm)')
    ax1.grid(True, alpha=0.3)
    line_current, = ax1.plot([], [], 'b-', linewidth=1.5, label='Current')
    ax1.legend()
    
    # Subplot 2: Trace history overlay
    ax2.set_title('Trace History (Last 10)')
    ax2.set_xlabel('Frequency Point')
    ax2.set_ylabel('Amplitude (dBm)')
    ax2.grid(True, alpha=0.3)
    
    # Subplot 3: Peak levels over time
    ax3.set_title('Peak Level Trend')
    ax3.set_xlabel('Reading Number')
    ax3.set_ylabel('Peak Amplitude (dBm)')
    ax3.grid(True, alpha=0.3)
    line_peak, = ax3.plot([], [], 'r-o', linewidth=2, markersize=6)
    
    # Subplot 4: Statistics
    ax4.axis('off')
    ax4.set_title('Statistics & Info')
    text_stats = ax4.text(0.1, 0.9, '', transform=ax4.transAxes, 
                         fontsize=11, verticalalignment='top', family='monospace',
                         bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # Data buffers
    trace_history = deque(maxlen=10)
    peak_history = deque(maxlen=100)
    reading_count = [0]  # Use list to allow modification in nested function
    
    def update(frame):
        """Update plot with new data"""
        trace = reader.read_trace()
        
        if trace is not None:
            reading_count[0] += 1
            trace_history.append(trace)
            peak_history.append(np.max(trace))
            
            # Update subplot 1: Current trace
            x_data = np.arange(len(trace))
            line_current.set_data(x_data, trace)
            ax1.set_xlim(0, 500)
            ax1.set_ylim(np.min(trace) - 5, np.max(trace) + 5)
            
            # Update subplot 2: History overlay
            ax2.clear()
            ax2.set_title('Trace History (Last 10)')
            ax2.set_xlabel('Frequency Point')
            ax2.set_ylabel('Amplitude (dBm)')
            ax2.grid(True, alpha=0.3)
            
            for idx, hist_trace in enumerate(trace_history):
                alpha = 0.3 + (idx / len(trace_history)) * 0.7  # Fade in
                ax2.plot(hist_trace, alpha=alpha, linewidth=1, label=f'Read #{reading_count[0]-len(trace_history)+idx+1}')
            
            if len(trace_history) > 1:
                ax2.legend(fontsize=8, loc='upper right')
            
            # Update subplot 3: Peak trend
            if len(peak_history) > 0:
                indices = np.arange(reading_count[0] - len(peak_history) + 1, reading_count[0] + 1)
                line_peak.set_data(indices, list(peak_history))
                ax3.set_xlim(max(0, reading_count[0] - 100), reading_count[0] + 5)
                ax3.set_ylim(np.min(peak_history) - 2, np.max(peak_history) + 2)
            
            # Update subplot 4: Statistics
            peak = np.max(trace)
            minimum = np.min(trace)
            average = np.mean(trace)
            
            stats_text = f"""
READINGS: {reading_count[0]}
BUFFER: {len(trace_history)} traces

CURRENT TRACE:
Peak:    {peak:8.2f} dBm
Min:     {minimum:8.2f} dBm
Avg:     {average:8.2f} dBm
Range:   {peak-minimum:8.2f} dB

STATUS: OK
"""
            text_stats.set_text(stats_text)
            
            return [line_current, line_peak, text_stats]
        else:
            # Error display
            error_text = f"ERROR:\n{reader.last_error}\n\n(Retrying...)"
            text_stats.set_text(error_text)
            return [text_stats]
    
    # Create animation
    ani = animation.FuncAnimation(fig, update, interval=1000, repeat=True, blit=False)
    
    return fig, ani


def main():
    """Main entry point"""
    print("V4-C Spectrum Analyzer - TRACE Plotter")
    print("=" * 60)
    print()
    print("Configuration:")
    print("  Analyzer IP:  192.168.27.236")
    print("  SCPI Port:    5025")
    print("  Update Rate:  1 Hz")
    print()
    print("Creating visualization...")
    
    fig, ani = create_plotter()
    
    print("Opening window... (close to exit)")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
