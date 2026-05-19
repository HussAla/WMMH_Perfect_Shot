from enum import Enum, auto

import numpy as np
from numpy import cos, floor, pi, sin
from PySide6.QtCore import Property, QObject, QPoint, QPointF, QTimer, Signal, Slot
from PySide6.QtGui import QPainter, QPixmap, QQuaternion, QVector3D
from shibokensupport import (
    feature,  # type: ignore[import-not-found]  # type: ignore[import-not-found]
)

feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()


from engine.managers.sound_manager import SoundManager


class BallColor(Enum):
    YELLOW = auto()
    BLUE = auto()
    RED = auto()
    PURPLE = auto()
    ORANGE = auto()
    GREEN = auto()
    DARK_RED = auto()
    BLACK = auto()
    EMPTY = auto()


class BallStyle:
    SLOT_WIDTH: int = 162
    SLOT_HEIGHT: int = 101
    PADDING_1: int = 3
    PADDING_2: int = 18
    PADDING_Y: int = 23

    def __init__(
        self, ball_color: BallColor, is_striped: bool, sprite_sheet: QPixmap = None
    ) -> None:
        super().__init__()

        self.__SPRITE_SHEET: QPixmap = sprite_sheet
        self.__ball_color = ball_color
        self.__is_striped = is_striped

        if ball_color == BallColor.EMPTY:
            self.__is_striped = True  # force the "stripes" for the empty slot

    # read-only
    @property
    def ball_color(self) -> BallColor:
        return self.__ball_color

    # read-only
    @property
    def is_striped(self) -> bool:
        return self.__is_striped

    @property
    def number(self) -> int:
        return (
            self.ball_color.value
            - 1
            + (8 if self.__is_striped else 0)
            - (1 if self.ball_color == BallColor.EMPTY else 0)
        )

    # read-only
    @property
    def slot_pixmap(self) -> QPixmap:
        if self.__SPRITE_SHEET is None:
            return QPixmap()
        # it should return a pixmap of its corresponding slot image
        row = self.number // 4  # the row of the sprite-sheet, from 0-3
        column = self.number % 4  # the current column ranging from 0-3

        # I know it is over complicated due to it having an asymetrical padding
        X = int(
            column * BallStyle.SLOT_WIDTH
            + floor(column / 2) * BallStyle.PADDING_1
            + round(column / 3) * BallStyle.PADDING_2
        )
        Y = int(row * BallStyle.SLOT_HEIGHT + BallStyle.PADDING_Y * row)

        return self.__SPRITE_SHEET.copy(
            X, Y, BallStyle.SLOT_WIDTH, BallStyle.SLOT_HEIGHT
        )
    

