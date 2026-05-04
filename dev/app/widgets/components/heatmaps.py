import sys
import random
import numpy as np
from cv2 import resize, GaussianBlur, normalize, INTER_LINEAR, NORM_MINMAX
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
        self.__grid_w = 120
        self.__grid_h = 60
        
        self.__render_ui()
        self.__init_dynamic_data()

    def __render_ui(self):
        from __feature__ import snake_case, true_property # pyright: ignore
        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(15, 15, 15, 15)
        self.__main_layout.spacing = 20

        self.__view = QHeatmapView(self)
        self.__main_layout.add_widget(self.__view, 1)

        self.__controls_layout = QVBoxLayout()
        
        self.__time_label = QLabel("Time Lapse", self)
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
        self.__show_pockets = QCheckBox("Poches", self)
        self.__show_balls.checked = True
        self.__show_walls.checked = True
        self.__show_pockets.checked = True
        self.__show_balls.style_sheet = "color: white;"
        self.__show_walls.style_sheet = "color: white;"
        self.__show_pockets.style_sheet = "color: white;"
        
        self.__check_layout.add_widget(self.__show_balls)
        self.__check_layout.add_widget(self.__show_walls)
        self.__check_layout.add_widget(self.__show_pockets)
        self.__check_layout.add_stretch()

        self.__controls_layout.add_widget(self.__time_label)
        self.__controls_layout.add_widget(self.__time_slider)
        self.__controls_layout.add_widget(self.__time_val_display)
        self.__controls_layout.add_layout(self.__check_layout)
        
        self.__main_layout.add_layout(self.__controls_layout)

        self.__time_slider.valueChanged.connect(self.__on_filters_changed)
        self.__show_balls.stateChanged.connect(self.__on_filters_changed)
        self.__show_walls.stateChanged.connect(self.__on_filters_changed)
        self.__show_pockets.stateChanged.connect(self.__on_filters_changed)

    def set_data(self, data: list[dict]):
        self.__raw_data = data
        self.__update_display()

    def __on_filters_changed(self):
        from __feature__ import snake_case, true_property # pyright: ignore
        self.__time_val_display.text = f"{self.__time_slider.value} ms"
        self.__update_display()

    def __update_display(self):
        from __feature__ import snake_case, true_property # pyright: ignore
        limit = self.__time_slider.value
        balls_on = self.__show_balls.checked
        walls_on = self.__show_walls.checked
        pockets_on = self.__show_pockets.checked
        
        filtered = [
            d for d in self.__raw_data 
            if d["time_of_collision"] <= limit and 
            ((d["other_object"] == "Ball" and balls_on) or 
             (d["other_object"] == "WallSegment" and walls_on) or
             (d["other_object"] == "Pocket" and pockets_on))
        ]

        if not filtered:
            self.__view.update_pixmap(None)
            return

        x = [d["position"][0] for d in filtered]
        y = [d["position"][1] for d in filtered]
        
        matrix, _, _ = np.histogram2d(
            y, x, bins=[self.__grid_h, self.__grid_w], range=[[0.0, 1.0], [0.0, 1.0]]
        )
        matrix = matrix.astype(np.float32)
        matrix = GaussianBlur(matrix, (0,0), 2)
        matrix = resize(matrix, None, fx=2.5, fy=2.5, interpolation=INTER_LINEAR)

        pixmap = self.__matrix_to_pixmap(matrix)
        self.__view.update_pixmap(pixmap)

    def __get_color(self, intensity: float) -> QColor:
        if intensity < 0.01:
            return QColor(0, 0, 0, 0)
            
        alpha = int(100 + 155 * intensity) 
        
        if intensity < 0.2: 
            t = intensity / 0.2
            r, g, b = 0, int(255 * t), 255
        elif intensity < 0.5: 
            t = (intensity - 0.2) / 0.3
            r, g, b = int(255 * t), 255, int(255 * (1 - t))
        else: 
            t = (intensity - 0.5) / 0.5
            r, g, b = 255, int(255 * (1 - t)), 0
            
        return QColor(r, g, b, alpha)

    def __matrix_to_pixmap(self, matrix: np.ndarray) -> QPixmap:
        from __feature__ import snake_case, true_property # pyright: ignore
        h, w = matrix.shape
        img = QImage(w, h, QImage.Format.Format_ARGB32)
        img.fill(Qt.GlobalColor.transparent)
        
        matrix = normalize(matrix, None, 0, 1.0, NORM_MINMAX)
        max_val = 1.0

        for row in range(h):
            for col in range(w):
                val = matrix[row, col]
                if val > 0:
                    intensity = val / max_val
                    color = self.__get_color(intensity)
                    img.set_pixel_color(col, row, color)
        
        return QPixmap.from_image(img)

    def __init_dynamic_data(self):
        data = []
        
        # 1. Balle-Balle (Casse)
        for _ in range(30):
            data.append({
                "other_object": "Ball",
                "position": [random.normalvariate(0.75, 0.05), random.normalvariate(0.5, 0.1)],
                "time_of_collision": random.randint(0, 200)
            })

        # 2. Balle-Mur (Bandes)
        for _ in range(60):
            side = random.choice(['top', 'bottom', 'left', 'right'])
            if side == 'top':    pos = [random.random(), 0.0]
            elif side == 'bottom': pos = [random.random(), 1.0]
            elif side == 'left':   pos = [0.0, random.random()]
            else:                  pos = [1.0, random.random()]
            data.append({
                "other_object": "WallSegment",
                "position": pos,
                "time_of_collision": random.randint(100, 5000)
            })

        # 3. Balle-Poche (6 points clés)
        pockets = [[0,0], [0.5,0], [1,0], [0,1], [0.5,1], [1,1]]
        for _ in range(50):
            p = random.choice(pockets)
            # On simule une petite dispersion autour de l'entrée de la poche
            data.append({
                "other_object": "Pocket", # Identifiant corrigé
                "position": [p[0] + random.uniform(-0.02, 0.02), p[1] + random.uniform(-0.02, 0.02)],
                "time_of_collision": random.randint(500, 5000)
            })

        for d in data:
            d["position"] = [max(0, min(1, x)) for x in d["position"]]
            
        self.set_data(data)

class QHeatmapView(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        from __feature__ import snake_case, true_property # pyright: ignore
        self.__pixmap: QPixmap | None = None
        self.minimum_height = 400

    def update_pixmap(self, pixmap: QPixmap | None):
        self.__pixmap = pixmap
        self.update()

    @override
    def paint_event(self, event: QPaintEvent):
        from __feature__ import snake_case, true_property # pyright: ignore
        painter = QPainter(self)
        
        painter.fill_rect(self.rect, QColor("#0a2e0a"))

        if self.__pixmap:
            painter.set_render_hint(QPainter.RenderHint.SmoothPixmapTransform)
            painter.draw_pixmap(self.rect, self.__pixmap)
        
        painter.end()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = QMainWindow()
    win.setWindowTitle("Heatmap Dynamique - Billard")
    win.resize(900, 600)
    win.style_sheet = "background-color: #121212;"
    heatmap = QCollisionHeatmap()
    win.set_central_widget(heatmap)
    win.show()
    sys.exit(app.exec())