# this page is the starting page

# pyside6 imports
from PySide6.QtCore import QSize, Signal
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget, QApplication

# other imports
from sys import argv

from __feature__ import snake_case, true_property

class QMainPage(QWidget):

    onGameCreated: Signal
    onGameLoaded: Signal
    onSettingsClicked: Signal
    
    def __init__(self):
        super().__init__()
        
        # rendering the ui
        self.__render_ui()

    def __render_ui(self):
        self.__layout = QVBoxLayout(self)

        # designing the title widget
        self.__title_container = QWidget()
        self.__title_layout = QVBoxLayout(self.__title_container)
        self.__title_label = QLabel("WWMH: Le coup parfait!")
        
        # assigning the parents
        self.__title_layout.add_widget(self.__title_label)

        # designing the buttons widget
        self.__buttons_container = QWidget()
        self.__buttons_layout = QVBoxLayout(self.__buttons_container)

        self.__play_btn = QPushButton("Nouvelle Partie",self.__buttons_container)
        self.__load_game_btn = QPushButton("Charger une partie")
        self.__setting_btn = QPushButton("Reglages")

        # assigning the parents
        self.__buttons_layout.add_widget(self.__play_btn)
        self.__buttons_layout.add_widget(self.__load_game_btn)
        self.__buttons_layout.add_widget(self.__setting_btn)

        # assigning the parent (main page)
        self.__layout.add_widget(self.__title_container)
        self.__layout.add_widget(self.__buttons_container)

       
        

        
def main():
    # testing 
    app = QApplication(argv)
    window = QMainPage()

    window.minimum_height = 500
    window.minimum_width = 1000
    window.show()

    exit(app.exec())

main()
