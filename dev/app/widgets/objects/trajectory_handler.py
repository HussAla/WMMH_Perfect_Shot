from typing import TYPE_CHECKING, override

import numpy as np
from engine.managers.settings_manager import SettingsManager
from PySide6.QtCore import QObject, QPoint, QRectF, QSizeF, Qt, Slot
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.objects.ball import QBall

if TYPE_CHECKING:
    from engine.game_rules import RuleSet
    from widgets.objects.game_overlay import QGame


class RaycastResult:
    def __init__(
        self,
        result: bool = False,
        ball: QBall | None = None,
        position: np.ndarray | None = None,
        distance: float = np.inf,
    ):
        super().__init__()
        self.__result = result
        self.__ball = ball
        self.__position = np.zeros(2) if position is None else position
        self.__distance = distance

    @property
    def result(self) -> bool:
        return self.__result

    @property
    def ball(self) -> QBall | None:
        return self.__ball

    @property
    def position(self) -> np.ndarray:
        return self.__position

    @property
    def distance(self) -> float:
        return self.__distance


class QTrajectory(QAbsolutePositionWidget):
    MIN_PREDICTION_LENGTH = 1e-3
    DEFAULT_COLOR = QColor(255, 255, 255)
    INVALID_COLOR = QColor(255, 0, 0)

    def __init__(self, parent: "QGame", widget_parent: QWidget | None = None):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(widget_parent or parent)
        self.__game = parent
        self.__balls: list[QBall] = list(parent.balls_handler.get_all_balls())  # pyright: ignore
        self.__white_ball: QBall = parent.balls_handler.get_ball("white")  # pyright: ignore
        self.__is_visible = True
        self.__cue_angle = 0.0
        self.__raycast_result = RaycastResult()

        self.__settings: SettingsManager = parent.parent().settings_manager  # pyright: ignore
        self.__rule_set: RuleSet | None = parent.rule_set

        self.__balls.remove(self.__white_ball)

        # set the size
        self.set_attribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.relative_size = QSizeF(1.0, 1.0)

    @property
    def is_visible(self) -> bool:
        return self.__is_visible

    @is_visible.setter
    def is_visible(self, value: bool):
        self.__is_visible = value
        self.update()

    @property
    def table_dimensions_2d(self) -> QRectF:
        if not self.__game.quick_widget:
            return QRectF()

        view = self.__game.quick_widget.root_object().find_child(
            QObject, "game_view_3d"
        )
        if view is None:
            return QRectF()

        dimensions = view.property("table_dimensions_2d")
        return dimensions if isinstance(dimensions, QRectF) else QRectF()

    def raycast_walls(
        self,
        white_ball_pos: np.ndarray,
        direction: np.ndarray,
        radius: float,
    ) -> RaycastResult:
        table = self.table_dimensions_2d

        bounds_x = np.array(
            [
                table.left() + radius,
                table.right() - radius,
            ]
        )

        bounds_y = np.array(
            [
                table.top() + radius,
                table.bottom() - radius,
            ]
        )

        eps = 1e-8
        candidates_t = []
        candidates_pos = []

        # these 2 calculations are the same idea, just with different axis

        # start with horizontal walls
        if abs(direction[1]) > eps:
            t_y = (bounds_y - white_ball_pos[1]) / direction[
                1
            ]  # algebre linear: p = po + t * d => t = (p - po) / d
            x_y = white_ball_pos[0] + direction[0] * t_y

            valid_y = (t_y > 0) & (x_y >= bounds_x[0]) & (x_y <= bounds_x[1])

            candidates_t.append(t_y[valid_y])
            candidates_pos.append(np.column_stack((x_y[valid_y], bounds_y[valid_y])))

        # and then vertical walls
        if abs(direction[0]) > eps:
            t_x = (bounds_x - white_ball_pos[0]) / direction[0]
            y_x = white_ball_pos[1] + direction[1] * t_x

            valid_x = (t_x > 0) & (y_x >= bounds_y[0]) & (y_x <= bounds_y[1])

            candidates_t.append(t_x[valid_x])
            candidates_pos.append(np.column_stack((bounds_x[valid_x], y_x[valid_x])))

        if not candidates_t:
            return RaycastResult()

        all_t = np.concatenate(candidates_t)
        all_pos = np.vstack(candidates_pos)
        if all_t.size == 0:
            return RaycastResult()

        hit_index = int(np.argmin(all_t))

        return RaycastResult(
            True,
            None,
            all_pos[hit_index],
            float(all_t[hit_index]),
        )

    def draw_path_to_wall(
        self,
        painter: QPainter,
        start_pos: np.ndarray,
        direction: np.ndarray,
        radius: float,
        color: QColor,
    ) -> None:
        direction_length = np.linalg.norm(direction)
        if direction_length <= self.MIN_PREDICTION_LENGTH:
            return

        direction = direction / direction_length
        wall_hit = self.raycast_walls(start_pos, direction, radius)
        if not wall_hit.result:
            return

        start = QPoint(int(start_pos[0]), int(start_pos[1]))
        end = QPoint(int(wall_hit.position[0]), int(wall_hit.position[1]))

        end = (end - start) * self.__settings._prediction_length + start

        gradient = QLinearGradient(start, end)
        gradient.set_color_at(0, self.with_alpha(color, color.alpha()))
        gradient.set_color_at(1, self.with_alpha(color, 0))

        pen = QPen(gradient, 2)
        pen.set_style(Qt.PenStyle.DashLine)
        painter.set_pen(pen)
        painter.draw_line(start, end)

    def raycast(self) -> RaycastResult:
        # function that returns the first intersection
        # this function can be heavy, it must therefore be optimized.
        #
        # The idea of keeping the distances in squares was from Chat GPT 5.5;

        white_ball_pos = np.array(
            [self.__white_ball.position_2d.x(), self.__white_ball.position_2d.y()]
        )
        # start by converting QPointF to np array
        available_balls = [ball for ball in self.__balls if ball.is_pocketed == False]
        positions = np.array(
            [[ball.position_2d.x(), ball.position_2d.y()] for ball in available_balls]
        )  # pyright: ignore
        if positions.size == 0:
            return RaycastResult()

        radius = self.__white_ball.radius_2d
        if radius <= 0:
            return RaycastResult()

        direction = np.array([np.cos(self.__cue_angle), np.sin(self.__cue_angle)])
        to_balls = positions - white_ball_pos
        projected_distances = (
            to_balls @ direction
        )  # projection orthogonal, la norme n'est pas necessaire puisqu'elle est normalisee
        center_distances_squared = np.sum(to_balls * to_balls, axis=1)
        perpendicular_distances_squared = (
            center_distances_squared - projected_distances * projected_distances
        )

        collision_radius = radius * 2
        valid_hits = (projected_distances > 0) & (
            perpendicular_distances_squared <= collision_radius * collision_radius
        )
        if not np.any(valid_hits):
            # if theres no valid hits with balls, we are going to check with the walls
            return self.raycast_walls(white_ball_pos, direction, radius)

        contact_offsets = np.sqrt(
            np.maximum(
                0, collision_radius * collision_radius - perpendicular_distances_squared
            )
        )
        hit_distances = projected_distances - contact_offsets
        hit_distances = np.where(valid_hits, hit_distances, np.inf)
        hit_index = int(np.argmin(hit_distances))
        hit_distance = float(hit_distances[hit_index])
        hit_position = white_ball_pos + direction * hit_distance

        return RaycastResult(
            True,
            available_balls[hit_index],
            hit_position,
            hit_distance,
        )

    @Slot(float)
    def set_orientation(self, angle_deg: float):
        self.__cue_angle = np.radians(180 - angle_deg)
        self.__raycast_result = self.raycast()
        self.update()

    def with_alpha(self, color: QColor, alpha: int) -> QColor:
        return QColor(color.red(), color.green(), color.blue(), alpha)

    def is_invalid_target(self, hit_ball: QBall | None, game_state) -> bool:
        if hit_ball is None or self.__rule_set is None:
            return False

        from engine.game_rules import GameState

        if game_state == GameState.OPEN_POOL:
            return hit_ball is self.__rule_set.black_ball

        if game_state != GameState.PLAYING:
            return False

        if hit_ball is self.__rule_set.black_ball:
            return not self.__rule_set.can_current_player_shoot_black()

        return hit_ball not in self.__rule_set.current_player.assigned_balls

    @override
    def paint_event(self, event: QPaintEvent):
        from engine.game_rules import GameState

        if not self.__raycast_result.result or not self.__is_visible:
            return

        painter = QPainter(self)
        did_save = False
        try:
            painter.set_render_hint(QPainter.RenderHint.Antialiasing)
            painter.save()
            did_save = True

            start = QPoint(
                int(self.__white_ball.position_2d.x()),  # pyright: ignore
                int(self.__white_ball.position_2d.y()),  # pyright: ignore
            )

            position = QPoint(
                int(self.__raycast_result.position[0]),
                int(self.__raycast_result.position[1]),
            )

            self.__rule_set = self.parent().parent().rule_set  # pyright: ignore
            game_state = (
                self.__rule_set.current_state
                if self.__rule_set is not None
                else GameState.WAITING_FOR_PLAYERS
            )
            is_invalid_target = self.is_invalid_target(
                self.__raycast_result.ball, game_state
            )
            color = self.INVALID_COLOR if is_invalid_target else self.DEFAULT_COLOR

            gradient = QLinearGradient(start, position)
            gradient.set_color_at(0, self.with_alpha(color, 255))
            gradient.set_color_at(1, self.with_alpha(color, 0))

            painter.set_pen(QPen(gradient, 3))
            painter.draw_line(start, position)

            radius = self.__white_ball.radius_2d
            hit_ball = self.__raycast_result.ball

            if hit_ball is not None:
                incoming_direction = np.array(
                    [
                        np.cos(self.__cue_angle),
                        np.sin(self.__cue_angle),
                    ]
                )
                target_position = np.array(
                    [
                        hit_ball.position_2d.x(),
                        hit_ball.position_2d.y(),
                    ]
                )

                hit_normal = target_position - self.__raycast_result.position
                normal_length = np.linalg.norm(hit_normal)

                if normal_length > 0:
                    hit_normal = hit_normal / normal_length

                white_ball_direction = incoming_direction - (
                    np.dot(incoming_direction, hit_normal) * hit_normal
                )

                self.draw_path_to_wall(
                    painter,
                    target_position,
                    hit_normal,
                    radius,
                    self.with_alpha(color, 210),
                )
                self.draw_path_to_wall(
                    painter,
                    self.__raycast_result.position,
                    white_ball_direction,
                    radius,
                    self.with_alpha(color, 160),
                )

                contact_position = self.__raycast_result.position + hit_normal * radius
                contact_point = QPoint(
                    int(contact_position[0]), int(contact_position[1])
                )

                painter.set_pen(QPen(self.with_alpha(color, 210), 2))
                painter.set_brush(Qt.BrushStyle.NoBrush)
                painter.draw_ellipse(position, int(radius), int(radius))

                painter.set_pen(Qt.PenStyle.NoPen)
                painter.set_brush(self.with_alpha(color, 240))
                painter.draw_ellipse(contact_point, 4, 4)

            else:
                # we hit a wall so draw a small circle at the contact point
                painter.set_pen(Qt.PenStyle.NoPen)
                painter.set_brush(self.with_alpha(color, 240))
                painter.draw_ellipse(position, 4, 4)

        finally:
            if did_save and painter.is_active():
                painter.restore()
            if painter.is_active():
                painter.end()

        super().paint_event(event)
