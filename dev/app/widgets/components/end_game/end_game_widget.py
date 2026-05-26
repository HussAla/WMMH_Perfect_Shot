from typing import TYPE_CHECKING, cast

from PySide6.QtCore import (
    QEasingCurve,
    QMargins,
    QParallelAnimationGroup,
    QPoint,
    QPointF,
    QPropertyAnimation,
    QSize,
    QSizeF,
    Signal,
    Slot,
)
from PySide6.QtGui import QColor, QFont, QMouseEvent, QResizeEvent, Qt
from PySide6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.end_game.heatmaps import QTableHeatmapOverlay
from widgets.components.settings_page.slider import QCustomSliderWidget
from widgets.components.settings_page.switch import QSwitchWidget

if TYPE_CHECKING:
    from widgets.objects.game_overlay import QGame
    from widgets.pages.game_page import QGamePage


class QUsernameWidget(QAbsolutePositionWidget):
    # a widget in which theres the winner's name
    RELATIVE_POSITION = QPointF(0.5, 0.075)
    HIDDEN_POSITION = QPointF(0.5, -0.16)
    RELATIVE_SIZE = QSizeF(0.56, 0.14)

    def __init__(self, parent: "QEndGameWidget", user_name: str):
        super().__init__(parent)
        self.__user_name: str = user_name
        self.__render_ui()

    def __render_ui(self):

        # assigning position and size
        self.relative_size = self.RELATIVE_SIZE
        self.relative_position = self.RELATIVE_POSITION

        self.anchor_point = QPointF(0.5, 0)

        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__user_name_label = QLabel(self.__user_name, self)
        self.__user_name_label.alignment = Qt.AlignmentFlag.AlignCenter
        self.__user_name_label.word_wrap = False

        # adding decorations

        font = QFont("Cinzel")
        font.set_pixel_size(52)
        font.set_weight(QFont.Weight.Bold)
        font.set_letter_spacing(QFont.SpacingType.PercentageSpacing, 108)
        self.__user_name_label.font = font
        self.__user_name_label.style_sheet = """
            QLabel {
                color: #fff4c2;
                background: transparent;
                font-weight: 700;
            }
        """

        shadow = QGraphicsDropShadowEffect(self.__user_name_label)
        shadow.blur_radius = 26
        shadow.offset = QPointF(0, 4)
        shadow.color = QColor(85, 39, 0, 220)
        self.__user_name_label.graphics_effect = shadow

        self.__main_layout.add_widget(self.__user_name_label)

    def set_text(self, value: str):
        self.__user_name_label.text = f"{value} A GAGNÉ"


class QQuitButton(QAbsolutePositionWidget):
    onClicked: Signal = Signal()
    RELATIVE_POSITION = QPointF(0.5, 0.85)
    HIDDEN_POSITION = QPointF(0.5, 1)
    RELATIVE_SIZE = QSizeF(0.2, 0.1)

    def __init__(self, parent: QWidget):
        super().__init__(parent)

        self.__render_ui()

    def __render_ui(self):

        # assigning position and size
        self.relative_size = self.RELATIVE_SIZE
        self.relative_position = self.RELATIVE_POSITION

        self.anchor_point = QPointF(0.5, 0)

        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__logo = QAspectRatioLabel(self, ":/quit_btn")
        self.__logo.onClicked.connect(self.onClicked.emit)

        self.__main_layout.add_widget(self.__logo)

        self.onClicked.connect(lambda: print("clicked"))

    def mouse_press_event(self, _):
        self.onClicked.emit()


class QInvisibleButton(QAbsolutePositionWidget):
    onClicked: Signal = Signal()
    RELATIVE_SIZE = QSizeF(0.109, 0.416)
    RELATIVE_POSITION = QPointF(0.019, 0.270)

    def __init__(self, parent: "QHeatmapWidget"):
        super().__init__(parent)

        self.relative_position = self.RELATIVE_POSITION
        self.relative_size = self.RELATIVE_SIZE

    def mouse_press_event(self, _: QMouseEvent):
        self.onClicked.emit()


