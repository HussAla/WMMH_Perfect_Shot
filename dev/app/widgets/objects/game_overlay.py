# PySide imports
from pathlib import Path
from typing import TYPE_CHECKING, cast, override

from engine.managers.profile_manager import Profile
from engine.physics_objects import QCamera

# pyside 6
from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QMargins,
    QParallelAnimationGroup,
    QPointF,
    QPropertyAnimation,
    QSizeF,
    Qt,
    QUrl,
    Signal,
)
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPaintEvent, QVector3D
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QLayout, QVBoxLayout, QWidget
from ux.ux_manager import UXManager
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.end_game.heatmaps import QTableHeatmapOverlay
from widgets.components.game.fps_widget import QFPSWidget
from widgets.components.game.hud import QHud
from widgets.components.game.pool_table import QCentralWidget
from widgets.components.game.quit_btn import QQuitButton
from widgets.components.game.shoot_widget import QShootWidgetContainer

# local imports
from widgets.components.profile_label import QProfileContainer
from widgets.components.spin_ball import QSpinBall
from widgets.objects.ball import QBallGrabber, QBallHandler
from widgets.objects.cue import QCue
from widgets.objects.trajectory_handler import QTrajectory

if TYPE_CHECKING:
    from engine.game_rules import RuleSet
    from widgets.pages.game_page import QGamePage

QML_MAIN_FILE = Path(__file__).resolve().parents[2] / "qt-quick" / "main.qml"


class QTopGradientBar(QAbsolutePositionWidget):
    RELATIVE_HEIGHT = 0.22

    def __init__(self, parent: QWidget):
        super().__init__(parent)

        self.relative_position = QPointF(0, 0)
        self.relative_size = QSizeF(1, self.RELATIVE_HEIGHT)
        self.set_attribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    @override
    def paint_event(self, event: QPaintEvent):
        painter = QPainter(self)
        gradient = QLinearGradient(0, 0, 0, self.height)
        gradient.set_color_at(0.0, QColor(0, 0, 0, 255))
        gradient.set_color_at(1.0, QColor(0, 0, 0, 0))
        painter.fill_rect(self.rect, gradient)
        painter.end()


