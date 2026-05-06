# this component is a little different than QAspectRatio
# is also sizes the widget into the QPixmap, leaving no empty space.


from typing import override

from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtGui import QPixmap, QResizeEvent
from PySide6.QtWidgets import QApplication, QLabel, QSizePolicy, QVBoxLayout, QWidget


class QAbsoluteRatioLabel(QLabel):
    def __init__(self, parent=None, image_url: str = ""):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.__pixmap_original = QPixmap(image_url)
        self.pixmap = self.__pixmap_original
        self.scaled_contents = True

        policy = QSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )
        policy.set_height_for_width(True)
        self.size_policy = policy

    @property
    def aspect_ratio(self) -> float:
        if self.__pixmap_original.is_null() or self.__pixmap_original.height() == 0:
            return 1.0

        return self.__pixmap_original.width() / self.__pixmap_original.height()

    def has_height_for_width(self) -> bool:
        return True

    def height_for_width(self, width: int) -> int:
        return int(width / self.aspect_ratio)

    def size_hint(self) -> QSize:
        return self.__pixmap_original.size()


if __name__ == "__main__":
    app = QApplication()

    window = QWidget()
    window.window_title = "Aspect Ratio Test"
    window.resize(300, 200)

    layout = QVBoxLayout(window)

    image = QAbsoluteRatioLabel(window, "./dev/app/assets/logo.png")
    layout.add_widget(image)

    window.show()
    exit(app.exec())