class QHeatmapWidget(QAbsolutePositionWidget):
    OPENED_POSITION = QPointF(0.588, 0.281)
    CLOSED_POSTION = QPointF(0.933, 0.281)
    HIDDEN_POSITION = QPointF(1, 0.281)
    RELATIVE_SIZE = QSizeF(0.427, 0.464)

    def __init__(self, parent: QWidget):
        super().__init__(parent)

        self.__heat_map: QTableHeatmapOverlay | None = None
        self.__is_opened = False

        self.__render_ui()

    def bind_heatmap(self, heat_map: QTableHeatmapOverlay) -> None:
        self.__heat_map = heat_map
        self.__time_slider.onValueChanged.connect(heat_map.set_time_limit)
        self.__balls_switch.onValueChanged.connect(heat_map.set_show_balls)
        self.__walls_switch.onValueChanged.connect(heat_map.set_show_walls)
        self.__pockets_switch.onValueChanged.connect(heat_map.set_show_pockets)

    def __render_ui(self):

        # make it initially hidden
        self.relative_position = self.HIDDEN_POSITION
        self.relative_size = self.RELATIVE_SIZE

        # handling the content

        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__bg = QAspectRatioLabel(self, ":/heat_map_widget")
        self.__bg.alignment = Qt.AlignmentFlag.AlignRight
        self.__content = QAbsolutePositionWidget(self.__bg)
        self.__content.relative_size = QSizeF(0.704, 0.607)
        self.__content.relative_position = QPointF(0.202, 0.228)

        # position tuned
        self.__content.relative_size = QSizeF(0.663, 0.610)
        self.__content.relative_position = QPointF(0.217, 0.202)

        self.__render_content()

        self.__btn = QInvisibleButton(self)
        self.__btn.onClicked.connect(self.toggle)

        self.__main_layout.add_widget(self.__bg)

        self.__current_animation: QPropertyAnimation | None = None

    def __render_content(self) -> None:
        self.__content_layout = QVBoxLayout(self.__content)
        self.__content_layout.contents_margins = QMargins(10, 8, 10, 8)  # pyright: ignore
        self.__content_layout.spacing = 4

        self.__time_widget = QWidget(self.__content)
        self.__time_layout = QVBoxLayout(self.__time_widget)
        self.__time_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__time_layout.spacing = 0

        self.__time_slider = QCustomSliderWidget(
            self.__time_widget,
            "Temps",
            default_value=5000,
            is_percentage=False,
            minimum=0,
            maximum=5000,
            step=100,
        )
        self.__time_layout.add_widget(self.__time_slider)

        self.__switch_widget = QWidget(self.__content)
        self.__switch_layout = QVBoxLayout(self.__switch_widget)
        self.__switch_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__switch_layout.spacing = 0

        self.__balls_switch = QSwitchWidget(self.__switch_widget, "Billes")
        self.__walls_switch = QSwitchWidget(self.__switch_widget, "Bandes")
        self.__pockets_switch = QSwitchWidget(self.__switch_widget, "Poches")

        self.__switch_layout.add_widget(self.__balls_switch)
        self.__switch_layout.add_widget(self.__walls_switch)
        self.__switch_layout.add_widget(self.__pockets_switch)

        self.__content_layout.add_widget(self.__time_widget, 1)
        self.__content_layout.add_widget(self.__switch_widget, 3)

    def toggle(self):
        self.animate_to(
            self.closed_position if self.__is_opened else self.opened_position
        )
        self.__is_opened = not self.__is_opened

    def animate_to(self, end_position: QPointF):
        if self.__current_animation:
            self.__current_animation.delete_later()
            self.__current_animation = None

        self.__current_animation = QPropertyAnimation(
            self, b"relative_position_prop", self
        )
        self.__current_animation.start_value = self.relative_position
        self.__current_animation.end_value = end_position
        self.__current_animation.easing_curve = QEasingCurve.Type.OutExpo
        self.__current_animation.set_property("duration", 500)  # pyright: ignore
        self.__current_animation.start()

    def set_opened(self, value: bool) -> None:
        self.__is_opened = value

    # this was done because since the widget was aligned to the right, if it got bigger the left empty side will also get bigger
    # meaning that the image will be (decaler) by the right too much

    @property
    def opened_position(self) -> QPointF:
        if self.__bg.pixmap is None or self.__bg.pixmap.is_null():
            return self.OPENED_POSITION

        parent = self.parent_widget()
        if parent is None or parent.width <= 0:
            return self.CLOSED_POSTION

        return QPointF(
            1 - self.__bg.pixmap.width() / parent.width, self.OPENED_POSITION.y()
        )

    @property
    def closed_position(self) -> QPointF:
        if self.__bg.pixmap is None or self.__bg.pixmap.is_null():
            return self.CLOSED_POSTION

        parent = self.parent_widget()
        if parent is None or parent.width <= 0:
            return self.CLOSED_POSTION

        button_right = (
            QInvisibleButton.RELATIVE_POSITION.x()
            + QInvisibleButton.RELATIVE_SIZE.width()
        ) * self.__bg.pixmap.width()
        return QPointF(1 - button_right / parent.width, self.CLOSED_POSTION.y())

    def sync_geometry(self, update_position: bool = True) -> None:
        self.update_geometry()
        self.__main_layout.activate()
        self.__bg.resize(self.size)

        self.__bg.resize_event(QResizeEvent(self.__bg.size, self.__bg.size))

        if self.__bg.pixmap is None or self.__bg.pixmap.is_null():
            return

        # the image is aligned at the right
        # therefore we got to change the reference position (it isnt 0 anymore)
        right_margin = self.width - self.__bg.pixmap.width()
        ref_pos = QPoint(right_margin, self.__bg.pixmap_position.y())

        self.absolute_position = -QPoint(right_margin, 0)

        self.__content.reference_size = self.__bg.pixmap.size()
        self.__content.absolute_position = ref_pos

        self.__btn.reference_size = self.__bg.pixmap.size()
        self.__btn.absolute_position = ref_pos

    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.sync_geometry()

    def resizeEvent(self, event: QResizeEvent):
        self.resize_event(event)


