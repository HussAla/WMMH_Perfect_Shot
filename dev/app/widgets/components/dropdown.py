from typing import override

from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QMargins,
    QPoint,
    QPointF,
    QPropertyAnimation,
    QRect,
    QSize,
    QSizeF,
    QTimer,
    Signal,
)
from PySide6.QtGui import (
    QFont,
    QPainter,
    QPaintEvent,
    QPixmap,
    QRegion,
    QResizeEvent,
    Qt,
    QTransform,
)
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel


class QTriangle(QWidget):
    # TRIANGLE GEOMETRY
    RELATIVE_POSITION = QPointF(0.727, 0.416)
    RELATIVE_SIZE = QSizeF(0.161, 0.221)

    def __init__(self, parent: QWidget):
        super().__init__(parent)

        self.__pixmap_original = QPixmap(":/arrow")
        self.__pixmap: QPixmap
        self.__angle = 0
        self.__animation = QPropertyAnimation(self, b"angle", self)
        self.__animation.set_property("duration", 160)  # pyright: ignore
        self.__animation.easing_curve = QEasingCurve.Type.InOutCubic

        self.refresh_pixmap()

    def paint_event(self, event: QPaintEvent):
        super().paint_event(event)

        # draw the triangle in the middle

        painter = QPainter(self)
        painter.translate(self.width / 2, self.height / 2)
        painter.translate(
            -self.__pixmap.size().width() / 2, -self.__pixmap.size().height() / 2
        )

        # now we can draw the pixmap

        painter.draw_pixmap(0, 0, self.__pixmap)

    @property
    def angle(self) -> float:
        return self.__angle

    @angle.setter
    def angle(self, value: float):
        self.__angle = value
        self.refresh_pixmap()

    @override
    def resize_event(self, event: QResizeEvent) -> None:
        super().resize_event(event)
        self.refresh_pixmap()

    def refresh_pixmap(self):
        # we first rotate the pixmap
        transform = QTransform()
        transform.rotate(self.__angle)
        rotated_pixmap = self.__pixmap_original.transformed(transform)

        self.__pixmap = rotated_pixmap.scaled(
            self.size,  # pyright: ignore
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )  # pyright: ignore

        self.update()

    def get_angle(self) -> float:
        return self.__angle

    def set_angle(self, angle: float):
        self.__angle = angle
        self.refresh_pixmap()

    def toggle_rotation(self):
        self.__animation.stop()
        self.__animation.start_value = self.angle
        self.__animation.end_value = 180 if self.angle < 90 else 0
        self.__animation.start()

    angle = Property(float, get_angle, set_angle)


class QDropdownButton(QAspectRatioLabel):
    def __init__(self, parent: "QCustomDropdown"):
        super().__init__(parent, ":/dropdown_btn")

        self.__render_ui()

    def __render_ui(self):

        self.__triangle_container = QAbsolutePositionWidget(self)
        self.__triangle_container.relative_size = QTriangle.RELATIVE_SIZE
        self.__triangle_container.relative_position = QTriangle.RELATIVE_POSITION

        self.__triangle_layout = QVBoxLayout(self.__triangle_container)
        self.__triangle_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__triangle = QTriangle(self.__triangle_container)

        self.__triangle_layout.add_widget(self.__triangle)

        self.onClicked.connect(self.__triangle.toggle_rotation)

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.refresh_geometry()

    def refresh_geometry(self):
        self.__triangle_container.reference_size = self.pixmap.size()
        self.__triangle_container.absolute_position = self.pixmap_position

    def toggle_triangle_rotation(self):
        self.__triangle.toggle_rotation()


