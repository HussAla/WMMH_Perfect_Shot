from typing import TYPE_CHECKING, override

import numpy as np
from PySide6.QtCore import QObject, QPoint, QRectF, QSizeF, Qt, Slot, QPointF, QTimer
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPaintEvent, QPen, QPainterPath, QBrush
from PySide6.QtWidgets import QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.objects.ball import QBall
from engine.physics_objects import BallColor

if TYPE_CHECKING:
    from engine.game import Game
    from widgets.objects.game_overlay import QGame


class QTrajectory(QAbsolutePositionWidget):
    MIN_PREDICTION_LENGTH = 0.05

    def __init__(self, parent: "QGame", widget_parent: QWidget | None = None, game : "Game | None" = None):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(widget_parent or parent)
        self.__qgame = parent
        self.__game : "Game | None" = game
        self.__balls: list[QBall] = list(parent.balls_handler.get_all_balls())  # pyright: ignore
        self.__white_ball: QBall = parent.balls_handler.get_ball("white")  # pyright: ignore
        self.__is_visible = True
        self.__cue_angle = 0.0

        self.__predicted : dict = {}

        self.__sim_timer = QTimer(self)
        self.__sim_timer.single_shot_ = True
        self.__sim_timer.timeout.connect(self.__run_sim)

        self.__balls.remove(self.__white_ball)

        # set the size
        self.set_attribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.relative_size = QSizeF(1.0, 1.0)
        self._max_cue_frames : int = 40

    @property
    def game(self) -> "Game | None":
        return self.__game
    
    @game.setter
    def game(self, game : "Game") -> None:
        self.__game = game

    @Slot(int)
    def set_max_cue_frames(self, n : int) -> None: # accessible via UI to make path longer/shorter
        self._max_cue_frames = max(2, n)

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
    

    def _get_qcolor(self, color_enum) -> QColor:
        color_map = {
            BallColor.YELLOW: QColor(255, 225, 0, 210),
            BallColor.BLUE: QColor(0, 100, 255, 210),
            BallColor.RED: QColor(255, 0, 0, 210),
            BallColor.PURPLE: QColor(150, 0, 255, 210),
            BallColor.ORANGE: QColor(255, 140, 0, 210),
            BallColor.GREEN: QColor(0, 180, 0, 210),
            BallColor.DARK_RED: QColor(139, 0, 0, 210),
            BallColor.BLACK: QColor(50, 50, 50, 210)
        }

        return color_map.get(color_enum, QColor(255, 255, 255, 210))


    def __run_sim(self) -> None:
        if self.__game is not None:
            self.__predicted = self.__game.get_predicted_trajectories()
        self.update()
    

    def _draw_sim_path(self, painter: QPainter, pts: list[np.ndarray], color: QColor):
        if len(pts) < 2:
            return

        path = QPainterPath()
        path.move_to(QPointF(pts[0][0], pts[0][1]))
        for i in range(1, len(pts)):
            path.line_to(QPointF(pts[i][0], pts[i][1]))

        start_pt = QPointF(pts[0][0], pts[0][1])
        end_pt = QPointF(pts[-1][0], pts[-1][1])
        gradient = QLinearGradient(start_pt, end_pt)
        
        gradient.set_color_at(1.0, color)
        fade_color = QColor(color.red(), color.green(), color.blue(), 30) 
        gradient.set_color_at(0.0, fade_color)

        pen = QPen(QBrush(gradient), 2.5, Qt.PenStyle.SolidLine)
        pen.set_cap_style(Qt.PenCapStyle.SquareCap)
        pen.set_join_style(Qt.PenJoinStyle.RoundJoin)
        
        painter.set_pen(pen)
        painter.set_brush(Qt.BrushStyle.NoBrush)

        painter.draw_path(path)


    @Slot(float)
    def set_orientation(self, angle_deg: float):
        self.__cue_angle = np.radians(180 - angle_deg)
        self.refresh()
        # print(self.__predicted)


    def refresh(self) -> None:
        # self.__raycast_result = self.raycast()
        if self.__game is not None:
            self.__predicted = self.__game.get_predicted_trajectories()
        else:
            self.__predicted = {}
        self.update()


    @override
    def show_event(self, event):
        super().show_event(event)
        if self.__game and not self.__game._is_simulating:
            QTimer.single_shot(1, self.refresh)
    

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
                cue_pixels = cue_pixels[:self._max_cue_frames]
                contact_frame = self.__predicted["contact_frame"]

                contact_frame = self.__predicted.get("contact_frame", -1)
                all_paths = self.__predicted.get("all_paths", {})
                ghost_pos = self.__predicted.get("ghost_position")

                # split cue path
                if contact_frame != -1 and contact_frame < len(cue_pixels):
                    pre_contact = [white_pixel_pos] + cue_pixels[1:contact_frame+1]
                    post_contact = cue_pixels[contact_frame:]
                else:
                    pre_contact = [white_pixel_pos] + cue_pixels[1:]
                    post_contact = []

                # aim path
                self._draw_sim_path(painter, pre_contact, QColor(255, 255, 255, 210))

                # cue path after hit
                if post_contact:
                    self._draw_sim_path(painter, post_contact, QColor(255, 255, 255, 120))

                # hit ball ball
                for obj_id, path_data in all_paths.items():
                    if path_data["color"] == BallColor.EMPTY: continue # Skip cue ball
                    pts = [self._m_to_pixels(p) for p in path_data["path"]]
                    if len(pts) > 1 and ghost_pos is not None:
                        self._draw_sim_path(painter, [self._m_to_pixels(ghost_pos)] + pts, self._get_qcolor(path_data["color"]))

                if ghost_pos is not None:
                    gb_px = cue_pixels[contact_frame] if 0 <= contact_frame < len(cue_pixels) else self._m_to_pixels(ghost_pos)
                    # draw ghost ball
                    painter.set_pen(QPen(QColor(255, 255, 255, 200), 1.5))
                    painter.set_brush(Qt.BrushStyle.NoBrush)
                    painter.draw_ellipse(QPoint(int(gb_px[0]), int(gb_px[1])), int(radius), int(radius))
                    # draw contact point
                    first_hit_path = next(
                        (pd["path"] for pd in all_paths.values() if pd["color"] != BallColor.EMPTY and pd["path"]),
                        None
                    )
                    if first_hit_path:
                        target_px = self._m_to_pixels(first_hit_path[0])
                        contact_dir = target_px - gb_px
                        norm = np.linalg.norm(contact_dir)
                        if norm > 0:
                            contact_dir /= norm
                        contact_dot = gb_px + contact_dir * radius
                        painter.set_pen(Qt.PenStyle.NoPen)
                        painter.set_brush(QColor(255, 255, 255, 255))
                        painter.draw_ellipse(QPoint(int(contact_dot[0]), int(contact_dot[1])), 3, 3)
                elif pre_contact:
                    # draw wall contact point
                    first_hit_path = next(
                        (pd["path"] for pd in all_paths.values() if pd["color"] != BallColor.EMPTY and pd["path"]),
                        None
                    )
                    if first_hit_path:
                        target_px = self._m_to_pixels(first_hit_path[0])
                        contact_dir = target_px - gb_px
                        norm = np.linalg.norm(contact_dir)
                        if norm > 0:
                            contact_dir /= norm
                        contact_dot = gb_px + contact_dir * radius
                        painter.set_pen(Qt.PenStyle.NoPen)
                        painter.set_brush(QColor(255, 255, 255, 255))
                        painter.draw_ellipse(QPoint(int(contact_dot[0]), int(contact_dot[1])), 3, 3)

        finally:
            if did_save and painter.is_active():
                painter.restore()
            if painter.is_active():
                painter.end()

        super().paint_event(event)