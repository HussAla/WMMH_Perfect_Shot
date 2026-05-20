from enum import Enum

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


class PromptImage(Enum):
    STRIPED = ":/striped_prompt"
    FULL = ":/full_prompt"
    WINNER = ":/winner_prompt"


class PromptBallType(QAbsolutePositionWidget):
    def __init__(self, parent: QWidget, image_url: str = ""):
        from __feature__ import snake_case, true_property  # pyright: ignore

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
        self.__layout.contents_margins = QMargins(0, 0, 0, 0)

        self.__image_label = QAspectRatioLabel(self, self.__image_url)
        self.__image_label.alignment = Qt.AlignmentFlag.AlignCenter
        self.__opacity_effect = QGraphicsOpacityEffect(self)
        self.__opacity_effect.opacity = 0
        self.set_graphics_effect(self.__opacity_effect)

        self.__layout.add_widget(self.__image_label)

    def prompt(self, prompt_image: PromptImage) -> QSequentialAnimationGroup:

        if self.__animation:
            self.__animation.stop()
            self.__animation.delete_later()

        self.__image_label.pixmap_original = QPixmap(prompt_image.value)
        self.prompt_size = QSize(0, 0)
        self.prompt_opacity = 1
        self.show()
        self.raise_()

        grow = QPropertyAnimation(self, b"prompt_size")
        grow.set_property("duration", 650)
        grow.start_value = QSize(0, 0)
        grow.end_value = self.parent().size
        grow.easing_curve = QEasingCurve.Type.OutBack

        pause = QPauseAnimation(2000)

        fade = QPropertyAnimation(self, b"prompt_opacity")
        fade.set_property("duration", 450)
        fade.start_value = 1
        fade.end_value = 0
        fade.easing_curve = QEasingCurve.Type.InQuad

        self.__animation = QSequentialAnimationGroup(self)
        self.__animation.add_animation(grow)
        self.__animation.add_animation(pause)
        self.__animation.add_animation(fade)
        self.__animation.finished.connect(self.hide)
        self.__animation.start()
        return self.__animation

    def get_prompt_size(self) -> QSize:
        return self.absolute_size

    def set_prompt_size(self, value: QSize):
        self.absolute_size = value

    def get_prompt_opacity(self) -> float:
        return self.__opacity_effect.opacity

    def set_prompt_opacity(self, value: float):
        self.__opacity_effect.opacity = max(0.0, min(1.0, value))
        self.update()

    prompt_size = Property(QSize, get_prompt_size, set_prompt_size)
    prompt_opacity = Property(float, get_prompt_opacity, set_prompt_opacity)
