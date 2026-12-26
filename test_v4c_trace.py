#!/usr/bin/env python3
"""
V4C Spectrum Analyzer - Trace Extraction and Real-time Plotting
Periodically reads trace data from V4C analyzer and displays it in a live plot.
"""

import socket
import struct
import time
import threading
from collections import deque
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk, messagebox


class V4CAnalyzerClient:
    """SCPI client for V4C Spectrum Analyzer over Ethernet"""
    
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
            print(f"[OK] Connected to {self.host}:{self.port}")
            return True
        except socket.timeout:
            print(f"[ERROR] Connection timeout to {self.host}:{self.port}")
            return False
        except ConnectionRefusedError:
            print(f"[ERROR] Connection refused by {self.host}:{self.port}")
            return False
        except Exception as e:
            print(f"[ERROR] Connection failed: {e}")
            return False
    
    def disconnect(self):
        """Close connection"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.connected = False
            print("[OK] Disconnected")
    
    def send_command(self, cmd):
        """Send SCPI command"""
        if not self.connected:
            raise RuntimeError("Not connected to analyzer")
        try:
            self.socket.sendall(f"{cmd}\r\n".encode('utf-8'))
        except Exception as e:
            raise RuntimeError(f"Send failed: {e}")
    
    def read_response(self, binary=False):
        """Read response from analyzer
        
        Note: Analyzer echoes the command back, so we need to skip it
        """
        if not self.connected:
            raise RuntimeError("Not connected to analyzer")
        try:
            if binary:
                # Binary format: #[digits][length][data]
                # First, skip the echoed command line
                echo_line = b''
                while True:
                    char = self.socket.recv(1)
                    if not char or char == b'\n':
                        break
                    echo_line += char
                
                # Now read the binary header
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
                # Text response - skip echo line first
                echo_line = b''
                while True:
                    char = self.socket.recv(1)
                    if not char or char == b'\n':
                        break
                    echo_line += char
                
                # Now read actual response
                response = b''
                while True:
                    char = self.socket.recv(1)
                    if not char or char == b'\n':
                        break
                    if char != b'\r':
                        response += char
                return response.decode('utf-8', errors='ignore').strip()
        except socket.timeout:
            raise RuntimeError("Read timeout")
        except Exception as e:
            raise RuntimeError(f"Read failed: {e}")
    
    def query(self, cmd):
        """Send query command and read response"""
        self.send_command(cmd)
        return self.read_response()
    
    def read_trace(self):
        """Read spectrum trace data
        
        Returns: list of 501 amplitude values (floats in dBm)
        """
        try:
            # Send trace query command
            self.send_command("TRACE?")
            
            # Read binary data
            data = self.read_response(binary=True)
            
            # Parse IEEE 32-bit big-endian floats
            # 501 points * 4 bytes = 2004 bytes
            if len(data) != 2004:
                raise ValueError(f"Expected 2004 bytes, got {len(data)}")
            
            # Unpack as big-endian floats
            floats = struct.unpack('>501f', data)
            return list(floats)
        except Exception as e:
            raise RuntimeError(f"Trace read failed: {e}")
    
    def read_frequency(self):
        """Read center frequency in MHz"""
        try:
            response = self.query("FREQ:CENT?")
            return float(response) / 1e6  # Convert to MHz
        except:
            return None
    
    def read_span(self):
        """Read frequency span in MHz"""
        try:
            response = self.query("FREQ:SPAN?")
            return float(response) / 1e6  # Convert to MHz
        except:
            return None
    
    def read_ref_level(self):
        """Read reference level in dBm"""
        try:
            response = self.query("DISP:WIND:TRAC:Y:RLEV?")
            return float(response)
        except:
            return None


class V4CTraceViewer:
    """GUI application for real-time trace viewing"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("V4C Spectrum Analyzer - Trace Viewer")
        self.root.geometry("1200x700")
        
        # Analyzer client
        self.client = V4CAnalyzerClient()
        
        # Data buffers (keep last 10 traces for history)
        self.max_history = 10
        self.trace_history = deque(maxlen=self.max_history)
        self.timestamps = deque(maxlen=self.max_history)
        self.frequency_values = deque(maxlen=self.max_history)
        self.span_values = deque(maxlen=self.max_history)
        
        # Settings
        self.update_interval = 1000  # ms
        self.reading_thread = None
        self.stop_reading = False
        self.lock = threading.Lock()
        
        # Create UI
        self.create_ui()
        
        # Keyboard shortcuts
        self.root.bind('<Escape>', lambda e: self.root.quit())
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_ui(self):
        """Create user interface"""
        # Top control panel
        control_frame = ttk.Frame(self.root)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        # Connection status
        self.status_var = tk.StringVar(value="Disconnected")
        self.status_label = ttk.Label(control_frame, text="Status: ", foreground="red")
        self.status_label.pack(side=tk.LEFT, padx=5)
        self.status_display = ttk.Label(control_frame, textvariable=self.status_var, 
                                        foreground="red", font=("", 10, "bold"))
        self.status_display.pack(side=tk.LEFT, padx=5)
        
        # Connect/Disconnect button
        self.connect_btn = ttk.Button(control_frame, text="Connect", command=self.on_connect)
        self.connect_btn.pack(side=tk.LEFT, padx=5)
        
        # Start/Stop reading
        self.start_btn = ttk.Button(control_frame, text="Start Reading", command=self.on_start_reading, 
                                    state=tk.DISABLED)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(control_frame, text="Stop Reading", command=self.on_stop_reading,
                                   state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Update interval
        ttk.Label(control_frame, text="Update (ms):").pack(side=tk.LEFT, padx=10)
        self.interval_var = tk.StringVar(value="1000")
        interval_spin = ttk.Spinbox(control_frame, from_=100, to=5000, textvariable=self.interval_var,
                                    width=6, command=self.on_interval_change)
        interval_spin.pack(side=tk.LEFT, padx=5)
        
        # Analyzer info
        info_frame = ttk.LabelFrame(control_frame, text="Analyzer Info", padding=10)
        info_frame.pack(side=tk.RIGHT, padx=10)
        
        self.freq_var = tk.StringVar(value="Freq: --")
        self.span_var = tk.StringVar(value="Span: --")
        self.ref_var = tk.StringVar(value="Ref: --")
        
        ttk.Label(info_frame, textvariable=self.freq_var).pack(side=tk.LEFT, padx=5)
        ttk.Label(info_frame, textvariable=self.span_var).pack(side=tk.LEFT, padx=5)
        ttk.Label(info_frame, textvariable=self.ref_var).pack(side=tk.LEFT, padx=5)
        
        # Main plot area
        self.fig, (self.ax_trace, self.ax_hist) = plt.subplots(2, 1, figsize=(10, 6))
        self.fig.tight_layout(pad=3.0)
        
        # Trace plot
        self.ax_trace.set_title("Spectrum Trace (Real-time)")
        self.ax_trace.set_xlabel("Frequency")
        self.ax_trace.set_ylabel("Amplitude (dBm)")
        self.ax_trace.grid(True, alpha=0.3)
        self.line_current, = self.ax_trace.plot([], [], 'b-', label='Current', linewidth=2)
        self.line_history = []
        self.ax_trace.legend(loc='upper right')
        
        # History plot
        self.ax_hist.set_title("Trace History")
        self.ax_hist.set_xlabel("Reading #")
        self.ax_hist.set_ylabel("Peak Level (dBm)")
        self.ax_hist.grid(True, alpha=0.3)
        self.line_peak, = self.ax_hist.plot([], [], 'r-o', label='Peak Level', linewidth=2)
        self.line_avg, = self.ax_hist.plot([], [], 'g-s', label='Avg Level', linewidth=2)
        self.ax_hist.legend(loc='upper right')
        
        # Embed matplotlib in tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Status bar
        self.status_bar = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def on_connect(self):
        """Connect to analyzer"""
        try:
            self.status_var.set("Connecting...")
            self.root.update()
            
            if self.client.connect():
                self.status_var.set("Connected")
                self.status_display.config(foreground="green")
                self.connect_btn.config(state=tk.DISABLED, text="Disconnect", 
                                       command=self.on_disconnect)
                self.start_btn.config(state=tk.NORMAL)
                self.update_analyzer_info()
                self.status_bar.config(text="Connected to analyzer")
            else:
                self.status_var.set("Failed")
                self.status_display.config(foreground="red")
                self.status_bar.config(text="Connection failed")
        except Exception as e:
            self.status_var.set("Error")
            messagebox.showerror("Connection Error", str(e))
    
    def on_disconnect(self):
        """Disconnect from analyzer"""
        self.on_stop_reading()
        self.client.disconnect()
        self.status_var.set("Disconnected")
        self.status_display.config(foreground="red")
        self.connect_btn.config(state=tk.NORMAL, text="Connect", command=self.on_connect)
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_bar.config(text="Disconnected")
    
    def on_start_reading(self):
        """Start periodic trace reading"""
        self.stop_reading = False
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.connect_btn.config(state=tk.DISABLED)
        
        # Start reading thread
        self.reading_thread = threading.Thread(target=self.read_traces_thread, daemon=True)
        self.reading_thread.start()
        self.status_bar.config(text="Reading traces...")
    
    def on_stop_reading(self):
        """Stop periodic trace reading"""
        self.stop_reading = True
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.connect_btn.config(state=tk.NORMAL)
        self.status_bar.config(text="Stopped")
        
        if self.reading_thread:
            self.reading_thread.join(timeout=2.0)
    
    def on_interval_change(self):
        """Update interval changed"""
        try:
            self.update_interval = int(self.interval_var.get())
        except:
            self.interval_var.set("1000")
            self.update_interval = 1000
    
    def read_traces_thread(self):
        """Thread: continuously read traces from analyzer"""
        consecutive_errors = 0
        max_errors = 5
        
        while not self.stop_reading:
            try:
                # Read trace
                trace = self.client.read_trace()
                
                # Store in buffer
                with self.lock:
                    self.trace_history.append(trace)
                    self.timestamps.append(datetime.now())
                    
                    # Read metadata
                    freq = self.client.read_frequency()
                    span = self.client.read_span()
                    if freq:
                        self.frequency_values.append(freq)
                    if span:
                        self.span_values.append(span)
                
                consecutive_errors = 0
                self.root.after(0, self.update_plot)
                
            except Exception as e:
                consecutive_errors += 1
                print(f"[ERROR] Read failed: {e}")
                
                if consecutive_errors >= max_errors:
                    self.root.after(0, lambda: messagebox.showerror("Read Error", 
                        f"Too many errors ({max_errors}). Stopping."))
                    self.root.after(0, self.on_stop_reading)
                    break
            
            time.sleep(self.update_interval / 1000.0)
    
    def update_analyzer_info(self):
        """Query and display analyzer info"""
        try:
            if self.client.connected:
                freq = self.client.read_frequency()
                span = self.client.read_span()
                ref = self.client.read_ref_level()
                
                if freq:
                    self.freq_var.set(f"Freq: {freq:.2f} MHz")
                if span:
                    self.span_var.set(f"Span: {span:.2f} MHz")
                if ref:
                    self.ref_var.set(f"Ref: {ref:.1f} dBm")
        except:
            pass
    
    def update_plot(self):
        """Update plot with latest trace data"""
        with self.lock:
            if not self.trace_history:
                return
            
            current_trace = self.trace_history[-1]
            
            # Generate frequency axis (assuming 501 points evenly spaced)
            freq_array = np.linspace(0, len(current_trace) - 1, len(current_trace))
            
            # Update current trace
            self.line_current.set_data(freq_array, current_trace)
            self.ax_trace.relim()
            self.ax_trace.autoscale_view()
            
            # Update history (peak and average levels)
            if len(self.trace_history) > 0:
                peak_levels = [max(trace) for trace in self.trace_history]
                avg_levels = [np.mean(trace) for trace in self.trace_history]
                indices = np.arange(len(peak_levels))
                
                self.line_peak.set_data(indices, peak_levels)
                self.line_avg.set_data(indices, avg_levels)
                
                self.ax_hist.relim()
                self.ax_hist.autoscale_view()
        
        self.canvas.draw_idle()
        
        # Update status
        if self.trace_history:
            self.status_bar.config(text=f"Traces: {len(self.trace_history)} | "
                                        f"Peak: {max(self.trace_history[-1]):.1f} dBm | "
                                        f"Avg: {np.mean(self.trace_history[-1]):.1f} dBm")
    
    def on_closing(self):
        """Handle window closing"""
        try:
            self.on_stop_reading()
            self.client.disconnect()
        except:
            pass
        self.root.destroy()


def main():
    """Main entry point"""
    print("V4C Spectrum Analyzer - Trace Viewer")
    print("=" * 50)
    print("Analyzer IP: 192.168.27.236")
    print("SCPI Port: 5025")
    print("")
    
    root = tk.Tk()
    app = V4CTraceViewer(root)
    root.mainloop()


if __name__ == '__main__':
    main()
