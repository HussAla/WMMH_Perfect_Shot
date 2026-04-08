from PySide6.QtWidgets import QVBoxLayout, QWidget

from dev.app.widgets.components.aspect_ratio_label import QAspectRatioLabel
from dev.app.widgets.components.image_button import QImageButton

class QExistingProfilesBtn(QImageButton):
    def __init__(self, parent: QWidget):
        super().__init__(parent,":/existing_profile_btn")

class QExistingProfilesContainer(QWidget):
    def __init__(self,parent: QWidget):
        super().__init__(parent)

        self._render_ui();

    def _render_ui(self):

        self.__main_layout = QVBoxLayout(self)
        
        self.__image_background = QAspectRatioLabel(self,"") # TODO: generate a background image


        self.__main_layout.add_widget(self.__image_background,1) # make it take the whole space



