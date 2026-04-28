import sys
import numpy as np
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QSlider, QLabel, QPushButton, QGroupBox, QFrame)
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QFont

# Imports de tes modules (assure-toi qu'ils sont dans le même dossier)
from game import Game, SaveManager
from pool_table import Table, WallSegment
from physics_objects import Ball, Cue
from player_profile import ProfileManager, Profile
from game_rules import RuleSet

class BilliardVisualizer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Le Coup Parfait - Simulateur de Physique")
        self.resize(1300, 850)

        # 1. INITIALISATION DU MOTEUR
        self.table = Table(width=2.1, height=1.05)
        self.ensure_walls_exist() # Correction cruciale pour les bords
        
        self.profile_mgr = ProfileManager()
        self.save_mgr = SaveManager()
        
        players_list = self.profile_mgr.profiles
        if not players_list or not isinstance(players_list, list):
            players_list = [Profile("Joueur 1")]

        self.rules = RuleSet(players_list, self.table)
        self.game = Game(self.profile_mgr, self.save_mgr, self.rules, self.table)
        self.cue = Cue()

        # Placement des billes
        self.cue_ball = Ball(0, np.array([0.5, 0.525]))
        self.target_ball = Ball(1, np.array([1.5, 0.525]))
        self.table._balls = [self.cue_ball, self.target_ball]

        # 2. PARAMÈTRES DE TIR
        self.aim_angle = 0.0
        self.shot_power = 5.0
        self.spin_x = 0.0 
        self.spin_z = 0.0 

        self.init_ui()

        # 3. BOUCLE DE SIMULATION
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_physics)
        self.timer.start(16)

    def ensure_walls_exist(self):
        """Garantit que la table a des segments de murs pour les collisions."""
        if not hasattr(self.table, '_wall_segments') or len(self.table._wall_segments) == 0:
            w, h = self.table._width, self.table._height
            # Création des 4 murs extérieurs
            pts = [np.array([0,0]), np.array([w,0]), np.array([w,h]), np.array([0,h])]
            self.table._wall_segments = [
                WallSegment(pts[0], pts[1]), # Haut
                WallSegment(pts[1], pts[2]), # Droite
                WallSegment(pts[2], pts[3]), # Bas
                WallSegment(pts[3], pts[0])  # Gauche
            ]

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        self.canvas = TableCanvas(self)
        main_layout.addWidget(self.canvas, stretch=4)

        controls = QVBoxLayout()
        
        # Groupe Tir
        shot_box = QGroupBox("Configuration du Tir")
        shot_layout = QVBoxLayout()
        self.lbl_power = QLabel(f"Vitesse: {self.shot_power} m/s")
        self.sld_power = QSlider(Qt.Horizontal)
        self.sld_power.setRange(0, 150)
        self.sld_power.setValue(50)
        self.sld_power.valueChanged.connect(self.sync_params)
        
        self.lbl_angle = QLabel(f"Angle: {self.aim_angle}°")
        self.sld_angle = QSlider(Qt.Horizontal)
        self.sld_angle.setRange(0, 359)
        self.sld_angle.valueChanged.connect(self.sync_params)

        btn_shoot = QPushButton("TIRER")
        btn_shoot.setFixedHeight(60)
        btn_shoot.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; font-size: 16px;")
        btn_shoot.clicked.connect(self.execute_shot)

        shot_layout.addWidget(self.lbl_power)
        shot_layout.addWidget(self.sld_power)
        shot_layout.addWidget(self.lbl_angle)
        shot_layout.addWidget(self.sld_angle)
        shot_layout.addWidget(btn_shoot)
        shot_box.setLayout(shot_layout)

        # Groupe Spin
        spin_box = QGroupBox("Effet (Spin / English)")
        spin_layout = QVBoxLayout()
        self.spin_ui = SpinSelector(self)
        spin_layout.addWidget(self.spin_ui)
        spin_box.setLayout(spin_layout)

        controls.addWidget(shot_box)
        controls.addWidget(spin_box)
        controls.addStretch()
        main_layout.addLayout(controls, stretch=1)

    def sync_params(self):
        self.shot_power = self.sld_power.value() / 10.0
        self.aim_angle = self.sld_angle.value()
        self.lbl_power.setText(f"Vitesse: {self.shot_power:.1f} m/s")
        self.lbl_angle.setText(f"Angle: {self.aim_angle}°")
        self.canvas.update()

    def execute_shot(self):
        if not self.game._is_simulating:
            rad = np.radians(self.aim_angle)
            direction = np.array([np.cos(rad), np.sin(rad)])
            self.cue.power = self.shot_power
            self.cue.orientation = direction
            self.cue.hit_offset = np.array([self.spin_x, self.spin_z])
            self.cue.strike(self.cue_ball)
            self.game._is_simulating = True

    def update_physics(self):
        if self.game._is_simulating:
            # Cette méthode appelle Table.update qui gère collisions et friction
            self.game.update(0.016) 
            self.canvas.update()
            if self.table.all_balls_stopped():
                self.game._is_simulating = False

