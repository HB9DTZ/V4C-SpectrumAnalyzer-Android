#!/usr/bin/env python3
"""
V4-C SCPI Trace Plotter - WITH PROPER SCALING
Real-time spectrum visualization with correct frequency and amplitude axes
"""

import socket
import struct
import time
import threading
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque
from queue import Queue, Empty


class AnalyzerSettings:
    """Store and manage analyzer settings"""
    def __init__(self):
        self.center_freq = 100e6  # Hz
        self.span = 20e6  # Hz
        self.ref_level = -50  # dBm
        self.pdiv = 10  # dB/division
        self.lock = threading.Lock()
    
    def get_frequency_axis(self, num_points=501):
        """Generate frequency axis in Hz"""
        with self.lock:
            start_freq = self.center_freq - self.span / 2
            end_freq = self.center_freq + self.span / 2
        return np.linspace(start_freq, end_freq, num_points)
    
    def get_amplitude_range(self):
        """Get amplitude display range in dBm"""
        with self.lock:
            top = self.ref_level
            bottom = self.ref_level - (10 * self.pdiv)  # Typically 10 divisions
        return bottom, top


class FastTraceReader(threading.Thread):
    """Fast background trace reader with persistent socket"""
    
    def __init__(self, queue, settings, ip="192.168.27.236", port=5025):
        super().__init__(daemon=True)
        self.queue = queue
        self.settings = settings
        self.ip = ip
        self.port = port
        self.running = True
        self.sock = None
        self.last_error = None
        self.read_count = 0
        
    def connect(self):
        """Persistent socket connection"""
        try:
            if self.sock:
                try:
                    self.sock.close()
                except:
                    pass
            
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(2)
            self.sock.connect((self.ip, self.port))
            self.last_error = None
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def send_command(self, cmd, timeout=1.0):
        """Send SCPI command and read response"""
        try:
            if not self.sock:
                return None
            
            self.sock.sendall((cmd + "\r\n").encode())
            response = b''
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                try:
                    chunk = self.sock.recv(4096)
                    if chunk:
                        response += chunk
                        # Check if we got a complete response
                        if b'\n' in response or (b'#' in response and len(response) > 100):
                            break
                except socket.timeout:
                    pass
            
            return response.decode('utf-8', errors='ignore').strip()
        except Exception as e:
            self.last_error = str(e)
            return None
    
    def read_settings(self):
        """Read analyzer settings"""
        try:
            if not self.sock:
                if not self.connect():
                    return False
            
            # Read center frequency
            cf_response = self.send_command("FREQ:CENT?", timeout=0.5)
            if cf_response:
                try:
                    # Parse frequency (might have units like MHz)
                    cf_value = float(''.join(c for c in cf_response if c.isdigit() or c == '.'))
                    # If response doesn't have units, assume MHz
                    if 'MHz' in cf_response or 'MHZ' in cf_response:
                        cf_value *= 1e6
                    elif 'GHz' in cf_response or 'GHZ' in cf_response:
                        cf_value *= 1e9
                    elif 'kHz' in cf_response or 'KHZ' in cf_response:
                        cf_value *= 1e3
                    elif cf_value < 1e3:  # Assume MHz if small number
                        cf_value *= 1e6
                    with self.settings.lock:
                        self.settings.center_freq = cf_value
                except:
                    pass
            
            # Read span
            span_response = self.send_command("FREQ:SPAN?", timeout=0.5)
            if span_response:
                try:
                    span_value = float(''.join(c for c in span_response if c.isdigit() or c == '.'))
                    if 'MHz' in span_response or 'MHZ' in span_response:
                        span_value *= 1e6
                    elif 'GHz' in span_response or 'GHZ' in span_response:
                        span_value *= 1e9
                    elif 'kHz' in span_response or 'KHZ' in span_response:
                        span_value *= 1e3
                    elif span_value < 1e3:  # Assume MHz if small number
                        span_value *= 1e6
                    with self.settings.lock:
                        self.settings.span = span_value
                except:
                    pass
            
            # Read reference level
            rlev_response = self.send_command("DISP:WIND:TRAC:Y:RLEV?", timeout=0.5)
            if rlev_response:
                try:
                    rlev_value = float(''.join(c for c in rlev_response.split()[0] if c.isdigit() or c == '.' or c == '-'))
                    with self.settings.lock:
                        self.settings.ref_level = rlev_value
                except:
                    pass
            
            # Read dB/div
            pdiv_response = self.send_command("DISP:WIND:TRAC:Y:PDIV?", timeout=0.5)
            if pdiv_response:
                try:
                    pdiv_value = float(''.join(c for c in pdiv_response.split()[0] if c.isdigit() or c == '.' or c == '-'))
                    with self.settings.lock:
                        self.settings.pdiv = pdiv_value
                except:
                    pass
            
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def read_trace(self):
        """Fast trace read with persistent connection"""
        try:
            if not self.sock:
                if not self.connect():
                    return None
            
            # Send command
            self.sock.sendall(b"TRACE?\r\n")
            
            # Read response with minimal delay
            all_data = b''
            timeout_start = time.time()
            
            while True:
                try:
                    chunk = self.sock.recv(4096)
                    if not chunk:
                        break
                    all_data += chunk
                    
                    # Check if we have enough data (2020 bytes)
                    if len(all_data) >= 2020:
                        break
                except socket.timeout:
                    break
                
                # Timeout after 1 second
                if time.time() - timeout_start > 1.0:
                    break
            
            if len(all_data) < 2020:
                return None
            
            # Fast parse
            header_pos = all_data.find(b'#4')
            if header_pos < 0:
                return None
            
            binary_start = header_pos + 6
            binary_data = all_data[binary_start : binary_start + 2004]
            
            if len(binary_data) < 2004:
                return None
            
            # Unpack as numpy array for speed
            amplitudes = np.frombuffer(binary_data, dtype=np.float32)
            return amplitudes
            
        except socket.timeout:
            self.connect()  # Reconnect on timeout
            return None
        except Exception as e:
            self.last_error = str(e)
            self.connect()
            return None
    
    def run(self):
        """Background thread: continuously read traces and settings"""
        self.connect()
        
        # Initial settings read
        self.read_settings()
        
        # Read settings every 2 seconds, trace continuously
        settings_read_time = time.time()
        
        while self.running:
            # Periodically update settings
            if time.time() - settings_read_time > 2.0:
                self.read_settings()
                settings_read_time = time.time()
            
            # Read trace
            trace = self.read_trace()
            if trace is not None:
                self.queue.put((trace, self.settings.center_freq, self.settings.span, 
                               self.settings.ref_level, self.settings.pdiv))
                self.read_count += 1
            else:
                # Minimal delay if read failed
                time.sleep(0.05)
    
    def stop(self):
        """Stop reader thread"""
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except:
                pass


