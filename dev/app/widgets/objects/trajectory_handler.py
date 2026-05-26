from typing import TYPE_CHECKING, override

import numpy as np
from PySide6.QtCore import QObject, QRectF, QSizeF, Qt, Slot, QPointF, QTimer
from PySide6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPaintEvent,
    QPen,
    QPainterPath,
    QBrush,
)
from PySide6.QtWidgets import QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.objects.ball import QBall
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
        self.__cached_trajectory: dict = {}
        self.__cache_dirty = True
        self.__cached_table_dimensions = QRectF()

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
        self.refresh()

    @property
    def is_visible(self) -> bool:
        return self.__is_visible

    @is_visible.setter
    def is_visible(self, value: bool):
        self.__is_visible = value
        self.update()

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


    def _m_to_pixels_from_rect(self, meter_pos: np.ndarray, rect: QRectF) -> np.ndarray:
        table_x = (meter_pos[0] - Table.DEFAULT_WORLD_MIN_X) / (
            Table.DEFAULT_WORLD_MAX_X - Table.DEFAULT_WORLD_MIN_X
        )
        table_y = (meter_pos[1] - Table.DEFAULT_WORLD_MIN_Z) / (
            Table.DEFAULT_WORLD_MAX_Z - Table.DEFAULT_WORLD_MIN_Z
        )
        return np.array(
            [
                rect.left() + table_x * rect.width(),
                rect.top() + table_y * rect.height(),
            ]
        )

    def _make_path(self, pts: list[np.ndarray]) -> QPainterPath:
        path = QPainterPath()
        path.move_to(QPointF(pts[0][0], pts[0][1]))
        for i in range(1, len(pts)):
            path.line_to(QPointF(pts[i][0], pts[i][1]))
        return path

    def _draw_cached_path(
        self,
        painter: QPainter,
        path: QPainterPath,
        color: QColor | QLinearGradient,
        width: float = 2.5,
        style: Qt.PenStyle = Qt.PenStyle.SolidLine,
    ):
        pen = QPen(QBrush(color), width, style)
        pen.set_cap_style(Qt.PenCapStyle.RoundCap)
        pen.set_join_style(Qt.PenJoinStyle.RoundJoin)
        if style == Qt.PenStyle.DotLine:
            pen.set_dash_pattern([0.8, 3.2])

        painter.set_pen(pen)
        painter.set_brush(Qt.BrushStyle.NoBrush)
        painter.draw_path(path)

    def _make_line_gradient(self, pts: list[np.ndarray]) -> QLinearGradient:
        start = QPointF(pts[0][0], pts[0][1])
        end = QPointF(pts[-1][0], pts[-1][1])
        gradient = QLinearGradient(start, end)
        gradient.set_color_at(0.0, QColor(255, 255, 255, 240))
        gradient.set_color_at(1.0, QColor(255, 255, 255, 60))
        return gradient

    def _make_warning_line_gradient(self, pts: list[np.ndarray]) -> QLinearGradient:
        start = QPointF(pts[0][0], pts[0][1])
        end = QPointF(pts[-1][0], pts[-1][1])
        gradient = QLinearGradient(start, end)
        gradient.set_color_at(0.0, QColor(255, 60, 60, 245))
        gradient.set_color_at(1.0, QColor(255, 60, 60, 80))
        return gradient

    def _can_touch_predicted_ball(self) -> bool:
        hit_ball = self.__predicted.get("hit_ball")
        rule_set = self.__qgame.rule_set
        if hit_ball is None or rule_set is None:
            return True

        return rule_set.can_touch_ball_first(hit_ball)

    @Slot(float)
    def set_orientation(self, angle_deg: float):
        self.__cue_angle = np.radians(180 - angle_deg)
        self.refresh()
        # print(self.__predicted)

    def __mark_cache_dirty(self) -> None:
        self.__cache_dirty = True

    def refresh(self) -> None:
        if self.__game is not None and self._max_cue_frames > 0:
            self.__predicted = self.__game.get_predicted_trajectories(self._max_cue_frames)
        else:
            self.__predicted = {}
        self.__mark_cache_dirty()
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

    def __rebuild_cached_trajectory(self, rect: QRectF) -> None:
        self.__cached_trajectory = {}
        self.__cached_table_dimensions = QRectF(rect)
        self.__cache_dirty = False

        pre_path = self.__predicted.get("pre_path", [])
        if not pre_path:
            return

        post_cue = self.__predicted.get("post_cue_path", [])
        ghost_pos = post_cue[0] if post_cue else self.__predicted.get("ghost_pos")
        contact_norm = self.__predicted.get("contact_norm")
        visual_radius = self.__white_ball.radius_2d or 8.0

        pre_pixels = [self._m_to_pixels_from_rect(p, rect) for p in pre_path]
        gb_px = None
        if ghost_pos is not None:
            gb_px = self._m_to_pixels_from_rect(ghost_pos, rect)
            pre_pixels.append(gb_px)

        wb_pos_2d = self.__white_ball.position_2d
        if wb_pos_2d.x() != 0 or wb_pos_2d.y() != 0:
            pre_pixels[0] = np.array([wb_pos_2d.x(), wb_pos_2d.y()])

        can_touch_predicted_ball = self._can_touch_predicted_ball()
        guide_color = (
            QColor(255, 255, 255, 230)
            if can_touch_predicted_ball
            else QColor(255, 0, 0, 230)
        )
        soft_guide_color = (
            QColor(255, 255, 255, 170)
            if can_touch_predicted_ball
            else QColor(255, 0, 0, 190)
        )
        pre_gradient = (
            self._make_line_gradient(pre_pixels)
            if can_touch_predicted_ball
            else self._make_warning_line_gradient(pre_pixels)
        )

        self.__cached_trajectory = {
            "pre_path": self._make_path(pre_pixels),
            "pre_gradient": pre_gradient,
            "guide_color": guide_color,
            "soft_guide_color": soft_guide_color,
            "ghost_center": QPointF(gb_px[0], gb_px[1]) if gb_px is not None else None,
            "visual_radius": float(visual_radius),
            "cue_path": None,
            "hit_path": None,
            "contact_dot": None,
        }

        if ghost_pos is None or contact_norm is None or gb_px is None:
            return

        if post_cue:
            cue_pixels = [self._m_to_pixels_from_rect(p, rect) for p in post_cue]
            cue_pixels[0] = gb_px
            self.__cached_trajectory["cue_path"] = self._make_path(cue_pixels)

        post_hit = self.__predicted.get("post_hit_path", [])
        if post_hit:
            hit_pixels = [self._m_to_pixels_from_rect(p, rect) for p in post_hit]
            self.__cached_trajectory["hit_path"] = self._make_path(hit_pixels)

        cn_2d = np.array([contact_norm[0], contact_norm[1]])
        cn_len = np.linalg.norm(cn_2d)
        if cn_len > 1e-8:
            cn_2d = cn_2d / cn_len
        cp_px = gb_px + cn_2d * visual_radius
        self.__cached_trajectory["contact_dot"] = QPointF(cp_px[0], cp_px[1])

    @override
    def paint_event(self, event: QPaintEvent):
        if not self.is_visible or not self.__predicted:
            super().paint_event(event)
            return

        rect = self.table_dimensions_2d
        if rect.is_empty():
            super().paint_event(event)
            return

        if self.__cache_dirty or rect != self.__cached_table_dimensions:
            self.__rebuild_cached_trajectory(rect)

        if not self.__cached_trajectory:
            super().paint_event(event)
            return

        painter = QPainter(self)
        did_save = False

        try:
            painter.set_render_hint(QPainter.RenderHint.Antialiasing)
            painter.save()
            did_save = True

            self._draw_cached_path(
                painter,
                self.__cached_trajectory["pre_path"],
                self.__cached_trajectory["pre_gradient"],
            )

            ghost_center = self.__cached_trajectory["ghost_center"]
            if ghost_center is not None:
                # ghost ball
                painter.set_pen(QPen(self.__cached_trajectory["guide_color"], 1.5))
                painter.set_brush(Qt.BrushStyle.NoBrush)
                painter.draw_ellipse(
                    ghost_center,
                    self.__cached_trajectory["visual_radius"],
                    self.__cached_trajectory["visual_radius"],
                )

                # cue ball post-impact path
                cue_path = self.__cached_trajectory["cue_path"]
                if cue_path is not None:
                    self._draw_cached_path(
                        painter,
                        cue_path,
                        self.__cached_trajectory["soft_guide_color"],
                        style=Qt.PenStyle.DotLine,
                    )

                # hit ball post-impact path
                hit_path = self.__cached_trajectory["hit_path"]
                if hit_path is not None:
                    self._draw_cached_path(
                        painter,
                        hit_path,
                        self.__cached_trajectory["guide_color"],
                    )

                # contact dot
                contact_dot = self.__cached_trajectory["contact_dot"]
                if contact_dot is not None:
                    painter.set_pen(Qt.PenStyle.NoPen)
                    painter.set_brush(self.__cached_trajectory["guide_color"])
                    painter.draw_ellipse(contact_dot, 3.0, 3.0)

        finally:
            if did_save and painter.is_active():
                painter.restore()
            if painter.is_active():
                painter.end()

        super().paint_event(event)
