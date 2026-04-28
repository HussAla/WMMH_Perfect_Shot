from typing import TYPE_CHECKING, cast, override

from numpy import radians, sin,cos,arctan2,degrees
from PySide6.QtCore import Property, QEvent, QObject, QPointF, Signal, Slot
from PySide6.QtGui import QCursor, QVector2D, QVector3D
from PySide6.QtQuick import QQuickItem
from widgets.components.game.shoot_widget import QShootWidgetContainer

if TYPE_CHECKING:
    from widgets.objects.game_overlay import QGame
    from widgets.objects.ball import QBall

def from_3d_to_2d(vec3d: QVector3D) -> QVector2D:
    return QVector2D(vec3d.x(), vec3d.y())


class QCue(QObject):
    onPositionChanged: Signal = Signal(QVector3D)
    onRotationChanged: Signal = Signal(QVector3D)
    RADIUS = 0.1   
    MAX_RADIUS = 0.3
    Y_AXIS = 1.27255

    # the 3d implementation of the cue
    def __init__(
        self,
        parent: "QGame",
        white_ball: "QBall",
    ):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.__angle = 0
        self.__delta_angle = 0.0
        self.__rotation = QVector3D(0, 0, 0)
        self.__is_mouse_held = False
        self.__white_ball = white_ball
        self.__power_widget = parent.power_widget
        self.__root = parent.quick_widget.root_object()
        self.position = QVector3D(white_ball.position.x(),white_ball.position.y(), white_ball.position.z())
        parent.install_event_filter(self)

        self.__power_widget.onPowerChanged.connect(self.__update_position)

    @property
    def root(self) -> QQuickItem | None:
        return self.__root

    @root.setter
    def root(self, value: QQuickItem | None) -> None:
        self.__root = value

    @property
    def position_2d(self) -> QPointF | None:
        if self.__root is None:
            return None

        view_3d = self.__root.find_child(QObject, "game_view_3d")
        if view_3d is None:
            return None

        return view_3d.property("whiteBallScreenPosition")  # pyright: ignore
    
    @Slot()
    def __update_position(self):
        angle_degrees = self.rotation.y()
        amplitude = self.RADIUS + self.MAX_RADIUS * self.__power_widget.power
        self.position = self.__white_ball.position + QVector3D(cos(radians(-angle_degrees)) * amplitude ,0,sin(radians(-angle_degrees)) * amplitude)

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

    @Property(QVector3D, notify=onPositionChanged)
    def position(self):  # pyright: ignore
        return self.__position

    @position.setter
    def position(self, value: QVector3D):
        self.__position = value
        self.onPositionChanged.emit(value)

    @override
    def event_filter(self, watched: QObject, event: QEvent, /) -> bool:
        result = super().event_filter(watched, event)
        parent = cast("QGame", self.parent())
        if watched is not parent and watched is not parent.quick_widget:
            return result

        event_type = event.type()
        ball_position = self.position_2d
        if ball_position is None:
            return result

        if event_type == QEvent.Type.MouseButtonPress:
            self.__is_mouse_held = True
            self.__delta_angle = 0.0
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
        angle_degrees = float(degrees(self.__angle + self.__delta_angle))
        self.rotation = QVector3D(0, angle_degrees, 0)
        self.__update_position()
        return result
