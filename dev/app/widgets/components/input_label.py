from typing import TYPE_CHECKING, cast, override

from PySide6.QtCore import (
    QDateTime,
    QEvent,
    QMargins,
    QMarginsF,
    QObject,
    QPoint,
    QPointF,
    QSize,
    QSizeF,
    Signal,
    Qt,
    QTimer,
)
from PySide6.QtGui import QFont, QResizeEvent
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from engine.managers.profile_manager import Profile, ProfileManager
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel, QAspectRatioWidget
from widgets.components.dropdown import QCustomDropdown

MAX_NAME_SIZE = 10  # the maximum supported name length (in characters)

if TYPE_CHECKING:
    from widgets.pages.player_name_page import QPlayerNamePage


class QCustomInput(QAspectRatioLabel):
    onTextChanged: Signal = Signal(str)
    # valeur obtenus par essai erreur
    RELATIVE_SIZE = QSizeF(0.709, 0.45)
    RELATIVE_POSITION = QPointF(0.16, 0.241)

    def __init__(self, parent: QWidget, placeholder: str):
        super().__init__(parent, ":/input_bg")
        self.alignment = Qt.AlignmentFlag.AlignTop
        self.__container = QAbsolutePositionWidget(self)
        self.__container_layout = QVBoxLayout(self.__container)
        self.__container_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__container_layout.spacing = 0

        self.__input = QLineEdit(self.__container)
        self.__input.font = QFont("Cinzel", weight=3)
        self.__input.frame = False
        self.__input.size_policy = QSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )  # pyright: ignore
        self.__input.placeholder_text = placeholder
        self.__input.textChanged.connect(self.onTextChanged.emit)

        self.__container.relative_size = self.RELATIVE_SIZE
        self.__container.relative_position = self.RELATIVE_POSITION
        self.__container_layout.add_widget(self.__input)
        self.update_overlay()
        QTimer.single_shot(0, self.update_overlay)

    @property
    def profile_name(self) -> str:
        return self.__input.text

    def set_profile_name(self, value: str) -> None:
        self.__input.text = value

    def update_overlay(self):
        pixmap = self.pixmap
        if pixmap is None or pixmap.is_null():
            return

        self.__container.reference_size = pixmap.size()
        self.refresh_font()
        self.__container.absolute_position = QPoint(0, 0)

    def refresh_font(self):
        pixmap = self.pixmap
        if pixmap is None or pixmap.is_null():
            return

        font = self.__input.font
        font.set_pixel_size(max(12, int(pixmap.height() * 0.18)))
        self.__input.font = font

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.update_overlay()


class QInputLabel(QWidget):
    def __init__(self, parent, image_url: str, placeholder: str):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        # private properties
        self.__image_url = image_url
        self.__placeholder = placeholder or "Votre nom ici"
        self.__parent_widget = parent
        # rendering the ui
        self.__render_ui()

    def __render_ui(self):
        self.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.spacing = 0
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright:ignore
        # debug
        # the tag near it
        self.__label_container = QAspectRatioLabel(self, self.__image_url)
        self.__label_container.alignment = (
            Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter
        )
        # i didn't use qss so that i could keep the aspect ratio of the image.
        # the parent of the input will be a normal widget

        self.__input = QCustomInput(self, self.__placeholder)
        self.__dropdown = QCustomDropdown(self.parent().parent())
        self.__input.onTextChanged.connect(lambda _: self._update_suggestions())
        self.__dropdown.onSampleSelected.connect(self.__input.set_profile_name)
        # finally adding the widgets
        self.__main_layout.add_widget(self.__label_container, 1)
        self.__main_layout.add_widget(self.__input, 1)

        self.parent().install_event_filter(self)

        self.schedule_dropdown_update()

    @override
    def event_filter(self, watched: QObject, event: QEvent) -> bool:
        if event.type() == QEvent.Type.Resize and watched is self.__parent_widget:
            self.schedule_dropdown_update()
        return False

    def validate_name(self) -> bool:
        # a method that validates if the input matches the name constraint
        # we won't need regex for now since we are only accepting alpha characters (Aa-Zz)
        return self.__input.profile_name.isalpha()

    def schedule_dropdown_update(self):
        QTimer.single_shot(0, self.update_dropdown)

    def update_dropdown(self):
        pixmap = self.__input.pixmap
        if (
            pixmap is None
            or pixmap.is_null()
            or self.__input.width == 0
            or self.__input.height == 0
        ):
            self.schedule_dropdown_update()
            return

        pos = self.__input.map_to_global(QPoint(0, 0)) + QPoint(
            0, pixmap.size().height()
        )
        player_page: "QPlayerNamePage" = cast("QPlayerNamePage", self.parent().parent())
        pos = player_page.map_from_global(pos)

        self.__dropdown.absolute_position = pos
        self.__dropdown.absolute_size = QSize(
            self.__input.width, int(player_page.height * 0.4)
        )
        self.__dropdown.refresh_click_mask()
        self.__dropdown.raise_()
        self._update_suggestions()

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.schedule_dropdown_update()

    @property
    def profile_name(self) -> str:
        return self.__input.profile_name

    def refresh_font(self):
        self.__input.refresh_font()

    def _suggest_profile_names(self, profile_pattern: str) -> list[str]:
        return [profile.name for profile in self.__recent_profiles()]

    def _update_suggestions(self):
        names = self._suggest_profile_names(self.profile_name)
        profiles_by_name = {p.name: p for p in self.__recent_profiles()}
        self.__dropdown.set_samples(
            [
                (name, f"{profiles_by_name[name].money}$")
                for name in names
                if name in profiles_by_name
            ]
        )

    def __recent_profiles(self) -> list[Profile]:
        profile_manager = ProfileManager()
        indexed_profiles = list(enumerate(profile_manager.profiles))
        indexed_profiles.sort(
            key=lambda item: (
                self.__profile_creation_timestamp(item[1]),
                item[0],
            ),
            reverse=True,
        )
        return [profile for _, profile in indexed_profiles[:3]]

    def __profile_creation_timestamp(self, profile: Profile) -> int:
        creation_time = QDateTime.from_string(
            profile.creation_time, "dd-MM-yyyy HH:mm:ss"
        )
        if creation_time.is_valid():
            return creation_time.to_secs_since_epoch()

        return 0
