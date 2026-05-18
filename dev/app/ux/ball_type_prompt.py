# THIS FILE DOES NOT USE FEATURE PYTHONIC SEMANTICS DUE TO IT NOT WORKING WITH ANIMATIONS
# it is normal that your code editor flag it as errors.
from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QMargins,
    QPauseAnimation,
    QPointF,
    QPropertyAnimation,
    QSequentialAnimationGroup,
    QSize,
)
from PySide6.QtGui import QPixmap, Qt
from PySide6.QtWidgets import QGraphicsOpacityEffect, QHBoxLayout, QWidget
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
    def __init__(self, parent: QWidget, image_url: str = ""):
        super().__init__(parent)

        self.anchor_point = QPointF(0.5, 0.5)
        self.relative_position = QPointF(0.5, 0.5)
        self.absolute_size = QSize(0, 0)
        self.__image_url = image_url
        self.__animation: QSequentialAnimationGroup | None = None
        self.__render_ui()
        self.hide()

    def __render_ui(self):

        self.__layout = QHBoxLayout(self)
        self.__layout.setContentsMargins(QMargins(0, 0, 0, 0))

        self.__image_label = QAspectRatioLabel(self, self.__image_url)
        self.__image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__opacity_effect = QGraphicsOpacityEffect(self)
        self.__opacity_effect.setOpacity(0)
        self.setGraphicsEffect(self.__opacity_effect)

        self.__layout.addWidget(self.__image_label)

    def prompt(self, ball_type: BallType):
        if self.__animation:
            self.__animation.stop()
            self.__animation.deleteLater()

        self.__image_label.pixmap_original = ball_type.to_image()
        self.prompt_size = QSize(0, 0)
        self.prompt_opacity = 1
        self.show()
        self.raise_()

        grow = QPropertyAnimation(self, b"prompt_size")
        grow.setDuration(650)
        grow.setStartValue(QSize(0, 0))
        grow.setEndValue(self.parent().size())
        grow.setEasingCurve(QEasingCurve.Type.OutBack)

        pause = QPauseAnimation(2000)

        fade = QPropertyAnimation(self, b"prompt_opacity")
        fade.setDuration(450)
        fade.setStartValue(1)
        fade.setEndValue(0)
        fade.setEasingCurve(QEasingCurve.Type.InQuad)

        self.__animation = QSequentialAnimationGroup(self)
        self.__animation.addAnimation(grow)
        self.__animation.addAnimation(pause)
        self.__animation.addAnimation(fade)
        self.__animation.finished.connect(self.hide)
        self.__animation.start()

    def get_prompt_size(self) -> QSize:
        return self.absolute_size

    def set_prompt_size(self, value: QSize):
        self.absolute_size = value

    def get_prompt_opacity(self) -> float:
        return self.__opacity_effect.opacity()

    def set_prompt_opacity(self, value: float):
        self.__opacity_effect.setOpacity(value)

    prompt_size = Property(QSize, get_prompt_size, set_prompt_size)
    prompt_opacity = Property(float, get_prompt_opacity, set_prompt_opacity)
