# this page is the starting page
# Author: Wassim Kenichi
from __future__ import annotations
from typing import TYPE_CHECKING, override
# pyside6 imports
from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget, QApplication

#local imports
from widgets.pages.abstract_page import QPage
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.image_button import QImageButton

# other imports
from sys import argv


if TYPE_CHECKING:
    from main import QPageHandler

class QMainPage(QPage):
    page_id: str = "main_page"

    onNewGameBtnClicked: Signal = Signal()
    onLoadGameBtnCliked: Signal = Signal()
    onSettingsBtnClicked: Signal = Signal()


    def __init__(self,parent: 'QPageHandler'):
       super().__init__(parent)
       

    @override
    def _handle_widgets(self):
        # this function handles the switching widgets from the page_handler
        self.__play_btn.clicked.connect(lambda: self.go_to_page_from_id("player_name_page"))
        
        self.__setting_btn.clicked.connect(lambda: self.go_to_page_from_id("settings_page"))
        
        self.__load_game_btn.clicked.connect(lambda: self.go_to_page_from_id("load_game_page"))
        
        self.__test_physics_btn.clicked.connect(lambda: self.go_to_page_from_id("game_page"))
                                             
    @override
    def _render_ui(self):

        from __feature__ import snake_case, true_property # pyright: ignore

        self.__layout = QVBoxLayout(self)

        # designing the title widget
        self.__title_container = QWidget(self)
        self.__title_layout = QVBoxLayout(self.__title_container)
        # adding the title image
        self.__title_label = QAspectRatioLabel(self.__title_container,":/main_logo")

        # assigning the parents
        self.__title_layout.add_widget(self.__title_label)

        # designing the buttons widget
        self.__buttons_container = QWidget(self)
        self.__buttons_layout = QVBoxLayout(self.__buttons_container)

        self.__play_btn  = QImageButton(self,":/newgame_btn")
        self.__load_game_btn = QImageButton(self,":/charger_btn")
        self.__setting_btn = QImageButton(self,":/reglage_btn")
        
        icon_size = QSize(500,100)
        self.__play_btn.icon_size = icon_size
        self.__load_game_btn.icon_size = icon_size
        self.__setting_btn.icon_size = icon_size

        # setting the classes (for the style)
        self.__play_btn.set_property("class","btn") # pyright: ignore
        self.__load_game_btn.set_property("class","btn") # pyright: ignore
        self.__setting_btn.set_property("class","btn") # pyright: ignore
        # assigning the parents
        self.__buttons_layout.spacing = 0
        self.__buttons_layout.add_widget(self.__play_btn)
        self.__buttons_layout.add_widget(self.__load_game_btn)
        self.__buttons_layout.add_widget(self.__setting_btn)

        # assigning the parent (main page)
        self.__layout.add_widget(self.__title_container)
        self.__layout.add_widget(self.__buttons_container)
        
        # Test physics button
        self.__bottom_layout = QHBoxLayout()
        self.__test_physics_btn = QPushButton("Test Physics", self)
        self.__test_physics_btn.set_fixed_size(QSize(100, 30))
        self.__bottom_layout.add_widget(self.__test_physics_btn)
        self.__layout.add_layout(self.__bottom_layout)
        

        # assinging the signals
        self.__play_btn.clicked.connect(self.onNewGameBtnClicked.emit)
        self.__setting_btn.clicked.connect(self.onSettingsBtnClicked.emit)
        self.__load_game_btn.clicked.connect(self.onLoadGameBtnCliked.emit)


