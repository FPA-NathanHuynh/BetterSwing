"""Madgwick AHRS filter for sensor fusion."""
import numpy as np


class MadgwickFilter:
    def __init__(self, beta=0.1):
        """
        Initialize Madgwick filter.
        
        Args:
            beta: Filter gain (higher = faster response but more noise)
        """
        self.beta = beta
        self.q = np.array([1.0, 0.0, 0.0, 0.0])  # Quaternion [w, x, y, z]
    
    def update(self, gyro, accel, dt):
        """
        Update orientation estimate.
        
        Args:
            gyro: Gyroscope readings [x, y, z] in rad/s
            accel: Accelerometer readings [x, y, z] (will be normalized)
            dt: Time step in seconds
        """
        q = self.q
        gx, gy, gz = gyro
        ax, ay, az = accel
        
        # Normalize accelerometer
        norm = np.sqrt(ax*ax + ay*ay + az*az)
        if norm < 1e-10:
            return
        ax, ay, az = ax/norm, ay/norm, az/norm
        
        # Gradient descent step
        q0, q1, q2, q3 = q
        
        # Objective function
        f = np.array([
            2*(q1*q3 - q0*q2) - ax,
            2*(q0*q1 + q2*q3) - ay,
            2*(0.5 - q1*q1 - q2*q2) - az
        ])
        
        # Jacobian
        j = np.array([
            [-2*q2,  2*q3, -2*q0, 2*q1],
            [ 2*q1,  2*q0,  2*q3, 2*q2],
            [ 0,    -4*q1, -4*q2, 0   ]
        ])
        
        # Gradient
        step = j.T @ f
        step_norm = np.linalg.norm(step)
        if step_norm > 1e-10:
            step /= step_norm
        
        # Gyroscope quaternion rate of change
        q_dot = 0.5 * np.array([
            -q1*gx - q2*gy - q3*gz,
             q0*gx + q2*gz - q3*gy,
             q0*gy - q1*gz + q3*gx,
             q0*gz + q1*gy - q2*gx
        ])
        
        # Fuse gyro and accel
        q_dot -= self.beta * step
        
        # Integrate
        self.q = q + q_dot * dt
        
        # Normalize quaternion
        self.q /= np.linalg.norm(self.q)
    
    def get_quaternion(self):
        """Return current orientation quaternion [w, x, y, z]."""
        return self.q.copy()
    
    def get_euler(self):
        """Return current orientation as Euler angles [roll, pitch, yaw] in degrees."""
        q0, q1, q2, q3 = self.q
        
        # Roll (x-axis rotation)
        sinr_cosp = 2 * (q0*q1 + q2*q3)
        cosr_cosp = 1 - 2 * (q1*q1 + q2*q2)
        roll = np.arctan2(sinr_cosp, cosr_cosp)
        
        # Pitch (y-axis rotation)
        sinp = 2 * (q0*q2 - q3*q1)
        sinp = np.clip(sinp, -1, 1)
        pitch = np.arcsin(sinp)
        
        # Yaw (z-axis rotation)
        siny_cosp = 2 * (q0*q3 + q1*q2)
        cosy_cosp = 1 - 2 * (q2*q2 + q3*q3)
        yaw = np.arctan2(siny_cosp, cosy_cosp)
        
        return np.degrees([roll, pitch, yaw])
    
    def reset(self):
        """Reset orientation to identity."""
        self.q = np.array([1.0, 0.0, 0.0, 0.0])
    
    def get_rotation_matrix(self):
        """Return 4x4 rotation matrix for OpenGL with axis remapping."""
        q0, q1, q2, q3 = self.q
        
        # Standard rotation matrix
        r = np.array([
            [1-2*(q2*q2+q3*q3), 2*(q1*q2-q0*q3),   2*(q1*q3+q0*q2)],
            [2*(q1*q2+q0*q3),   1-2*(q1*q1+q3*q3), 2*(q2*q3-q0*q1)],
            [2*(q1*q3-q0*q2),   2*(q2*q3+q0*q1),   1-2*(q1*q1+q2*q2)]
        ])
        
        # Remap: swap Y and Z for OpenGL
        remap = np.array([
            [1, 0, 0],
            [0, 0, 1],
            [0, 1, 0]
        ])
        r = remap @ r @ remap.T
        
        # Build 4x4 matrix
        result = np.eye(4, dtype=np.float32)
        result[:3, :3] = r
        return result
