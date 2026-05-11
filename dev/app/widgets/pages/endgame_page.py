from typing import TYPE_CHECKING, override

from PySide6.QtCore import QMargins, Qt, Slot, QDateTime
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from widgets.pages.abstract_page import QPage
from widgets.components.heatmaps import QCollisionHeatmap
from engine.game import Game

if TYPE_CHECKING:
    from main import QPageHandler


class QEndGamePage(QPage):
    return_id = "main_page"
    page_id = "endgame_page"

    def __init__(self, parent: "QPageHandler"):
        self._game: Game | None = None
        super().__init__(parent)

    @override
    def _render_ui(self):
        from __feature__ import snake_case, true_property  # pyright: ignore

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(30, 30, 30, 30)  # pyright: ignore
        self.__main_layout.spacing = 20

        # 1. Winner Label
        self.__winner_label = QLabel("...", self)
        self.__winner_label.alignment = Qt.AlignmentFlag.AlignCenter
        self.__winner_label.style_sheet = "color: white;"
        
        font = QFont("Cinzel")
        font.set_pixel_size(48)
        font.set_bold(True)
        self.__winner_label.font = font

        # 2. Heatmaps Widget
        self.__heatmap = QCollisionHeatmap(parent=self)

        # 3. Buttons Layout
        self.__buttons_layout = QHBoxLayout()
        
        self.__quit_btn = QPushButton("Quitter", self)
        self.__save_quit_btn = QPushButton("Sauvegarder et Quitter", self)
        
        self.__quit_btn.set_property("class", "btn")  # pyright: ignore
        self.__save_quit_btn.set_property("class", "btn")  # pyright: ignore

        self.__quit_btn.minimum_height = 50
        self.__save_quit_btn.minimum_height = 50
        self.__quit_btn.cursor = Qt.CursorShape.PointingHandCursor
        self.__save_quit_btn.cursor = Qt.CursorShape.PointingHandCursor

        self.__buttons_layout.add_widget(self.__quit_btn)
        self.__buttons_layout.add_stretch()
        self.__buttons_layout.add_widget(self.__save_quit_btn)

        # Add to Main Layout
        self.__main_layout.add_widget(self.__winner_label)
        self.__main_layout.add_widget(self.__heatmap, 1)
        self.__main_layout.add_layout(self.__buttons_layout)

    @override
    def _handle_widgets(self):
        from __feature__ import snake_case, true_property  # pyright: ignore
        self.__quit_btn.clicked.connect(self.return_to_page)
        self.__save_quit_btn.clicked.connect(self.__on_save_quit)

    def setup_endgame(self, game: Game, winner_name: str):
        from __feature__ import snake_case, true_property  # pyright: ignore
        self._game = game
        self.__winner_label.text = f"{winner_name} a gagné!"
        self.__heatmap.set_data(game.get_heatmap_data())

    @Slot()
    def __on_save_quit(self):
        if self._game:
            save_name = f"{self.__winner_label.text.split()[0]}_{QDateTime.current_date_time().to_string('dd-MM-yyyy_HH-mm-ss')}"
            try:
                self._game.save(save_name)
            except Exception as e:
                print(f"Erreur de sauvegarde: {e}")
        self.return_to_page()