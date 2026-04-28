# PySide imports
from typing import TYPE_CHECKING, override

from engine.physics_objects import QCamera
from engine.player_profile import Profile

# local imports
from objects.ball import QBallHandler
from objects.cue import QCue

# pyside 6
from PySide6.QtCore import (
    Property,
    QMargins,
    QObject,
    QUrl,
)
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QLayout, QVBoxLayout, QWidget
from widgets.components.game.shoot_widget import QShootWidgetContainer


class QGame(QWidget):
    # the main 3d game

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        # creating game hierarchy

        self._create_game_hierarchy()
        self.__render_ui()

    def __render_ui(self):
        print("Once the app closes, there will be tons of errors, ignore them.")

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__main_layout.spacing = 0

        self.__quick_widget = QQuickWidget(self)
        self.__quick_widget.root_context().set_context_property("backend", self)
        self.__quick_widget.resize_mode = QQuickWidget.ResizeMode.SizeRootObjectToView  # pyright: ignore
        self.__quick_widget.source = QUrl("./dev/app/qt-quick/main.qml")
        self.__cue.root = self.__quick_widget.root_object()
        self.__quick_widget.install_event_filter(self.__cue)

        self.__quick_layout = QVBoxLayout(self.__quick_widget)
        self.__quick_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__quick_layout.spacing = 0

        self.__main_layout.add_widget(self.__quick_widget)

    def _create_game_hierarchy(self):

        self.__camera = QCamera(self)
        self.__balls_handler = QBallHandler(self)
        self.__cue = QCue(self, self.__balls_handler.get_ball("white"))

    @Property(QCue, constant=True)
    def cue(self) -> QCue:
        return self.__cue

    @Property(QBallHandler, constant=True)
    def balls_handler(self) -> QBallHandler:
        return self.__balls_handler

    @Property(QCamera, constant=True)
    def camera(self) -> QCamera:
        return self.__camera

    @property
    def power_widget(self) -> QShootWidgetContainer:
        return self.__power_widget

    @power_widget.setter
    def power_widget(self, value: QShootWidgetContainer):
        self.__power_widget = value
        self.__cue.power_widget = value

    @property
    def quick_widget(self) -> QQuickWidget:
        return self.__quick_widget

    @property
    def quick_layout(self) -> QLayout:
        return self.__quick_layout
