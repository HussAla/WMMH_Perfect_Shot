# this page is the starting page
# Author: Wassim Kenichi

# pyside6 imports
from PySide6.QtCore import QSize, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget, QApplication

# other imports
from sys import argv

# style directory
STYLES = "./dev/app/widgets/styles/main_page_style.qss"
from __feature__ import snake_case, true_property

class QMainPage(QWidget):

    onGameCreated: Signal
    onGameLoaded: Signal
    onSettingsClicked: Signal
    
    def __init__(self):
        super().__init__()
        
        self.object_name = "main_page_background"

        # rendering the ui

        self.__render_ui()

    def __render_ui(self):

        with open(STYLES) as f:
            self.style_sheet = f.read()



        self.__layout = QVBoxLayout(self)

        # designing the title widget
        self.__title_container = QWidget(self)
        self.__title_layout = QVBoxLayout(self.__title_container)
       
        # adding the title image
        self.__title_label = QLabel("",self.__title_container)
        title_pix_map = QPixmap("./dev/app/assets/logo.png")
        self.__title_label.pixmap = title_pix_map
        
        # designing the title
        self.__title_label.scaled_contents = True
        # assigning the parents
        self.__title_layout.add_widget(self.__title_label)

        # designing the buttons widget
        self.__buttons_container = QWidget(self)
        self.__buttons_layout = QVBoxLayout(self.__buttons_container)

        self.__play_btn = QPushButton("Nouvelle Partie",self.__buttons_container)
        self.__load_game_btn = QPushButton("Charger une partie",self.__buttons_container)
        self.__setting_btn = QPushButton("Reglages",self.__buttons_container)

        # assigning the parents
        self.__buttons_layout.add_widget(self.__play_btn)
        self.__buttons_layout.add_widget(self.__load_game_btn)
        self.__buttons_layout.add_widget(self.__setting_btn)

        # setting properties (for styling)
        self.__play_btn.set_property("class","btn")
        self.__load_game_btn.set_property("class","btn")
        self.__setting_btn.set_property("class","btn")

        # assigning the parent (main page)
        self.__layout.add_widget(self.__title_container)
        self.__layout.add_widget(self.__buttons_container)

        # adding the style sheet
        
def main():
    # testing 
    app = QApplication(argv)
    window = QMainPage()

    window.minimum_height = 700
    window.minimum_width = 1000
    window.show()

    exit(app.exec())

main()
