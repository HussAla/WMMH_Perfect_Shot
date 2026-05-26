from typing import TYPE_CHECKING, override

import numpy as np
from cv2 import INTER_LINEAR, NORM_MINMAX, GaussianBlur, normalize, resize
from engine.pool_table import Table
from PySide6.QtCore import QObject, QRectF, QSizeF, Qt, Slot
from PySide6.QtGui import QColor, QImage, QPainter, QPaintEvent, QPixmap
from PySide6.QtWidgets import QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget

if TYPE_CHECKING:
    from engine.collisions import Collision
    from widgets.objects.game_overlay import QGame


class QTableHeatmapOverlay(QAbsolutePositionWidget):
    GRID_W = 160
    GRID_H = 84

    def __init__(self, game: "QGame", parent: QWidget | None = None):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent or game.quick_widget)

        self.__game = game
        self.__raw_data: list[dict] = []
        self.__pixmap: QPixmap | None = None
        self.__time_limit_ms: float | None = None
        self.__show_balls = True
        self.__show_walls = True
        self.__show_pockets = True
        self.relative_size = QSizeF(1.0, 1.0)
        self.set_attribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.hide()

    @Slot(object)
    def add_collision(self, collision: "Collision") -> None:
        self.__raw_data.append(collision.to_dict())
        if self.visible:
            self.__update_pixmap()

    def set_collision_data(self, collisions: list[dict]) -> None:
        self.__raw_data = list(collisions)
        self.__update_pixmap()

    def clear_data(self) -> None:
        self.__raw_data.clear()
        self.__pixmap = None
        self.update()

    def show_heatmap(self) -> None:
        self.__update_pixmap()
        self.show()
        self.raise_()

    def hide_heatmap(self) -> None:
        self.hide()

    @Slot(float)
    def set_time_limit(self, value: float) -> None:
        self.__time_limit_ms = max(0.0, value)
        self.__update_pixmap()

    @Slot(bool)
    def set_show_balls(self, value: bool) -> None:
        self.__show_balls = value
        self.__update_pixmap()

    @Slot(bool)
    def set_show_walls(self, value: bool) -> None:
        self.__show_walls = value
        self.__update_pixmap()

    @Slot(bool)
    def set_show_pockets(self, value: bool) -> None:
        self.__show_pockets = value
        self.__update_pixmap()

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

    def __update_pixmap(self) -> None:
        if not self.__raw_data:
            self.__pixmap = None
            self.update()
            return

        positions = []
        for data in self.__filtered_data():
            position = data.get("position")
            if not isinstance(position, list) or len(position) < 2:
                continue
            positions.append(
                self.__world_to_normalized(float(position[0]), float(position[1]))
            )

        if not positions:
            self.__pixmap = None
            self.update()
            return

        points = np.array(positions)
        matrix, _, _ = np.histogram2d(
            points[:, 1],
            points[:, 0],
            bins=[self.GRID_H, self.GRID_W],
            range=[[0.0, 1.0], [0.0, 1.0]],
        )
        matrix = matrix.astype(np.float32)
        matrix = GaussianBlur(matrix, (0, 0), 4)
        matrix = resize(matrix, None, fx=2.5, fy=2.5, interpolation=INTER_LINEAR)
        self.__pixmap = self.__matrix_to_pixmap(matrix)
        self.update()

    def __filtered_data(self) -> list[dict]:
        if not self.__raw_data:
            return []

        filtered = []
        for data in self.__raw_data:
            if (
                self.__time_limit_ms is not None
                and float(data.get("time_of_collision", 0.0)) > self.__time_limit_ms
            ):
                continue

            other_object = str(data.get("other_object", ""))

            if other_object == "Ball" and not self.__show_balls:
                continue
            if other_object == "WallSegment" and not self.__show_walls:
                continue
            if other_object == "Pocket" and not self.__show_pockets:
                continue

            filtered.append(data)

        return filtered

    def __world_to_normalized(self, x: float, z: float) -> tuple[float, float]:
        nx = (x - Table.DEFAULT_WORLD_MIN_X) / (
            Table.DEFAULT_WORLD_MAX_X - Table.DEFAULT_WORLD_MIN_X
        )
        ny = (Table.DEFAULT_WORLD_MAX_Z - z) / (
            Table.DEFAULT_WORLD_MAX_Z - Table.DEFAULT_WORLD_MIN_Z
        )
        return float(np.clip(nx, 0.0, 1.0)), float(np.clip(ny, 0.0, 1.0))

    def __matrix_to_pixmap(self, matrix: np.ndarray) -> QPixmap:
        h, w = matrix.shape
        img = QImage(w, h, QImage.Format.Format_ARGB32)
        img.fill(Qt.GlobalColor.transparent)

        matrix = normalize(matrix, None, 0, 1.0, NORM_MINMAX)

        for row in range(h):
            for col in range(w):
                intensity = float(matrix[row, col])
                if intensity <= 0:
                    continue
                img.set_pixel_color(col, row, self.__get_color(intensity))

        return QPixmap.from_image(img)

    def __get_color(self, intensity: float) -> QColor:
        if intensity < 0.2:
            t = intensity / 0.2
            r, g, b = 0, int(255 * t), 255
            alpha = int(100 * t)
        elif intensity < 0.5:
            t = (intensity - 0.2) / 0.3
            r, g, b = int(255 * t), 255, int(255 * (1 - t))
            alpha = int(100 + 50 * t)
        else:
            t = (intensity - 0.5) / 0.5
            r, g, b = 255, int(255 * (1 - t)), 0
            alpha = int(150 + 70 * t)

        return QColor(r, g, b, alpha)

    @override
    def paint_event(self, event: QPaintEvent):
        if not self.__pixmap:
            return

        table_rect = self.table_dimensions_2d
        if table_rect.is_empty():
            return

        painter = QPainter(self)
        painter.set_render_hint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.draw_pixmap(table_rect, self.__pixmap, self.__pixmap.rect())
        painter.end()
