from typing import TYPE_CHECKING, cast, override

from engine.physics_objects import Ball, BallColor, BallStyle
from numpy import array, clip, ndarray, result_type
from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QEvent,
    QObject,
    QPoint,
    QPointF,
    QPropertyAnimation,
    Signal,
    Slot,
)
from PySide6.QtGui import QCursor, QQuaternion, QVector2D, QVector3D
from widgets.objects.cue import QCue

if TYPE_CHECKING:
    from engine.game_rules import RuleSet
    from widgets.objects.game_overlay import QGame


BALL_DICT = {
    "yellow_full": BallStyle(BallColor.YELLOW, False),
    "blue_striped": BallStyle(BallColor.BLUE, True),
    "red_full": BallStyle(BallColor.RED, False),
    "blue_full": BallStyle(BallColor.BLUE, False),
    "dark_red_striped": BallStyle(BallColor.DARK_RED, True),
    "yellow_striped": BallStyle(BallColor.YELLOW, True),
    "green_full": BallStyle(BallColor.GREEN, False),
    "purple_striped": BallStyle(BallColor.PURPLE, True),
    "orange_full": BallStyle(BallColor.ORANGE, False),
    "green_striped": BallStyle(BallColor.GREEN, True),
    "purple_full": BallStyle(BallColor.PURPLE, False),
    "red_striped": BallStyle(BallColor.RED, True),
    "orange_striped": BallStyle(BallColor.ORANGE, True),
    "dark_red_full": BallStyle(BallColor.DARK_RED, False),
    "white": BallStyle(BallColor.EMPTY, True),
    "black": BallStyle(BallColor.BLACK, False),
}

BALL_START_POSITIONS = {
    "yellow_full": QVector3D(0.295624, 0.795254, -0.003177),
    "blue_striped": QVector3D(0.47054, 0.795254, -0.105643),
    "red_full": QVector3D(0.426694, 0.795254, -0.0800573),
    "blue_full": QVector3D(0.339228, 0.795254, -0.0287884),
    "dark_red_striped": QVector3D(0.339263, 0.795254, 0.0221801),
    "yellow_striped": QVector3D(0.382831, 0.795254, -0.0544212),
    "green_full": QVector3D(0.383017, 0.795254, 0.0474667),
    "purple_striped": QVector3D(0.426694, 0.795254, -0.0290686),
    "orange_full": QVector3D(0.426694, 0.795254, 0.0220215),
    "green_striped": QVector3D(0.426694, 0.795254, 0.0732849),
    "purple_full": QVector3D(0.470305, 0.795254, -0.00356185),
    "red_striped": QVector3D(0.470585, 0.795254, -0.054774),
    "orange_striped": QVector3D(0.4704, 0.795254, 0.0478203),
    "dark_red_full": QVector3D(0.470798, 0.795254, 0.0988432),
    "white": QVector3D(-0.601481, 0.795254, -0.003177),
    "black": QVector3D(0.382804, 0.795254, -0.0034503),
}


