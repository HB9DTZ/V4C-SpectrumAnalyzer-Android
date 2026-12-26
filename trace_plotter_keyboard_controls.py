#!/usr/bin/env python3
"""
V4-C SCPI Trace Plotter - WITH KEYBOARD FREQUENCY CONTROLS
Real-time spectrum with waterfall and keyboard-based frequency controls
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
        self.cmd_lock = threading.Lock()
        
        # Timing statistics
        self.trace_times = deque(maxlen=100)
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
            self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1024*1024)
            self.sock.settimeout(1.0)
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
    
    def set_frequency_param(self, cmd_name, value_mhz):
        """Set frequency parameter (CF, SPAN, START, STOP)
        value_mhz: frequency in MHz
        """
        with self.cmd_lock:
            try:
                # Map parameter names to SCPI commands - use MHz directly
                scpi_cmd_map = {
                    'CF': f'FREQ:CENT {value_mhz} MHZ',
                    'SPAN': f'FREQ:SPAN {value_mhz} MHZ',
                    'START': f'FREQ:START {value_mhz} MHZ',
                    'STOP': f'FREQ:STOP {value_mhz} MHZ',
                }
                
                if cmd_name not in scpi_cmd_map:
                    return False, f"Unknown command: {cmd_name}"
                
                scpi_cmd = scpi_cmd_map[cmd_name]
                print(f"\nDEBUG: Setting {cmd_name}")
                print(f"DEBUG: SCPI command: {scpi_cmd}")
                
                # Ensure socket is properly connected
                if self.sock is None:
                    print("DEBUG: Socket is None, reconnecting...")
                    if not self.connect():
                        return False, "Cannot connect to analyzer"
                
                try:
                    # Send command with error handling
                    print(f"DEBUG: Sending command to socket...")
                    self.sock.sendall((scpi_cmd + "\r\n").encode())
                    print(f"DEBUG: Command sent successfully")
                    
                    # Delay for analyzer to process
                    time.sleep(0.2)
                    
                    return True, f"✓ {cmd_name} = {value_mhz:.3f} MHz"
                    
                except (BrokenPipeError, OSError, AttributeError) as sock_err:
                    print(f"DEBUG: Socket error: {type(sock_err).__name__}: {sock_err}")
                    print("DEBUG: Attempting to reconnect...")
                    self.sock = None
                    if self.connect():
                        # Retry after reconnect
                        self.sock.sendall((scpi_cmd + "\r\n").encode())
                        time.sleep(0.2)
                        return True, f"✓ {cmd_name} = {value_mhz:.3f} MHz (reconnected)"
                    else:
                        return False, "Lost connection to analyzer"
                        
            except ValueError as ve:
                return False, f"Invalid value: {ve}"
            except Exception as e:
                print(f"DEBUG: Unexpected error: {type(e).__name__}: {e}")
                import traceback
                traceback.print_exc()
                return False, f"Error: {str(e)}"
    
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
            
            cmd_start = time.perf_counter()
            self.sock.sendall(b"TRACE?\r\n")
            
            all_data = b''
            expected_size = 2020
            recv_timeout_start = time.perf_counter()
            
            while len(all_data) < expected_size:
                try:
                    remaining = expected_size - len(all_data)
                    chunk = self.sock.recv(remaining + 100)
                    if not chunk:
                        break
                    all_data += chunk
                except socket.timeout:
                    if time.perf_counter() - recv_timeout_start > 1.0:
                        break
                    continue
            
            cmd_time = (time.perf_counter() - cmd_start) * 1000.0
            
            if len(all_data) < 2020:
                return None, cmd_time
            
            header_pos = all_data.find(b'#4')
            if header_pos < 0:
                return None, cmd_time
            
            binary_start = header_pos + 6
            binary_data = all_data[binary_start : binary_start + 2004]
            
            if len(binary_data) < 2004:
                return None, cmd_time
            
            amplitudes = np.frombuffer(binary_data, dtype=np.float32)
            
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
            if time.time() - settings_read_time > 2.0:
                self.read_settings()
                settings_read_time = time.time()
            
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


def create_waterfall_plotter_with_controls(ref_level=-50.0, pdiv=10.0):
    """Create plotter with spectrum, waterfall, and frequency controls"""
    
    settings = AnalyzerSettings()
    settings.ref_level = ref_level
    settings.pdiv = pdiv
    data_queue = Queue(maxsize=5)
    
    reader = FastTraceReader(data_queue, settings)
    reader.start()
    
    time.sleep(1)
    
    # Create figure
    fig = plt.figure(figsize=(14, 10))
    
    # Create subplots
    gs = fig.add_gridspec(2, 1, height_ratios=[1, 2], hspace=0.3)
    ax_spec = fig.add_subplot(gs[0])
    ax_wfall = fig.add_subplot(gs[1])
    
    fig.suptitle('V4-C Analyzer - SPECTRUM + WATERFALL\nPress: C=CF, S=SPAN, T=START, O=STOP (Enter MHz value)', 
                 fontsize=11, fontweight='bold')
    
    # Spectrum
    ax_spec.set_ylabel('Amplitude (dBm)')
    ax_spec.grid(True, alpha=0.2, which='both')
    line_spec, = ax_spec.plot([], [], 'b-', linewidth=1.0)
    ax_spec.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x/1e6:.3f}'))
    
    # Update settings with analyzer values (will be set during first trace)
    settings.ref_level = -50.0
    settings.pdiv = 10.0
    
    # Waterfall
    ax_wfall.set_ylabel('Time (trace #)')
    ax_wfall.grid(True, alpha=0.2)
    ax_wfall.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x/1e6:.3f}'))
    
    waterfall_buffer = deque(maxlen=500)
    waterfall_image = None
    im = None
    
    read_count = [0]
    last_update = [time.time()]
    freq_axis = None
    cbar = None
    
    WATERFALL_HEIGHT = 500
    
    # Text for timing and status display
    text_timing = ax_spec.text(0.02, 0.95, '', transform=ax_spec.transAxes,
                              fontsize=9, verticalalignment='top', family='monospace',
                              bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
    
    text_status = ax_spec.text(0.02, 0.75, 'Ready\nC=CF  S=SPAN  T=START  O=STOP', 
                              transform=ax_spec.transAxes,
                              fontsize=9, verticalalignment='top', family='monospace',
                              bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
    
    # Input buffer for keyboard
    input_buffer = {'value': '', 'waiting': False, 'cmd': ''}
    
    def on_key_press(event):
        """Handle keyboard input"""
        if event.key is None:
            return
        
        key = event.key.lower()
        
        # Start frequency input
        if key in ['c', 's', 't', 'o'] and not input_buffer['waiting']:
            input_buffer['waiting'] = True
            input_buffer['cmd'] = key
            input_buffer['value'] = ''
            cmd_map = {'c': 'CF', 's': 'SPAN', 't': 'START', 'o': 'STOP'}
            text_status.set_text(f"Enter {cmd_map[key]} value (MHz)\nType number and press ENTER")
            fig.canvas.draw_idle()
        
        # Accumulate input
        elif input_buffer['waiting']:
            if key == 'enter':
                # Submit value
                try:
                    value_mhz = float(input_buffer['value'])
                    cmd_map = {'c': 'CF', 's': 'SPAN', 't': 'START', 'o': 'STOP'}
                    cmd_name = cmd_map[input_buffer['cmd']]
                    
                    success, msg = reader.set_frequency_param(cmd_name, value_mhz)
                    text_status.set_text(msg)
                    
                except ValueError:
                    text_status.set_text("Invalid value! Try again.\nC=CF  S=SPAN  T=START  O=STOP")
                
                input_buffer['waiting'] = False
                input_buffer['value'] = ''
                input_buffer['cmd'] = ''
                fig.canvas.draw_idle()
            
            elif key == 'backspace':
                input_buffer['value'] = input_buffer['value'][:-1]
                text_status.set_text(f"Enter value: {input_buffer['value']}")
                fig.canvas.draw_idle()
            
            elif key == 'escape':
                input_buffer['waiting'] = False
                input_buffer['value'] = ''
                input_buffer['cmd'] = ''
                text_status.set_text('Cancelled\nC=CF  S=SPAN  T=START  O=STOP')
                fig.canvas.draw_idle()
            
            else:
                # Add to input buffer
                if key.isdigit() or key == '.':
                    input_buffer['value'] += key
                    text_status.set_text(f"Enter value (MHz): {input_buffer['value']}")
                    fig.canvas.draw_idle()
    
    # Connect keyboard event
    fig.canvas.mpl_connect('key_press_event', on_key_press)
    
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
            
            # Update settings in the AnalyzerSettings object
            with settings.lock:
                settings.ref_level = ref_level
                settings.pdiv = pdiv
            
            read_count[0] += 1
            current_time = time.time()
            elapsed = current_time - last_update[0]
            last_update[0] = current_time
            
            if freq_axis is None or len(freq_axis) != len(trace):
                freq_axis = np.linspace(cf - span/2, cf + span/2, len(trace))
            elif cf != settings.center_freq or span != settings.span:
                freq_axis = np.linspace(cf - span/2, cf + span/2, len(trace))
            
            waterfall_buffer.appendleft(trace)
            
            # Calculate amplitude range from analyzer settings
            bottom_ampl = ref_level - (10 * pdiv)  # 10 divisions below ref level
            top_ampl = ref_level
            
            # Update spectrum with analyzer-based amplitude range
            line_spec.set_data(freq_axis, trace)
            ax_spec.set_ylim(bottom_ampl, top_ampl)
            ax_spec.set_xlim(freq_axis[0], freq_axis[-1])
            
            # Set y-axis ticks at every dB/div interval
            yticks = np.arange(bottom_ampl, top_ampl + pdiv/2, pdiv)
            ax_spec.set_yticks(yticks)
            ax_spec.set_yticklabels([f'{int(y)}' for y in yticks])
            
            # Update waterfall
            if len(waterfall_buffer) > 0:
                num_traces = len(waterfall_buffer)
                
                if num_traces < WATERFALL_HEIGHT:
                    padding = np.full((WATERFALL_HEIGHT - num_traces, len(trace)), np.nan)
                    waterfall_data = np.vstack([np.array(list(waterfall_buffer)), padding])
                else:
                    waterfall_data = np.array(list(waterfall_buffer)[-WATERFALL_HEIGHT:])
                
                if im is not None:
                    im.remove()
                
                if cbar is not None:
                    try:
                        cbar.remove()
                    except:
                        pass
                
                extent = [freq_axis[0], freq_axis[-1], 
                         num_traces - WATERFALL_HEIGHT, num_traces]
                
                im = ax_wfall.imshow(waterfall_data, aspect='auto', 
                                    extent=extent, cmap='viridis', 
                                    vmin=bottom_ampl, vmax=top_ampl,
                                    interpolation='nearest',
                                    alpha=1.0)
                
                ax_wfall.set_xlim(freq_axis[0], freq_axis[-1])
                ax_wfall.set_ylim(num_traces - WATERFALL_HEIGHT, num_traces)
            
            # Update timing display
            timing_text = f"SCPI: {trace_time:.1f}ms | Avg: {reader.avg_trace_time:.1f}ms | FPS: {1/elapsed:.1f} | Ref: {ref_level} dBm | dB/div: {pdiv}"
            text_timing.set_text(timing_text)
            
            return [line_spec]
        
        except Exception as e:
            print(f"Update error: {e}")
            import traceback
            traceback.print_exc()
            return [line_spec]
    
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
    print("V4-C Spectrum Analyzer - WITH KEYBOARD FREQUENCY CONTROLS")
    print("=" * 70)
    
    # Read analyzer settings BEFORE starting plotter
    print("\nReading analyzer settings...")
    
    try:
        sock_init = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock_init.settimeout(2)
        sock_init.connect(("192.168.27.236", 5025))
        
        # Read Reference Level
        sock_init.sendall(b"DISP:WIND:TRAC:Y:RLEV?\r\n")
        response = b''
        start = time.time()
        while time.time() - start < 1.0:
            try:
                chunk = sock_init.recv(1024)
                if chunk:
                    response += chunk
                    if b'\n' in response:
                        break
            except socket.timeout:
                break
        
        ref_level = -50.0  # Default
        try:
            ref_level_str = response.decode('utf-8', errors='ignore').strip().split('\n')[-1]
            ref_level = float(ref_level_str)
        except:
            pass
        
        time.sleep(0.2)
        
        # Read dB/div
        sock_init.sendall(b"DISP:WIND:TRAC:Y:PDIV?\r\n")
        response = b''
        start = time.time()
        while time.time() - start < 1.0:
            try:
                chunk = sock_init.recv(1024)
                if chunk:
                    response += chunk
                    if b'\n' in response:
                        break
            except socket.timeout:
                break
        
        pdiv = 10.0  # Default
        try:
            pdiv_str = response.decode('utf-8', errors='ignore').strip().split('\n')[-1]
            pdiv = float(pdiv_str)
        except:
            pass
        
        sock_init.close()
        
        print(f"[OK] Reference Level: {ref_level} dBm")
        print(f"[OK] dB/div: {pdiv} dB")
        print(f"[OK] Amplitude Range: {ref_level - 10*pdiv} to {ref_level} dBm")
        
    except Exception as e:
        print(f"[WARNING] Could not read analyzer settings: {e}")
        ref_level = -50.0
        pdiv = 10.0
        print(f"  Using defaults: Ref Level = {ref_level} dBm, dB/div = {pdiv} dB")
    
    print()
    print("Keyboard Controls:")
    print("  C - Set Center Frequency (CF)")
    print("  S - Set Frequency Span (SPAN)")
    print("  T - Set Start Frequency (START)")
    print("  O - Set Stop Frequency (STOP)")
    print()
    print("Usage:")
    print("  1. Press a key (C/S/T/O)")
    print("  2. Type frequency value in MHz (e.g., 94.500)")
    print("  3. Press ENTER to send command")
    print("  4. Press ESCAPE to cancel")
    print()
    print("Creating plotter...")
    
    fig, ani, reader = create_waterfall_plotter_with_controls(ref_level, pdiv)
    
    print("Opening visualization window...")
    print("Click on window and use keyboard controls")
    print("Close window to exit")
    print()
    
    plt.tight_layout()
    plt.show()
    
    reader.stop()
    reader.join(timeout=2)


if __name__ == "__main__":
    main()
