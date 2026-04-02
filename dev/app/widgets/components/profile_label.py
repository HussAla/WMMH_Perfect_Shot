# This is the UI showing the player's user name as well as its scored balls.

# PySide imports and Python

from enum import Enum
from PySide6.QtCore import QMargins
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

# widgets imports

from widgets.components.aspect_ratio_label import QAspectRatioWidget

# engine imports

from engine.player_profile import Profile, ProfileManager
from engine.physics_objects import BallColor,Ball



class ProfileDirection(Enum):
    Left = True
    Right = False
    
    def __str__(self) -> str:
        return "left" if self.value else "right"

class QBallSlot(QWidget):

    def __init__(self,parent: QWidget):
        super().__init__(parent)

    def fill_ball(ball_color: BallColor):
        pass



class QProfileWidget(QWidget):

    def __init__(self, parent: QWidget, profile: Profile, direction: ProfileDirection):
        # profile direction is the side of the widget, whether you want it on the left or on the right.
        super().__init__(parent)
        
        self.__profile: Profile = profile
        self.__direction = direction
        self.__render_ui()
    
    def __render_ui(self):
        from __feature__ import snake_case, true_property # pyright: ignore

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0,0,0,0) # pyright: ignore
        

        self.__profile_container = QAspectRatioWidget(self,f":/profile_label_{self.__direction}")
        self.__profile_label = self.__profile_container.label
        self.__profile_layout = QVBoxLayout(self.__profile_label)

        self.__profile_balls_container = QWidget(self.__profile_label)
        

        self.__main_layout.add_widget(self.__profile_label)






class QProfileContainer(QWidget):
    def __init__(self, parent: QWidget, profile_manager: ProfileManager):
        super().__init__(parent)
        self.__profile_manager = profile_manager

        self._render_ui()

    def _render_ui(self):
        from __feature__ import snake_case, true_property # pyright: ignore
        
        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0,0,0,0) # pyright: ignore


        self.__left_profile = QProfileWidget(self,self.__profile_manager.profiles[0],ProfileDirection.Left)
        self.__right_profile = QProfileWidget(self,self.__profile_manager.profiles[1],ProfileDirection.Right)
        
        self.__main_layout.add_stretch(1)
        self.__main_layout.add_widget(self.__left_profile)
        self.__main_layout.add_widget(self.__right_profile)
        self.__main_layout.add_stretch(1)



