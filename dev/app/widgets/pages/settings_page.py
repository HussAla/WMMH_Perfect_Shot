# this page handles the settings of the game
# such as volume, sensitivity and controls (maybe)


# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from typing import TYPE_CHECKING, override

from PySide6.QtCore import QMargins
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget
from widgets.components.input_label import QInputLabel
from widgets.components.page_title import QPageTitle
from widgets.components.return_btn import QReturnBtn
from widgets.components.settings_page.settings_section import QSettingsSection
from widgets.components.settings_page.slider import QCustomSliderWidget
from widgets.components.settings_page.switch import QSwitchWidget
from widgets.pages.abstract_page import QPage

if TYPE_CHECKING:
    from main import QPageHandler


class QControlsSection(QSettingsSection):
    CONTROLS_SECTION_HEIGHT = 330

    def __init__(self, parent: "QSettingsPage"):
        super().__init__(parent, ":/controls_title")

        self.__render_ui()

    @override
    def __render_ui(self):

        self.set_fixed_height(self.CONTROLS_SECTION_HEIGHT)
        self.__mouse_sensitivity = QCustomSliderWidget(self, "Sensibilite souris")
        self.__tablet_sensitivity = QCustomSliderWidget(
            self, "Sensibilite tablette", 2, False, 1, 5, 4
        )
        self.__tablet_enabled = QSwitchWidget(self, "Tablette active")

        self.__tablet_sensitivity.link(self.__tablet_enabled)

        self.main_layout.add_widget(self.__mouse_sensitivity)
        self.main_layout.add_widget(self.__tablet_sensitivity)
        self.main_layout.add_widget(self.__tablet_enabled)


class QAudioSection(QSettingsSection):
    SECTION_HEIGHT = 250

    def __init__(self, parent: "QSettingsPage"):
        super().__init__(parent, ":/audio_title")

        self.__render_ui()

    @override
    def __render_ui(self):
        self.set_fixed_height(self.SECTION_HEIGHT)
        self.__sound_enabled = QSwitchWidget(self, "Son active")
        self.__volume = QCustomSliderWidget(self, "Volume")

        self.main_layout.add_widget(self.__sound_enabled)
        self.main_layout.add_widget(self.__volume)

        self.__volume.link(self.__sound_enabled)


class QSettingsPage(QPage):
    return_id = "main_page"
    page_id = "settings_page"
    TITLE_HEIGHT = 110

    def __init__(self, parent: "QPageHandler"):
        super().__init__(parent)

    @override
    def _render_ui(self):
        from __feature__ import snake_case, true_property

        self.__main_layout = QVBoxLayout(self)

        # adding the page title first
        self.__page_title = QPageTitle(self, ":/settings_title")
        self.__page_title.set_fixed_height(self.TITLE_HEIGHT)

        self.__container = QWidget(self)
        self.__container_layout = QVBoxLayout(self.__container)
        self.__container_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        # adding the audio section
        self.__audio_section = QAudioSection(self)

        # adding the controles section
        self.__controls_section = QControlsSection(self)

        # adding the return component
        self.__return_comp = QReturnBtn(self, self._parent)

        # finally adding to the layout
        self.__container_layout.add_stretch(2)
        self.__container_layout.add_widget(self.__audio_section)
        self.__container_layout.add_stretch(1)
        self.__container_layout.add_widget(self.__controls_section)
        self.__container_layout.add_stretch(2)

        self.__main_layout.add_widget(self.__page_title)
        self.__main_layout.add_widget(self.__container)
        self.__main_layout.add_widget(self.__return_comp)

    @override
    def _handle_widgets(self):
        pass
