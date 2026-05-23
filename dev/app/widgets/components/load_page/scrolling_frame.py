from typing import cast, override

from engine.managers.save_manager import GameStats, SaveManager
from PySide6.QtCore import QDateTime, QLocale, QMargins, QSize, Signal
from PySide6.QtGui import QFont, QPainter, QPaintEvent, QPixmap, QResizeEvent, Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from widgets.components.image_button import QImageButton


class QScrollingFrame(QScrollArea):
    onLoadRequest: Signal = Signal(GameStats)  # TODO: link with the QGamePage
    from __feature__ import snake_case, true_property  # pyright: ignore

    def __init__(self, parent: QWidget, save_manager: SaveManager):
        super().__init__(parent)
        self.object_name = "scrolling_frame"

        self.__save_manager = save_manager
        self.__samples: list[QSampleWidget] = []
        self.__render_ui()

    def __render_ui(self):

        # removing the default area scroll frame
        self.widget_resizable = True
        self.set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.viewport().set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.style_sheet = """
            QScrollArea {
                background: transparent;
                border: none;
            }

            QScrollArea > QWidget > QWidget {
                background: transparent;
            }
        """

        self.__content = QWidget(self)
        self.__main_layout = QVBoxLayout(self.__content)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.set_widget(self.__content)

        # TODO: sort profiles by the most recent

        self.load_games(self.get_games())

    def get_games(self):
        games = self.__save_manager.games[:5]
        games.sort(key=lambda e: e.time_of_save)
        return games

    def refresh_games(self):
        self.load_games(self.get_games())

    def clear_games(self):
        for sample in self.__samples:
            self.__main_layout.remove_widget(sample)
            sample.delete_later()
        self.__samples.clear()

    def load_games(self, games: list[GameStats]):
        # load the games into the ui
        self.clear_games()

        for game in games:
            sample = QSampleWidget(self, game)
            sample.onLoadRequest.connect(self.onLoadRequest.emit)
            self.__samples.append(sample)
            self.__main_layout.add_widget(
                sample, alignment=Qt.AlignmentFlag.AlignHCenter
            )
        self.__main_layout.add_stretch()


class QSampleWidget(QWidget):
    onLoadRequest: Signal = Signal(GameStats)

    RELATIVE_WIDTH = 0.6

    def __init__(self, parent: "QScrollingFrame", game: GameStats):
        super().__init__(parent)

        self.__original_pixmap = QPixmap(":/load_bg")  # TODO: change the url
        self.__pixmap = QPixmap()

        self.__profile_1 = game.player_1_stats.profile
        self.__profile_2 = game.player_2_stats.profile
        self.__game_stats = game

        self.__render_ui()

        # make the size hint the maximum allowed size
        self.size_policy = QSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum
        )  # pyright: ignore

    def __render_ui(self):

        self.__main_layout = QHBoxLayout(self)

        # self.__main_layout.alignment = Qt.AlignmentFlag.AlignVCenter  # pyright: ignore

        # user's name
        self.__user_name = QLabel(self)
        self.__user_name.set_property("class", "user_name")
        self.__user_name.text = f"{self.__profile_1.name} VS\n{self.__profile_2.name}"
        # date

        self.__date = QLabel(self)
        self.__date.set_property("class", "date")

        # getting the time in french canadian
        locale = QLocale(QLocale.Language.French, QLocale.Country.Canada)
        dt = QDateTime.from_secs_since_epoch(self.__game_stats.start_time)
        self.__date.text = locale.to_string(dt, "dddd d MMMM yyyy, HH:mm")

        # load button

        self.__load_btn = QImageButton(self, ":/load_btn")

        # adding to the layout

        self.__main_layout.add_stretch(1)
        self.__main_layout.add_widget(self.__user_name, 2)
        self.__main_layout.add_widget(self.__date, 2)
        self.__main_layout.add_widget(self.__load_btn, 3)
        self.__main_layout.add_stretch(1)

        # link it
        self.__load_btn.clicked.connect(
            lambda: self.onLoadRequest.emit(self.__game_stats)
        )

    @override
    def size_hint(self, /) -> QSize:  # pyright: ignore
        return self.__pixmap.size()

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        parent: QScrollingFrame = cast(QScrollingFrame, self.parent())
        self.__pixmap = self.__original_pixmap.scaled_to_width(
            int(parent.width * self.RELATIVE_WIDTH),
            Qt.TransformationMode.SmoothTransformation,
        )

    @override
    def paint_event(self, event: QPaintEvent):
        super().paint_event(event)

        painter = QPainter(self)

        # draw the background image

        painter.draw_pixmap(0, 0, self.__pixmap)
