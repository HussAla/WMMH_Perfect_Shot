# this page handles the settings of the game
# such as volume, sensitivity and controls (maybe)


# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from typing import TYPE_CHECKING, override

from PySide6.QtWidgets import QVBoxLayout, QWidget
from widgets.pages.abstract_page import QPage
from widgets.components.input_label import QInputLabel
from widgets.components.page_title import QPageTitle
from widgets.components.return_btn import QReturnBtn

if TYPE_CHECKING:
    from main import QPageHandler

class QSettingsPage(QPage):
    return_id = "main_page"
    page_id = "settings_page"

    def __init__(self, parent: 'QPageHandler'):
        super().__init__(parent)
    
    @override
    def _render_ui(self):
        from __feature__ import snake_case, true_property
        
        self.__main_layout = QVBoxLayout(self)
        
        # adding the page title first
        self.__page_title = QPageTitle(self,":/settings_title")

        # adding the return component
        self.__return_comp = QReturnBtn(self,self._parent)

        # finally adding to the layout
        
        self.__main_layout.add_widget(self.__page_title)
        self.__main_layout.add_stretch(1)
        self.__main_layout.add_widget(QWidget())
        self.__main_layout.add_stretch(1)
        self.__main_layout.add_widget(self.__return_comp)
        

    @override
    def _handle_widgets(self):
        pass
