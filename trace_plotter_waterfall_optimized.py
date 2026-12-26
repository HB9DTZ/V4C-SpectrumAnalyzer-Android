#!/usr/bin/env python3
"""
V4-C SCPI Trace Plotter - OPTIMIZED FOR MAXIMUM SPEED
Real-time spectrum with waterfall - speed optimized
Measures SCPI command to complete reception time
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
            bottom = self.ref_level - (10 * self.pdiv)
        return bottom, top


class FastTraceReader(threading.Thread):
    """Ultra-fast background trace reader with persistent socket"""
    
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
        
        # Timing statistics
        self.trace_times = deque(maxlen=100)  # Last 100 trace times
        self.avg_trace_time = 0.0
        self.min_trace_time = float('inf')
        self.max_trace_time = 0.0
        
    def connect(self):
        """Fast persistent socket connection"""
        try:
            if self.sock:
                try:
                    self.sock.close()
                except:
                    pass
            
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)  # Disable Nagle
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1024*1024)  # Large recv buffer
            self.sock.settimeout(1.0)  # 1 second timeout
            self.sock.connect((self.ip, self.port))
            self.last_error = None
            return True
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def send_command(self, cmd, timeout=1.0):
        """Send SCPI command and read response - fast"""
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
                    cf_value = float(''.join(c for c in cf_response if c.isdigit() or c == '.'))
                    if 'MHz' in cf_response or 'MHZ' in cf_response:
                        cf_value *= 1e6
                    elif 'GHz' in cf_response or 'GHZ' in cf_response:
                        cf_value *= 1e9
                    elif 'kHz' in cf_response or 'KHZ' in cf_response:
                        cf_value *= 1e3
                    elif cf_value < 1e3:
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
                    elif span_value < 1e3:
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
        """Ultra-fast trace read - SCPI to complete reception"""
        try:
            if not self.sock:
                if not self.connect():
                    return None, 0
            
            # Measure time from command send to complete reception
            cmd_start = time.perf_counter()
            
            # Send command - no delay
            self.sock.sendall(b"TRACE?\r\n")
            
            # Fast binary read
            all_data = b''
            expected_size = 2020
            recv_timeout_start = time.perf_counter()
            
            # Keep receiving until we have all data
            while len(all_data) < expected_size:
                try:
                    # Try to receive remaining bytes
                    remaining = expected_size - len(all_data)
                    chunk = self.sock.recv(remaining + 100)  # Slightly more to be sure
                    if not chunk:
                        break
                    all_data += chunk
                except socket.timeout:
                    # Check if we've waited too long
                    if time.perf_counter() - recv_timeout_start > 1.0:
                        break
                    continue
            
            # Measure total time
            cmd_time = (time.perf_counter() - cmd_start) * 1000.0  # Convert to ms
            
            if len(all_data) < 2020:
                return None, cmd_time
            
            # Fast binary parse
            header_pos = all_data.find(b'#4')
            if header_pos < 0:
                return None, cmd_time
            
            binary_start = header_pos + 6
            binary_data = all_data[binary_start : binary_start + 2004]
            
            if len(binary_data) < 2004:
                return None, cmd_time
            
            # Unpack as numpy array
            amplitudes = np.frombuffer(binary_data, dtype=np.float32)
            
            # Update timing statistics
            self.trace_times.append(cmd_time)
            self.avg_trace_time = np.mean(list(self.trace_times))
            self.min_trace_time = min(self.min_trace_time, cmd_time)
            self.max_trace_time = max(self.max_trace_time, cmd_time)
            
            return amplitudes, cmd_time
            
        except socket.timeout:
            self.connect()
            return None, 0
        except Exception as e:
            self.last_error = str(e)
            self.connect()
            return None, 0
    
    def run(self):
        """Background thread: continuously read traces"""
        self.connect()
        self.read_settings()
        
        settings_read_time = time.time()
        
        while self.running:
            # Periodically update settings
            if time.time() - settings_read_time > 2.0:
                self.read_settings()
                settings_read_time = time.time()
            
            # Read trace with timing
            trace, trace_time = self.read_trace()
            if trace is not None:
                self.queue.put((trace, self.settings.center_freq, self.settings.span, 
                               self.settings.ref_level, self.settings.pdiv, trace_time))
                self.read_count += 1
    
    def stop(self):
        """Stop reader thread"""
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except:
                pass


def create_waterfall_plotter():
    """Create plotter with spectrum and waterfall"""
    
    settings = AnalyzerSettings()
    data_queue = Queue(maxsize=5)
    
    reader = FastTraceReader(data_queue, settings)
    reader.start()
    
    time.sleep(1)
    
    # Create figure
    fig, (ax_spec, ax_wfall) = plt.subplots(2, 1, figsize=(14, 10), 
                                             gridspec_kw={'height_ratios': [1, 2]})
    fig.suptitle('V4-C Analyzer - SPECTRUM + WATERFALL', fontsize=12, fontweight='bold')
    
    # Spectrum
    ax_spec.set_ylabel('Amplitude (dBm)')
    ax_spec.grid(True, alpha=0.2)
    line_spec, = ax_spec.plot([], [], 'b-', linewidth=1.0)
    ax_spec.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x/1e6:.3f}'))
    
    # Waterfall
    ax_wfall.set_ylabel('Time (seconds ago)')
    ax_wfall.grid(True, alpha=0.2)
    ax_wfall.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x/1e6:.3f}'))
    
    waterfall_buffer = deque(maxlen=500)  # Buffer for traces
    waterfall_image = None
    im = None
    
    read_count = [0]
    last_update = [time.time()]
    freq_axis = None
    cbar = None
    
    # Fixed waterfall height in pixels
    WATERFALL_HEIGHT = 500  # pixels - shows 500 traces at once
    
    # Text for timing display
    text_timing = ax_spec.text(0.02, 0.95, '', transform=ax_spec.transAxes,
                              fontsize=9, verticalalignment='top', family='monospace',
                              bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
    
    def update(frame):
        """Update function"""
        nonlocal freq_axis, waterfall_image, im, cbar
        try:
            trace = None
            cf = settings.center_freq
            span = settings.span
            ref_level = settings.ref_level
            pdiv = settings.pdiv
            trace_time = 0
            
            while True:
                try:
                    data = data_queue.get_nowait()
                    trace, cf, span, ref_level, pdiv, trace_time = data
                except Empty:
                    break
            
            if trace is None:
                return [line_spec]
            
            read_count[0] += 1
            current_time = time.time()
            elapsed = current_time - last_update[0]
            last_update[0] = current_time
            
            # Generate frequency axis if needed
            if freq_axis is None or len(freq_axis) != len(trace):
                freq_axis = np.linspace(cf - span/2, cf + span/2, len(trace))
            elif cf != settings.center_freq or span != settings.span:
                freq_axis = np.linspace(cf - span/2, cf + span/2, len(trace))
            
            # Add trace to waterfall - 1 pixel per trace
            waterfall_buffer.appendleft(trace)
            
            # Amplitude range
            bottom_ampl, top_ampl = ref_level - 10*pdiv, ref_level
            
            # Update spectrum
            line_spec.set_data(freq_axis, trace)
            vmin, vmax = np.min(trace), np.max(trace)
            ax_spec.set_ylim(min(bottom_ampl, vmin - 2), max(top_ampl, vmax + 2))
            ax_spec.set_xlim(freq_axis[0], freq_axis[-1])
            
            # Update waterfall - 1 pixel per trace, scrolling DOWN from top
            if len(waterfall_buffer) > 0:
                # Create waterfall image with fixed height
                # Pad with white rows at bottom if not enough traces yet
                num_traces = len(waterfall_buffer)
                
                if num_traces < WATERFALL_HEIGHT:
                    # Pad with white (NaN) rows at BOTTOM
                    padding = np.full((WATERFALL_HEIGHT - num_traces, len(trace)), np.nan)
                    waterfall_data = np.vstack([np.array(list(waterfall_buffer)), padding])
                else:
                    # Keep only most recent WATERFALL_HEIGHT traces
                    waterfall_data = np.array(list(waterfall_buffer)[-WATERFALL_HEIGHT:])
                
                if im is not None:
                    im.remove()
                
                if cbar is not None:
                    try:
                        cbar.remove()
                    except:
                        pass
                
                # Display with white background for empty space
                extent = [freq_axis[0], freq_axis[-1], 
                         num_traces - WATERFALL_HEIGHT, num_traces]
                
                im = ax_wfall.imshow(waterfall_data, aspect='auto', 
                                    extent=extent, cmap='viridis', 
                                    vmin=bottom_ampl, vmax=top_ampl,
                                    interpolation='nearest',
                                    alpha=1.0)
                
                ax_wfall.set_xlim(freq_axis[0], freq_axis[-1])
                # Scroll view to follow new traces - newest at bottom
                ax_wfall.set_ylim(num_traces - WATERFALL_HEIGHT, num_traces)
            
            # Update timing display
            timing_text = f"""SCPI Time: {trace_time:.1f}ms