class QDropdownSample(QAspectRatioLabel):
    onSelected: Signal = Signal(str)
    MONEY_RELATIVE_POSITION = QPointF(0.674, 0.427)
    MONEY_RELATIVE_SIZE = QSizeF(0.116, 0.150)

    USERNAME_RELATIVE_POSITION = QPointF(0.082, 0.427)
    USERNAME_RELATIVE_SIZE = QSizeF(0.498, 0.150)

    def __init__(self, parent: QWidget, username: str, money: str):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent, ":/dropdown_sample")

        self.__username = username
        self.__money = money

        self.__render_ui()
        self.onClicked.connect(lambda: self.onSelected.emit(self.__username))

    def __render_ui(self):
        self.__username_widget = QAbsolutePositionWidget(self)
        self.__username_widget.relative_size = self.USERNAME_RELATIVE_SIZE
        self.__username_widget.relative_position = self.USERNAME_RELATIVE_POSITION

        self.__money_widget = QAbsolutePositionWidget(self)
        self.__money_widget.relative_size = self.MONEY_RELATIVE_SIZE
        self.__money_widget.relative_position = self.MONEY_RELATIVE_POSITION

        # designing each widgets

        # username

        self.__username_layout = QVBoxLayout(self.__username_widget)
        self.__username_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__username_label = QLabel(self.__username, self.__username_widget)
        self.__username_label.alignment = (
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        )
        self.__username_label.style_sheet = "color: white;background: transparent;"
        self.__username_label.set_attribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
        )
        self.__username_layout.add_widget(self.__username_label)

        # money
        self.__money_layout = QVBoxLayout(self.__money_widget)
        self.__money_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__money_label = QLabel(self.__money, self.__money_widget)
        self.__money_label.alignment = (
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight
        )
        self.__money_label.style_sheet = (
            "color: rgb(235, 200, 92);background: transparent;"
        )
        self.__money_label.set_attribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
        )
        self.__money_layout.add_widget(self.__money_label)
        self.__refresh_label_fonts()

    def __refresh_label_fonts(self):
        pixmap = self.pixmap
        if pixmap is None or pixmap.is_null():
            return

        username_font = QFont("Cinzel")
        username_font.set_weight(QFont.Weight.DemiBold)
        username_font.set_pixel_size(max(10, int(pixmap.height() * 0.14)))
        self.__username_label.font = username_font

        # the money case is smaller
        money_font = QFont("Cinzel")
        money_font.set_weight(QFont.Weight.Bold)
        money_font.set_pixel_size(max(5, int(pixmap.height() * 0.08)))
        self.__money_label.font = money_font

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)

        self.__username_widget.reference_size = self.pixmap.size()
        self.__money_widget.reference_size = self.pixmap.size()

        self.__username_widget.absolute_position = self.pixmap_position
        self.__money_widget.absolute_position = self.pixmap_position
        self.__refresh_label_fonts()