def create_scaled_plotter():
    """Create plotter with proper scaling"""
    
    # Settings and queues
    settings = AnalyzerSettings()
    data_queue = Queue(maxsize=5)
    
    # Start reader thread
    reader = FastTraceReader(data_queue, settings)
    reader.start()
    
    # Give reader time to get initial settings
    time.sleep(1)
    
    # Create figure
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle('V4-C Analyzer - SCALED SPECTRUM PLOTTER', fontsize=12, fontweight='bold')
    
    # Subplot 1: Current trace with frequency axis
    ax1.set_title('Current Spectrum Trace (Real-Time)', fontsize=10)
    ax1.set_xlabel('Frequency (MHz)')
    ax1.set_ylabel('Amplitude (dBm)')
    ax1.grid(True, alpha=0.2)
    line_current, = ax1.plot([], [], 'b-', linewidth=0.8)
    
    # Subplot 2: History
    ax2.set_title('Trace History (Overlay)', fontsize=10)
    ax2.set_xlabel('Frequency (MHz)')
    ax2.set_ylabel('Amplitude (dBm)')
    ax2.grid(True, alpha=0.2)
    
    # Subplot 3: Peak trend
    ax3.set_title('Peak Level Trend', fontsize=10)
    ax3.set_xlabel('Read #')
    ax3.set_ylabel('Peak (dBm)')
    ax3.grid(True, alpha=0.2)
    line_peak, = ax3.plot([], [], 'r-o', linewidth=1.5, markersize=4)
    
    # Subplot 4: Stats
    ax4.axis('off')
    ax4.set_title('Statistics & Settings', fontsize=10)
    text_stats = ax4.text(0.05, 0.95, '', transform=ax4.transAxes,
                         fontsize=9, verticalalignment='top', family='monospace',
                         bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
    
    # Data buffers
    trace_history = deque(maxlen=5)
    peak_history = deque(maxlen=200)
    read_count = [0]
    last_update = [time.time()]
    freq_axis = None
    
    def update(frame):
        """Fast update function"""
        nonlocal freq_axis
        try:
            # Get latest trace from queue (non-blocking)
            trace = None
            cf = settings.center_freq
            span = settings.span
            ref_level = settings.ref_level
            pdiv = settings.pdiv
            
            while True:
                try:
                    data = data_queue.get_nowait()
                    trace, cf, span, ref_level, pdiv = data
                except Empty:
                    break
            
            if trace is None:
                return [line_current, line_peak, text_stats]
            
            read_count[0] += 1
            current_time = time.time()
            elapsed = current_time - last_update[0]
            last_update[0] = current_time
            
            # Generate frequency axis if settings changed
            if freq_axis is None or len(freq_axis) != len(trace):
                freq_axis = np.linspace(cf - span/2, cf + span/2, len(trace))
            elif cf != settings.center_freq or span != settings.span:
                freq_axis = np.linspace(cf - span/2, cf + span/2, len(trace))
            
            # Convert frequency to MHz for display
            freq_axis_mhz = freq_axis / 1e6
            
            # Add to history
            trace_history.append((freq_axis_mhz.copy(), trace.copy()))
            peak = float(np.max(trace))
            peak_history.append(peak)
            
            # Calculate amplitude range
            bottom_ampl, top_ampl = ref_level - 10*pdiv, ref_level
            
            # Update subplot 1: Current trace
            line_current.set_data(freq_axis_mhz, trace)
            vmin, vmax = np.min(trace), np.max(trace)
            ax1.set_ylim(min(bottom_ampl, vmin - 2), max(top_ampl, vmax + 2))
            ax1.set_xlim(freq_axis_mhz[0], freq_axis_mhz[-1])
            
            # Update subplot 2: History
            ax2.clear()
            ax2.set_title('Trace History (Overlay)', fontsize=10)
            ax2.set_xlabel('Frequency (MHz)')
            ax2.set_ylabel('Amplitude (dBm)')
            ax2.grid(True, alpha=0.2)
            ax2.set_xlim(freq_axis_mhz[0], freq_axis_mhz[-1])
            ax2.set_ylim(bottom_ampl, top_ampl)
            
            for idx, (hist_freq, hist_trace) in enumerate(trace_history):
                alpha = 0.3 + (idx / max(len(trace_history), 1)) * 0.7
                ax2.plot(hist_freq, hist_trace, alpha=alpha, linewidth=0.8, color='blue')
            
            # Update subplot 3: Peak trend
            if len(peak_history) > 0:
                indices = np.arange(read_count[0] - len(peak_history) + 1, read_count[0] + 1)
                line_peak.set_data(indices, list(peak_history))
                ax3.set_xlim(max(0, read_count[0] - 100), read_count[0] + 5)
                ax3.set_ylim(min(peak_history) - 1, max(peak_history) + 1)
            
            # Update subplot 4: Stats and Settings
            avg = float(np.mean(trace))
            minimum = float(np.min(trace))
            stats_text = f"""ANALYZER SETTINGS:
Center Freq:  {cf/1e6:8.2f} MHz
Span:         {span/1e6:8.2f} MHz
Ref Level:    {ref_level:8.1f} dBm
dB/div:       {pdiv:8.1f} dB

CURRENT TRACE:
Peak:         {peak:8.1f} dBm
Min:          {minimum:8.1f} dBm
Avg:          {avg:8.1f} dBm
Range:        {peak-minimum:8.1f} dB

PERFORMANCE:
Read #{read_count[0]:5d}
FPS:          {1/elapsed:7.1f}
"""
            text_stats.set_text(stats_text)
            
            return [line_current, line_peak, text_stats]
        
        except Exception as e:
            print(f"Update error: {e}")
            import traceback
            traceback.print_exc()
            return [line_current, line_peak, text_stats]
    
    # Create animation
    ani = animation.FuncAnimation(fig, update, interval=50, repeat=True, 
                                 blit=False, cache_frame_data=False)
    
    # Store reader in figure for cleanup
    fig.reader = reader
    
    # Handle window close
    def on_close(event):
        reader.stop()
        plt.close(fig)
    
    fig.canvas.mpl_connect('close_event', on_close)
    
    return fig, ani, reader


def main():
    """Main entry point"""
    print("V4-C Spectrum Analyzer - SCALED SPECTRUM PLOTTER")
    print("=" * 70)
    print("Features:")
    print("  - Frequency axis (MHz) - reads center freq and span")
    print("  - Amplitude scaling - reads ref level and dB/div")
    print("  - Persistent socket connection")
    print("  - Background reader thread")
    print("  - Periodic settings update")
    print()
    print("Creating plotter...")
    
    fig, ani, reader = create_scaled_plotter()
    
    print("Opening visualization window...")
    print("Close window to exit")
    print()
    
    plt.tight_layout()
    plt.show()
    
    # Cleanup
    reader.stop()
    reader.join(timeout=2)


if __name__ == "__main__":
    main()
