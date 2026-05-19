# must be parented to an overlay taking the whole screen for both classes
from typing import TYPE_CHECKING, cast, override

from engine.managers.settings_manager import SettingsManager
from engine.managers.sound_manager import SoundManager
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
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.settings_page.slider import QCustomSliderWidget
from widgets.components.settings_page.switch import QSwitchWidget

if TYPE_CHECKING:
    from widgets.components.game.fps_widget import QFPSWidget
    from widgets.objects.game_overlay import QGame


class QHud(QAbsolutePositionWidget):
    onClicked: Signal = Signal()

    def __init__(self, parent: QQuickWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.anchor_point = QPointF(1, 1)
        self.absolute_size = QSize(1380, 345) * 0.2
        self.relative_position = QPointF(1, 1)
        self.__game_overlay = self.parent()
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
        self.__tablet_btn = QIconBtn(
            self.__content_widget, ":/tablet_btn", ":/selected_tablet_btn"
        )
        self.__assistance_btn = QIconBtn(
            self.__content_widget, ":/assistance_btn", ":/selected_assistance_btn"
        )

        self.__audio_btn = QIconBtn(
            self.__content_widget,
            ":/audio_btn",
            ":/selected_audio_btn",
        )

        # remove the layout from the list because we dont need it

        for widget in self.__content_widget.children():
            if isinstance(widget, QIconBtn):
                widget.onClicked.connect(self.__toggle_widget)

        self.__content_layout.add_stretch()
        self.__content_layout.add_widget(self.__physics_btn)
        self.__content_layout.add_widget(self.__assistance_btn)
        self.__content_layout.add_widget(self.__tablet_btn)
        self.__content_layout.add_widget(self.__audio_btn)
        self.__content_layout.add_stretch()

        self.__main_layout.add_widget(self.__label)

        # now for the widgets

        self.__physics_widget = QPhysicsWidget(self.parent())
        self.__physics_btn.link(self.__physics_widget)

        self.__tablet_widget = QTabletWidget(self.parent())
        self.__tablet_btn.link(self.__tablet_widget)

        self.__assistance_widget = QAssistWidget(self.parent())
        self.__assistance_btn.link(self.__assistance_widget)

        self.__audio_widget = QAudioWidget(self.parent())
        self.__audio_btn.link(self.__audio_widget)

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

    def bind_settings(
        self, settings_manager: SettingsManager, fps_widget: "QFPSWidget"
    ):
        self.__physics_widget.bind_settings(settings_manager)
        self.__tablet_widget.bind_settings(settings_manager)
        self.__assistance_widget.bind_settings(settings_manager, fps_widget)
        self.__audio_widget.bind_settings(settings_manager)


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


class QHudWidget(QAbsolutePositionWidget):
    RELATIVE_SIZE = QSizeF(0.5, 0.5)
    CONTENT_RELATIVE_SIZE = QSizeF(0.805, 0.524)
    CONTENT_RELATIVE_POSITION = QPointF(0.109, 0.307)

    def __init__(self, parent: QWidget, background_image: str):
        super().__init__(parent)

        # make it in the middle
        self.anchor_point = QPointF(0.5, 0.5)
        self.relative_position = QPointF(0.5, 0.5)
        self.__hidden_position = QPointF(0, 1)  # it's an overestimate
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
        if is_visible:
            self.raise_()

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


class QTabletWidget(QHudWidget):
    def __init__(self, parent: QWidget | QObject):
        super().__init__(cast(QWidget, parent), ":/tablet_widget")

        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QVBoxLayout(self._content_widget)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__main_layout.spacing = 0

        self.__tablet_enabled_switch = QSwitchWidget(
            self._content_widget, "Tablette active"
        )
        self.__invert_direction_switch = QSwitchWidget(
            self._content_widget, "Inverser direction"
        )
        self.__smoothing_slider = QCustomSliderWidget(
            self._content_widget, "Lissage du mouvement"
        )
        self.__dead_zone_slider = QCustomSliderWidget(
            self._content_widget, "Zone morte"
        )
        self.__sensitivity_slider = QCustomSliderWidget(
            self._content_widget, "Sensibilité tablette", 2, False, 1, 5, 4
        )

        self.__smoothing_slider.link(self.__tablet_enabled_switch)
        self.__dead_zone_slider.link(self.__tablet_enabled_switch)
        self.__sensitivity_slider.link(self.__tablet_enabled_switch)

        self.__main_layout.add_widget(self.__tablet_enabled_switch)
        self.__main_layout.add_widget(self.__invert_direction_switch)
        self.__main_layout.add_widget(self.__smoothing_slider)
        self.__main_layout.add_widget(self.__dead_zone_slider)
        self.__main_layout.add_widget(self.__sensitivity_slider)

    def bind_settings(self, settings_manager: SettingsManager):
        self.__tablet_enabled_switch.switch.checked = settings_manager._tablet_enabled
        self.__invert_direction_switch.switch.checked = (
            settings_manager._tablet_invert_direction
        )
        self.__smoothing_slider.value = settings_manager._tablet_motion_smoothing
        self.__dead_zone_slider.value = settings_manager._tablet_dead_zone
        self.__sensitivity_slider.value = settings_manager._tablet_sensitivity

        self.__tablet_enabled_switch.onValueChanged.connect(
            settings_manager.set_tablet_enabled
        )
        self.__invert_direction_switch.onValueChanged.connect(
            settings_manager.set_tablet_invert_direction
        )
        self.__smoothing_slider.onValueChanged.connect(
            settings_manager.set_tablet_motion_smoothing
        )
        self.__dead_zone_slider.onValueChanged.connect(
            settings_manager.set_tablet_dead_zone
        )
        self.__sensitivity_slider.onValueChanged.connect(
            settings_manager.set_tablet_sensitivity
        )


class QAssistWidget(QHudWidget):
    def __init__(self, parent: QWidget | QObject):
        super().__init__(cast(QWidget, parent), ":/assistance_widget")

        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QVBoxLayout(self._content_widget)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__main_layout.spacing = 0

        self.__trajectory_switch = QSwitchWidget(
            self._content_widget, "Afficher trajectoire"
        )
        self.__fouls_switch = QSwitchWidget(self._content_widget, "Afficher fautes")
        self.__fps_switch = QSwitchWidget(self._content_widget, "Afficher IPS")
        self.__prediction_length_slider = QCustomSliderWidget(
            self._content_widget, "Longueur de prédiction"
        )

        self.__main_layout.add_widget(self.__trajectory_switch)
        self.__main_layout.add_widget(self.__fouls_switch)
        self.__main_layout.add_widget(self.__fps_switch)
        self.__main_layout.add_widget(self.__prediction_length_slider)

    def bind_settings(
        self, settings_manager: SettingsManager, fps_widget: "QFPSWidget"
    ):
        self.__trajectory_switch.switch.checked = settings_manager._show_trajectory
        self.__fouls_switch.switch.checked = settings_manager._show_fouls
        self.__fps_switch.switch.checked = settings_manager._show_fps
        self.__prediction_length_slider.value = settings_manager._prediction_length
        fps_widget.set_enabled(settings_manager._show_fps)

        self.__trajectory_switch.onValueChanged.connect(
            settings_manager.set_show_trajectory
        )
        self.__fouls_switch.onValueChanged.connect(settings_manager.set_show_fouls)
        self.__fps_switch.onValueChanged.connect(settings_manager.set_show_fps)
        self.__fps_switch.onValueChanged.connect(fps_widget.set_enabled)
        self.__prediction_length_slider.onValueChanged.connect(
            settings_manager.set_prediction_length
        )


class QAudioWidget(QHudWidget):
    def __init__(self, parent: "QGame | QObject"):
        super().__init__(cast(QWidget, parent), ":/audio_widget")

        self.__sound_manager = parent.parent().sound_manager
        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QVBoxLayout(self._content_widget)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__main_layout.spacing = 0

        # content

        self.__master_volume_slider = QCustomSliderWidget(
            self._content_widget, "Volume principal", 100, True
        )

        self.__music_volume_slider = QCustomSliderWidget(
            self._content_widget, "Volume Musique", 100, True
        )

        self.__sfx_volume_slider = QCustomSliderWidget(
            self._content_widget, "Volume SFX", 100, True
        )

        self.__master_volume_switch = QSwitchWidget(
            self._content_widget, "Volume principal"
        )

        self.__main_layout.add_widget(self.__master_volume_slider)
        self.__main_layout.add_widget(self.__music_volume_slider)
        self.__main_layout.add_widget(self.__sfx_volume_slider)
        self.__main_layout.add_widget(self.__master_volume_switch)

    def bind_settings(self, settings_manager: SettingsManager):

        self.__master_volume_slider.onValueChanged.connect(
            self.__sound_manager.update_master_volume
        )

        self.__music_volume_slider.onValueChanged.connect(
            self.__sound_manager.update_music_volume
        )

        self.__sfx_volume_slider.onValueChanged.connect(
            self.__sound_manager.update_sfx_volume
        )

        self.__master_volume_switch.onValueChanged.connect(
            self.__sound_manager.toggle_master_mute
        )


class QPhysicsWidget(QHudWidget):
    def __init__(self, parent: QWidget | QObject):
        super().__init__(cast(QWidget, parent), ":/physics_widget")

        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QVBoxLayout(self._content_widget)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__main_layout.spacing = 0

        self.__spin_switch = QSwitchWidget(self._content_widget, "Effets de bille")
        self.__friction_slider = QCustomSliderWidget(
            self._content_widget, "Friction tapis", 20, False, 0, 100, 100
        )
        self.__ball_restitution_slider = QCustomSliderWidget(
            self._content_widget, "Rebond billes", 95, False, 0, 100, 100
        )
        self.__wall_restitution_slider = QCustomSliderWidget(
            self._content_widget, "Rebond bandes", 85, False, 0, 100, 100
        )
        self.__power_slider = QCustomSliderWidget(
            self._content_widget, "Puissance max", 5, False, 1, 10, 9
        )

        self.__friction_slider.link(self.__spin_switch)

        self.__main_layout.add_widget(self.__spin_switch)
        self.__main_layout.add_widget(self.__friction_slider)
        self.__main_layout.add_widget(self.__ball_restitution_slider)
        self.__main_layout.add_widget(self.__wall_restitution_slider)
        self.__main_layout.add_widget(self.__power_slider)

    def bind_settings(self, settings_manager: SettingsManager):
        self.__spin_switch.switch.checked = settings_manager._spin_enabled
        self.__friction_slider.value = settings_manager._cloth_friction
        self.__ball_restitution_slider.value = settings_manager._ball_restitution
        self.__wall_restitution_slider.value = settings_manager._wall_restitution
        self.__power_slider.value = settings_manager._max_shot_power

        self.__spin_switch.onValueChanged.connect(settings_manager.set_spin_enabled)
        self.__friction_slider.onValueChanged.connect(
            settings_manager.set_cloth_friction
        )
        self.__ball_restitution_slider.onValueChanged.connect(
            settings_manager.set_ball_restitution
        )
        self.__wall_restitution_slider.onValueChanged.connect(
            settings_manager.set_wall_restitution
        )
        self.__power_slider.onValueChanged.connect(settings_manager.set_max_shot_power)
