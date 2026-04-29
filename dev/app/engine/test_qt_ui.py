import sys
import numpy as np
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QSlider, QLabel, QPushButton, QGroupBox, QFrame)
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QVector3D, QPainterPath

from game import Game, SaveManager
from pool_table import Table, WallSegment
from physics_objects import Ball, Cue
from player_profile import ProfileManager, Profile
from game_rules import RuleSet

class SpinSelector(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(160, 160)
        self.spin_x = 0.0
        self.spin_z = 0.0

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        c = QPointF(80, 80)
        r = 70
        
        # Background
        painter.setBrush(QColor("#2c3e50"))
        painter.setPen(QPen(QColor("#34495e"), 3))
        painter.drawEllipse(c, r, r)
        
        # Crosshair
        painter.setPen(QPen(QColor("#7f8c8d"), 1, Qt.DashLine))
        painter.drawLine(80, 10, 80, 150)
        painter.drawLine(10, 80, 150, 80)
        
        # Spin dot
        dot_x = 80 + (self.spin_x * r)
        dot_z = 80 + (self.spin_z * r)
        painter.setBrush(QColor("#e74c3c"))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(dot_x, dot_z), 8, 8)

    def mousePressEvent(self, event): 
        self.update_spin(event.pos())
        
    def mouseMoveEvent(self, event): 
        self.update_spin(event.pos())
        
    def update_spin(self, pos):
        dx = (pos.x() - 80) / 70.0
        dz = (pos.y() - 80) / 70.0
        if np.sqrt(dx**2 + dz**2) <= 1.0:
            self.spin_x = dx
            self.spin_z = dz
            self.update()