class QBall(QObject):
    onPositionChanged: Signal = Signal(QVector3D)
    onPosition2DChanged: Signal = Signal(QPointF)
    onRadius2DChanged: Signal = Signal(float)
    onRotationChanged: Signal = Signal(QQuaternion)
    onPocketedChanged: Signal = Signal(bool)
    onPocketFallFinished: Signal = Signal()
    onVisibleChanged: Signal = Signal(bool)

    Y_AXIS: float = 0.795254
    POCKET_FALL_DISTANCE: float = 0.28
    POCKET_FALL_DURATION_MS: int = 450

    def __init__(self, parent: QObject, position: QVector3D, ball_style: BallStyle):
        super().__init__(parent)
        self._position = position
        self._position_2d = QPointF()
        self._radius_2d = 0.0
        self._rotation = QQuaternion()
        self._ball_style = ball_style
        self._ball = Ball(array([position.x(), position.z()]))
        self._is_pocketed = self._ball.is_pocketed
        self.__visible = True
        self._fall_animation = QPropertyAnimation(self, b"position", self)
        self._is_fall_animation_running = False

        self._ball.onPositionChanged.connect(self.set_position)
        self._ball.onOrientationChanged.connect(self.set_orientation)
        self._ball.onPocketedChanged.connect(self.set_pocketed)
        self._fall_animation.finished.connect(self.__on_fall_animation_finished)

    @property
    def ball_object(self) -> Ball:
        return self._ball

    @property
    def ball_style(self) -> BallStyle:
        return self._ball_style

    @Property(QVector3D, notify=onPositionChanged)
    def position(self) -> QVector3D:  # pyright: ignore
        return self._position

    @position.setter
    def position(self, value: QVector3D) -> None:
        self._position = value
        self.onPositionChanged.emit(value)

    # do not touch this, it is handled by qml
    @Property(QPointF, notify=onPosition2DChanged)
    def position_2d(self) -> QPointF:  # pyright: ignore
        return self._position_2d

    @position_2d.setter
    def position_2d(self, value: QPointF) -> None:
        if self._position_2d == value:
            return
        self._position_2d = value
        self.onPosition2DChanged.emit(value)

    @Property(float, notify=onRadius2DChanged)
    def radius_2d(self) -> float:  # pyright: ignore
        return self._radius_2d

    @radius_2d.setter
    def radius_2d(self, value: float) -> None:
        if self._radius_2d == value:
            return
        self._radius_2d = value
        self.onRadius2DChanged.emit(value)

    @Property(QQuaternion, notify=onRotationChanged)
    def rotation(self) -> QQuaternion:  # pyright: ignore
        return self._rotation

    @rotation.setter
    def rotation(self, value: QQuaternion) -> None:
        self._rotation = value
        self.onRotationChanged.emit(value)

    @Property(bool, notify=onPocketedChanged)
    def is_pocketed(self) -> bool:  # pyright: ignore
        return self._is_pocketed

    @is_pocketed.setter
    def is_pocketed(self, value: bool) -> None:
        if self._is_pocketed == value:
            return
        self._is_pocketed = value
        self.onPocketedChanged.emit(value)

    @property
    def is_pocket_animation_running(self) -> bool:
        return self._is_fall_animation_running

    @Slot(object)
    def set_position(self, position: ndarray):
        if self.is_pocketed:
            return
        self.position = QVector3D(float(position[0]), self.Y_AXIS, float(position[1]))

    @Slot(QVector3D)
    def set_orientation(self, orientation: QQuaternion):
        self.rotation = orientation  # pyright: ignore

    @Slot(bool)
    def set_pocketed(self, is_pocketed: bool):
        self.is_pocketed = is_pocketed
        self._fall_animation.stop()

        if is_pocketed:
            self._is_fall_animation_running = True
            self._fall_animation.start_value = self.position
            self._fall_animation.end_value = QVector3D(
                self.position.x(),
                self.Y_AXIS - self.POCKET_FALL_DISTANCE,
                self.position.z(),
            )
            self._fall_animation.start()
            return

        self._is_fall_animation_running = False
        self.position = QVector3D(
            float(self._ball.position[0]),
            self.Y_AXIS,
            float(self._ball.position[1]),
        )

    def __on_fall_animation_finished(self):
        if not self._is_fall_animation_running:
            return

        self._is_fall_animation_running = False
        self.onPocketFallFinished.emit()

    @Property(bool, notify=onVisibleChanged)
    def visible(self) -> bool:
        return self.__visible

    @visible.setter
    def visible(self, value: bool):
        self.__visible = value
        self.onVisibleChanged.emit(value)


class QBallHandler(QObject):
    # a class that handles all the balls together

    def __init__(self, parent: QObject):
        from __feature__ import snake_case, true_property

        super().__init__(parent)
        self.__balls: dict[str, QBall] = {}

        self.__init_balls()  # create the balls

    def __init_balls(self):
        for key, ball_style in BALL_DICT.items():
            ball = QBall(self, BALL_START_POSITIONS[key], ball_style)
            self.__balls[key] = ball

    @Slot(str, result=QBall)
    def get_ball(self, object_name: str) -> QBall:
        # this is a qml slot, you can still use it in python
        return self.__balls[object_name]

    def get_all_balls(self) -> list[QBall]:
        # returns a list of QBall of all balls with the white one in index = 0
        balls = list(self.__balls.values())
        white_ball = self.get_ball("white")

        balls.remove(white_ball)
        balls.insert(0, white_ball)

        return balls

    def reset_positions(self):
        for key, ball in self.__balls.items():
            pos = BALL_START_POSITIONS[key]  # pyright: ignore
            ball._fall_animation.stop()
            ball._is_fall_animation_running = False
            ball.is_pocketed = False
            ball.visible = True
            ball.ball_object.is_pocketed = False
            ball.ball_object.velocity = array([0.0, 0.0])
            ball.ball_object.angular_velocity = array([0.0, 0.0, 0.0])
            ball.ball_object.is_moving = False
            ball.ball_object.position = array([pos.x(), pos.z()])


