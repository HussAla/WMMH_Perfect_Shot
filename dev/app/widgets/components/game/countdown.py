from PySide6.QtWidgets import QWidget

class QCountdown(QWidget):

    def __init__(self, parent: QWidget):
        super().__init__(parent)

        self.__render_ui()


    def __render_ui(self):

        self.__main_layout = QVBx