class PhysicsBall: 
    """ math and physics elements of Ball and SimBall classes """
    __slots__ = ()
    # Idea to use __slots__ to use less RAM by Gemini 3.1
    # __slots__ prevents the class from creating a unique dictionnary for itself, saving memory.
    # Here, PhysicsBall is just just gives the equations to apply to whoever uses them, without
    # storing any values or variables (no __init__). SimBall, which inherits from PhysicsBall, will store the 
    # values and variables and is its own object that has memory. SimBall defines only 6 slots, 
    # so it can only ever have 6 items, which are the 6 needed in PhysicsBall's equations.
    # Then, unlike a dictionnary, to acesss that value, it simply goes to the right slot and 
    # accesses its value. PhysicsBall doesn't need slots, but its children do, so its slot is empty.

    MASS: float = 0.165
    BALL_RADIUS: float = 0.0285
    RESTITUTION_BALL: float = (0.95) # how much kinetic energy is preserved in a collision
    # (1 = perfectly elastic (complete enrgy transfer) and 0 = all energy lost)
    RESTITUTION_WALL : float = 0.85
    INERTIA : float = (2/5) * MASS * (BALL_RADIUS**2) # how hard is it to change the spin (2/5*m*r^2)
    MU_SLIDING : float = 0.2 # friction coeff between ball and cloth when sliding
    MU_ROLLING : float = 0.02 # friction coeff between ball and cloth when rolling
    GRAVITY : float = 9.82 # for normal force (N = m*g)
    LIMIT : float = 1e-5 # small value close to 0
    MAX_SHOT_SPEED : float = 7.0 # m/s
    DRAG_SPEED_THRESHOLD = 0.05  # m/s

    def get_state(self) -> np.ndarray:
        return np.array(
            [
            self.position[0], self.position[1],
            self.velocity[0], self.velocity[1],
            self.angular_velocity[0], self.angular_velocity[1], self.angular_velocity[2],
            ]
        )

    def set_state(self, state: np.ndarray) -> None:
        self.position = state[0:2].copy()
        self.velocity = state[2:4].copy()
        self.angular_velocity = state[4:7].copy()


    def _derivative(self, state: np.ndarray) -> np.ndarray:
        vx, vy = state[2], state[3]
        wx, wy, wz = state[4], state[5], state[6]

        speed = np.sqrt(vx**2 + vy**2)
        omega_mag = np.sqrt(wx**2 + wy**2 + wz**2)

        if speed < self.LIMIT and omega_mag < self.LIMIT:
            return np.zeros(7)

        v_contact_x = vx - wy * self.BALL_RADIUS
        v_contact_y = vy + wx * self.BALL_RADIUS
        v_contact_speed = np.sqrt(v_contact_x**2 + v_contact_y**2)

        ax, ay = 0.0, 0.0
        dwx, dwy, dwz = 0.0, 0.0, 0.0

        if v_contact_speed > self.LIMIT:
            # Sliding friction with drag at low contact speeds
            friction_mag = self.MU_SLIDING * self.GRAVITY
            if v_contact_speed < self.DRAG_SPEED_THRESHOLD:
                friction_mag *= v_contact_speed / self.DRAG_SPEED_THRESHOLD

            ax = -friction_mag * (v_contact_x / v_contact_speed)
            ay = -friction_mag * (v_contact_y / v_contact_speed)

            dwx = (5 / 2) * ay / self.BALL_RADIUS
            dwy = -(5 / 2) * ax / self.BALL_RADIUS
        else:
            # Rolling friction with drag at low speeds
            if speed > self.LIMIT:
                friction_mag = self.MU_ROLLING * self.GRAVITY
                if speed < self.DRAG_SPEED_THRESHOLD:
                    friction_mag *= speed / self.DRAG_SPEED_THRESHOLD

                ax = -friction_mag * (vx / speed)
                ay = -friction_mag * (vy / speed)
                dwx = -ay / self.BALL_RADIUS
                dwy = ax / self.BALL_RADIUS

        # Lateral swerve effect from sidespin (wz)
        if speed > self.LIMIT and abs(wz) > self.LIMIT:
            lateral_dir = np.array([-vy, vx]) / speed
            lateral_strength = min(abs(wz) * self.BALL_RADIUS, 1.0)
            lateral_acc = (
                lateral_dir
                * np.sign(wz)
                * self.MU_ROLLING
                * self.GRAVITY
                * lateral_strength
                * 0.2
            )
            ax += lateral_acc[0]
            ay += lateral_acc[1]

            dwx -= lateral_acc[1] / self.BALL_RADIUS
            dwy += lateral_acc[0] / self.BALL_RADIUS

        # Sidespin friction with drag at low speeds
        if abs(wz) > self.LIMIT:
            wz_friction = self.MU_ROLLING * self.GRAVITY / self.BALL_RADIUS * 2.0
            if abs(wz) < self.DRAG_SPEED_THRESHOLD / self.BALL_RADIUS:
                wz_friction *= abs(wz) * self.BALL_RADIUS / self.DRAG_SPEED_THRESHOLD
            dwz = -np.sign(wz) * wz_friction

        return np.array([vx, vy, ax, ay, dwx, dwy, dwz])
    
    def _rk4_step(self, dt: float) -> None:
        state = self.get_state()
        k1 = self._derivative(state)
        k2 = self._derivative(state + dt / 2 * k1)
        k3 = self._derivative(state + dt / 2 * k2)
        k4 = self._derivative(state + dt * k3)
        self.set_state(state + (dt / 6) * (k1 + 2 * k2 + 2 * k3 + k4))


    def apply_friction(self, dt: float) -> None:
        self._rk4_step(dt)


    def apply_force(self, impulse: float, direction: np.ndarray) -> None:
        self.velocity += (impulse / self.MASS) * direction


    def apply_spin(
        self, hit_offset: np.ndarray, orientation: np.ndarray, impulse: float) -> None:
        offset_x = hit_offset[0] * self.BALL_RADIUS
        offset_y = hit_offset[1] * self.BALL_RADIUS

        # Sidespin (Torque around Z axis)
        torque_z = -offset_x * impulse * 0.1
        dwz = torque_z / self.INERTIA

        # Topspin/Backspin (Torque around horizontal axis perpendicular to aim)
        roll_axis = np.array([-orientation[1], orientation[0]])
        torque_roll = offset_y * impulse * 0.1
        dw_roll = torque_roll / self.INERTIA

        self.angular_velocity[0] += dw_roll * roll_axis[0]
        self.angular_velocity[1] += dw_roll * roll_axis[1]
        self.angular_velocity[2] += dwz