Avg: {reader.avg_trace_time:.1f}ms
Min: {reader.min_trace_time:.1f}ms
Max: {reader.max_trace_time:.1f}ms
FPS: {1/elapsed:.1f}"""
            text_timing.set_text(timing_text)
            
            return [line_spec]
        
        except Exception as e:
            print(f"Update error: {e}")
            import traceback
            traceback.print_exc()
            return [line_spec]
    
    # Animation with 20ms interval
    ani = animation.FuncAnimation(fig, update, interval=20, repeat=True, 
                                 blit=False, cache_frame_data=False)
    
    fig.reader = reader
    
    def on_close(event):
        reader.stop()
        plt.close(fig)
    
    fig.canvas.mpl_connect('close_event', on_close)
    
    return fig, ani, reader


def main():
    """Main entry point"""
    print("V4-C Spectrum Analyzer - OPTIMIZED WATERFALL PLOTTER")
    print("=" * 70)
    print("Optimizations:")
    print("  - TCP_NODELAY enabled (disable Nagle algorithm)")
    print("  - Large socket receive buffer (1MB)")
    print("  - Fast binary reception without extra delays")
    print("  - Timing measurement: SCPI command to complete reception")
    print("  - Display timing statistics in top-left")
    print()
    print("Creating plotter...")
    
    fig, ani, reader = create_waterfall_plotter()
    
    print("Opening visualization window...")
    print("Close window to exit")
    print()
    
    plt.tight_layout()
    plt.show()
    
    reader.stop()
    reader.join(timeout=2)


if __name__ == "__main__":
    main()
