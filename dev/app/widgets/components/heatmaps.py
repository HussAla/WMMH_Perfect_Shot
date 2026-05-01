import sys
import random
import numpy as np
from typing import override

from PySide6.QtCore import Qt, QMargins
from PySide6.QtGui import QImage, QPixmap, QPainter, QPaintEvent, QColor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QHBoxLayout, QSlider, QCheckBox, QLabel
)

class QCollisionHeatmap(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        from __feature__ import snake_case, true_property # pyright: ignore
        
        self.__raw_data: list[dict] = []
        self.__grid_w = 12
        self.__grid_h = 6
        
        self.__render_ui()
        self.__init_dummy_data()

    def __render_ui(self):
        from __feature__ import snake_case, true_property # pyright: ignore
        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(15, 15, 15, 15)
        self.__main_layout.spacing = 20

        self.__view = QHeatmapView(self)
        self.__main_layout.add_widget(self.__view, 1)

        self.__controls_layout = QVBoxLayout()
        
        self.__time_label = QLabel("time lapse", self)
        self.__time_label.style_sheet = "color: white; font-weight: bold;"
        
        self.__time_slider = QSlider(Qt.Orientation.Horizontal, self)
        self.__time_slider.minimum = 0
        self.__time_slider.maximum = 5000
        self.__time_slider.value = 5000
        
        self.__time_val_display = QLabel(f"{self.__time_slider.value} ms", self)
        self.__time_val_display.style_sheet = "color: #aaaaaa;"

        self.__check_layout = QHBoxLayout()
        self.__show_balls = QCheckBox("Billes", self)
        self.__show_walls = QCheckBox("Murs", self)
        self.__show_balls.checked = True
        self.__show_walls.checked = True
        self.__show_balls.style_sheet = "color: white;"
        self.__show_walls.style_sheet = "color: white;"
        
        self.__check_layout.add_widget(self.__show_balls)
        self.__check_layout.add_widget(self.__show_walls)
        self.__check_layout.add_stretch()

        self.__controls_layout.add_widget(self.__time_label)
        self.__controls_layout.add_widget(self.__time_slider)
        self.__controls_layout.add_widget(self.__time_val_display)
        self.__controls_layout.add_layout(self.__check_layout)
        
        self.__main_layout.add_layout(self.__controls_layout)

        self.__time_slider.valueChanged.connect(self.__on_filters_changed)
        self.__show_balls.stateChanged.connect(self.__on_filters_changed)
        self.__show_walls.stateChanged.connect(self.__on_filters_changed)

    def set_data(self, data: list[dict]):
        from __feature__ import snake_case, true_property # pyright: ignore
        self.__raw_data = data
        self.__update_display()

    def __on_filters_changed(self, *args):
        from __feature__ import snake_case, true_property # pyright: ignore
        self.__time_val_display.text = f"{self.__time_slider.value} ms"
        self.__update_display()

    def __update_display(self):
        from __feature__ import snake_case, true_property # pyright: ignore
        limit = self.__time_slider.value
        balls_on = self.__show_balls.checked
        walls_on = self.__show_walls.checked
        
        filtered = [
            d for d in self.__raw_data 
            if d["time_of_collision"] <= limit and 
            ((d["other_object"] == "Ball" and balls_on) or 
             (d["other_object"] == "WallSegment" and walls_on))
        ]

        if not filtered:
            self.__view.update_pixmap(None)
            return

        x = [d["position"][0] for d in filtered]
        y = [d["position"][1] for d in filtered]
        
        matrix, _, _ = np.histogram2d(
            y, x, bins=[self.__grid_h, self.__grid_w], range=[[0.0, 1.0], [0.0, 1.0]]
        )

        pixmap = self.__matrix_to_pixmap(matrix)
        self.__view.update_pixmap(pixmap)

    def __get_color(self, intensity: float) -> QColor:
        if intensity == 0:
            return QColor(0, 0, 0, 0)
            
        a = int(120 + 135 * intensity) 
        
        if intensity < 0.10: 
            t = intensity / 0.10
            r = int(65 * (1 - t))               
            g = int(105 + 150 * t)              
            b = int(225 + 30 * t)               
            
        elif intensity < 0.35: 
            t = (intensity - 0.10) / 0.25
            r = int(255 * t)
            g = 255
            b = int(255 * (1 - t))
            
        else: 
            t = (intensity - 0.35) / 0.65
            r = 255
            g = int(255 * (1 - t))
            b = 0
            
        return QColor(max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), a)
            
        return QColor(r, g, b, a)

    def __matrix_to_pixmap(self, matrix: np.ndarray) -> QPixmap:
        
        from __feature__ import snake_case, true_property # pyright: ignore
        img = QImage(self.__grid_w, self.__grid_h, QImage.Format.Format_ARGB32)
        img.fill(Qt.GlobalColor.transparent)
        
        max_val = matrix.max()
        if max_val == 0: return QPixmap.from_image(img)

        for row in range(self.__grid_h):
            for col in range(self.__grid_w):
                val = matrix[row, col]
                if val > 0:
                    intensity = np.sqrt(val / max_val)
                    
                    color = self.__get_color(intensity)
                    img.set_pixel_color(col, row, color)
        
        return QPixmap.from_image(img)

    def __init_dummy_data(self):
        """
        Données 100% hardcodées simulant la réception d'un JSON du moteur de jeu.
        """
        test_data = [
            # --- 1. LA CASSE (0 à 300ms) : Forte concentration autour de X=0.75, Y=0.5 ---
            {"other_object": "Ball", "position": [0.75, 0.50], "time_of_collision": 10},
            {"other_object": "Ball", "position": [0.76, 0.52], "time_of_collision": 45},
            {"other_object": "Ball", "position": [0.74, 0.48], "time_of_collision": 55},
            {"other_object": "Ball", "position": [0.77, 0.55], "time_of_collision": 80},
            {"other_object": "Ball", "position": [0.73, 0.45], "time_of_collision": 95},
            {"other_object": "Ball", "position": [0.78, 0.51], "time_of_collision": 110},
            {"other_object": "Ball", "position": [0.72, 0.49], "time_of_collision": 125},
            {"other_object": "Ball", "position": [0.75, 0.58], "time_of_collision": 150},
            {"other_object": "Ball", "position": [0.79, 0.42], "time_of_collision": 180},
            {"other_object": "Ball", "position": [0.71, 0.56], "time_of_collision": 210},
            {"other_object": "Ball", "position": [0.80, 0.53], "time_of_collision": 240},
            {"other_object": "Ball", "position": [0.70, 0.47], "time_of_collision": 270},
            {"other_object": "Ball", "position": [0.76, 0.49], "time_of_collision": 285},
            {"other_object": "Ball", "position": [0.74, 0.51], "time_of_collision": 295},

            # --- 2. LES POCHES (500 à 5000ms) : Collisions dans les 6 trous ---
            # Poche Haut-Gauche
            {"other_object": "WallSegment", "position": [0.02, 0.03], "time_of_collision": 600},
            {"other_object": "Ball", "position": [0.03, 0.05], "time_of_collision": 610},
            {"other_object": "WallSegment", "position": [0.01, 0.04], "time_of_collision": 1200},
            # Poche Haut-Milieu
            {"other_object": "WallSegment", "position": [0.49, 0.02], "time_of_collision": 1500},
            {"other_object": "WallSegment", "position": [0.51, 0.01], "time_of_collision": 2300},
            {"other_object": "Ball", "position": [0.50, 0.03], "time_of_collision": 2350},
            # Poche Haut-Droite
            {"other_object": "WallSegment", "position": [0.98, 0.05], "time_of_collision": 800},
            {"other_object": "Ball", "position": [0.97, 0.03], "time_of_collision": 3100},
            {"other_object": "WallSegment", "position": [0.99, 0.04], "time_of_collision": 3150},
            # Poche Bas-Gauche
            {"other_object": "WallSegment", "position": [0.02, 0.97], "time_of_collision": 950},
            {"other_object": "Ball", "position": [0.03, 0.95], "time_of_collision": 1800},
            {"other_object": "WallSegment", "position": [0.01, 0.96], "time_of_collision": 4200},
            # Poche Bas-Milieu
            {"other_object": "WallSegment", "position": [0.49, 0.98], "time_of_collision": 2100},
            {"other_object": "Ball", "position": [0.51, 0.99], "time_of_collision": 2150},
            {"other_object": "WallSegment", "position": [0.50, 0.97], "time_of_collision": 3600},
            # Poche Bas-Droite
            {"other_object": "WallSegment", "position": [0.98, 0.95], "time_of_collision": 1400},
            {"other_object": "WallSegment", "position": [0.97, 0.97], "time_of_collision": 2700},
            {"other_object": "Ball", "position": [0.99, 0.96], "time_of_collision": 4800},

            # --- 3. LES BANDES : Rebonds sur les bords ---
            # Bandes Hautes (Y proche de 0)
            {"other_object": "WallSegment", "position": [0.25, 0.01], "time_of_collision": 750},
            {"other_object": "WallSegment", "position": [0.75, 0.02], "time_of_collision": 1100},
            {"other_object": "WallSegment", "position": [0.35, 0.01], "time_of_collision": 2400},
            {"other_object": "WallSegment", "position": [0.85, 0.01], "time_of_collision": 3300},
            # Bandes Basses (Y proche de 1)
            {"other_object": "WallSegment", "position": [0.20, 0.99], "time_of_collision": 1300},
            {"other_object": "WallSegment", "position": [0.65, 0.98], "time_of_collision": 1900},
            {"other_object": "WallSegment", "position": [0.40, 0.99], "time_of_collision": 2800},
            {"other_object": "WallSegment", "position": [0.80, 0.99], "time_of_collision": 4100},
            # Bandes Gauche (X proche de 0)
            {"other_object": "WallSegment", "position": [0.01, 0.30], "time_of_collision": 1600},
            {"other_object": "WallSegment", "position": [0.02, 0.70], "time_of_collision": 2900},
            {"other_object": "WallSegment", "position": [0.01, 0.50], "time_of_collision": 4500},
            # Bandes Droite (X proche de 1)
            {"other_object": "WallSegment", "position": [0.99, 0.25], "time_of_collision": 850},
            {"other_object": "WallSegment", "position": [0.98, 0.80], "time_of_collision": 2200},
            {"other_object": "WallSegment", "position": [0.99, 0.45], "time_of_collision": 3700},

            # --- 4. LE JEU GÉNÉRAL : Collisions éparpillées sur la table ---
            {"other_object": "Ball", "position": [0.30, 0.40], "time_of_collision": 1000},
            {"other_object": "Ball", "position": [0.60, 0.70], "time_of_collision": 1750},
            {"other_object": "Ball", "position": [0.20, 0.80], "time_of_collision": 2050},
            {"other_object": "Ball", "position": [0.40, 0.20], "time_of_collision": 2600},
            {"other_object": "Ball", "position": [0.80, 0.30], "time_of_collision": 3200},
            {"other_object": "Ball", "position": [0.15, 0.50], "time_of_collision": 3900},
            {"other_object": "Ball", "position": [0.65, 0.85], "time_of_collision": 4400},
            {"other_object": "Ball", "position": [0.55, 0.45], "time_of_collision": 4900},
        ]
        
        # Envoi des données au widget
        self.set_data(test_data)

class QHeatmapView(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        from __feature__ import snake_case, true_property # pyright: ignore
        self.__pixmap: QPixmap | None = None
        self.minimum_height = 300

    def update_pixmap(self, pixmap: QPixmap | None):
        self.__pixmap = pixmap
        self.update()

    @override
    def paint_event(self, event: QPaintEvent):
        from __feature__ import snake_case, true_property # pyright: ignore
        painter = QPainter(self)
        
        painter.fill_rect(self.rect, QColor("#0d3b0d"))

        if self.__pixmap:
            painter.set_render_hint(QPainter.RenderHint.SmoothPixmapTransform)
            painter.draw_pixmap(self.rect, self.__pixmap)
        
        painter.end()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    win = QMainWindow()
    win.setWindowTitle("Analyse des Collisions - Billard")
    win.setStyleSheet("background-color: #121212;")
    heatmap = QCollisionHeatmap()
    win.set_central_widget(heatmap)
    
    win.show()
    sys.exit(app.exec())