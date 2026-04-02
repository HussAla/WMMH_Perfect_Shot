

from typing import override
from PySide6.QtCore import QPoint, QSize
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import QWidget


class QAbsolutePositionWidget(QWidget):
    # this is a widget that does not depend on its 'siblings', in contrast with a classical layout that superposes widgets on top of each other

    def __init__(self,parent: QWidget):
        super().__init__(parent)

        self._absolute_position = QPoint()
        self._relative_position = QPoint()
        self._absolute_size = QSize()
        self._relative_size = QSize()

    def set_absolute_position(self,position: QPoint):
        self._absolute_position = position

    def set_relative_position(self,position: QPoint):
        self._relative_position = position

    def set_absolute_size(self,size: QSize):
        self._absolute_size = size

    def set_relative_size(self, size: QSize):
        self._relative_size = size

    @override
    def resize_event(self, event: QResizeEvent, /) -> None:
        super().resize_event(event)



