# This is the UI showing the player's user name as well as its scored balls.

# PySide imports and Python

from enum import Enum
from typing import cast
from PySide6.QtCore import QMargins, QPointF, QSizeF
from PySide6.QtGui import QPixmap, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLayout, QVBoxLayout, QWidget

# widgets imports

from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioLabel, QAspectRatioWidget

# engine imports

from engine.player_profile import Profile, ProfileManager
from engine.physics_objects import BallColor,Ball, BallStyle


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
        self.layout().contents_margins = QMargins(0,0,0,0) # pyright: ignore
        self.label.pixmap_original = self.__ball_style.slot_pixmap


    @property
    def ball_style(self):
        return self.__ball_style

    @ball_style.setter
    def ball_style(self,ball_style: BallStyle):
        self.__ball_style = ball_style
        self.__render_ui()

    def fill_image(self, ball_style: BallStyle | None):
        pass


class QBallSlotContainer(QAbsolutePositionWidget):
    
    BALL_SLOT_COUNT = 8

    def __init__(self,parent: QWidget, direction: ProfileDirection, ball_colors_list: list[BallStyle]):
        super().__init__(parent)

        # setting the geometry (par essai-erreur)
        self.relative_size = QSizeF(.42,.25)
        self.relative_position = QPointF(.315,.345)

        # adjusting the side
        if direction == ProfileDirection.Left:
            self.anchor_point = QPointF(1,0)
            self.relative_position = QPointF(1 - self.relative_position.x() , self.relative_position.y())

        self.__sprite_sheet = QPixmap(":/ball_slots")       
        self.__render_ui()
        self.__set_ball_colors(ball_colors_list)
    
    @property
    def sprite_sheet(self):
        return self.__sprite_sheet


    def __set_ball_colors(self, ball_colors_list : list[BallStyle]):
        main_layout = cast(QLayout,self.layout())
        
        # change the ball colors
        for index, child in enumerate(main_layout.children()): 
            slot = cast(QBallSlot,child)
            slot.ball_style = ball_colors_list[index]

    def __render_ui(self):
        
        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0,0,0,0) # pyright: ignore
        # create all slots
        for i in range(self.BALL_SLOT_COUNT):
            ball_slot = QBallSlot(self,BallStyle(BallColor.EMPTY,True,self.sprite_sheet)) # testing
            self.__main_layout.add_widget(ball_slot,1)

class QProfileWidget(QWidget):

    def __init__(self, parent: QWidget, profile: Profile | None, direction: ProfileDirection):
        # profile direction is the side of the widget, whether you want it on the left or on the right.
        super().__init__(parent)
        
        self.__profile: Profile | None = profile
        self.__direction = direction
        self.__render_ui()
    
    def __render_ui(self):
        from __feature__ import snake_case, true_property # pyright: ignore

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0,0,0,0) # pyright: ignore
        

        self.__profile_container = QAspectRatioWidget(self,f":/profile_label_{self.__direction}")
        
        # BALL SLOTS HANDLING
        sprite_sheet = QPixmap(":/ball_slots")
        self.__ball_slots_container = QBallSlotContainer(self,self.__direction,[BallStyle(BallColor.EMPTY,True, sprite_sheet) for i in range(8)])

        # USER NAME HANDLING
        self.__user_name_container = QAbsolutePositionWidget(self.__profile_container)
        
        # these sizings/positions are approximations and are subject to change.
        self.__user_name_container.relative_position = QPointF(0.042,.67) if self.__direction == ProfileDirection.Right else QPointF(.70,.67)
        self.__user_name_container.relative_size = QSizeF(.25,.1)

        self.__user_name_layout = QVBoxLayout(self.__user_name_container)
        self.__user_name_label = QLabel(self.__profile.name if self.__profile else "Unnamed user",self.__user_name_container)
        self.__user_name_layout.contents_margins = QMargins(0,0,0,0) # pyright: ignore
        self.__user_name_label.style_sheet = "color: white"
        self.__user_name_layout.add_widget(self.__user_name_label,1,alignment=Qt.AlignmentFlag.AlignBaseline)

        self.__main_layout.add_widget(self.__profile_container)
        
    def set_profile(self, profile: Profile):
        self.__user_name_label.text = profile.name
        self.__profile = profile




class QProfileContainer(QWidget):
    def __init__(self, parent: QWidget, profile_manager: ProfileManager | None):
        super().__init__(parent)
        self.__profile_manager = profile_manager

        self._render_ui()

    def _render_ui(self):
        from __feature__ import snake_case, true_property # pyright: ignore
        
        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0,0,0,0) # pyright: ignore


        self.__left_profile = QProfileWidget(self,self.__profile_manager.profiles[0] if self.__profile_manager else None,ProfileDirection.Left)
        self.__right_profile = QProfileWidget(self,self.__profile_manager.profiles[1] if self.__profile_manager else None,ProfileDirection.Right)
        
        self.__main_layout.add_stretch(1)
        self.__main_layout.add_widget(self.__left_profile)
        self.__main_layout.add_widget(self.__right_profile)
        self.__main_layout.add_stretch(1)
    
    def update_data(self, profile_manager: ProfileManager):
        self.__left_profile.set_profile(profile_manager.profiles[0])
        self.__right_profile.set_profile(profile_manager.profiles[1])


