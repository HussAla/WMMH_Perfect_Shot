from typing import TYPE_CHECKING, override

import numpy as np
from PySide6.QtCore import QObject, QPoint, QRectF, QSizeF, Qt, Slot, QPointF
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPaintEvent, QPen, QPainterPath, QBrush
from PySide6.QtWidgets import QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.objects.ball import QBall

if TYPE_CHECKING:
    from engine.game import Game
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

    def __init__(self, parent: "QGame", widget_parent: QWidget | None = None, game : "Game | None" = None):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(widget_parent or parent)
        self.__qgame = parent
        self.__game : "Game | None" = game
        self.__balls: list[QBall] = list(parent.balls_handler.get_all_balls())  # pyright: ignore
        self.__white_ball: QBall = parent.balls_handler.get_ball("white")  # pyright: ignore
        self.__is_visible = True
        self.__cue_angle = 0.0
        # self.__raycast_result = RaycastResult()

        self.__predicted : dict = {}

        self.__balls.remove(self.__white_ball)

        # set the size
        self.set_attribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.relative_size = QSizeF(1.0, 1.0)

    @property
    def game(self) -> "Game | None":
        return self.__game
    
    @game.setter
    def game(self, game : "Game") -> None:
        self.__game = game

    @property
    def is_visible(self) -> bool:
        return self.__is_visible

    @is_visible.setter
    def is_visible(self, value: bool):
        self.__is_visible = value

    @property
    def table_dimensions_2d(self) -> QRectF:
        if not self.__qgame.quick_widget:
            return QRectF()

        view = self.__qgame.quick_widget.root_object().find_child(
            QObject, "game_view_3d"
        )
        if view is None:
            return QRectF()

        dimensions = view.property("table_dimensions_2d")
        return dimensions if isinstance(dimensions, QRectF) else QRectF()
    

    def _m_to_pixels(self, meter_pos : np.ndarray) -> np.ndarray:
        from engine.pool_table import Table as t

        rect = self.table_dimensions_2d
        if rect.is_empty():
            return meter_pos.copy()
        table_x = (meter_pos[0] - t.DEFAULT_WORLD_MIN_X) / (t.DEFAULT_WORLD_MAX_X - t.DEFAULT_WORLD_MIN_X)
        table_y = (meter_pos[1] - t.DEFAULT_WORLD_MIN_Z) / (t.DEFAULT_WORLD_MAX_Z - t.DEFAULT_WORLD_MIN_Z)
        return np.array([
            rect.left() + table_x * rect.width(),
            rect.top() + table_y * rect.height()
        ])
    

    def _draw_sim_path(self, painter : QPainter, pts : list[np.ndarray], color : QColor, width : int = 2) -> None:
        if len(pts) < 2:
            return
        
        pixel_pts = [self._m_to_pixels(p) for p in pts]

        gradient = QLinearGradient(QPointF(pixel_pts[0][0], pixel_pts[0][1]),
                               QPointF(pixel_pts[-1][0], pixel_pts[-1][1]))
        gradient.set_color_at(1, color)
        gradient.set_color_at(0, QColor(color.red(), color.green(), color.blue(), 0))

        pen = QPen(QBrush(gradient), width)
        pen.set_style(Qt.PenStyle.DashLine)
        painter.set_pen(pen)
        path = QPainterPath()
        path.move_to(pixel_pts[0][0], pixel_pts[0][1])
        for p in pixel_pts[1:]:
            path.line_to(p[0], p[1])
        painter.draw_path(path)


    
    def raycast_walls(
        self,
        white_ball_pos: np.ndarray,
        direction: np.ndarray,
        radius: float,
    ) -> RaycastResult:
        table = self.table_dimensions_2d

        bounds_x = np.array([
            table.left() + radius,
            table.right() - radius,
        ])

        bounds_y = np.array([
            table.top() + radius,
            table.bottom() - radius,
        ])

        eps = 1e-8
        candidates_t = []
        candidates_pos = []


        # these 2 calculations are the same idea, just with different axis

        # start with horizontal walls
        if abs(direction[1]) > eps:
            t_y = (bounds_y - white_ball_pos[1]) / direction[1] # algebre linear: p = po + t * d => t = (p - po) / d
            x_y = white_ball_pos[0] + direction[0] * t_y

            valid_y = (t_y > 0) & (x_y >= bounds_x[0]) & (x_y <= bounds_x[1])

            candidates_t.append(t_y[valid_y])
            candidates_pos.append(
                np.column_stack((x_y[valid_y], bounds_y[valid_y]))
            )

        # and then vertical walls
        if abs(direction[0]) > eps:
            t_x = (bounds_x - white_ball_pos[0]) / direction[0]
            y_x = white_ball_pos[1] + direction[1] * t_x

            valid_x = (t_x > 0) & (y_x >= bounds_y[0]) & (y_x <= bounds_y[1])

            candidates_t.append(t_x[valid_x])
            candidates_pos.append(
                np.column_stack((bounds_x[valid_x], y_x[valid_x]))
            )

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

        gradient = QLinearGradient(start, end)
        gradient.set_color_at(1, color)
        gradient.set_color_at(0, QColor(color.red(), color.green(), color.blue(), 0))

        pen = QPen(QBrush(gradient), 2)
        pen.set_style(Qt.PenStyle.DashLine)
        painter.set_pen(pen)
        painter.draw_line(start, end)

    # def raycast(self) -> RaycastResult:
    #     # function that returns the first intersection
    #     # this function can be heavy, it must therefore be optimized.
    #     #
    #     # The idea of keeping the distances in squares was from Chat GPT 5.5;

    #     white_ball_pos = np.array(
    #         [self.__white_ball.position_2d.x(), self.__white_ball.position_2d.y()]
    #     )
    #     # start by converting QPointF to np array
    #     positions = np.array(
    #         [[ball.position_2d.x(), ball.position_2d.y()] for ball in self.__balls]
    #     )
    #     if positions.size == 0:
    #         return RaycastResult()

    #     radius = self.__white_ball.radius_2d
    #     if radius <= 0:
    #         return RaycastResult()

    #     direction = np.array([np.cos(self.__cue_angle), np.sin(self.__cue_angle)])
    #     to_balls = positions - white_ball_pos
    #     projected_distances = (
    #         to_balls @ direction
    #     )  # projection orthogonal, la norme n'est pas necessaire puisqu'elle est normalisee
    #     center_distances_squared = np.sum(to_balls * to_balls, axis=1)
    #     perpendicular_distances_squared = (
    #         center_distances_squared - projected_distances * projected_distances
    #     )

    #     collision_radius = radius * 2
    #     valid_hits = (projected_distances > 0) & (
    #         perpendicular_distances_squared <= collision_radius * collision_radius
    #     )
    #     if not np.any(valid_hits):
    #         # if theres no valid hits with balls, we are going to check with the walls
    #         return self.raycast_walls(white_ball_pos, direction, radius)

    #     contact_offsets = np.sqrt(
    #         np.maximum(
    #             0, collision_radius * collision_radius - perpendicular_distances_squared
    #         )
    #     )
    #     hit_distances = projected_distances - contact_offsets
    #     hit_distances = np.where(valid_hits, hit_distances, np.inf)
    #     hit_index = int(np.argmin(hit_distances))
    #     hit_distance = float(hit_distances[hit_index])
    #     hit_position = white_ball_pos + direction * hit_distance

    #     return RaycastResult(
    #         True,
    #         self.__balls[hit_index],
    #         hit_position,
    #         hit_distance,
    #     )

    @Slot(float)
    def set_orientation(self, angle_deg: float):
        self.__cue_angle = np.radians(180 - angle_deg)
        # self.__raycast_result = self.raycast()
        if self.__game is not None:
            self.__predicted = self.__game.get_predicted_trajectories()
        else:
            self.__predicted = {}
        self.update()


    def refresh(self) -> None:
        # self.__raycast_result = self.raycast()
        if self.__game is not None:
            self.__predicted = self.__game.get_predicted_trajectories()
        else:
            self.__predicted = {}
        self.update()


    @override
    def show_event(self, event):
        # self.__raycast_result = self.raycast()
        if self.__game is not None:
            self.__predicted = self.__game.get_predicted_trajectories()
        self.update()
        return super().show_event(event)
    

    @override
    def paint_event(self, event: QPaintEvent):
        if not self.is_visible:
            super().paint_event(event)
            return
        
        has_sim = bool(self.__predicted.get("cue_path"))
        if not has_sim:
            super().paint_event(event)
            return

        painter = QPainter(self)
        did_save = False
        
        try:
            painter.set_render_hint(QPainter.RenderHint.Antialiasing)
            painter.save()
            did_save = True

            white_pixel_pos = np.array([self.__white_ball.position_2d.x(),
                                        self.__white_ball.position_2d.y()])
            radius = self.__white_ball.radius_2d

            if has_sim:
                cue_pixels = [self._m_to_pixels(p) for p in self.__predicted["cue_path"]]
                hit_pixels = [self._m_to_pixels(p) for p in self.__predicted["hit_path"]]
                contact_frame = self.__predicted["contact_frame"]

                if 0 < contact_frame < len(cue_pixels):
                    # if ball-ball collision
                    pre_contact = [white_pixel_pos] + cue_pixels[1 : contact_frame + 1]
                    post_contact = cue_pixels[contact_frame:]
                    ghost_ball = cue_pixels[contact_frame]
                else:
                    # if no ball-ball collision (ball-wall trajectory)
                    pre_contact = [white_pixel_pos] + cue_pixels[1:]
                    post_contact = []
                    ghost_ball = None

                self._draw_sim_path(painter, pre_contact, QColor(255, 255, 255, 210))

                if ghost_ball is not None:
                    # outline of ghost ball at contact point
                    painter.set_pen(QPen(QColor(255, 255, 255, 210), 2))
                    painter.set_brush(Qt.BrushStyle.NoBrush)
                    painter.draw_ellipse(QPoint(int(ghost_ball[0]), int(ghost_ball[1])), int(radius), int(radius))

                    # contact point (shifts with spin and aim)
                    if hit_pixels:
                        n = hit_pixels[0] - ghost_ball
                        n_norm = np.linalg.norm(n)
                        if n_norm > 0:
                            n /= n_norm

                        dot = ghost_ball + n * radius
                        painter.set_pen(Qt.PenStyle.NoPen)
                        painter.set_brush(QColor(255, 255, 255, 240))
                        painter.draw_ellipse(QPoint(int(dot[0]), int(dot[1])), 4, 4)

                    # cue ball predicted trajectory (blue line)
                    if post_contact:
                        self._draw_sim_path(painter, [ghost_ball] + post_contact, QColor(120, 210, 255, 210))

                    # hit ball predicted trajectory (yellow line)
                    if hit_pixels:
                        self._draw_sim_path(painter, hit_pixels, QColor(255, 214, 102, 210))

                else: # wall collision (show only dot)
                    if pre_contact:
                        end_point = pre_contact[-1]
                        painter.set_pen(Qt.PenStyle.NoPen)
                        painter.set_brush(QColor(255, 255, 255, 240))
                        painter.draw_ellipse(QPoint(end_point[0], end_point[1]), 4, 4)

        finally:
            if did_save and painter.is_active():
                painter.restore()
            if painter.is_active():
                painter.end()

        super().paint_event(event)