class QGame(QWidget):
    # the main 3d game
    onResized: Signal = Signal()

    def __init__(self, parent: "QGamePage"):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        # creating game hierarchy
        self.__quick_widget = None
        self.__rule_set = None
        self.__ui_animation: QParallelAnimationGroup | None = None
        self.__rule_set = None

        self._create_game_hierarchy()
        self.__render_ui()

    def __render_ui(self):
        print("Once the app closes, there will be tons of errors, ignore them.")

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
        self.__top_gradient_bar = QTopGradientBar(self.__quick_widget)
        self.__top_gradient_bar.lower()

        self.__profile_container = QProfileContainer(self.__quick_widget, None)
        self.__profile_container.relative_size = QSizeF(1, 0.3)
        self.__profile_container.relative_position = QPointF(0, -0.3)

        self.__central_widget = QCentralWidget(self.__quick_widget)
        self.__central_widget.power_widget.relative_position = QPointF(
            -QCentralWidget.SHOOT_SIZE.width(), QCentralWidget.SHOOT_POSITION.y()
        )
        self.__central_widget.spin_container.relative_position = QPointF(
            1, QCentralWidget.SPIN_POSITION.y()
        )
        self.__last_widget_test = QWidget(self)
        self.__last_widget_test.set_attribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )
        self.__last_widget_test.set_attribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.__power_widget = self.__central_widget.power_widget
        self.__cue.power_widget = self.power_widget
        self.__power_widget.onPowerChanged.connect(
            self.__camera.set_field_of_view_from_power
        )
        self.__cue.root = self.__quick_widget.root_object()

        self.__trajectory_handler = QTrajectory(self, self.__quick_widget)
        self.__cue.onRotationChanged.connect(self.__update_trajectory_orientation)
        self.__camera.onRotationChanged.connect(self.__refresh_trajectory)
        self.__heatmap_overlay = QTableHeatmapOverlay(self)

        # GAME OVERLAY
        self.__quick_layout.add_widget(self.__last_widget_test)

        # GAME HUD
        self.__hud = QHud(self.__quick_widget)
        self.__hud.relative_position = QPointF(1 + self.__hud.relative_size.width(), 1)
        self.__fps_widget = QFPSWidget(self.__quick_widget)

        # UX
        self.__ux_manager = UXManager(self)

        # QUIT BUTTOn
        self.__quit = QQuitButton(self.__quick_widget)

        # FIXING ZINDEX
        self.__top_gradient_bar.lower()
        self.__profile_container.raise_()
        self.__central_widget.raise_()
        self.__last_widget_test.raise_()
        self.__heatmap_overlay.raise_()
        self.__trajectory_handler.raise_()
        self.__fps_widget.raise_()
        self.__ux_manager.ball_highlight.raise_()
        self.__hud.raise_()
        self.__ux_manager.prompt_notice.raise_()
        self.__ux_manager.prompt_ball_type.raise_()
        self.__quit.raise_()

        # connecting slots
        self.spin_ball.onCursorPositionChanged.connect(
            self.__cue.cue_object.set_spin_position
        )

    def open_ui(self):
        self.__animate_ui(
            [
                (self.__profile_container, QPointF(0, 0)),
                (self.__power_widget, QCentralWidget.SHOOT_POSITION),
                (self.__central_widget.spin_container, QCentralWidget.SPIN_POSITION),
                (self.__hud, QPointF(1, 1)),
            ],
            QEasingCurve.Type.OutExpo,
        )

        self.__profile_container.raise_()
        self.__central_widget.raise_()
        self.__power_widget.raise_()
        self.__central_widget.spin_container.raise_()
        self.__hud.raise_()
        self.__quit.raise_()

    def close_ui(self) -> QParallelAnimationGroup:
        return self.__animate_ui(
            [
                (self.__profile_container, QPointF(0, -0.3)),
                (
                    self.__power_widget,
                    QPointF(
                        -QCentralWidget.SHOOT_SIZE.width(),
                        QCentralWidget.SHOOT_POSITION.y(),
                    ),
                ),
                (
                    self.__central_widget.spin_container,
                    QPointF(1, QCentralWidget.SPIN_POSITION.y()),
                ),
                (
                    self.__hud,
                    QPointF(
                        1,
                        1 + self.__hud.relative_size.height(),
                    ),
                ),
            ],
            QEasingCurve.Type.InExpo,
        )

    def __animate_ui(
        self,
        targets: list[tuple[QWidget, QPointF]],
        easing_curve: QEasingCurve.Type,
    ):
        if self.__ui_animation:
            self.__ui_animation.stop()
            self.__ui_animation.delete_later()

        self.__ui_animation = QParallelAnimationGroup(self)

        for widget, end_position in targets:
            self.__ui_animation.add_animation(
                self.__make_ui_animation(widget, end_position, easing_curve)
            )

        self.__ui_animation.start()
        return self.__ui_animation

    def __make_ui_animation(
        self,
        widget: QWidget,
        end_position: QPointF,
        easing_curve: QEasingCurve.Type = QEasingCurve.Type.OutExpo,
    ) -> QPropertyAnimation:
        animation = QPropertyAnimation(widget, b"relative_position_prop", self)
        animation.set_property("duration", 2000)
        animation.start_value = widget.relative_position  # pyright: ignore
        animation.end_value = end_position
        animation.easing_curve = easing_curve
        return animation

    def _create_game_hierarchy(self):

        self.__balls_handler = QBallHandler(self)
        self.__camera = QCamera(self, self.__balls_handler.get_ball("white"))
        self.__cue = QCue(self, self.__balls_handler.get_ball("white"))
        self.__ball_grabber = QBallGrabber(self, self.__balls_handler.get_ball("white"))

    def __update_trajectory_orientation(self, rotation: QVector3D):
        self.__trajectory_handler.set_orientation(rotation.y())

    def __refresh_trajectory(self, _: QVector3D):
        self.__trajectory_handler.set_orientation(self.__cue.rotation.y())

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

    @property
    def fps_widget(self) -> QFPSWidget:
        return self.__fps_widget

    @property
    def heatmap_overlay(self) -> QTableHeatmapOverlay:
        return self.__heatmap_overlay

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

    @property
    def balls_grabber(self) -> QBallGrabber:
        return self.__ball_grabber

    @power_widget.setter
    def power_widget(self, value: QShootWidgetContainer):
        self.__power_widget = value
        self.__cue = QCue(self, self.__balls_handler.get_ball("white"))

    @property
    def rule_set(self) -> "RuleSet | None":
        return self.__rule_set

    @rule_set.setter
    def rule_set(self, value: "RuleSet"):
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

    @property
    def quit_btn(self):
        return self.__quit
