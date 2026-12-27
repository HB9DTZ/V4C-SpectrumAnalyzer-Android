"""
V4-C Spectrum Analyzer for Android
Kivy-based real-time spectrum display and waterfall visualization
Runs on Android 8+ with the V4-C/Deviser E80 spectrum analyzer
"""

import socket
import struct
import time
import threading
import numpy as np
from collections import deque
from queue import Queue, Empty

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.garden.graph import Graph, MeshLinePlot
from kivy.clock import Clock
from kivy.logger import Logger


class AnalyzerSettings:
    """Store and manage analyzer settings"""
    def __init__(self):
        self.center_freq = 100e6  # Hz
        self.span = 20e6  # Hz
        self.ref_level = -50  # dBm
        self.pdiv = 10  # dB/division
        self.lock = threading.Lock()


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
        """Set frequency parameter (CF, SPAN, START, STOP)"""
        with self.cmd_lock:
            try:
                scpi_cmd_map = {
                    'CF': f'FREQ:CENT {value_mhz} MHZ',
                    'SPAN': f'FREQ:SPAN {value_mhz} MHZ',
                    'START': f'FREQ:START {value_mhz} MHZ',
                    'STOP': f'FREQ:STOP {value_mhz} MHZ',
                }
                
                if cmd_name not in scpi_cmd_map:
                    return False, f"Unknown command: {cmd_name}"
                
                scpi_cmd = scpi_cmd_map[cmd_name]
                
                if self.sock is None:
                    if not self.connect():
                        return False, "Cannot connect to analyzer"
                
                try:
                    self.sock.sendall((scpi_cmd + "\r\n").encode())
                    time.sleep(0.2)
                    return True, f"{cmd_name} = {value_mhz:.3f} MHz"
                    
                except (BrokenPipeError, OSError, AttributeError) as sock_err:
                    self.sock = None
                    if self.connect():
                        self.sock.sendall((scpi_cmd + "\r\n").encode())
                        time.sleep(0.2)
                        return True, f"{cmd_name} = {value_mhz:.3f} MHz (reconnected)"
                    else:
                        return False, "Lost connection to analyzer"
                        
            except ValueError as ve:
                return False, f"Invalid value: {ve}"
            except Exception as e:
                return False, f"Error: {str(e)}"
    
    def read_settings(self):
        """Read analyzer settings"""
        try:
            if not self.sock:
                if not self.connect():
                    return False
            
            # Read Reference Level
            ref_response = self.send_command("DISP:WIND:TRAC:Y:RLEV?", timeout=0.5)
            if ref_response:
                try:
                    self.settings.ref_level = float(ref_response.split('\n')[-1])
                except:
                    pass
            
            # Read dB/div
            pdiv_response = self.send_command("DISP:WIND:TRAC:Y:PDIV?", timeout=0.5)
            if pdiv_response:
                try:
                    self.settings.pdiv = float(pdiv_response.split('\n')[-1])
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