class SimBall(PhysicsBall):
    __slots__ = ("position", "velocity", "angular_velocity", "is_pocketed", "is_moving", "is_draggable")

    def __init__(self, ball: "Ball"):
        self.position = ball.position.copy()
        self.velocity = ball.velocity.copy()
        self.angular_velocity = ball.angular_velocity.copy()
        self.is_pocketed = ball.is_pocketed
        self.is_moving = ball.is_moving
        self.is_draggable = ball.is_draggable

    @classmethod
    def from_state(cls, position: np.ndarray, velocity: np.ndarray, angular_velocity: np.ndarray | None = None) -> "SimBall":
        sim = cls.__new__(cls)
        sim.position = position.copy()
        sim.velocity = velocity.copy()
        sim.angular_velocity = np.zeros(3) if angular_velocity is None else angular_velocity.copy()
        sim.is_pocketed = False
        sim.is_moving = True
        sim.is_draggable = False
        return sim



class Ball(QObject, PhysicsBall):
    # QObject works with its own dict system, so Ball doesn't work with __slots__
    onPositionChanged: Signal = Signal(object)
    onOrientationChanged: Signal = Signal(QQuaternion)
    onPocketedChanged: Signal = Signal(bool)

    def __init__(self, ball_position) -> None:
        super().__init__()
        self._position: np.ndarray = ball_position
        self._velocity: np.ndarray = np.zeros(2)
        self._angular_velocity: np.ndarray = np.zeros(3)  # [wx, wy, wz] in rad/s
        self._spin: float = 0.0
        self._is_pocketed: bool = False
        self._is_draggable: bool = False
        self._is_moving: bool = False
        self._orientation: QQuaternion = QQuaternion()

    @property
    def position(self) -> np.ndarray:
        return self._position

    @position.setter
    def position(self, pos: np.ndarray) -> None:
        self._position = pos
        self.onPositionChanged.emit(self._position)

    @property
    def velocity(self) -> np.ndarray:
        return self._velocity

    @velocity.setter
    def velocity(self, velocity: np.ndarray) -> None:
        self._velocity = velocity

    @property
    def angular_velocity(self) -> np.ndarray:
        return self._angular_velocity

    @angular_velocity.setter
    def angular_velocity(self, ang_velocity: np.ndarray) -> None:
        self._angular_velocity = ang_velocity

    @property
    def spin(self) -> float:
        return self._spin

    @spin.setter
    def spin(self, spin: float) -> None:
        self._spin = spin

    @property
    def is_pocketed(self) -> bool:
        return self._is_pocketed

    @is_pocketed.setter
    def is_pocketed(self, boolean: bool) -> None:
        if self._is_pocketed == boolean:
            return
        self._is_pocketed = boolean
        self.onPocketedChanged.emit(boolean)

    @property
    def is_draggable(self) -> bool:
        return self._is_draggable

    @is_draggable.setter
    def is_draggable(self, boolean: bool) -> None:
        self._is_draggable = boolean

    @property
    def is_moving(self) -> bool:
        return self._is_moving

    @is_moving.setter
    def is_moving(self, boolean: bool) -> None:
        self._is_moving = boolean

    @property
    def orientation(self) -> QQuaternion:
        return self._orientation

    @orientation.setter
    def orientation(self, quaternion: QQuaternion) -> None:
        self._orientation = quaternion
        self.onOrientationChanged.emit(quaternion)


    def _rotate(self, dt: float):
        wx, wy, wz = self.angular_velocity
        omega_mag = np.sqrt(wx**2 + wy**2 + wz**2)

        if omega_mag > self.LIMIT:
            axis = QVector3D(-wx, wz, -wy).normalized()
            angle = np.degrees(omega_mag * dt)
            delta_rot = QQuaternion.from_axis_and_angle(axis, angle)
            self.orientation = delta_rot * self._orientation


    def _rk4_step(self, dt) -> None:
        super()._rk4_step(dt)
        self._rotate(dt)



