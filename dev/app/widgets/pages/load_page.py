# this page is the starting page

# pyside6 imports
from PySide6.QtCore import QSize, Signal
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QLabel, QPushButton, QTableView, QTableWidget, QVBoxLayout, QWidget, QApplication

# other imports
from sys import argv

from typing import TypedDict

class GameData(TypedDict):
    player_1: str
    player_2: str
    name: str
    date: float


class QLoadPage(QWidget):
    onGameLoad: Signal = Signal();

    def __init__(self):
        super().__init__()
        from __feature__ import snake_case, true_property

        self.__data = data
        
        self.__render_ui()
        
    def __render_ui(self):

        # designing the title container

        self.__layout = QVBoxLayout(self)
        
        self.__title_container = QWidget()
        self.__title_layout = QVBoxLayout(self.__title_container)

        self.__title_label = QLabel("Charger une partie")
        self.__title_layout.add_widget(self.__title_label)
        
        # designing the table

        self.__table_widget = QTableView()


        self.__table_container = QWidget()

        # assigning parents to the current widget (self)
        self.__layout.add_widget(self.__title_label)
        self.__layout.add_widget(self.__table_container)

    @property
    def data(self):
        return self.__data

    @data.setter
    def data(self,data: GameData):
        self.__data = data
        self.update_table()

    def update_table(self):
        # this function updates the table visually
        # TODO: implement this
        
        

        
