# This is the UI showing the player's user name as well as its scored balls.

# PySide imports and Python

from enum import Enum

# other imports
from random import choice
from typing import cast, override

# engine imports
from engine.physics_objects import Ball, BallColor, BallStyle
from engine.player_profile import Profile, ProfileManager

# pyside6 imports
from PySide6.QtCore import QMargins, QPoint, QPointF, QSize, QSizeF, Slot
from PySide6.QtGui import QPixmap, QResizeEvent, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLayout, QVBoxLayout, QWidget

# widgets imports
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioLabel, QAspectRatioWidget


class ProfileDirection(Enum):
    Left = True
    Right = False

    def __str__(self) -> str:
        return "left" if self.value else "right"


class QBallSlot(QAspectRatioWidget):
    def __init__(self, parent: QWidget, ball_style: BallStyle):
        super().__init__(parent, "")

        self.__ball_style: BallStyle = ball_style

        self.__render_ui()

    def __render_ui(self):
        self.layout().contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.label.pixmap_original = self.__ball_style.slot_pixmap

    @property
    def ball_style(self):
        return self.__ball_style

    @ball_style.setter
    def ball_style(self, ball_style: BallStyle):
        self.__ball_style = ball_style
        self.__render_ui()


class QBallSlotContainer(QAbsolutePositionWidget):
    BALL_SLOT_COUNT = 8
    SCALE_POS = QPointF(0.27, 0.334)
    SCALE_SIZE = QSizeF(0.41, 0.34)

    def __init__(self, parent: QWidget, direction: ProfileDirection):
        super().__init__(parent)

        self.__sprite_sheet = QPixmap(":/ball_slots")
        self.__render_ui()

    def __render_ui(self):
        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        # create all slots
        for _ in range(self.BALL_SLOT_COUNT):
            ball_slot = QBallSlot(
                self, BallStyle(BallColor.EMPTY, True, self.sprite_sheet)
            )  # testing
            self.__main_layout.add_widget(ball_slot, 1)

    @property
    def sprite_sheet(self):
        return self.__sprite_sheet

    @property
    def ball_colors(self) -> list[BallStyle]:
        return self.__ball_colors

    @Slot()
    def set_ball_colors(self, ball_colors_list: list[BallStyle]):

        self.__ball_colors = ball_colors_list
        # change the ball colors
        object_list = self.children()
        object_list.pop(
            0
        )  # remove the layout from the list, keeping therefore only the ball slots

        if len(object_list) != len(ball_colors_list):
            raise Exception("error in argument #1 : list is not long enough!")

        for index, child in enumerate(object_list):
            slot = cast(QBallSlot, child)
            slot.ball_style = ball_colors_list[index]


class QUserNameContainer(QAbsolutePositionWidget):
    # the widget that holds the username
    # must be dynamically updated.
    SCALE_POS = QPointF(0.695, 0.69)
    SCALE_SIZE = QSizeF(0.265, 0.12)

    def __init__(self, parent: "QProfileWidget", profile: Profile):
        super().__init__(parent)

        self.__profile = profile
        self.__render_ui()

    def __render_ui(self):
        # these sizings/positions are approximations and are subject to change.
        self.__user_name_layout = QVBoxLayout(self)
        self.__user_name_label = QLabel(
            self.__profile.name if self.__profile else "Unnamed user", self
        )
        self.__user_name_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__user_name_label.style_sheet = "color: white"
        self.__user_name_layout.add_widget(
            self.__user_name_label, 1, alignment=Qt.AlignmentFlag.AlignBaseline
        )

    def update_profile(self, profile: Profile):
        self.__profile = profile
        self.__user_name_label.text = self.__profile.name


class QProfileWidget(QAspectRatioLabel):
    # the actual profile holding the image and the user name container
    def __init__(self, parent: QWidget, profile: Profile, direction: ProfileDirection):
        # profile direction is the side of the widget, whether you want it on the left or on the right.
        super().__init__(parent, f":/profile_label_{direction}")

        self.__profile: Profile = profile
        self.__direction = direction
        self.__render_ui()

    def __render_ui(self):
        from __feature__ import snake_case, true_property  # pyright: ignore

        # BALL SLOTS HANDLING
        self.__ball_slots_container = QBallSlotContainer(self, self.__direction)
        self.__ball_slots_container.relative_size = QBallSlotContainer.SCALE_SIZE

        def inverse_pos(pos: QPointF, size: QSizeF) -> QPointF:
            return QPointF(
                1 - pos.x() - size.width(),
                pos.y(),
            )

        self.__ball_slots_container.relative_position = (
            QBallSlotContainer.SCALE_POS
            if self.__direction == ProfileDirection.Left
            else inverse_pos(
                QBallSlotContainer.SCALE_POS, QBallSlotContainer.SCALE_SIZE
            )
        )

        # USER NAME HANDLING
        self.__user_name_container = QUserNameContainer(self, self.__profile)
        self.__user_name_container.relative_size = QUserNameContainer.SCALE_SIZE
        self.__user_name_container.relative_position = (
            QUserNameContainer.SCALE_POS
            if self.__direction == ProfileDirection.Left
            else inverse_pos(
                QUserNameContainer.SCALE_POS, QUserNameContainer.SCALE_SIZE
            )
        )

    def set_profile(self, profile: Profile):
        self.__user_name_container.update_profile(profile)
        self.__profile = profile

    @property
    def sprite_sheet(self) -> QPixmap:
        return self.__ball_slots_container.sprite_sheet

    @property
    def ball_colors(self) -> list[BallStyle]:
        return self.__ball_slots_container.ball_colors

    @ball_colors.setter
    def ball_colors(self, colors: list[BallStyle]):
        self.__ball_slots_container.set_ball_colors(colors)

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        # update each positions

        # start with the username container

        self.__user_name_container.reference_size = self.pixmap.size()
        self.__user_name_container.absolute_position = self.pixmap_position

        # now the ball slot container

        self.__ball_slots_container.reference_size = self.pixmap.size()
        self.__ball_slots_container.absolute_position = self.pixmap_position


class QProfileContainer(QWidget):
    def __init__(self, parent: QWidget, profile_manager: ProfileManager | None):
        super().__init__(parent)
        self.__profile_manager = profile_manager

        self._render_ui()

    def _render_ui(self):
        from __feature__ import snake_case, true_property  # pyright: ignore

        self.set_fixed_height(150)
        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__left_profile = QProfileWidget(
            self,
            self.__profile_manager.profiles[0] if self.__profile_manager else None,
            ProfileDirection.Left,
        )
        self.__right_profile = QProfileWidget(
            self,
            self.__profile_manager.profiles[1] if self.__profile_manager else None,
            ProfileDirection.Right,
        )

        # TESTING
        self.__left_profile.ball_colors = [
            BallStyle(
                choice(list(BallColor)),
                choice([False, True]),
                self.__left_profile.sprite_sheet,
            )
            for _ in range(QBallSlotContainer.BALL_SLOT_COUNT)
        ]
        self.__right_profile.ball_colors = [
            BallStyle(
                choice(list(BallColor)),
                choice([False, True]),
                self.__left_profile.sprite_sheet,
            )
            for _ in range(QBallSlotContainer.BALL_SLOT_COUNT)
        ]
        ###

        self.__main_layout.add_widget(self.__left_profile, 1)
        self.__main_layout.add_widget(self.__right_profile, 1)

    def update_data(self, profile_manager: ProfileManager):
        self.__left_profile.set_profile(profile_manager.profiles[0])
        self.__right_profile.set_profile(profile_manager.profiles[1])
