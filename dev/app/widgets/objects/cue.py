from typing import TYPE_CHECKING, cast, override
import numpy as np

from engine.managers.settings_manager import SettingsManager
from engine.physics_objects import Cue
from numpy import arctan2, cos, degrees, radians, sign, sin, pi
from PySide6.QtCore import Property, QEvent, QObject, QPointF, Signal, Slot
from PySide6.QtGui import QCursor, QVector2D, QVector3D
from PySide6.QtQuick import QQuickItem
from widgets.components.game.shoot_widget import QShootWidgetContainer

if TYPE_CHECKING:
    from widgets.objects.ball import QBall
    from widgets.objects.game_overlay import QGame


def from_3d_to_2d(vec3d: QVector3D) -> QVector2D:
    return QVector2D(vec3d.x(), vec3d.y())


class QCue(QObject):
    onPositionChanged: Signal = Signal(QVector3D)
    onRotationChanged: Signal = Signal(QVector3D)
    on2dRotationChanged: Signal = Signal(float)
    onCueShoot: Signal = Signal(float)
    onVisualChanged: Signal = Signal(bool)
    onSpinChanged : Signal = Signal(QPointF)

    MAX_MARGIN = 0.3
    Y_AXIS = 1.27255
    TILT = 15

    # the 3d implementation of the cue
    def __init__(self, parent: "QGame", white_ball: "QBall"):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.__angle = pi
        self.__delta_angle = 0.0
        self.__settings_manager = parent.parent().settings_manager
        self.__rotation = QVector3D(0, 0, 0)
        self.__is_mouse_held = False
        self.__white_ball = white_ball
        self.position = QVector3D(
            white_ball.position.x(), white_ball.position.y(), white_ball.position.z()
        )
        self.__radius = 0.0
        self.__is_visible = True
        self.__root = None
        self.__cue = Cue()
        self.__power_widget = None
        self.__spin_pos = QPointF(0, 0)
        self.__smoothed_angle : float = float(degrees(self.__angle)) * -1

        self.on2dRotationChanged.connect(self.__cue.set_orientation)
        initial_angle_deg = float(degrees(self.__angle)) * -1 # -180
        self.rotation = QVector3D(0, initial_angle_deg, 15)

    @property
    def cue_object(self) -> Cue:
        return self.__cue

    @Property(bool, notify=onVisualChanged)
    def visible(self) -> bool:
        return self.__is_visible

    @visible.setter
    def visible(self, value: bool):
        self.__is_visible = value
        self.onVisualChanged.emit(value)

    @property
    def power_widget(self) -> QShootWidgetContainer:
        return self.__power_widget

    @power_widget.setter
    def power_widget(self, value: QShootWidgetContainer) -> None:
        self.__power_widget = value
        self.__power_widget.onPowerChanged.connect(self.update_position)
        self.__power_widget.onHandleShoot.connect(self.onCueShoot)
        self.__update_position()

    @property
    def root(self) -> QQuickItem | None:
        return self.__root

    @root.setter
    def root(self, value: QQuickItem) -> None:
        self.__root = value

    @property
    def radius(self):
        if not self.__root:
            return 0.0
        if self.__radius is None or self.__radius == 0.0:
            self.__radius = self.__root.find_child(QObject, "white").property("radius")
        return self.__radius

    @property
    def position_2d(self) -> QPointF | None:
        if self.__root is None:
            return None

        view_3d = self.__root.find_child(QObject, "game_view_3d")
        if view_3d is None:
            return None

        return view_3d.property("whiteBallScreenPosition")  # pyright: ignore

    @Slot()
    def update_position(self):
        if not self.__power_widget:
            return
        angle_degrees = self.rotation.y()  # pyright: ignore
        amplitude = self.radius + self.MAX_MARGIN * self.__power_widget.power
        self.position = self.__white_ball.position + QVector3D(
            cos(radians(-angle_degrees)) * amplitude,
            0,
            sin(radians(-angle_degrees)) * amplitude,
        )

    @Slot()
    def reset_aim(self):
        self.__update_position()
        self.on2dRotationChanged.emit(self.rotation.y())

    @property
    def cursor_position_2d(self) -> QPointF:
        parent = cast("QGame", self.parent())
        return QPointF(parent.map_from_global(QCursor.pos()))

    @Property(QVector3D, notify=onRotationChanged)
    def rotation(self):  # pyright: ignore
        return self.__rotation

    @rotation.setter
    def rotation(self, value: QVector3D):
        self.__rotation = value
        self.onRotationChanged.emit(value)
        self.on2dRotationChanged.emit(value.y())

    @Property(QVector3D, notify=onPositionChanged)
    def position(self):  # pyright: ignore
        return self.__position

    @position.setter
    def position(self, value: QVector3D):
        self.__position = value
        self.onPositionChanged.emit(value)

    @Property(QPointF, notify=onSpinChanged)
    def spin_pos(self):
        return self.__spin_pos
    
    @Slot(QPointF)
    def set_spin_position(self, value : QPointF):
        self.__spin_pos = value
        self.cue_object.hit_offset = np.array([value.x(), value.y()])
        self.onSpinChanged.emit(value)

    @override
    def event_filter(self, watched: QObject, event: QEvent, /) -> bool:
        # if self.__settings_manager._tablet_enabled:
        # disable the mouse controls if the tablet is enabled
        #    return True
        result = False
        parent = cast("QGame", self.parent())
        event.set_accepted(False)
        if watched is not parent.quick_widget or not self.visible:
            return result

        event_type = event.type()
        ball_position = self.position_2d
        if ball_position is None:
            return result

        if event_type == QEvent.Type.MouseButtonPress:
            self.__is_mouse_held = True
            self.__delta_angle = 0.0
            # deactivate camera rotation
            self.parent().camera
            initial_vec = QVector2D(self.cursor_position_2d - ball_position)
            if initial_vec.length() == 0.0:
                return result

            self.__initial_direction = initial_vec

        elif event_type == QEvent.Type.MouseButtonRelease:
            if self.__is_mouse_held:
                self.__angle += self.__delta_angle
                self.__delta_angle = 0.0
                self.__is_mouse_held = False
            return result

        if event_type != QEvent.Type.MouseMove or not self.__is_mouse_held:
            return result
        current_vec = QVector2D(self.cursor_position_2d - ball_position)

        if current_vec.length() == 0.0 or self.__initial_direction.length() == 0.0:
            return result

        # take the angle
        a1 = arctan2(self.__initial_direction.y(), self.__initial_direction.x())
        a2 = arctan2(current_vec.y(), current_vec.x())
        delta = a2 - a1

        self.__delta_angle = cast(float, delta)
        angle_degrees = float(degrees(self.__angle + self.__delta_angle)) * -1
        diff = angle_degrees - self.__smoothed_angle
        # normalize the angle to -180 to 180 degrees so it doesn't do a full rotation
        while diff > 180:
            diff -= 360
        while diff < -180:
            diff += 360
        SMOOTHING = 0.25 # 0.0 = no movement, 1.0 = instant snappy movement
        self.__smoothed_angle += diff * SMOOTHING
        self.rotation = QVector3D(0, self.__smoothed_angle, 15)
        self.__update_position()
        event.accept()
        return True
