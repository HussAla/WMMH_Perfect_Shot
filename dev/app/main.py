# this file is the entry point of the project, it assemble each widgets together.

# pyside6 imports
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QStackedWidget, QVBoxLayout, QWidget, QApplication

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

        
    def __render_ui(self):

        self.__main_page = QMainPage(self)
        self.add_widget(self.__main_page)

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