class TableCanvas(QFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.p = parent
        self.scale = 500 

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        ox = (self.width() - (self.p.table._width * self.scale)) / 2
        oy = (self.height() - (self.p.table._height * self.scale)) / 2
        painter.translate(ox, oy)

        # 1. Tapis
        painter.setBrush(QColor("#0e4d2a"))
        painter.setPen(QPen(QColor("#4e342e"), 15))
        painter.drawRect(0, 0, self.p.table._width * self.scale, self.p.table._height * self.scale)

        # 2. Visualisation des murs (Debug visuel)
        painter.setPen(QPen(Qt.red, 2))
        for wall in self.p.table._wall_segments:
            p1, p2 = wall._p1 * self.scale, wall._p2 * self.scale
            painter.drawLine(QPointF(p1[0], p1[1]), QPointF(p2[0], p2[1]))

        # 3. Visée
        if not self.p.game._is_simulating:
            bp = self.p.cue_ball.position * self.scale
            rd = np.radians(self.p.aim_angle)
            painter.setPen(QPen(Qt.white, 1, Qt.DashLine))
            painter.drawLine(QPointF(bp[0], bp[1]), QPointF(bp[0]+np.cos(rd)*150, bp[1]+np.sin(rd)*150))

        # 4. Billes
        for ball in self.p.table._balls:
            if ball.is_pocketed: continue
            bx, by = ball.position * self.scale
            r = ball.BALL_RADIUS * self.scale
            painter.setBrush(Qt.white if ball.number == 0 else QColor("#fbc02d"))
            painter.setPen(QPen(Qt.black, 1))
            painter.drawEllipse(QPointF(bx, by), r, r)

class SpinSelector(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.p = parent
        self.setFixedSize(160, 160)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        c = QPointF(80, 80)
        r = 70
        painter.setBrush(Qt.white)
        painter.setPen(QPen(Qt.black, 2))
        painter.drawEllipse(c, r, r)
        painter.setPen(QPen(QColor("#eee"), 1))
        painter.drawLine(80, 10, 80, 150); painter.drawLine(10, 80, 150, 80)
        dot_x, dot_z = 80 + (self.p.spin_x * r), 80 + (self.p.spin_z * r)
        painter.setBrush(Qt.red)
        painter.drawEllipse(QPointF(dot_x, dot_z), 5, 5)

    def mousePressEvent(self, event): self.update_spin(event.pos())
    def mouseMoveEvent(self, event): self.update_spin(event.pos())
    def update_spin(self, pos):
        dx, dz = (pos.x()-80)/70.0, (pos.y()-80)/70.0
        if np.sqrt(dx**2 + dz**2) <= 1.0:
            self.p.spin_x, self.p.spin_z = dx, dz
            self.update()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BilliardVisualizer()
    window.show()
    sys.exit(app.exec())


    # PROBLEMS WITH PHYSICS : Doesn't seem to be friction with table, doesn't seem to have energy transfer, balls don't slow down, 
        # when touching walls if under a certain speed just stops, ball doesn't veer like it should with the spin

    # WHAT WORKS : Collision detection and handling -> Collisions with walls or balls are detected and they bounce away from eachother,
        # but it doesn't seem like there is spin, energy transfer or friction.

    # à cause du code de mick?? Refaire tout à partir du dernier commit et refaire t_o_i ou autre méthode réaliste from scratch?9