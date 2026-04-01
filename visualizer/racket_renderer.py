"""3D badminton racket renderer using PyOpenGL."""
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math


class RacketRenderer:
    def __init__(self, width=800, height=600):
        """Initialize Pygame and OpenGL."""
        pygame.init()
        pygame.display.set_mode((width, height), DOUBLEBUF | OPENGL)
        pygame.display.set_caption("Badminton Racket IMU Visualizer")
        
        self.width = width
        self.height = height
        
        self._setup_opengl()
    
    def _setup_opengl(self):
        """Configure OpenGL settings."""
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        # Light position
        glLightfv(GL_LIGHT0, GL_POSITION, [5, 5, 5, 1])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.3, 0.3, 0.3, 1])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.8, 0.8, 0.8, 1])
        
        # Perspective
        glMatrixMode(GL_PROJECTION)
        gluPerspective(45, self.width/self.height, 0.1, 50.0)
        glMatrixMode(GL_MODELVIEW)
        
        # Background color
        glClearColor(0.1, 0.1, 0.15, 1.0)
    
    def _draw_cylinder(self, radius, height, slices=16):
        """Draw a cylinder along Z axis."""
        quad = gluNewQuadric()
        gluQuadricNormals(quad, GLU_SMOOTH)
        
        # Cylinder body
        gluCylinder(quad, radius, radius, height, slices, 1)
        
        # Bottom cap
        glPushMatrix()
        glRotatef(180, 1, 0, 0)
        gluDisk(quad, 0, radius, slices, 1)
        glPopMatrix()
        
        # Top cap
        glPushMatrix()
        glTranslatef(0, 0, height)
        gluDisk(quad, 0, radius, slices, 1)
        glPopMatrix()
        
        gluDeleteQuadric(quad)
    
    def _draw_ellipse_ring(self, rx, ry, tube_radius, segments=32):
        """Draw a 3D elliptical tube (racket head frame)."""
        tube_segments = 8
        
        for i in range(segments):
            angle1 = 2 * math.pi * i / segments
            angle2 = 2 * math.pi * (i + 1) / segments
            
            # Center points on ellipse
            cx1 = rx * math.cos(angle1)
            cy1 = ry * math.sin(angle1)
            cx2 = rx * math.cos(angle2)
            cy2 = ry * math.sin(angle2)
            
            # Normal direction (tangent to ellipse)
            nx1 = math.cos(angle1)
            ny1 = math.sin(angle1) * rx / ry
            nx2 = math.cos(angle2)
            ny2 = math.sin(angle2) * rx / ry
            
            glBegin(GL_QUAD_STRIP)
            for j in range(tube_segments + 1):
                tube_angle = 2 * math.pi * j / tube_segments
                
                # First vertex
                ox1 = tube_radius * math.cos(tube_angle) * nx1
                oy1 = tube_radius * math.cos(tube_angle) * ny1
                oz1 = tube_radius * math.sin(tube_angle)
                glNormal3f(math.cos(tube_angle) * nx1, math.cos(tube_angle) * ny1, math.sin(tube_angle))
                glVertex3f(cx1 + ox1, cy1 + oy1, oz1)
                
                # Second vertex
                ox2 = tube_radius * math.cos(tube_angle) * nx2
                oy2 = tube_radius * math.cos(tube_angle) * ny2
                oz2 = tube_radius * math.sin(tube_angle)
                glNormal3f(math.cos(tube_angle) * nx2, math.cos(tube_angle) * ny2, math.sin(tube_angle))
                glVertex3f(cx2 + ox2, cy2 + oy2, oz2)
            glEnd()
    
    def _draw_strings(self, rx, ry, num_strings=8):
        """Draw racket strings."""
        glColor3f(0.9, 0.9, 0.9)
        glLineWidth(1.0)
        
        # Horizontal strings
        glBegin(GL_LINES)
        for i in range(num_strings):
            t = -1 + 2 * (i + 1) / (num_strings + 1)
            y = t * ry * 0.85
            x_range = rx * 0.85 * math.sqrt(max(0, 1 - (y/(ry*0.85))**2))
            glVertex3f(-x_range, y, 0)
            glVertex3f(x_range, y, 0)
        glEnd()
        
        # Vertical strings
        glBegin(GL_LINES)
        for i in range(num_strings):
            t = -1 + 2 * (i + 1) / (num_strings + 1)
            x = t * rx * 0.85
            y_range = ry * 0.85 * math.sqrt(max(0, 1 - (x/(rx*0.85))**2))
            glVertex3f(x, -y_range, 0)
            glVertex3f(x, y_range, 0)
        glEnd()
    
    def _draw_racket(self):
        """Draw the complete racket model."""
        # Handle (dark brown) - pointing down from origin
        glColor3f(0.4, 0.2, 0.1)
        glPushMatrix()
        glTranslatef(0, -2.0, 0)
        glRotatef(-90, 1, 0, 0)
        self._draw_cylinder(0.15, 2.0)
        glPopMatrix()
        
        # Shaft (lighter) - from origin going up
        glColor3f(0.5, 0.5, 0.5)
        glPushMatrix()
        glRotatef(-90, 1, 0, 0)
        self._draw_cylinder(0.08, 2.5)
        glPopMatrix()
        
        # Head frame (colored) - at top of shaft, rotated 90° yaw
        glColor3f(0.2, 0.6, 0.9)
        glPushMatrix()
        glTranslatef(0, 3.8, 0)
        glRotatef(90, 0, 1, 0)  # 90° yaw rotation
        self._draw_ellipse_ring(1.0, 1.3, 0.08)
        
        # Strings
        self._draw_strings(1.0, 1.3)
        glPopMatrix()
    
    def _draw_axes(self, length=1.5):
        """Draw reference axes."""
        glDisable(GL_LIGHTING)
        glLineWidth(2.0)
        
        glBegin(GL_LINES)
        # X axis (red)
        glColor3f(1, 0, 0)
        glVertex3f(0, 0, 0)
        glVertex3f(length, 0, 0)
        # Y axis (green)
        glColor3f(0, 1, 0)
        glVertex3f(0, 0, 0)
        glVertex3f(0, length, 0)
        # Z axis (blue)
        glColor3f(0, 0, 1)
        glVertex3f(0, 0, 0)
        glVertex3f(0, 0, length)
        glEnd()
        
        glEnable(GL_LIGHTING)
    
    def render(self, rotation_matrix):
        """
        Render frame with given rotation.
        
        Args:
            rotation_matrix: 4x4 numpy array rotation matrix
        """
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # Camera position
        glTranslatef(0, -1.5, -12)
        
        # Draw reference axes (fixed)
        self._draw_axes()
        
        # Apply rotation
        glMultMatrixf(rotation_matrix.T.flatten())
        
        # Draw racket
        self._draw_racket()
        
        pygame.display.flip()
    
    def handle_events(self):
        """
        Handle Pygame events.
        
        Returns:
            'quit' if should quit, 'reset' if reset pressed, None otherwise
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return 'quit'
                if event.key == pygame.K_r:
                    return 'reset'
        return None
    
    def cleanup(self):
        """Clean up Pygame."""
        pygame.quit()
