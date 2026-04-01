"""Serial communication with ESP32 IMU."""

import serial
import serial.tools.list_ports
import threading
import time


class SerialReader:
    def __init__(self, port=None, baudrate=115200):
        """
        Initialize serial reader.

        Args:
            port: Serial port (auto-detect if None)
            baudrate: Baud rate (default 115200)
        """
        self.port = port or self._find_port()
        self.baudrate = baudrate
        self.serial = None
        self.running = False
        self.thread = None

        # Latest sensor data
        self.accel = [0.0, 0.0, 0.0]
        self.gyro = [0.0, 0.0, 0.0]
        self.lock = threading.Lock()
        self.last_update = 0

    def _find_port(self):
        """Auto-detect ESP32 serial port."""
        ports = serial.tools.list_ports.comports()
        for p in ports:
            # Common ESP32 USB-serial chips
            if any(
                x in p.description.lower()
                for x in ["cp210", "ch340", "ftdi", "usb", "serial"]
            ):
                print(f"Found serial port: {p.device} ({p.description})")
                return p.device

        # Return first available port
        if ports:
            print(f"Using first available port: {ports[0].device}")
            return ports[0].device

        raise RuntimeError("No serial ports found. Is the ESP32 connected?")

    def connect(self):
        """Connect to serial port."""
        try:
            self.serial = serial.Serial(
                self.port,
                self.baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                # timeout=0.1,
                dsrdtr=True,  # Enable DTR/DSR flow control
                rtscts=True,  # Disable RTS/CTS flow control
            )
            print(f"Connected to {self.port} at {self.baudrate} baud")

            # Set DTR high to signal "terminal ready" - this is what Arduino IDE does
            # self.serial.dtr = True
            # self.serial.rts = False
            # time.sleep(0.1)
            #
            # # Optional: Reset ESP32 by toggling DTR
            # self.serial.dtr = False
            # time.sleep(0.05)
            # self.serial.dtr = True

            time.sleep(2)  # Wait for ESP32 to boot
            self.serial.reset_input_buffer()
            print("ESP32 reset - waiting for calibration to complete...")
            return True
        except serial.SerialException as e:
            print(f"Failed to connect: {e}")
            return False

    def start(self):
        """Start reading thread."""
        if not self.serial:
            if not self.connect():
                return False

        self.running = True
        self.thread = threading.Thread(target=self._read_loop, daemon=True)
        self.thread.start()
        return True

    def stop(self):
        """Stop reading thread."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1.0)
        if self.serial:
            self.serial.close()

    def _read_loop(self):
        """Background thread to read serial data."""
        while self.running:
            try:
                if self.serial.in_waiting:
                    line = (
                        self.serial.readline().decode("utf-8", errors="ignore").strip()
                    )
                    # if line:
                        # print(f"[Serial] {line}")  # Show ALL incoming data
                    self._parse_line(line)
            except Exception as e:
                print(f"Serial read error: {e}")
                time.sleep(0.1)

    def _parse_line(self, line):
        """Parse CSV line: accX,accY,accZ,gyroX,gyroY,gyroZ"""
        try:
            parts = line.split(",")
            if len(parts) >= 6:
                values = [float(x) for x in parts[:6]]
                with self.lock:
                    self.accel = values[0:3]
                    self.gyro = values[3:6]
                    self.last_update = time.time()
        except (ValueError, IndexError):
            pass  # Skip non-CSV lines (calibration messages, etc.)

    def get_data(self):
        """Get latest sensor data."""
        with self.lock:
            return self.accel.copy(), self.gyro.copy()

    def is_connected(self):
        """Check if receiving data."""
        return time.time() - self.last_update < 0.5
