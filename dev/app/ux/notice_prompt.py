from enum import Enum

from engine.managers.settings_manager import SettingsManager
from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QMargins,
    QPauseAnimation,
    QPointF,
    QPropertyAnimation,
    QSequentialAnimationGroup,
    QSizeF,
)
from PySide6.QtGui import QPixmap
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QGraphicsOpacityEffect, QHBoxLayout
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioLabel


class NoticeType(Enum):
    NOT_4_BALL_HIT_WALL = ":/4_ball_break"
    WHITE_BALL_NO_COLLISION = ":/white_ball_no_collision"
    TIMER_END = ":/timer_end_notice"
    WRONG_BALL = ":/illegal_shot"
    INVALID_SHOT = ":/invalid_shot"
    WHITE_BALL_POCKETED = ":/white_ball_pocketed"


class PromptNotice(QAbsolutePositionWidget):
    RELATIVE_SIZE = QSizeF(0.65, 0.2)
    NULL_SIZE = QSizeF(0, 0)

    def __init__(self, parent: QQuickWidget) -> None:
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.__animation = None
        self.__settings_manager: SettingsManager = (
            parent.parent().parent().settings_manager  # pyright: ignore
        )
        self.__render_ui()

    def __render_ui(self):
        self.anchor_point = QPointF(0.5, 1)
        self.relative_position = QPointF(0.5, 0.95)
        self.relative_size = self.NULL_SIZE

        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__opacity_effect = QGraphicsOpacityEffect(self)
        self.__opacity_effect.opacity = 0
        self.set_graphics_effect(self.__opacity_effect)

        # handling the image

        self.__label = QAspectRatioLabel(self, "")

        self.__main_layout.add_widget(self.__label)

    def prompt(self, notice_type: NoticeType):

        if not self.__settings_manager._show_fouls:
            return

        if self.__animation:
            self.__animation.stop()
            self.__animation.delete_later()

        self.__animation = QSequentialAnimationGroup(self)
        self.__label.pixmap_original = QPixmap(notice_type.value)
        self.prompt_size = self.NULL_SIZE
        self.prompt_opacity = 1
        self.show()
        self.raise_()

        # setting the properties of the animations
        grow = QPropertyAnimation(self, b"prompt_size")
        grow.start_value = self.NULL_SIZE
        grow.end_value = self.RELATIVE_SIZE
        grow.set_property("duration", 1000)  # pyright: ignore
        grow.easing_curve = QEasingCurve.Type.OutExpo

        pause = QPauseAnimation(2000)

        fade = QPropertyAnimation(self, b"prompt_opacity")
        fade.start_value = 1
        fade.end_value = 0
        fade.set_property("duration", 450)  # pyright: ignore
        fade.easing_curve = QEasingCurve.Type.InQuad

        self.__animation.add_animation(grow)
        self.__animation.add_animation(pause)
        self.__animation.add_animation(fade)
        self.__animation.finished.connect(self.hide)

        self.__animation.start()

    def get_prompt_size(self) -> QSizeF:
        return self.relative_size

    def set_prompt_size(self, value: QSizeF):
        self.relative_size = value

    def get_prompt_opacity(self) -> float:
        return self.__opacity_effect.opacity

    def set_prompt_opacity(self, value: float):
        self.__opacity_effect.opacity = value

    prompt_size = Property(QSizeF, get_prompt_size, set_prompt_size)
    prompt_opacity = Property(float, get_prompt_opacity, set_prompt_opacity)
