# PySide imports
from pathlib import Path
from typing import TYPE_CHECKING, cast, override

from engine.managers.profile_manager import Profile
from engine.physics_objects import QCamera

# pyside 6
from PySide6.QtCore import (
    Property,
    QMargins,
    QObject,
    Qt,
    QUrl,
    Signal,
)
from PySide6.QtGui import QVector3D
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QLayout, QVBoxLayout, QWidget
from widgets.components.game.hud import QHud
from widgets.components.game.pool_table import QCentralWidget
from widgets.components.game.shoot_widget import QShootWidgetContainer

# local imports
from widgets.components.profile_label import QProfileContainer
from widgets.components.spin_ball import QSpinBall
from widgets.objects.ball import QBallGrabber, QBallHandler
from widgets.objects.cue import QCue
from widgets.objects.trajectory_handler import QTrajectory

if TYPE_CHECKING:
    from widgets.pages.game_page import QGamePage

QML_MAIN_FILE = Path(__file__).resolve().parents[2] / "qt-quick" / "main.qml"


class QGame(QWidget):
    # the main 3d game
    onResized: Signal = Signal()
    debugWallSegmentsChanged: Signal = Signal()
    debugPocketsChanged: Signal = Signal()

    def __init__(self, parent: "QGamePage"):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        # creating game hierarchy
        self.__quick_widget = None
        self.__debug_wall_segments: list[dict[str, float]] = []
        self.__debug_pockets: list[dict[str, float]] = []
        self._create_game_hierarchy()
        self.__render_ui()

    def __render_ui(self):
        print("Once the app closes, there will be tons of errors, ignore them.")

        def _on_length_changed(v):
            self.__trajectory_handler.set_max_cue_frames(int(v))
            self.__trajectory_handler.refresh()
            self.__hud.assist_widget.onLengthChanged.connect(_on_length_changed)

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__main_layout.spacing = 0

        # QUICK WIDGET
        self.__quick_widget = QQuickWidget(self)
        self.__quick_widget.root_context().set_context_property("backend", self)
        self.__quick_widget.resize_mode = QQuickWidget.ResizeMode.SizeRootObjectToView  # pyright: ignore
        self.__quick_widget.source = QUrl.from_local_file(str(QML_MAIN_FILE))
        self.__cue.root = self.__quick_widget.root_object()

        # EVENT FILTERS
        self.__quick_widget.install_event_filter(self.__cue)
        self.__quick_widget.install_event_filter(self.__ball_grabber)

        self.__quick_layout = QVBoxLayout(self.__quick_widget)
        self.__quick_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__quick_layout.spacing = 0

        self.__main_layout.add_widget(self.__quick_widget)

        # CREATING THE WIDGETS
        self.__profile_container = QProfileContainer(self, None)
        self.__central_widget = QCentralWidget(self)
        self.__last_widget_test = QWidget(self)
        self.__last_widget_test.set_attribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )
        self.__power_widget = self.__central_widget.power_widget
        self.__cue.power_widget = self.power_widget
        self.__cue.root = self.__quick_widget.root_object()

        self.__trajectory_handler = QTrajectory(self)
        self.__cue.onRotationChanged.connect(self.__update_trajectory_orientation)

        # GAME OVERLAY
        self.__quick_layout.add_widget(self.__profile_container, 2)
        self.__quick_layout.add_widget(self.__central_widget, 5)
        self.__quick_layout.add_widget(self.__last_widget_test)

        # GAME HUD
        self.__hud = QHud(self.__quick_widget)
        self.__profile_container.raise_()
        self.__central_widget.raise_()
        self.__last_widget_test.raise_()
        self.__hud.raise_()
        self.__trajectory_handler.raise_()

        # connecting slots
        self.spin_ball.onCursorPositionChanged.connect(
            self.__cue.set_spin_position
        )
        self.__cue.onSpinChanged.connect(lambda _ : self.__trajectory_handler.refresh())

    def _create_game_hierarchy(self):

        self.__camera = QCamera(self)
        self.__balls_handler = QBallHandler(self)
        self.__cue = QCue(self, self.__balls_handler.get_ball("white"))
        self.__ball_grabber = QBallGrabber(self, self.__balls_handler.get_ball("white"))

    def __update_trajectory_orientation(self, rotation: QVector3D):
        self.__trajectory_handler.set_orientation(rotation.y())

    @property
    def sound_manager(self):
        return self.parent().sound_manager

    @property
    def trajectory(self) -> QTrajectory:
        return self.__trajectory_handler

    @property
    def spin_ball(self) -> QSpinBall:
        return self.__central_widget.spin

    @property
    def profile_container(self) -> QProfileContainer:
        return self.__profile_container

    @property
    def hud(self) -> QHud:
        return self.__hud

    @Property(QCue, constant=True)
    def cue(self) -> QCue:
        return self.__cue

    @Property(QBallHandler, constant=True)
    def balls_handler(self) -> QBallHandler:
        return self.__balls_handler

    @Property(QCamera, constant=True)
    def camera(self) -> QCamera:
        return self.__camera

    @Property("QVariantList", notify=debugWallSegmentsChanged)
    def debug_wall_segments(self) -> list[dict[str, float]]:  # pyright: ignore
        return self.__debug_wall_segments

    def set_debug_wall_segments(self, wall_segments) -> None:
        self.__debug_wall_segments = [
            {
                "x1": float(wall.p1[0]),
                "z1": float(wall.p1[1]),
                "x2": float(wall.p2[0]),
                "z2": float(wall.p2[1]),
                "nx": float(wall.normal[0]),
                "nz": float(wall.normal[1]),
            }
            for wall in wall_segments
        ]
        self.debugWallSegmentsChanged.emit()

    @Property("QVariantList", notify=debugPocketsChanged)
    def debug_pockets(self) -> list[dict[str, float]]:  # pyright: ignore
        return self.__debug_pockets

    def set_debug_pockets(self, pockets) -> None:
        self.__debug_pockets = [
            {
                "x": float(pocket.pocket_position[0]),
                "z": float(pocket.pocket_position[1]),
                "radius": float(pocket.POCKET_RADIUS),
            }
            for pocket in pockets
        ]
        self.debugPocketsChanged.emit()

    @property
    def power_widget(self) -> QShootWidgetContainer:
        return self.__power_widget

    @power_widget.setter
    def power_widget(self, value: QShootWidgetContainer):
        self.__power_widget = value
        self.__cue = QCue(self, self.__balls_handler.get_ball("white"))

    @property
    def rule_set(self) -> "RuleSet | None":
        return self.__rule_set

    @rule_set.setter
    def rule_set(self, value: 'RuleSet'):
        self.__rule_set = value

    @property
    def ux_manager(self) -> UXManager:
        return self.__ux_manager

    @property
    def quick_widget(self) -> QQuickWidget | None:
        return self.__quick_widget

    @property
    def quick_layout(self) -> QLayout:
        return self.__quick_layout

    @override
    def resize_event(self, event):
        super().resize_event(event)
        self.onResized.emit()
