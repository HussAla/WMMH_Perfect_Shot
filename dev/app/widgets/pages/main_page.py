# this page is the starting page

# pyside6 imports
from PySide6.QtCore import QSize
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QPushButton, QVBoxLayout, QWidget, QApplication

# other imports
from sys import argv

from __feature__ import snake_case, true_property

class QMainPage(QWidget):
    def __init__(self):
        self.__layout = QVBoxLayout(self)
        self.__title = QWidget()
        
        # designing the buttons widget
        self.__buttons_container = QWidget(self)
        self.__buttons_container
        self.__play_btn = QPushButton("Nouvelle Partie",self.__buttons_container)
        self.__load_game_btn = QPushButton("Charger une partie")
        self.__setting_btn = QPushButton("Reglages")
        
        
        