class SpectrumAnalyzerApp(App):
    """Main Kivy application"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = "V4-C Spectrum Analyzer"
        
        self.settings = AnalyzerSettings()
        self.data_queue = Queue(maxsize=5)
        self.reader = None
        
        self.trace_data = None
        self.freq_axis = None
        self.waterfall_buffer = deque(maxlen=100)
        self.waterfall_data = None
        
        self.plot_line = None
        self.graph = None
        self.status_label = None
        
    def build(self):
        """Build the UI"""
        main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Header with status
        self.status_label = Label(text='Connecting to analyzer...', size_hint_y=0.1,
                                   color=(0, 1, 0, 1))
        main_layout.add_widget(self.status_label)
        
        # Graph for spectrum
        self.graph = Graph(xlabel='Frequency (MHz)', ylabel='Amplitude (dBm)',
                          title='V4-C Spectrum Analyzer',
                          size_hint=(1, 0.5), pos_hint={'x': 0, 'y': 0.5})
        self.plot_line = MeshLinePlot(color=[0, 1, 0, 1])
        self.graph.add_plot(self.plot_line)
        main_layout.add_widget(self.graph)
        
        # Control buttons
        button_layout = GridLayout(cols=4, size_hint_y=0.15, spacing=5)
        
        btn_cf = Button(text='CF')
        btn_cf.bind(on_press=self.on_cf_press)
        button_layout.add_widget(btn_cf)
        
        btn_span = Button(text='SPAN')
        btn_span.bind(on_press=self.on_span_press)
        button_layout.add_widget(btn_span)
        
        btn_start = Button(text='START')
        btn_start.bind(on_press=self.on_start_press)
        button_layout.add_widget(btn_start)
        
        btn_stop = Button(text='STOP')
        btn_stop.bind(on_press=self.on_stop_press)
        button_layout.add_widget(btn_stop)
        
        main_layout.add_widget(button_layout)
        
        # Start the trace reader
        self.reader = FastTraceReader(self.data_queue, self.settings)
        self.reader.start()
        
        # Schedule periodic updates
        Clock.schedule_interval(self.update_display, 0.05)
        
        return main_layout
    
    def update_display(self, dt):
        """Update spectrum display from queue"""
        try:
            while True:
                try:
                    data = self.data_queue.get_nowait()
                    trace, cf, span, ref_level, pdiv, trace_time = data
                    
                    self.trace_data = trace
                    self.settings.ref_level = ref_level
                    self.settings.pdiv = pdiv
                    
                    # Generate frequency axis
                    self.freq_axis = np.linspace(cf - span/2, cf + span/2, len(trace))
                    
                    # Update status
                    self.status_label.text = (
                        f'CF: {cf/1e6:.3f} MHz | SPAN: {span/1e6:.3f} MHz | '
                        f'Ref: {ref_level} dBm | dB/div: {pdiv} | '
                        f'Trace: {trace_time:.1f}ms'
                    )
                    
                except Empty:
                    break
            
            # Update plot if we have data
            if self.trace_data is not None and self.freq_axis is not None:
                # Convert Hz to MHz for display
                freq_mhz = self.freq_axis / 1e6
                
                # Create plot points
                points = list(zip(freq_mhz, self.trace_data))
                self.plot_line.points = points
                
                # Update graph limits
                ref_level = self.settings.ref_level
                pdiv = self.settings.pdiv
                
                self.graph.ymin = ref_level - (10 * pdiv)
                self.graph.ymax = ref_level
                
                self.graph.xmin = freq_mhz[0]
                self.graph.xmax = freq_mhz[-1]
        
        except Exception as e:
            Logger.error('SpectrumAnalyzerApp', f'Update error: {e}')
    
    def show_frequency_dialog(self, cmd_name):
        """Show dialog for frequency input"""
        content = BoxLayout(orientation='vertical', spacing=10)
        
        label = Label(text=f'Enter {cmd_name} value (MHz):', size_hint_y=0.3)
        content.add_widget(label)
        
        text_input = TextInput(text='', multiline=False, size_hint_y=0.3)
        content.add_widget(text_input)
        
        button_layout = BoxLayout(size_hint_y=0.3, spacing=5)
        
        def on_submit(instance):
            try:
                value = float(text_input.text)
                success, msg = self.reader.set_frequency_param(cmd_name, value)
                self.status_label.text = msg
                popup.dismiss()
            except ValueError:
                self.status_label.text = 'Invalid frequency value'
        
        def on_cancel(instance):
            popup.dismiss()
        
        btn_ok = Button(text='OK', size_hint_x=0.5)
        btn_ok.bind(on_press=on_submit)
        button_layout.add_widget(btn_ok)
        
        btn_cancel = Button(text='Cancel', size_hint_x=0.5)
        btn_cancel.bind(on_press=on_cancel)
        button_layout.add_widget(btn_cancel)
        
        content.add_widget(button_layout)
        
        popup = Popup(title=f'Set {cmd_name}', content=content,
                     size_hint=(0.9, 0.6))
        popup.open()
    
    def on_cf_press(self, instance):
        """Handle CF button press"""
        self.show_frequency_dialog('CF')
    
    def on_span_press(self, instance):
        """Handle SPAN button press"""
        self.show_frequency_dialog('SPAN')
    
    def on_start_press(self, instance):
        """Handle START button press"""
        self.show_frequency_dialog('START')
    
    def on_stop_press(self, instance):
        """Handle STOP button press"""
        self.show_frequency_dialog('STOP')
    
    def on_stop(self):
        """Stop the app"""
        if self.reader:
            self.reader.stop()
            self.reader.join(timeout=2)


if __name__ == '__main__':
    app = SpectrumAnalyzerApp()
    app.run()