class QDropdownContent(QWidget):
    animationFinished: Signal = Signal(bool)

    RELATIVE_SIZE = QSizeF(1, 0.876)
    RELATIVE_POSITION = QPointF(0, 0.034)

    def __init__(self, parent: "QCustomDropdown"):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.__render_ui()

    def __render_ui(self):

        # setting the background image
        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__bg_container = QAbsolutePositionWidget(self)
        self.__bg_container.relative_size = QSizeF(1, 1)
        self.__bg_layout = QVBoxLayout(self.__bg_container)
        self.__bg_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__bg = QAspectRatioLabel(self.__bg_container, ":/dropdown_bg")
        self.__bg_layout.add_widget(self.__bg)

        # now for the content
        self.__content = QAbsolutePositionWidget(self.__bg)
        self.__content.relative_position = self.RELATIVE_POSITION
        self.__content.relative_size = self.RELATIVE_SIZE

        self.__content_layout = QVBoxLayout(self.__content)
        self.__content_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__content_layout.spacing = 0

        self.__is_open = False
        self.__bg_container.relative_position = QPointF(0, -1)
        self.__animation = QPropertyAnimation(
            self.__bg_container, b"relative_position_prop", self
        )
        self.__animation.set_property("duration", 180)  # pyright: ignore
        self.__animation.easing_curve = QEasingCurve.Type.InOutCubic
        self.__animation.finished.connect(self.__handle_animation_finished)

        self.schedule_content_geometry_update()

    def add_sample(self, username: str, money: str) -> QDropdownSample:
        sample = QDropdownSample(self.__content, username, money)
        self.__content_layout.add_widget(sample, 1)
        return sample

    def clear_samples(self):
        while self.__content_layout.count():
            item = self.__content_layout.take_at(0)
            widget = item.widget()
            if widget is not None:
                widget.delete_later()

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)

        self.schedule_content_geometry_update()
        self.__content.reference_size = self.__bg.pixmap.size()
        self.__content.absolute_position = self.__bg.pixmap_position

    def schedule_content_geometry_update(self):
        QTimer.single_shot(0, self.update_content_geometry)

    def update_content_geometry(self):
        pixmap = self.__bg.pixmap
        if (
            pixmap is None
            or pixmap.is_null()
            or self.__bg.width == 0
            or self.__bg.height == 0
        ):
            self.schedule_content_geometry_update()
            return

        self.__content.reference_size = pixmap.size()
        self.__content.absolute_position = self.__bg.pixmap_position

    def set_content_visible(self, visible: bool):
        self.animate_content(visible)

    def animate_content(self, visible: bool):
        self.__is_open = visible
        self.__bg_container.visible = True
        self.__animation.stop()
        self.__animation.start_value = self.__bg_container.relative_position
        self.__animation.set_property("duration", 250)  # pyright: ignore
        self.__animation.easing_curve = (
            QEasingCurve.Type.OutCubic if visible else QEasingCurve.Type.InCubic
        )
        self.__animation.end_value = QPointF(0, 0) if visible else QPointF(0, -1)
        self.__animation.start()

    def __handle_animation_finished(self):
        self.animationFinished.emit(self.__is_open)


class QCustomDropdown(QAbsolutePositionWidget):
    onSampleSelected: Signal = Signal(str)

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.__is_content_open = False
        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.spacing = 0

        # adding the widgets

        self.__dropdown_btn = QDropdownButton(self)
        self.__dropdown_content = QDropdownContent(self)
        self.__dropdown_content.animationFinished.connect(
            self.__handle_content_animation_finished
        )
        self.__dropdown_content.set_content_visible(False)
        self.__dropdown_content.set_attribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
        )

        self.__main_layout.add_widget(self.__dropdown_btn, 1)
        self.__main_layout.add_widget(self.__dropdown_content, 3)

        self.__dropdown_btn.onClicked.connect(self.toggle_content)
        QTimer.single_shot(0, self.refresh_click_mask)

    def set_samples(self, samples: list[tuple[str, str]]) -> None:
        self.__dropdown_content.clear_samples()
        for username, money in samples:
            sample = self.__dropdown_content.add_sample(username, money)
            sample.onSelected.connect(self.__select_sample)
        self.__dropdown_content.schedule_content_geometry_update()

    def __select_sample(self, username: str) -> None:
        self.onSampleSelected.emit(username)
        if self.__is_content_open:
            self.toggle_content()

    def toggle_content(self):
        self.__is_content_open = not self.__is_content_open
        self.__dropdown_content.set_attribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents,
            not self.__is_content_open,
        )
        if self.__is_content_open:
            self.__update_click_mask()
        self.__dropdown_content.set_content_visible(self.__is_content_open)

    def __handle_content_animation_finished(self, is_open: bool):
        if not is_open:
            self.__update_click_mask()

    def __update_click_mask(self):
        if self.__is_content_open:
            self.clear_mask()
            return

        self.set_mask(QRegion(QRect(0, 0, self.width, self.__dropdown_btn.height)))

    def refresh_click_mask(self):
        self.__update_click_mask()

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.__update_click_mask()
