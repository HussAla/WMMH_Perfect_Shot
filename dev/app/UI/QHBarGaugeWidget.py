import sys
from typing import override, TypeAlias

from numpy.typing import ArrayLike
import numpy as np

import PySide6
from __feature__ import snake_case, true_property # type: ignore[import-not-found]

from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtWidgets import QApplication, QWidget
from PySide6.QtGui import QPainter, QBrush, QColor, QPaintEvent, QGradient, QLinearGradient

from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

BrushType: TypeAlias = QBrush | QGradient | QColor | None

class QHBarGaugeWidget(QWidget):
    def __init__(self, 
                 bar_nb: int = 1,
                 starting_values: np.ndarray[float] | None = None,
                 default_start_value: float = 1.0,
                 spacing: int = 20,
                 padding: int = 10,
                 bar_width: int = 50,
                 bar_height: int = 100,
                 min_value: float = 0.0,
                 max_value: float = 1.0,
                 fill_brush: BrushType = None,
                 bar_brush: BrushType = None,
                 background_brush: BrushType = None,
                 animation_enabled: bool = True,
                 anim_step: float = 0.005
                 ) -> None:
        super().__init__()


        self.__bar_nb = min(max(1, bar_nb), 20)
        self.__bar_width = bar_width
        self.__bar_height = bar_height
        self.__spacing = spacing
        self.__padding = padding

        self.__min_value = min_value
        self.__max_value = max_value
        if starting_values is None:
            self.__values = np.full(self.__bar_nb, default_start_value, dtype = float) # créé un array de taille self.__bar_nb rempli de default_values
                                                                                       # source: https://numpy.org/devdocs/reference/generated/numpy.full.html
        else:
            self.__values = np.ndarray(starting_values[:self.__bar_nb] + [default_start_value] * (self.__bar_nb - len(starting_values)))
        self.__target_values = self.__values.copy()

        self.__fill_brush = fill_brush or QBrush(QColor(0, 150, 70))
        self.__bar_brush = bar_brush or QBrush(QColor(100, 100, 100))
        self.__background_brush = background_brush or QBrush(QColor(0, 0, 0))

        self.size = QSize((self.__bar_width + self.__spacing) * self.__bar_nb - self.__spacing + 2 * self.__padding, self.__bar_height + 2 * self.__padding)

        self.__animation_enabled = animation_enabled
        self.__animating = False
        self.__anim_step = anim_step

        self.__timer = QTimer(self)
        self.__timer.timeout.connect(self.__animate)

        self.update()


    def _normalized_value(self, value: ArrayLike): # source pour la formule: https://www.educba.com/normalization-formula/
        # source pour le type hinting: ChatGPT 5.2 -> value peut être un float, int, liste ou ndarray
        return (value - self.__min_value) / (self.__max_value - self.__min_value)
    
    def set_target_values(self, target_values: np.ndarray[float]) -> None:
        for bar, value in enumerate(target_values): # permet d'acceder à l'index et la valeur de chaque élément d'une liste 
                                                    # (source: https://www.w3schools.com/python/ref_func_enumerate.asp)
            if bar >= self.__bar_nb:
                break
            self.__target_values[bar] = min(max(self.__min_value, value), self.__max_value)

        if self.__animation_enabled:
            self.start_anim()
        else:
            self.__values = self.__target_values.copy()
            self.update()

    def start_anim(self):
        if not self.__animating:
            self.__animating = True
            self.__timer.start(20)

    def stop_anim(self):
        self.__animating = False
        self.__timer.stop()
            
    def __animate(self):
        diff = self.__target_values - self.__values
        self.__values += np.clip(diff, -self.__anim_step, self.__anim_step) # source: ChatGPT 5.2, https://numpy.org/devdocs/reference/generated/numpy.clip.html
        # le clip permet de garder les valeurs entre un minimum et un maximum -> si plus petit que min, valeur = min et si plus grand que max, valeur = max

        anim_finished = np.all(abs(diff) <= self.__anim_step) # abs(diff) donne la distance du goal en valeur abs, le faire <= à anim_step donne un array de vrais ou 
                                                              # faux (vrai si <= et faux si >), puis np.all continue d'animer jusqu'à ce que tous les éléments soient 
                                                              # pareils (tous vrais) -> continue d'animer jusqu'à ce qu'ils arrivent tous à leur but 
                                                              # source: https://numpy.org/devdocs/reference/generated/numpy.all.html

        self.update()

        if anim_finished:
            self.stop_anim()


    @override
    def paint_event(self, event: QPaintEvent) -> None:

        gauge_painter = QPainter(self)
        gauge_painter.set_render_hint(QPainter.RenderHint.Antialiasing)

        gauge_painter.set_brush(self.__background_brush)
        gauge_painter.set_pen(Qt.NoPen)
        gauge_painter.draw_rect(0, 0, self.width, self.height)

        for bar, value in enumerate(self.__values): # permet d'acceder à l'index et la valeur de chaque élément d'une liste 
                                                    # (source: https://www.w3schools.com/python/ref_func_enumerate.asp)
            x = bar * (self.__bar_width + self.__spacing) + self.__padding

            gauge_painter.set_brush(self.__bar_brush)
            gauge_painter.set_pen(Qt.NoPen)
            gauge_painter.draw_rect(x, self.__padding, self.__bar_width, self.__bar_height)

            fill_height = int(self.__bar_height * self._normalized_value(value))
            fill_top = (self.__bar_height - fill_height) + self.__padding
            gradient = QLinearGradient(x + self.__bar_width / 2, self.__padding, x + self.__bar_width / 2, self.__padding + self.__bar_height) #test de gradient
            gradient.set_color_at(0.0, QColor(255, 0, 0)) #test de gradient
            gradient.set_color_at(0.5, QColor(255, 255, 0)) #test de gradient
            gradient.set_color_at(1.0, QColor(0, 255, 0)) #test de gradient
            self.__fill_brush = gradient #test de gradient
            gauge_painter.set_brush(self.__fill_brush)
            gauge_painter.set_pen(Qt.NoPen)
            gauge_painter.draw_rect(x, fill_top, self.__bar_width, fill_height)
            
        gauge_painter.end()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = QHBarGaugeWidget(4, bar_width = 25, bar_height = 250, animation_enabled=True) 
    window.show()

    timer = QTimer(window)
    timer.timeout.connect(lambda: window.set_target_values([.3, 0.8, 0.25, 1.0, 0.985, 0.456, 0.654, 0.32]))
    # source pour le lambda: rédigé par ChatGPT 5.2 -> c'est juste pour tester l'animation et l'affichage, mais 
    #                                              ce n'est pas comme ça qu'il sera utilisé dans le code principal
    timer.start(50)

    sys.exit(app.exec())