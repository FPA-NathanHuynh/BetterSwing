# Better Swing 🏸

Better Swing is a badminton racket swing analyzer that helps athletes reliably practice and improve their swing technique using real-time IMU sensor data.

## Overview

Better Swing uses a QMI8658 6-axis IMU (accelerometer + gyroscope) mounted on a badminton racket to capture swing motion data. The system streams sensor data from an ESP32 microcontroller to a Python-based 3D visualizer, providing real-time feedback on racket orientation and movement.

## Features

- **Real-time Sensor Data Collection**: Captures accelerometer and gyroscope data at high frequency
- **3D Visualization**: Live 3D rendering of racket orientation using Madgwick sensor fusion
- **Serial Communication**: Efficient CSV-based data streaming over USB
- **Calibration**: Automated IMU calibration for accurate measurements

## Hardware Requirements

- **Microcontroller**: ESP32-C6
- **IMU Sensor**: QMI8658 6-axis IMU (accelerometer + gyroscope)
- **Connection**: I2C communication (SDA: GPIO 18, SCL: GPIO 19)
- **Power**: USB connection for power and data

## Installation

### Firmware Setup

The firmware runs on the ESP32-C6 and streams IMU data over serial.

**Prerequisites:**
- [Arduino CLI](https://arduino.github.io/arduino-cli/latest/installation/)
- [just command runner](https://github.com/casey/just)
- ESP32 board support package

**Steps:**

1. Install ESP32 board support in Arduino CLI:
   ```bash
   arduino-cli core install esp32:esp32
   ```

2. Install required library (FastIMU):
   ```bash
   arduino-cli lib install FastIMU
   ```

3. Build the firmware:
   ```bash
   cd firmware
   just build
   ```

4. Upload to ESP32 (replace PORT with your device):
   ```bash
   just upload PORT=/dev/tty.usbmodem1101
   ```

### Visualizer Setup

The visualizer is a Python application that renders the racket orientation in 3D.

**Prerequisites:**
- Python 3.8 or higher
- uv (recommended) or pip

**Option 1: Using uv (recommended)**
```bash
cd visualizer
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

**Option 2: Using pip**
```bash
cd visualizer
pip install -r requirements.txt
```

**Dependencies:**
- pyserial >= 3.5
- pygame >= 2.5.0
- PyOpenGL >= 3.1.7
- numpy >= 1.24.0

## Usage

1. **Connect the Hardware**: Plug the ESP32 with the IMU into your computer via USB

2. **Start the Firmware**: Flash the firmware to the ESP32 (see installation steps)

3. **Calibrate the IMU**: 
   - Keep the racket level during gyro/accel calibration
   - If magnetometer is present, move the racket in a figure-8 pattern

4. **Run the Visualizer**:
   ```bash
   cd visualizer
   python main.py
   ```

5. **Practice Your Swing**: The 3D visualization will update in real-time as you swing the racket

## Roadmap

### Current Status (MVP)
- ✅ Real-time IMU data collection (accel + gyro)
- ✅ Serial data streaming via CSV format
- ✅ 3D orientation visualization with Madgwick filter
- ✅ Automated calibration routine

### Phase 1: Enhanced Analysis
- [ ] Swing velocity and acceleration metrics
- [ ] Swing trajectory recording and playback
- [ ] Peak force detection
- [ ] Swing classification (smash, clear, drop, etc.)

### Phase 2: Training Features
- [ ] Reference swing comparison
- [ ] Form deviation analysis
- [ ] Historical swing data tracking
- [ ] Performance metrics dashboard

### Phase 3: Advanced Features
- [ ] Machine learning-based swing analysis
- [ ] Mobile app integration
- [ ] Multi-sensor support
- [ ] Cloud data sync and sharing
- [ ] Coaching recommendations

## Project Structure

```
.
├── firmware/           # ESP32 Arduino firmware
│   ├── qmi8658_imu.ino # Main firmware code
│   └── justfile        # Build automation
├── visualizer/         # Python 3D visualization
│   ├── main.py         # Main application
│   ├── madgwick.py     # Sensor fusion algorithm
│   ├── racket_renderer.py # 3D rendering
│   └── serial_reader.py   # Serial communication
├── docs/              # Additional documentation
└── README.md          # This file
```

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is licensed under the GNU General Public License v3.0 - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [FastIMU](https://github.com/LiquidCGS/FastIMU) library for sensor interfacing
- Uses Madgwick AHRS algorithm for sensor fusion
- 3D visualization powered by PyOpenGL and Pygame

---

**Better Swing** - Practice makes perfect 🏸
