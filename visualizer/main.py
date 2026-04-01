#!/usr/bin/env python3
"""Badminton Racket IMU Visualizer - Main entry point."""
import sys
import time
import argparse
import numpy as np

from serial_reader import SerialReader
from madgwick import MadgwickFilter
from racket_renderer import RacketRenderer


def main():
    parser = argparse.ArgumentParser(description='Badminton Racket IMU Visualizer')
    parser.add_argument('-p', '--port', help='Serial port (auto-detect if not specified)')
    parser.add_argument('-b', '--baud', type=int, default=921600, help='Baud rate')
    parser.add_argument('--beta', type=float, default=0.05, help='Madgwick filter gain (lower = less drift, slower response)')
    args = parser.parse_args()
    
    print("Badminton Racket IMU Visualizer")
    print("Controls: R = Reset orientation, ESC = Quit")
    print("-" * 40)
    
    # Initialize components
    reader = SerialReader(port=args.port, baudrate=args.baud)
    madgwick = MadgwickFilter(beta=args.beta)
    renderer = RacketRenderer()
    
    # Start serial reader
    if not reader.start():
        print("Failed to start serial reader")
        return 1
    
    print("Waiting for IMU data...")
    
    last_time = time.time()
    
    try:
        while True:
            # Handle UI events
            event = renderer.handle_events()
            if event == 'quit':
                break
            elif event == 'reset':
                madgwick.reset()
                print("Orientation reset")
            
            # Get sensor data
            accel, gyro = reader.get_data()
            
            # Calculate dt
            current_time = time.time()
            dt = current_time - last_time
            last_time = current_time
            
            # Clamp dt to reasonable range
            dt = max(0.001, min(dt, 0.1))
            
            # Convert gyro from deg/s to rad/s, invert yaw
            gyro_rad = [gyro[0] * np.pi / 180.0, 
                        gyro[1] * np.pi / 180.0, 
                        -gyro[2] * np.pi / 180.0]
            
            # Update filter
            madgwick.update(gyro_rad, accel, dt)
            
            # Render
            rotation = madgwick.get_rotation_matrix()
            renderer.render(rotation)
            
            # Status indicator
            if reader.is_connected():
                euler = madgwick.get_euler()
                print(f"Angles: roll={euler[0]:7.1f} pitch={euler[1]:7.1f} yaw={euler[2]:7.1f}", end='\r')
            
            # ~60 FPS
            time.sleep(0.016)
    
    except KeyboardInterrupt:
        print("\nInterrupted")
    
    finally:
        reader.stop()
        renderer.cleanup()
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
