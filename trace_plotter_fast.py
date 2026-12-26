#!/usr/bin/env python3
"""
V4-C SCPI Trace Plotter - OPTIMIZED FOR SPEED
Real-time high-speed trace visualization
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


class FastTraceReader(threading.Thread):
    """Fast background trace reader with persistent socket"""
    
    def __init__(self, queue, ip="192.168.27.236", port=5025):
        super().__init__(daemon=True)
        self.queue = queue
        self.ip = ip
        self.port = port
        self.running = True
        self.sock = None
        self.last_error = None
        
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
        """Background thread: continuously read traces"""
        self.connect()
        
        while self.running:
            trace = self.read_trace()
            if trace is not None:
                self.queue.put(trace)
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


def create_fast_plotter():
    """Create optimized high-speed plotter"""
    
    # Data queue
    data_queue = Queue(maxsize=5)  # Keep only latest traces
    
    # Start reader thread
    reader = FastTraceReader(data_queue)
    reader.start()
    
    # Create figure with minimal overhead
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle('V4-C Analyzer - High-Speed TRACE Plotter', fontsize=12, fontweight='bold')
    
    # Subplot 1: Current trace
    ax1.set_title('Current Spectrum Trace (Real-Time)', fontsize=10)
    ax1.set_xlabel('Point')
    ax1.set_ylabel('Amplitude (dBm)')
    ax1.grid(True, alpha=0.2)
    ax1.set_xlim(0, 500)
    ax1.set_ylim(-130, -100)
    line_current, = ax1.plot([], [], 'b-', linewidth=0.8)
    
    # Subplot 2: History
    ax2.set_title('Trace History (Overlay)', fontsize=10)
    ax2.set_xlabel('Point')
    ax2.set_ylabel('Amplitude (dBm)')
    ax2.grid(True, alpha=0.2)
    ax2.set_xlim(0, 500)
    ax2.set_ylim(-130, -100)
    
    # Subplot 3: Peak trend
    ax3.set_title('Peak Level Trend', fontsize=10)
    ax3.set_xlabel('Read #')
    ax3.set_ylabel('Peak (dBm)')
    ax3.grid(True, alpha=0.2)
    line_peak, = ax3.plot([], [], 'r-o', linewidth=1.5, markersize=4)
    
    # Subplot 4: Stats
    ax4.axis('off')
    ax4.set_title('Statistics', fontsize=10)
    text_stats = ax4.text(0.05, 0.95, '', transform=ax4.transAxes,
                         fontsize=10, verticalalignment='top', family='monospace',
                         bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
    
    # Data buffers
    trace_history = deque(maxlen=5)  # Only keep last 5 for speed
    peak_history = deque(maxlen=200)
    read_count = [0]
    last_update = [time.time()]
    
    # Pre-allocate arrays
    x_data = np.arange(501)
    
    def update(frame):
        """Fast update function"""
        try:
            # Get latest trace from queue (non-blocking)
            trace = None
            while True:
                try:
                    trace = data_queue.get_nowait()
                except Empty:
                    break
            
            if trace is None:
                return [line_current, line_peak, text_stats]
            
            read_count[0] += 1
            current_time = time.time()
            elapsed = current_time - last_update[0]
            last_update[0] = current_time
            
            # Add to history
            trace_history.append(trace)
            peak = float(np.max(trace))
            peak_history.append(peak)
            
            # Update subplot 1: Current trace (fastest)
            line_current.set_data(x_data, trace)
            vmin, vmax = np.min(trace), np.max(trace)
            ax1.set_ylim(vmin - 2, vmax + 2)
            
            # Update subplot 2: History
            ax2.clear()
            ax2.set_title('Trace History (Overlay)', fontsize=10)
            ax2.set_xlabel('Point')
            ax2.set_ylabel('Amplitude (dBm)')
            ax2.grid(True, alpha=0.2)
            ax2.set_xlim(0, 500)
            
            for idx, hist_trace in enumerate(trace_history):
                alpha = 0.3 + (idx / max(len(trace_history), 1)) * 0.7
                ax2.plot(hist_trace, alpha=alpha, linewidth=0.8, color='blue')
            
            # Update subplot 3: Peak trend
            if len(peak_history) > 0:
                indices = np.arange(read_count[0] - len(peak_history) + 1, read_count[0] + 1)
                line_peak.set_data(indices, list(peak_history))
                ax3.set_xlim(max(0, read_count[0] - 100), read_count[0] + 5)
                ax3.set_ylim(min(peak_history) - 1, max(peak_history) + 1)
            
            # Update subplot 4: Stats (fast calculation)
            avg = float(np.mean(trace))
            minimum = float(np.min(trace))
            stats_text = f"""READ: {read_count[0]}
PEAK: {peak:.1f} dBm
MIN:  {minimum:.1f} dBm
AVG:  {avg:.1f} dBm
RANGE: {peak-minimum:.1f} dB

FPS: {1/elapsed:.1f}
"""
            text_stats.set_text(stats_text)
            
            return [line_current, line_peak, text_stats]
        
        except Exception as e:
            print(f"Update error: {e}")
            return [line_current, line_peak, text_stats]
    
    # Create animation with minimal interval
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
    print("V4-C Spectrum Analyzer - HIGH-SPEED TRACE PLOTTER")
    print("=" * 70)
    print("Optimizations:")
    print("  - Persistent socket connection")
    print("  - Background reader thread")
    print("  - Minimal update interval (50ms)")
    print("  - Fast numpy operations")
    print("  - Reduced plot redraws")
    print()
    print("Creating plotter...")
    
    fig, ani, reader = create_fast_plotter()
    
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
