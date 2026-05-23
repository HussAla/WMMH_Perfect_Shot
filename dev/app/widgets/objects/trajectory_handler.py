from typing import TYPE_CHECKING, override

import numpy as np
from PySide6.QtCore import QObject, QPoint, QRectF, QSizeF, Qt, Slot, QPointF, QTimer
from PySide6.QtGui import QColor, QPainter, QPaintEvent, QPen, QPainterPath, QBrush
from PySide6.QtWidgets import QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.objects.ball import QBall
from engine.physics_objects import BallColor, PhysicsBall
from engine.pool_table import Table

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
        self._max_cue_frames : int = 1

    @property
    def game(self) -> "Game | None":
        return self.__game
    
    @game.setter
    def game(self, game: "Game") -> None:
        self.__game = game
        # refresh whenever white ball is moved
        self.__white_ball._ball.onPositionChanged.connect(self._on_white_ball_moved)

    @Slot(int)
    def set_max_cue_frames(self, n : int) -> None: # accessible via UI to make path longer/shorter
        self._max_cue_frames = max(1, n)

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
            BallColor.GREEN: QColor(0, 255, 0, 210),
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

        pen = QPen(QBrush(color), 2.5, Qt.PenStyle.SolidLine)
        pen.set_cap_style(Qt.PenCapStyle.RoundCap)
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
        if self.__game is not None and self._max_cue_frames > 0:
            self.__predicted = self.__game.get_predicted_trajectories(self._max_cue_frames)
        else:
            self.__predicted = {}
        self.update()

    @Slot(object)
    def _on_white_ball_moved(self, _) -> None:
        if self.__is_visible:
            self.refresh()


    @override
    def show_event(self, event):
        super().show_event(event)
        if self.__game and not self.__game._is_simulating:
            QTimer.single_shot(1, self.refresh)
    

    @override
    def paint_event(self, event: QPaintEvent):
        if not self.is_visible or not self.__predicted:
            super().paint_event(event)
            return

        pre_path = self.__predicted.get("pre_path", [])
        if not pre_path:
            super().paint_event(event)
            return

        rect = self.table_dimensions_2d
        if rect.is_empty():
            super().paint_event(event)
            return

        def m2p(world_pos: np.ndarray) -> np.ndarray:
            tx = (world_pos[0] - Table.DEFAULT_WORLD_MIN_X) / (Table.DEFAULT_WORLD_MAX_X - Table.DEFAULT_WORLD_MIN_X)
            tz = (world_pos[1] - Table.DEFAULT_WORLD_MIN_Z) / (Table.DEFAULT_WORLD_MAX_Z - Table.DEFAULT_WORLD_MIN_Z)
            return np.array([rect.left() + tx * rect.width(), rect.top() + tz * rect.height()])

        painter = QPainter(self)
        did_save = False

        try:
            painter.set_render_hint(QPainter.RenderHint.Antialiasing)
            painter.save()
            did_save = True

            post_cue = self.__predicted.get("post_cue_path", [])
            if post_cue:
                ghost_pos = post_cue[0]
            else:
                ghost_pos = self.__predicted.get("ghost_pos")

            contact_norm = self.__predicted.get("contact_norm")
            visual_radius = self.__white_ball.radius_2d or 8.0

            pre_pixels = [m2p(p) for p in pre_path]
            if ghost_pos is not None:
                gb_px = m2p(ghost_pos)
                pre_pixels.append(gb_px)

            wb_pos_2d = self.__white_ball.position_2d
            if wb_pos_2d.x() != 0 or wb_pos_2d.y() != 0:
                pre_pixels[0] = np.array([wb_pos_2d.x(), wb_pos_2d.y()])
                
            self._draw_sim_path(painter, pre_pixels, QColor(255, 255, 255, 210))

            if ghost_pos is not None and contact_norm is not None:
                # ghost ball
                painter.set_pen(QPen(QColor(255, 255, 255, 200), 1.5))
                painter.set_brush(Qt.BrushStyle.NoBrush)
                painter.draw_ellipse(QPointF(gb_px[0], gb_px[1]), float(visual_radius), float(visual_radius))

                # cue ball post-impact path
                if post_cue:
                    cue_pixels = [m2p(p) for p in post_cue]
                    cue_pixels[0] = gb_px
                    self._draw_sim_path(painter, cue_pixels, QColor(255, 255, 255, 120))

                # hit ball post-impact path
                post_hit = self.__predicted.get("post_hit_path", [])
                hit_color = self.__predicted.get("hit_color")
                if post_hit and hit_color:
                    hit_pixels = [m2p(p) for p in post_hit]
                    self._draw_sim_path(painter, hit_pixels, self._get_qcolor(hit_color))

                # contact dot
                cn_2d = np.array([contact_norm[0], contact_norm[1]])
                cn_len = np.linalg.norm(cn_2d)
                if cn_len > 1e-8:
                    cn_2d = cn_2d / cn_len
                cp_px = gb_px + cn_2d * visual_radius
                
                painter.set_pen(Qt.PenStyle.NoPen)
                painter.set_brush(QColor(255, 255, 255, 255))
                painter.draw_ellipse(QPointF(cp_px[0], cp_px[1]), 3.0, 3.0)

        finally:
            if did_save and painter.is_active():
                painter.restore()
            if painter.is_active():
                painter.end()

        super().paint_event(event)