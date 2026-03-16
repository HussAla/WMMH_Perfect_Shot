# this file handles the player naming


from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QVBoxLayout, QWidget

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from widgets.components.input_label import QInputLabel
from widgets.components.page_title import QPageTitle
from widgets.components.return_btn import QReturnBtn


class QPlayerNamePage(QWidget):
    page_id: str = "player_name_page" # unique id
    return_id: str = "main_page" # return id
    def __init__(self,parent):
        super().__init__(parent)
        from __feature__ import snake_case, true_property
        
        self.__parent = parent # hold the stacked widget for futur use

        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QVBoxLayout(self)
        
        # player container
        self.__player_name_container = QWidget(self)
        self.__player_name_container_layout = QHBoxLayout(self.__player_name_container)

        self.__player_1_label = QInputLabel("Player 1 name :")
        self.__player_2_label = QInputLabel("Player 2 name :")

        # return button

        self.__return_btn = QReturnBtn(self,self.__parent)
                       
        # title

        
        self.__page_title = QPageTitle(self,":/nouvelle_partie_title")
        
        # adding player container parents
        self.__main_layout.add_widget(self.__page_title)
        self.__main_layout.add_stretch()
        self.__main_layout.add_widget(self.__player_name_container)
        self.__player_name_container_layout.add_widget(self.__player_1_label)
        self.__player_name_container_layout.add_widget(self.__player_2_label)
        self.__main_layout.add_stretch()
        self.__main_layout.add_widget(self.__return_btn)

        self.set_contents_margins(0,0,0,0)

