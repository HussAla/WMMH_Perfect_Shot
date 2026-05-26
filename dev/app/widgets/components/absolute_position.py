# i needed absolute position widgets for placing text in images


from typing import override

from PySide6.QtCore import Property, QEvent, QPoint, QPointF, QRect, QSize, QSizeF, Qt
from PySide6.QtWidgets import QApplication, QLabel, QSlider, QVBoxLayout, QWidget


class QAbsolutePositionWidget(QWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        from __feature__ import snake_case, true_property  # pyright: ignore

        self._parent_widget_ref = parent
        self._absolute_position = QPoint(0, 0)
        self._relative_position = QPointF(0.0, 0.0)
        self._reference_size = None

        self._absolute_size = QSize(0, 0)
        self._relative_size = QSizeF(0.0, 0.0)
        # self.set_attribute(Qt.WidgetAttribute.WA_StyledBackground,True)
        # self.style_sheet = "background: red;"
        self._anchor_point = QPointF(0.0, 0.0)
        self.set_attribute(Qt.WidgetAttribute.WA_StyledBackground, True)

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

    def get_relative_position_prop(self) -> QPointF:
        return self.relative_position

    def set_relative_position_prop(self, position: QPointF) -> None:
        self.relative_position = position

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
        self.update_geometry()

    def update_geometry(self) -> None:
        parent = self._parent_widget_ref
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
        if watched is self._parent_widget_ref and event.type() == QEvent.Type.Resize:
            self.update_geometry()
        return False

    relative_position_prop = Property(
        QPointF, get_relative_position_prop, set_relative_position_prop
    )


# for debugging purposes:
class QAbsolutePositionTuner(QWidget):
    def __init__(self, target: QAbsolutePositionWidget):
        super().__init__(None, Qt.WindowType.Window)

        self.relative_size = QSizeF(0.2, 0.1)
        self.relative_position = QPointF(0, 0)

        self.target = target
        self.set_attribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self.window_title = (
            f"Position tuner: {target.object_name or target.__class__.__name__}"
        )
        self.minimum_size = QSize(300, 180)
        target.destroyed.connect(self.close)

        layout = QVBoxLayout(self)

        self.output = QLabel(self)

        self.x_slider = self.__make_slider(
            "x", self.target.relative_position.x(), layout
        )
        self.y_slider = self.__make_slider(
            "y", self.target.relative_position.y(), layout
        )
        self.w_slider = self.__make_slider(
            "w", self.target.relative_size.width(), layout
        )
        self.h_slider = self.__make_slider(
            "h", self.target.relative_size.height(), layout
        )

        layout.add_widget(self.output)

        self.__refresh_output()
        self.show()

    def __make_slider(self, name: str, value: float, layout: QVBoxLayout) -> QSlider:
        label = QLabel(self)
        slider = QSlider(Qt.Orientation.Horizontal, self)

        slider.minimum = 0
        slider.maximum = 1000
        slider.value = int(value * 1000)

        def update(v: int):
            number = v / 1000
            label.text = f"{name}: {number:.3f}"

            pos = self.target.relative_position
            size = self.target.relative_size

            if name == "x":
                self.target.relative_position = QPointF(number, pos.y())
            elif name == "y":
                self.target.relative_position = QPointF(pos.x(), number)
            elif name == "w":
                self.target.relative_size = QSizeF(number, size.height())
            elif name == "h":
                self.target.relative_size = QSizeF(size.width(), number)

            self.__refresh_output()

        slider.valueChanged.connect(update)
        update(slider.value)

        layout.add_widget(label)
        layout.add_widget(slider)

        return slider

    def __refresh_output(self):
        pos = self.target.relative_position
        size = self.target.relative_size

        self.output.text = (
            f"RELATIVE_POSITION = QPointF({pos.x():.3f}, {pos.y():.3f})\n"
            f"RELATIVE_SIZE = QSizeF({size.width():.3f}, {size.height():.3f})"
        )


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
