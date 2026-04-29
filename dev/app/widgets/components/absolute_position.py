# Wassim, with the help of Chat GPT 5.4;
# I asked about how event_filter works and an exemple.


from typing import override

from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, QSize, QSizeF, Qt
from PySide6.QtWidgets import QApplication, QWidget


class QAbsolutePositionWidget(QWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        from __feature__ import snake_case, true_property  # pyright: ignore

        self._absolute_position = QPoint(0, 0)
        self._relative_position = QPointF(0.0, 0.0)
        self._reference_size = None

        self._absolute_size = QSize(0, 0)
        self._relative_size = QSizeF(0.0, 0.0)
        # self.set_attribute(Qt.WidgetAttribute.WA_StyledBackground,True)
        # self.style_sheet = "background: red;"
        self._anchor_point = QPointF(0.0, 0.0)

        parent.install_event_filter(self)
        self.update_geometry()

    @property
    def anchor_point(self) -> QPointF:
        return self._anchor_point

    @anchor_point.setter
    def anchor_point(self, point: QPointF):
        self._anchor_point = point

    @property
    def absolute_position(self) -> QPoint:
        return self._absolute_position

    @absolute_position.setter
    def absolute_position(self, position: QPoint) -> None:
        self._absolute_position = position
        self.update_geometry()

    @property
    def relative_position(self) -> QPointF:
        return self._relative_position

    @relative_position.setter
    def relative_position(self, position: QPointF) -> None:
        self._relative_position = position
        self.update_geometry()

    @property
    def absolute_size(self) -> QSize:
        return self._absolute_size

    @absolute_size.setter
    def absolute_size(self, size: QSize) -> None:
        self._absolute_size = size
        self.update_geometry()

    @property
    def relative_size(self) -> QSizeF:
        return self._relative_size

    @relative_size.setter
    def relative_size(self, size: QSizeF) -> None:
        self._relative_size = size
        self.update_geometry()

    @property
    def reference_size(self) -> QSize:
        # sometimes we dont want to be relative to the parent's size
        return self._reference_size

    @reference_size.setter
    def reference_size(self, size: QSize):
        self._reference_size = size

    def update_geometry(self) -> None:
        parent = self.parent_widget()
        if parent is None:
            return

        parent_width = (
            parent.width if not self._reference_size else self._reference_size.width()
        )
        parent_height = (
            parent.height if not self._reference_size else self._reference_size.height()
        )

        w = self._absolute_size.width() + int(
            parent_width * self._relative_size.width()
        )
        h = self._absolute_size.height() + int(
            parent_height * self._relative_size.height()
        )

        x = (
            self._absolute_position.x()
            + int(parent_width * self._relative_position.x())
            - self._anchor_point.x() * w
        )
        y = (
            self._absolute_position.y()
            + int(parent_height * self._relative_position.y())
            - self.anchor_point.y() * h
        )

        self.geometry = QRect(x, y, w, h)

    @override
    def event_filter(self, watched, event):
        if watched is self.parent_widget() and event.type() == QEvent.Type.Resize:
            self.update_geometry()
        return super().event_filter(watched, event)


if __name__ == "__main__":
    app = QApplication()

    window = QWidget()
    window.resize(500, 200)

    abs_pos_label = QAbsolutePositionWidget(window)
    abs_pos_label.style_sheet = "background: red;"

    abs_pos_label.relative_position = QPointF(0.5, 0.5)
    abs_pos_label.relative_size = QSizeF(0.5, 0.5)
    abs_pos_label.anchor_point = QPointF(0.5, 0.5)

    window.show()
    exit(app.exec())
