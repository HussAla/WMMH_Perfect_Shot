# this page is the starting page
# Author: Wassim Kenichi
from __future__ import annotations
from typing import TYPE_CHECKING
# pyside6 imports
from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget, QApplication
from widgets.components.image_button import QImageButton

# other imports
from sys import argv


if TYPE_CHECKING:
    from main import QPageHandler

class QMainPage(QWidget):
    page_id: str = "main_page"

    onNewGameBtnClicked: Signal = Signal()
    onLoadGameBtnCliked: Signal = Signal()
    onSettingsBtnClicked: Signal = Signal()
    
    def __init__(self,parent: QPageHandler):
        from __feature__ import snake_case, true_property

        super().__init__(parent)
        
        # setting the page changing events
        self.__parent = parent

        # rendering the ui

        self.__render_ui()
        self.__handle_widgets()
    def __handle_widgets(self):
        # this function handles the switching widgets from the page_handler
        
        self.__play_btn.clicked.connect(lambda: self.__parent.go_to_page_from_id("player_name_page"))
    def __render_ui(self):


        self.__layout = QVBoxLayout(self)

        # designing the title widget
        self.__title_container = QWidget(self)
        self.__title_container.object_name = "main_page_title"
        self.__title_layout = QVBoxLayout(self.__title_container)
        # adding the title image
        self.__title_label = QLabel("",self.__title_container)
        title_pix_map = QPixmap(":/main_logo")
        self.__title_label.pixmap = title_pix_map
        self.__title_label.scaled_contents = True
        # designing the title
        self.__title_label.scaled_contents = True
        # assigning the parents
        self.__title_layout.add_widget(self.__title_label)

        # designing the buttons widget
        self.__buttons_container = QWidget(self)
        self.__buttons_layout = QVBoxLayout(self.__buttons_container)

        self.__play_btn  = QImageButton(self,":/newgame_btn")
        self.__load_game_btn = QImageButton(self,":/charger_btn")
        self.__setting_btn = QImageButton(self,":/reglage_btn")
        
        icon_size = QSize(300,50)
        self.__play_btn.icon_size = icon_size
        self.__load_game_btn.icon_size = icon_size
        self.__setting_btn.icon_size = icon_size

        # setting the classes (for the style)
        self.__play_btn.set_property("class","btn")
        self.__load_game_btn.set_property("class","btn")
        self.__setting_btn.set_property("class","btn")
        # assigning the parents
        self.__buttons_layout.add_stretch(0)
        self.__buttons_layout.spacing = 0
        self.__buttons_layout.add_widget(self.__play_btn)
        self.__buttons_layout.add_widget(self.__load_game_btn)
        self.__buttons_layout.add_widget(self.__setting_btn)

        # assigning the parent (main page)
        self.__layout.add_widget(self.__title_container)
        self.__layout.add_widget(self.__buttons_container)
        

        # assinging the signals
        self.__play_btn.clicked.connect(self.onNewGameBtnClicked.emit)
        self.__setting_btn.clicked.connect(self.onSettingsBtnClicked.emit)
        self.__load_game_btn.clicked.connect(self.onLoadGameBtnCliked.emit)


def main():
    # testing 
    app = QApplication(argv)
    window = QMainPage()

    window.minimum_height = 700
    window.minimum_width = 1000
    window.show()

    exit(app.exec())

# main()
