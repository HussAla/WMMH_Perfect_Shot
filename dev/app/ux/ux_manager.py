from typing import TYPE_CHECKING

from PySide6.QtCore import QObject
from ux.ball_type_prompt import BallType, PromptBallType
from ux.notice_prompt import PromptNotice

if TYPE_CHECKING:
    from widgets.objects.game_overlay import QGame


class UXManager(QObject):
    def __init__(self, parent: "QGame"):
        super().__init__(parent)
        self.__game = parent

        if not parent.quick_widget:
            return

        self.__prompt_ball = PromptBallType(parent.quick_widget, "")
        self.__prompt_notice = PromptNotice(parent.quick_widget)

    def prompt_striped(self):
        self.__prompt_ball.prompt(BallType(True))

    def prompt_full(self):
        self.__prompt_ball.prompt(BallType(False))

    def open_ui(self):
        self.__game.open_ui()

    @property
    def prompt_ball_type(self) -> PromptBallType:
        return self.__prompt_ball

    @property
    def prompt_notice(self) -> PromptNotice:
        return self.__prompt_notice
