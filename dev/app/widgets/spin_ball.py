# WassWass, le ui qui est sensee determiner le spin de la balle blanche
from PySide6.QtCore import QSize
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QApplication
from sys import argv

from __feature__ import snake_case, true_property

class QSpinBall(QWidget):
    def __init__(self):
        super().__init__()
        self.minimum_height = 250
