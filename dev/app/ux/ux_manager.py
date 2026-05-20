from typing import TYPE_CHECKING

from PySide6.QtCore import QObject, QSequentialAnimationGroup
from ux.ball_highlight import BallHighlight
from ux.ball_type_prompt import PromptBallType, PromptImage
from ux.notice_prompt import PromptNotice

if TYPE_CHECKING:
    from widgets.objects.ball import QBall
    from widgets.objects.game_overlay import QGame


class UXManager(QObject):
    def __init__(self, parent: "QGame"):
        super().__init__(parent)
        self.__game = parent

        if not parent.quick_widget:
            return

        self.__prompt_ball = PromptBallType(parent.quick_widget, "")
        self.__prompt_notice = PromptNotice(parent.quick_widget)
        self.__ball_highlight = BallHighlight(parent.quick_widget)

    def prompt_striped(self):
        self.__prompt_ball.prompt(PromptImage.STRIPED)

    def prompt_full(self):
        self.__prompt_ball.prompt(PromptImage.FULL)

    def prompt_winner(self) -> QSequentialAnimationGroup:
        return self.__prompt_ball.prompt(PromptImage.WINNER)

    def open_ui(self):
        self.__game.open_ui()

    def highlight_balls(self, balls: list["QBall"]):
        self.__ball_highlight.highlight(balls)

    @property
    def prompt_ball_type(self) -> PromptBallType:
        return self.__prompt_ball

    @property
    def prompt_notice(self) -> PromptNotice:
        return self.__prompt_notice

    @property
    def ball_highlight(self) -> BallHighlight:
        return self.__ball_highlight
