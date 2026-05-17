from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QSize, QSizeF
from PySide6.QtGui import QPixmap, Qt
from PySide6.QtWidgets import QHBoxLayout, QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioLabel


class BallType:
    def __init__(self, is_striped: bool) -> None:
        self.__is_striped = is_striped

    def to_image(self) -> QPixmap:
        if self.__is_striped:
            return QPixmap(":/striped_prompt")
        return QPixmap(":/full_prompt")


class PromptBallType(QAbsolutePositionWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)

        self.relative_size = QSizeF(1, 1)
        self.__render_ui()

    def __render_ui(self):

        self.__layout = QHBoxLayout(self)

        self.__image_label = QAspectRatioLabel(self, "")
        self.__image_label.alignment = Qt.AlignmentFlag.AlignCenter

        self.__layout.add_widget(self.__image_label)

    def prompt(self, ball_type: BallType):

        self.__image_label.pixmap_original = ball_type.to_image()

        self.__anim = QPropertyAnimation(self.__image_label, b"size")
        self.__anim.start_value = QSize(0, 0)
        self.__anim.end_value = self.parent().size() * 0.6
        self.__anim.easing_curve = QEasingCurve.Type.OutBack

        self.__anim.start()
