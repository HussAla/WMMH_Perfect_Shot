# must be parented to an overlay taking the whole screen for both classes
from typing import cast, override

from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QMargins,
    QObject,
    QPointF,
    QPropertyAnimation,
    QSize,
    QSizeF,
    QTimer,
    Signal,
    Slot,
)
from PySide6.QtGui import QMouseEvent, QPixmap, QResizeEvent, Qt
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.settings_page.slider import QCustomSliderWidget


class QHud(QAbsolutePositionWidget):
    onClicked: Signal = Signal()

    def __init__(self, parent: QQuickWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.anchor_point = QPointF(1, 1)
        self.absolute_size = QSize(1380, 345) * 0.2
        self.relative_position = QPointF(1, 1)
        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__label = QAspectRatioLabel(self, ":/hud_bg")
        self.__label.alignment = (
            Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight
        )

        # designing the content
        self.__content_widget = QAbsolutePositionWidget(self)
        self.__content_widget.relative_size = QSizeF(1, 1)
        self.__content_widget.relative_position = QPointF(0.034, 0.157)
        self.__content_layout = QHBoxLayout(self.__content_widget)

        self.__physics_btn = QIconBtn(
            self.__content_widget, ":/physics_btn", ":/selected_physics_btn"
        )
        self.__dsakj = QIconBtn(
            self.__content_widget, ":/physics_btn", ":/selected_physics_btn"
        )
        self.__djskads = QIconBtn(
            self.__content_widget, ":/physics_btn", ":/selected_physics_btn"
        )

        # remove the layout from the list because we dont need it

        for widget in self.__content_widget.children():
            if isinstance(widget, QIconBtn):
                widget.onClicked.connect(self.__toggle_widget)

        self.__content_layout.add_stretch()
        self.__content_layout.add_widget(self.__physics_btn)
        self.__content_layout.add_widget(self.__djskads)
        self.__content_layout.add_widget(self.__dsakj)
        self.__content_layout.add_stretch()

        self.__main_layout.add_widget(self.__label)

        # now for the widgets

        self.__physics_widget = QPhysicsWidget(self.parent())
        self.__physics_btn.link(self.__physics_widget)

    @Slot("QIconBtn")
    def __toggle_widget(self, widget: "QIconBtn"):
        active = widget.is_activated
        self.__deactivate_all()
        widget.is_activated = not active

    def __deactivate_all(self):
        for widget in self.__content_widget.children():
            if isinstance(widget, QIconBtn):
                widget.is_activated = False

    @override
    def mouse_press_event(self, event: QMouseEvent):
        self.onClicked.emit()
        event.accept()


class QIconBtn(QAspectRatioLabel):
    onClicked: Signal = Signal(QWidget)

    def __init__(self, parent: QWidget, icon: str, selected_icon: str):
        super().__init__(parent, icon)
        self.__is_activated: bool = False
        self.__icon = QPixmap(icon)
        self.__selected_icon = QPixmap(selected_icon)
        self.__link = None

    @override
    def mouse_press_event(self, event: QMouseEvent):
        self.onClicked.emit(self)
        event.accept()

    @property
    def is_activated(self) -> bool:
        return self.__is_activated

    @is_activated.setter
    def is_activated(self, value: bool):
        self.__is_activated = value
        self.pixmap_original = self.__selected_icon if value else self.__icon

        if self.__link:
            # make it propagate to the link
            self.__link.toggle_ui(value)

    def link(self, widget: "QHudWidget"):
        self.__link = widget
        self.onClicked.connect(lambda _widget: self.__link.toggle_ui(self.is_activated))


class QHudWidget(QAbsolutePositionWidget):
    RELATIVE_SIZE = QSizeF(0.5, 0.5)
    CONTENT_RELATIVE_SIZE = QSizeF(0.805, 0.524)
    CONTENT_RELATIVE_POSITION = QPointF(0.109, 0.307)

    def __init__(self, parent: QWidget, background_image: str):
        super().__init__(parent)

        # make it in the middle
        self.anchor_point = QPointF(0.5, 0.5)
        self.relative_position = QPointF(0.5, 0.5)
        self.__hidden_position = QPointF(-1, 0)  # it's an overestimate
        self.relative_size = self.RELATIVE_SIZE
        self.__is_visible = False
        self.__image = background_image
        self.__current_animation = None

        self.__render_ui()

    def __render_ui(self):
        # create the content widget

        # this container is only for the animation
        self.__container = QAbsolutePositionWidget(self)
        self.__container.relative_size = QSizeF(1, 1)
        self.__container.relative_position = self.__hidden_position

        self.__bg = QAspectRatioLabel(self.__container, self.__image)
        self.__main_layout = QVBoxLayout(self.__container)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__main_layout.add_widget(self.__bg)

        self._content_widget = QAbsolutePositionWidget(self.__bg)
        self._content_widget.relative_position = self.CONTENT_RELATIVE_POSITION
        self._content_widget.relative_size = self.CONTENT_RELATIVE_SIZE
        QTimer.single_shot(0, self.__update_ref)

    def toggle_ui(self, is_visible: bool):
        if self.__current_animation:
            self.__current_animation.stop()
            self.__current_animation.delete_later()

        self.__current_animation = QPropertyAnimation(self, b"relative_pos_prop")
        #        self.__current_animation.setDuration(450)
        self.__current_animation.start_value = self.__container.relative_position
        self.__current_animation.end_value = (
            QPointF(0, 0) if is_visible else self.__hidden_position
        )
        self.__current_animation.easing_curve = QEasingCurve(
            QEasingCurve.Type.OutExpo if is_visible else QEasingCurve.Type.InExpo
        )
        self.__is_visible = is_visible
        self.__current_animation.start()

    def open_ui(self):
        self.toggle_ui(True)

    def close_ui(self):
        self.toggle_ui(False)

    def __update_ref(self):
        pixmap = self.__bg.pixmap
        if pixmap is None or pixmap.is_null():
            return

        self._content_widget.reference_size = pixmap.size()
        self._content_widget.absolute_position = self.__bg.pixmap_position

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        QTimer.single_shot(0, self.__update_ref)

    def get_position(self) -> QPointF:
        return self.__container.relative_position

    def set_position(self, value: QPointF):
        self.__container.relative_position = value

    relative_pos_prop = Property(QPointF, get_position, set_position)


class QPhysicsWidget(QHudWidget):
    def __init__(self, parent: QWidget | QObject):
        super().__init__(cast(QWidget, parent), ":/physics_widget")

        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QVBoxLayout(self._content_widget)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        # now for the content (mostly sliders and )
        self.__friction_slider = QCustomSliderWidget(
            self._content_widget, "Coefficient de friction", 1, False, 1, 5, 20, True
        )

        self.__main_layout.add_widget(self.__friction_slider, 1)
