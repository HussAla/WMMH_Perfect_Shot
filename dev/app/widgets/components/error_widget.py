from PySide6.QtWidgets import QWidget
from shiboken6.Shiboken import Enum
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.pages.abstract_page import QPage


class ErrorMessage(Enum):
    UNEXISTING_PROFILE = ""


class QErrorWidget(QAbsolutePositionWidget):
    def __init__(self, parent: QPage):
        super().__init__(parent)

    def pop_up(self, message: ErrorMessage):
        pass
