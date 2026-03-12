# this file is the entry point of the project, it assemble each widgets together.

# pyside6 imports
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget, QApplication

# resource imports
from resource import compiled_resource_rc

# other imports
import sys

# local imports
from widgets.bar_gauge import QHBarGaugeWidget
from widgets.pages.main_page import QMainPage
# from widgets.pages.load_page import QLoadPage

# style directory
STYLES = "./dev/app/widgets/styles/main_page_style.qss"

# settings
WINDOW_HEIGHT = 600
WINDOW_WIDTH = 1200

from __feature__ import snake_case, true_property


class QPageHandler(QStackedWidget):
    def __init__(self):
        super().__init__()
        # adding the style sheet
        with open(STYLES) as f:
            self.style_sheet = f.read()

        self.__render_ui()
        self.__btns_links = {}

    def __link_pages_btn(self,pages: list[QWidget],btns: list[QPushButton]):
        for btn,page in zip(btns,pages):
            self.__btns_links[btn] = page
            btn.clicked.connect(lambda: self.set_current_widget(self.__btns_links[btn]))
            

         
    def __render_ui(self):

        #creating the pages

        self.__main_page = QMainPage(self)
        
        # adding the widgets
        # self.add_widget(self.__load_page)
        self.add_widget(self.__main_page)

        # setting the default widget
        self.set_current_widget(self.__main_page)


def main():

    app = QApplication(sys.argv)
    window = QMainWindow()

    # setting the window dimensions
    window.minimum_height = WINDOW_HEIGHT
    window.minimum_width = WINDOW_WIDTH

    
    # setting the central widget
    central_widget = QPageHandler()
    window.set_central_widget(central_widget)


    window.show()
    window.window_title = "WMMH: Le coup parfait!"
    sys.exit(app.exec())

main()