class SimBall(PhysicsBall):
    """ lightweight pure numpy ball to simulate trajectories"""

    __slots__ = ("position", "velocity", "angular_velocity", "is_pocketed", "is_moving", "is_draggable")

    def __init__(self, ball : "Ball"):
        self.position = ball.position.copy()
        self.velocity = ball.velocity.copy()
        self.angular_velocity = ball.angular_velocity.copy()
        self.is_pocketed = ball.is_pocketed
        self.is_moving = ball.is_moving
        self.is_draggable = ball.is_draggable



class Ball(QObject, PhysicsBall):
    # QObject works with its own dict system, so Ball doesn't work with __slots__
    onPositionChanged: Signal = Signal(object)
    onOrientationChanged: Signal = Signal(QQuaternion)
    

    def __init__(self, ball_position) -> None:
        super().__init__()
        self._position: np.ndarray = ball_position
        self._velocity: np.ndarray = np.zeros(2)
        self._angular_velocity: np.ndarray = np.zeros(3)  # [wx, wy, wz] in rad/s
        self._spin: float = 0.0
        self._is_pocketed: bool = False
        self._is_draggable: bool = False
        self._is_moving: bool = False
        self._orientation: QQuaternion = QQuaternion()

    @property
    def position(self) -> np.ndarray:
        return self._position

    @position.setter
    def position(self, pos: np.ndarray) -> None:
        self._position = pos
        self.onPositionChanged.emit(self._position)

    @property
    def velocity(self) -> np.ndarray:
        return self._velocity

    @velocity.setter
    def velocity(self, velocity: np.ndarray) -> None:
        self._velocity = velocity

    @property
    def angular_velocity(self) -> np.ndarray:
        return self._angular_velocity

    @angular_velocity.setter
    def angular_velocity(self, ang_velocity: np.ndarray) -> None:
        self._angular_velocity = ang_velocity

    @property
    def spin(self) -> float:
        return self._spin

    @spin.setter
    def spin(self, spin: float) -> None:
        self._spin = spin

    @property
    def is_pocketed(self) -> bool:
        return self._is_pocketed

    @is_pocketed.setter
    def is_pocketed(self, boolean: bool) -> None:
        if self._is_pocketed == boolean:
            return
        self._is_pocketed = boolean

    @property
    def is_draggable(self) -> bool:
        return self._is_draggable

    @is_draggable.setter
    def is_draggable(self, boolean: bool) -> None:
        self._is_draggable = boolean

    @property
    def is_moving(self) -> bool:
        return self._is_moving

    @is_moving.setter
    def is_moving(self, boolean: bool) -> None:
        self._is_moving = boolean

    @property
    def orientation(self) -> QQuaternion:
        return self._orientation

    @orientation.setter
    def orientation(self, quaternion: QQuaternion) -> None:
        self._orientation = quaternion
        self.onOrientationChanged.emit(quaternion)


    def _rotate(self, dt: float):
        wx, wy, wz = self.angular_velocity
        omega_mag = np.sqrt(wx**2 + wy**2 + wz**2)

        if omega_mag > self.LIMIT:
            axis = QVector3D(-wx, wz, -wy).normalized()
            angle = np.degrees(omega_mag * dt)
            delta_rot = QQuaternion.from_axis_and_angle(axis, angle)
            self.orientation = delta_rot * self._orientation


    def _rk4_step(self, dt) -> None:
        super()._rk4_step(dt)
        self._rotate(dt)


    def to_dict(self) -> dict:
        return {
            "position": self.position.tolist(),
            "velocity": self.velocity.tolist(),
            "angular_velocity": self.angular_velocity.tolist(),
            "spin": self.spin,
            "is_pocketed": self.is_pocketed,
            "is_draggable": self.is_draggable,
            "is_moving": self.is_moving,
            "orientation": [
                self.orientation.scalar(),
                self.orientation.x(),
                self.orientation.y(),
                self.orientation.z(),
            ],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Ball":
        new_ball = cls(np.array(data["position"]))
        new_ball._velocity = np.array(data["velocity"])
        new_ball._angular_velocity = np.array(data["angular_velocity"])
        new_ball._spin = data.get("spin", 0.0)
        new_ball._is_pocketed = data["is_pocketed"]
        new_ball._is_draggable = data["is_draggable"]
        new_ball._is_moving = data.get("is_moving", False)
        quaternion = data.get("orientation", [1.0, 0.0, 0.0, 0.0])
        new_ball._orientation = QQuaternion(
            quaternion[0], quaternion[1], quaternion[2], quaternion[3]
        )

        return new_ball


class QCamera(QObject):
    onPositionChanged: Signal = Signal(QVector3D)
    onRotationChanged: Signal = Signal(QVector3D)

    def __init__(self, parent):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        # initial transforms
        self.__position = QVector3D(0, 2.5, 0)
        self.__rotation = QVector3D(270, 0, 0)  # order : ZXY

    @Property(QVector3D, notify=onRotationChanged)
    def rotation(self) -> QVector3D:  # pyright: ignore
        return self.__rotation

    @rotation.setter
    def rotation(self, value: QVector3D) -> None:
        if self.__rotation == value:
            return
        self.__rotation = value
        self.onRotationChanged.emit(value)

    @Property(QVector3D, notify=onPositionChanged)
    def position(self) -> QVector3D:  # pyright: ignore
        return self.__position

    @position.setter
    def position(self, value: QVector3D) -> None:
        if self.__position == value:
            return

        self.__position = value
        self.onPositionChanged.emit(value)


class Cue(QObject):

    def __init__(self) -> None:
        super().__init__()
        self.power: float = 0.0  # from power bar
        self.orientation: np.ndarray = np.array(
            [1.0, 0.0]
        )  # from aiming (turning the cue)
        self.hit_offset: np.ndarray = np.zeros(
            2
        )  # from spin setter (ball with red dot)

    def strike(self, sound_manager: SoundManager, ball: Ball, sensitivity: float = 1.0):
        ajusted_power = sensitivity * self.power
        speed = ajusted_power * Ball.MAX_SHOT_SPEED
        target_velocity = self.orientation * speed
        ball.velocity = target_velocity
        impulse_mag = self.power * Ball.MASS
        ball.apply_spin(self.hit_offset, self.orientation, impulse_mag)
        ball.is_moving = True

        if sound_manager:
            sound_manager.handle_collision_sfx("Cue_Strike", impulse_mag)

    def to_dict(self) -> dict:
        return {
            "power": self.power,
            "orientation": self.orientation.tolist(),
            "hit_offset": self.hit_offset.tolist(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Cue":
        new_cue = cls()
        new_cue.power = data["power"]
        new_cue.orientation = np.array(data["orientation"])
        new_cue.hit_offset = np.array(data["hit_offset"])

        return new_cue

    @Slot()
    def set_orientation(self, value: float):
        # The cue model sits behind the ball; the shot travels away from the cue.
        value = np.radians(value)
        self.orientation = np.array([-np.cos(value), np.sin(value)])

    @Slot()
    def set_spin_position(self, value: QPointF):
        # translate from QPoint to np array
        self.hit_offset = np.array([value.x(), value.y()])