class PoolCanvas(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.p = parent
        self.scale = 500 

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Fill background
        painter.fillRect(self.rect(), QColor("#1a1a2e"))
        
        if not hasattr(self.p, 'table'):
            return

        ox = (self.width() - (self.p.table._width * self.scale)) / 2
        oy = (self.height() - (self.p.table._height * self.scale)) / 2
        painter.translate(ox, oy)

        # Draw Table Cloth
        cloth_color = QColor("#0f5e32")
        painter.setBrush(cloth_color)
        painter.setPen(QPen(QColor("#3e2723"), 20, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawRect(0, 0, self.p.table._width * self.scale, self.p.table._height * self.scale)

        # Draw Pockets (Mockup)
        painter.setBrush(QColor("#111"))
        painter.setPen(Qt.NoPen)
        pocket_radius = 0.05 * self.scale
        pockets = [
            (0, 0), (self.p.table._width/2, -0.02), (self.p.table._width, 0),
            (0, self.p.table._height), (self.p.table._width/2, self.p.table._height+0.02), (self.p.table._width, self.p.table._height)
        ]
        for px, py in pockets:
            painter.drawEllipse(QPointF(px * self.scale, py * self.scale), pocket_radius, pocket_radius)

        # Draw Walls
        painter.setPen(QPen(QColor("#2d8659"), 4))
        for wall in self.p.table._wall_segments:
            p1 = wall._p1 * self.scale
            p2 = wall._p2 * self.scale
            painter.drawLine(QPointF(p1[0], p1[1]), QPointF(p2[0], p2[1]))

        # Draw Aiming Line
        if not self.p.game._is_simulating and not self.p.cue_ball.is_pocketed:
            bp = self.p.cue_ball.position * self.scale
            rd = np.radians(self.p.aim_angle)
            painter.setPen(QPen(QColor(255, 255, 255, 150), 2, Qt.DashLine))
            end_x = bp[0] + np.cos(rd) * 300
            end_y = bp[1] + np.sin(rd) * 300
            painter.drawLine(QPointF(bp[0], bp[1]), QPointF(end_x, end_y))

        # Draw Balls
        for ball in self.p.table._balls:
            if ball.is_pocketed: 
                continue
                
            bx = ball.position[0] * self.scale
            by = ball.position[1] * self.scale
            r = ball.BALL_RADIUS * self.scale
            
            # Base color
            if ball.number == 0:
                base_color = QColor("#ffffff")
            elif ball.number == 1:
                base_color = QColor("#f1c40f") # Yellow
            elif ball.number == 2:
                base_color = QColor("#e74c3c") # Red
            elif ball.number == 3:
                base_color = QColor("#3498db") # Blue
            else:
                base_color = QColor("#9b59b6") # Purple
                
            painter.setBrush(base_color)
            painter.setPen(QPen(QColor("#2c3e50"), 1))
            painter.drawEllipse(QPointF(bx, by), r, r)

            # Visualizing 3D Spin using Orientation Quaternion
            # We draw a few feature points on the sphere to see rotation
            painter.setPen(Qt.NoPen)
            
            # Function to draw a 3D point if it's on the visible hemisphere (z > 0)
            def draw_surface_point(px, py, pz, color, size=3):
                pt = QVector3D(px, py, pz)
                rotated = ball.orientation.rotatedVector(pt)
                if rotated.z() > 0: # Visible
                    painter.setBrush(QColor(color))
                    painter.drawEllipse(QPointF(bx + rotated.x() * r, by + rotated.y() * r), size, size)

            # Top dot (Number)
            draw_surface_point(0, 0, 1, "#000000", 4)
            # Four equator dots to visualize roll
            draw_surface_point(1, 0, 0, "#e74c3c", 2.5)
            draw_surface_point(-1, 0, 0, "#2ecc71", 2.5)
            draw_surface_point(0, 1, 0, "#3498db", 2.5)
            draw_surface_point(0, -1, 0, "#9b59b6", 2.5)
            
            # Subtle highlight for 3D effect
            highlight = QPainterPath()
            highlight.addEllipse(QPointF(bx - r*0.3, by - r*0.3), r*0.4, r*0.4)
            painter.fillPath(highlight, QColor(255, 255, 255, 60))

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pool Engine - UI Test Qt")
        self.resize(1400, 900)
        self.setStyleSheet("""
            QMainWindow { background-color: #0f0f1a; }
            QLabel { color: #ecf0f1; font-family: 'Segoe UI', sans-serif; font-size: 14px; }
            QGroupBox { 
                color: #3498db; 
                font-weight: bold; 
                border: 2px solid #2c3e50; 
                border-radius: 8px; 
                margin-top: 10px; 
                padding-top: 15px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
            QPushButton {
                background-color: #2980b9;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #3498db; }
            QPushButton:pressed { background-color: #2471a3; }
            QPushButton#resetBtn { background-color: #c0392b; }
            QPushButton#resetBtn:hover { background-color: #e74c3c; }
        """)

        # Engine Init
        self.table = Table(width=2.1, height=1.05)
        self.ensure_walls_exist()
        
        self.profile_mgr = ProfileManager()
        self.save_mgr = SaveManager()
        self.rules = RuleSet([Profile("Player 1")], self.table)
        self.game = Game(self.profile_mgr, self.save_mgr, self.rules, self.table)
        self.cue = Cue()

        self.aim_angle = 0.0
        self.shot_power = 2.0

        self.setup_balls()
        self.init_ui()

        # Physics Timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_physics)
        self.timer.start(16)

    def ensure_walls_exist(self):
        w, h = self.table._width, self.table._height
        pts = [np.array([0,0]), np.array([w,0]), np.array([w,h]), np.array([0,h])]
        self.table._wall_segments = [
            WallSegment(pts[0], pts[1]), # Top
            WallSegment(pts[1], pts[2]), # Right
            WallSegment(pts[2], pts[3]), # Bottom
            WallSegment(pts[3], pts[0])  # Left
        ]

    def setup_balls(self):
        # Cue Ball (White)
        self.cue_ball = Ball(0, np.array([0.5, 0.525]))
        # Target Balls (At least 3 balls total requested)
        self.target_1 = Ball(1, np.array([1.5, 0.525]))
        self.target_2 = Ball(2, np.array([1.55, 0.49]))
        self.target_3 = Ball(3, np.array([1.55, 0.56]))
        
        self.table._balls = [self.cue_ball, self.target_1, self.target_2, self.target_3]

    def reset_table(self):
        self.game._is_simulating = False
        self.setup_balls()
        self.canvas.update()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Canvas
        self.canvas = PoolCanvas(self)
        self.canvas.setStyleSheet("background-color: #1a1a2e; border: 2px solid #2c3e50; border-radius: 10px;")
        main_layout.addWidget(self.canvas, stretch=7)

        # Controls
        controls_layout = QVBoxLayout()
        controls_layout.setSpacing(15)

        # Shot Group
        shot_group = QGroupBox("SHOT CONTROLS")
        shot_layout = QVBoxLayout()
        
        self.lbl_power = QLabel(f"Power: {self.shot_power:.1f} m/s")
        self.sld_power = QSlider(Qt.Horizontal)
        self.sld_power.setRange(1, 50) # 0.1 to 5.0
        self.sld_power.setValue(int(self.shot_power * 10))
        self.sld_power.valueChanged.connect(self.sync_params)
        
        self.lbl_angle = QLabel(f"Angle: {self.aim_angle}°")
        self.sld_angle = QSlider(Qt.Horizontal)
        self.sld_angle.setRange(0, 359)
        self.sld_angle.setValue(0)
        self.sld_angle.valueChanged.connect(self.sync_params)

        shot_layout.addWidget(self.lbl_power)
        shot_layout.addWidget(self.sld_power)
        shot_layout.addWidget(self.lbl_angle)
        shot_layout.addWidget(self.sld_angle)
        shot_group.setLayout(shot_layout)

        # Spin Group
        spin_group = QGroupBox("SPIN SELECTOR")
        spin_layout = QVBoxLayout()
        self.spin_ui = SpinSelector()
        spin_layout.addWidget(self.spin_ui, alignment=Qt.AlignCenter)
        spin_group.setLayout(spin_layout)

        # Actions
        actions_group = QGroupBox("ACTIONS")
        actions_layout = QVBoxLayout()
        
        self.btn_shoot = QPushButton("TAKE SHOT")
        self.btn_shoot.setFixedHeight(50)
        self.btn_shoot.setStyleSheet("background-color: #27ae60; font-size: 16px;")
        self.btn_shoot.clicked.connect(self.execute_shot)

        self.btn_second_shot = QPushButton("SECOND SHOT (SAME POS)")
        self.btn_second_shot.clicked.connect(self.execute_shot)
        
        self.btn_reset = QPushButton("RESET TABLE")
        self.btn_reset.setObjectName("resetBtn")
        self.btn_reset.clicked.connect(self.reset_table)

        actions_layout.addWidget(self.btn_shoot)
        actions_layout.addWidget(self.btn_second_shot)
        actions_layout.addWidget(self.btn_reset)
        actions_group.setLayout(actions_layout)

        # Info Group
        info_group = QGroupBox("STATUS")
        info_layout = QVBoxLayout()
        self.lbl_status = QLabel("Ready")
        self.lbl_status.setStyleSheet("color: #2ecc71; font-weight: bold; font-size: 16px;")
        info_layout.addWidget(self.lbl_status)
        info_group.setLayout(info_layout)

        controls_layout.addWidget(shot_group)
        controls_layout.addWidget(spin_group)
        controls_layout.addWidget(actions_group)
        controls_layout.addWidget(info_group)
        controls_layout.addStretch()

        controls_widget = QWidget()
        controls_widget.setLayout(controls_layout)
        controls_widget.setFixedWidth(350)
        main_layout.addWidget(controls_widget, stretch=2)

    def sync_params(self):
        self.shot_power = self.sld_power.value() / 10.0
        self.aim_angle = self.sld_angle.value()
        self.lbl_power.setText(f"Power: {self.shot_power:.1f} m/s")
        self.lbl_angle.setText(f"Angle: {self.aim_angle}°")
        if not self.game._is_simulating:
            self.canvas.update()

    def execute_shot(self):
        if not self.game._is_simulating:
            if self.cue_ball.is_pocketed:
                self.lbl_status.setText("Cue ball pocketed! Reset table.")
                self.lbl_status.setStyleSheet("color: #e74c3c;")
                return

            rad = np.radians(self.aim_angle)
            direction = np.array([np.cos(rad), np.sin(rad)])
            self.cue.power = self.shot_power
            self.cue.orientation = direction
            self.cue.hit_offset = np.array([self.spin_ui.spin_x, self.spin_ui.spin_z])
            
            self.cue.strike(self.cue_ball)
            self.game._is_simulating = True
            
            self.lbl_status.setText("Simulating...")
            self.lbl_status.setStyleSheet("color: #f39c12;")
            self.btn_shoot.setEnabled(False)

    def update_physics(self):
        if self.game._is_simulating:
            # Physics step
            self.game.update(0.016) 
            self.canvas.update()
            
            if self.table.all_balls_stopped():
                self.game._is_simulating = False
                self.lbl_status.setText("Ready for Next Shot")
                self.lbl_status.setStyleSheet("color: #2ecc71;")
                self.btn_shoot.setEnabled(True)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
