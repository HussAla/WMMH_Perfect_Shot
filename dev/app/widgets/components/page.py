# this will implement a page class


from PySide6.QtWidgets import QWidget


class QPage(QWidget):
    return_id: str
    page_id: str
    def __init__(self):
        super().__init__()
