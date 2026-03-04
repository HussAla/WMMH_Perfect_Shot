# this file is the entry point of the project, it assemble each widgets together.

# pyside6 imports
from PySide6.QtCore import QSize
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QApplication

# other imports
from sys import argv

from __feature__ import snake_case, true_property

# local imports
from widgets.bar_gauge import QHBarGaugeWidget
class QMainPoolWidget(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.minimum_height = 600
        self.minimum_width = 1000

        # handling the widgets
        self.__layout = QHBoxLayout(self)
        self.__gauge = QHBarGaugeWidget()
        
        self.__right_widget = QWidget(self) # widget on the right side
        # it contains the ball spin and the gauge
        self.__right_layout = QVBoxLayout(self.__right_widget)
        # add it parents
        self.__right_layout.add_widget(self.__gauge)



def main():
    app = QApplication(argv)
    window = QMainPoolWidget()
    window.show()
    window.window_title = "WMMH: Le coup parfait!"
    exit(app.exec())

main()