class QEndGameWidget(QAbsolutePositionWidget):
    def __init__(self, parent: "QGame"):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.__ui_animation: QParallelAnimationGroup | None = None
        self.__render_ui()

    def __render_ui(self):

        # make it take the whole screen
        self.relative_size = QSizeF(1, 1)

        self.set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.__heat_map = QTableHeatmapOverlay(cast("QGame", self.parent()), self)
        self.__heat_map.hide_heatmap()

        self.__winner_widget = QUsernameWidget(self, "")
        self.__winner_widget.relative_position = QUsernameWidget.HIDDEN_POSITION

        self.__quit_btn = QQuitButton(self)
        self.__quit_btn.relative_position = QQuitButton.HIDDEN_POSITION
        self.__quit_btn.onClicked.connect(
            cast("QGamePage", self.parent().parent()).save_and_quit
        )

        self.__heat_map_widget = QHeatmapWidget(self)
        self.__heat_map_widget.bind_heatmap(self.__heat_map)

        self.hide()

    def open_ui(self):
        self.show()
        self.raise_()
        self.__heat_map.raise_()
        self.__heat_map_widget.raise_()
        self.__winner_widget.raise_()
        self.__quit_btn.raise_()

        self.__animate_ui(
            [
                (self.__winner_widget, QUsernameWidget.RELATIVE_POSITION),
                (self.__quit_btn, QQuitButton.RELATIVE_POSITION),
                (
                    self.__heat_map_widget,
                    self.__heat_map_widget.closed_position,
                ),
            ],
            QEasingCurve.Type.OutExpo,
        )

    def close_ui(self) -> None:
        self.__animate_ui(
            [
                (self.__winner_widget, QUsernameWidget.HIDDEN_POSITION),
                (self.__quit_btn, QQuitButton.HIDDEN_POSITION),
                (
                    self.__heat_map_widget,
                    self.__heat_map_widget.HIDDEN_POSITION,
                ),
            ],
            QEasingCurve.Type.OutExpo,
        )
        self.hide()

    def show_heatmap(self) -> None:
        self.show()
        self.raise_()
        self.__heat_map.show_heatmap()

    def hide_heatmap(self) -> None:
        self.__heat_map.hide_heatmap()

    def clear_heatmap(self) -> None:
        self.__heat_map.clear_data()

    def set_heatmap_data(self, collisions: list[dict]) -> None:
        self.__heat_map.set_collision_data(collisions)

    @Slot(object)
    def add_collision(self, collision: object) -> None:
        self.__heat_map.add_collision(collision)

    def __animate_ui(
        self,
        targets: list[tuple[QWidget, QPointF]],
        easing_curve: QEasingCurve.Type,
    ):
        if self.__ui_animation:
            self.__ui_animation.stop()
            self.__ui_animation.delete_later()

        self.__ui_animation = QParallelAnimationGroup(self)

        for widget, end_position in targets:
            self.__ui_animation.add_animation(
                self.__make_ui_animation(widget, end_position, easing_curve)
            )

        self.__ui_animation.start()

    def __make_ui_animation(
        self,
        widget: QWidget,
        end_position: QPointF,
        easing_curve: QEasingCurve.Type = QEasingCurve.Type.OutExpo,
    ) -> QPropertyAnimation:
        animation = QPropertyAnimation(widget, b"relative_position_prop", self)
        animation.set_property("duration", 1000)
        animation.start_value = widget.relative_position  # pyright: ignore
        animation.end_value = end_position
        animation.easing_curve = easing_curve
        return animation

    @Slot()
    def update_winner_name(self, winner_name: str):
        self.__winner_widget.set_text(winner_name)
