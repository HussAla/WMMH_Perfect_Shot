# this page is the starting page

# pyside6 imports
from PySide6.QtCore import QSize, Signal
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QLabel, QPushButton, QTableWidget, QVBoxLayout, QWidget, QApplication

# other imports
from sys import argv

from __feature__ import snake_case, true_property
from typing import TypedDict

class GameData(TypedDict):
    player_1: str
    player_2: str
    name: str
    date: float


class QLoadPage(QWidget):

    def __init__(self,data: GameData):
        super().__init__()
        self.__data = data
        
    def __render_ui(self):

        # designing the title container

        self.__layout = QVBoxLayout(self)
        
        self.__title_container = QWidget()
        self.__title_layout = QVBoxLayout(self.__title_container)

        self.__title_label = QLabel("Charger une partie")
        self.__title_layout.add_widget(self.__title_label)
        
        # designing the table

        self.__table_widget = QTableWidget()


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

        self.__table_widget.row_count = len(data)
        # TODO: finish the table widget data changing

    
        
def main():
    # testing 
    app = QApplication(argv)
    window = QLoadPage()

    window.minimum_height = 500
    window.minimum_width = 1000
    window.show()

    exit(app.exec())

main()
        


        
        

        
