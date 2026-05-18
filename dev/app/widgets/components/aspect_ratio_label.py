# i had trouble making an image without it stretching and thus losing its quality

from PySide6.QtCore import QMargins, QPoint, QPointF, QSize, Qt
from PySide6.QtGui import QGuiApplication, QPixmap, QResizeEvent
from PySide6.QtWidgets import QApplication, QLabel, QSizePolicy, QVBoxLayout, QWidget


# QLabels are hard to deal with, it is easier to use a container instead
class QAspectRatioWidget(QWidget):
    def __init__(self, parent, image_url: str):
        super().__init__(parent)
        from __feature__ import snake_case, true_property  # pyright: ignore

        self.__layout = QVBoxLayout(self)
        self.__label = QAspectRatioLabel(self, image_url)

        self.__layout.add_widget(self.__label)

    @property
    def label(self):
        return self.__label


class QAspectRatioLabel(QLabel):
    def __init__(self, parent: QWidget, image_url: str):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.size_policy = QSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )  # pyright: ignore
        self.alignment = Qt.AlignmentFlag.AlignCenter
        self.__pixmap_original = QPixmap(image_url)
        self.__parent = parent

    @property
    def pixmap_original(self) -> QPixmap:
        return self.__pixmap_original

    @pixmap_original.setter
    def pixmap_original(self, pixmap: QPixmap):
        self.__pixmap_original = pixmap
        self.resize_event(QResizeEvent(self.size, self.size))

    @property
    def pixmap_position(self) -> QPoint:
        middle = self.size / 2
        half_size = self.pixmap.size() / 2
        top_left_corner = middle - half_size
        return QPoint(top_left_corner.width(), top_left_corner.height())

    def resize_event(self, event: QResizeEvent):
        if not self.pixmap_original.is_null():
            scaled = self.pixmap_original.scaled(
                self.size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )  # pyright: ignore
            self.pixmap = scaled
        super().resize_event(event)

    def resizeEvent(self, event: QResizeEvent):
        self.resize_event(event)


if __name__ == "__main__":
    app = QApplication()

    window = QWidget()
    window.resize(500, 300)

    window.show()

    exit(app.exec())