class QBallGrabber(QObject):
    BALL_RADIUS: float = 0.0285
    MAX_X = 1.1102 - 0.0285
    MAX_Y = 0.58886 - 0.0285
    GRAB_DISTANCE = 40  # from how far of the white ball will the grab be considered

    def __init__(self, parent: "QGame", ball: QBall):
        super().__init__(parent)

        self.__is_grabbing = False
        self.__is_in_hand = False  # means that the ball is currently getting moved.
        self.__ball: QBall = ball

    @property
    def is_grabbing(self) -> bool:
        return self.__is_grabbing

    def start_grab(self):
        self.__is_grabbing = True

    def stop_grab(self):
        self.__is_grabbing = False

    @override
    def event_filter(self, watched: QObject, event: QEvent, /) -> bool:
        event.set_accepted(False)
        if not self.parent().quick_widget:  # pyright: ignore
            return False

        if (
            self.__is_grabbing and watched is self.parent().quick_widget  # pyright: ignore
        ):
            match event.type():
                case QEvent.Type.MouseMove:
                    if not self.__is_in_hand:
                        # the mouse moved, but the ball is not in the hand.
                        event.set_accepted(False)
                        return False

                    # now the case where the mouse moved and the ball is in the hand
                    # we simply update its position to match the cursor's
                    view = (
                        cast("QGame", self.parent())
                        .quick_widget.root_object()  # pyright: ignore
                        .find_child(QObject, "game_view_3d")
                    )
                    if view is None:
                        return False

                    cursor_pos = self.parent().quick_widget.map_from_global(
                        QCursor.pos()
                    )  # pyright: ignore

                    view.set_property("cursorScreenPosition", QPointF(cursor_pos))  # pyright: ignore
                    dedicated_position = view.property("cursorWhiteBallPlanePosition")  # pyright: ignore

                    # check if the ball will collide with another
                    if self.is_colliding(dedicated_position):
                        return True

                    self.__ball.position = QVector3D(
                        clip(dedicated_position.x(), -self.MAX_X, self.MAX_X),
                        self.__ball.position.y(),  # pyright: ignore
                        clip(dedicated_position.z(), -self.MAX_Y, self.MAX_Y),
                    )  # pyright: ignore
                    self.__ball.ball_object.position = array(
                        [self.__ball.position.x(), self.__ball.position.z()]  # pyright: ignore
                    )
                    return True
                case QEvent.Type.MouseButtonPress:
                    # the mouse was pressed
                    # first look if the cursor is at grabbable distance from the ball

                    cursor_pos = self.parent().quick_widget.map_from_global(
                        QCursor.pos()
                    )  # pyright: ignore

                    delta: QVector2D = QVector2D(
                        cursor_pos - self.__ball.position_2d.to_point()  # pyright: ignore
                    )
                    if delta.length_squared() >= self.GRAB_DISTANCE**2:
                        # we are too far from the white ball, we just ignore
                        return False

                    self.__is_in_hand = True

                    # disable the controls
                    # because you can't control the cue and grab the ball
                    rule_set: RuleSet | None = cast("QGame", self.parent()).rule_set

                    if rule_set:
                        rule_set.toggle_controls(False)

                    event.accept()
                    return True
                case QEvent.Type.MouseButtonRelease:
                    # reenable the controls and change the handling state
                    self.__is_in_hand = False

                    rule_set: RuleSet | None = cast("QGame", self.parent()).rule_set

                    if rule_set:
                        rule_set.toggle_controls(True)

        return False

    def is_colliding(self, pos: QVector3D) -> bool:

        for ball in cast("QGame", self.parent()).balls_handler.get_all_balls():
            if ball is not self.__ball and not ball.is_pocketed:
                delta: QVector3D = ball.position - pos
                if delta.length_squared() < (2 * self.BALL_RADIUS) ** 2:
                    return True

        return False
