from PySide6.QtCore import QObject


class QCue(QObject):
    def __init__(self, parent: QObject):
        super().__init__(parent)
